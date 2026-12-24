"""Plays the pass list of the real Fuse (recorded by record.lua) on the GPU, outside Resolve. Call use(PLUGIN) first.

    job = Job(1920, 1080, depth=(1920, 1080), look="Room Haze", density=0.6)
    out = render(job, src, depth)          # numpy arrays (h, w, 4), top row first"""
import ctypes as C
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import gen as B
import harness as H

FUSCRIPT = r"C:\Program Files\Blackmagic Design\DaVinci Resolve\fuscript.exe"
FUSE = P = Params = STRUCT = None
PRELUDE = H.PRELUDE.replace("#define __TEXTURE__ TexRef", "") + r"""
#define __TEXTURE2D__ TexRef
struct TexOut { float* p; int w, h; };
#define __TEXTURE2D_WRITE__ TexOut
#define __KERNEL__ extern "C" __global__
#define __CONSTANTREF__ const
#define DEFINE_KERNEL_ITERATORS_XY(x, y) int x = blockIdx.x * blockDim.x + threadIdx.x, y = blockIdx.y * blockDim.y + threadIdx.y;
#define _tanf tanf
#define _atan2f atan2f
__DEVICE__ float4 _tex2DVec4(TexRef t, int x, int y) {
  x = x < 0 ? 0 : (x >= t.w ? t.w - 1 : x); y = y < 0 ? 0 : (y >= t.h ? t.h - 1 : y);
  const float* q = t.p + ((size_t)y * t.w + x) * 4; return make_float4(q[0], q[1], q[2], q[3]); }
__DEVICE__ void _tex2DVec4Write(TexOut t, int x, int y, float4 c) {
  if (x < 0 || y < 0 || x >= t.w || y >= t.h) return;
  float* q = t.p + ((size_t)y * t.w + x) * 4; q[0] = c.x; q[1] = c.y; q[2] = c.z; q[3] = c.w; }
"""


class Tex(C.Structure):
    _fields_ = [("p", C.c_uint64), ("w", C.c_int), ("h", C.c_int)]


_mods = {}


def use(plugin):
    global FUSE, P, Params, STRUCT
    B.use(plugin)
    FUSE, P = B.fuse_path(), plugin.panel
    Params = type("Params", (C.Structure,), {"_fields_": [(n, C.c_int if t == "int" else C.c_float) for t, n in P.params()]})
    STRUCT = "typedef struct {\n" + "\n".join(f"  {t} {n};" for t, n in P.params()) + "\n} " + plugin.prefix + "Params;\n"
    _mods.clear()


def kernel(name):
    if name not in _mods:
        src = B.kernels()[name[len(B.G.prefix):]][0]
        mod, log = H.compile_module(PRELUDE + STRUCT + src)
        fn = C.c_void_p()
        H._ck(H.cu.cuModuleGetFunction(C.byref(fn), mod, name.encode()), "function")
        _mods[name] = fn
    return _mods[name]


class Job:
    def __init__(self, w, h, depth=None, look=None, time=0, quick=False, fail=None, **set_):
        self.w, self.h, self.depth, self.look, self.time, self.quick, self.fail, self.set = w, h, depth, look, time, quick, fail, set_

    def lua(self):
        def v(x):
            return f"{{ {x[0]!r}, {x[1]!r} }}" if isinstance(x, (tuple, list)) else repr(x)
        vals = {}
        for k, x in self.set.items():
            if isinstance(x, (tuple, list)) and len(x) == 3:
                vals.update({k + n: c for n, c in zip(("Red", "Green", "Blue"), x)})
            else:
                vals[k] = x
        zw, zh = self.depth or (0, 0)
        load = f"load = {[n for n, _ in P.LOOKS].index(self.look)}, " if self.look else ""
        fail = f'fail = "{self.fail}", ' if self.fail else ""
        return f"{{ w = {self.w}, h = {self.h}, zw = {zw}, zh = {zh}, time = {self.time}, quick = {str(self.quick).lower()}, {load}{fail}set = {{ " + ", ".join(f"{k} = {v(x)}" for k, x in vals.items()) + " } }"


def record(jobs):
    """pass lists of several jobs, one start of the Lua host"""
    tmp = Path(tempfile.mkdtemp()) / "driver.lua"
    tmp.write_text(f"FUSE_PATH = [[{FUSE.as_posix()}]]\nJOBS = {{\n" + ",\n".join(j.lua() for j in jobs) + "\n}\n" + (HERE / "record.lua").read_text(encoding="ascii"), encoding="ascii")
    r = subprocess.run([FUSCRIPT, "-l", "lua", str(tmp)], capture_output=True, text=True, timeout=120)
    plans, info, fails, ended = [], "", [], False
    for l in (r.stdout + r.stderr).splitlines():
        f = l.split("|")
        if f[0] == "JOB":
            plans.append(dict(passes=[], out=None, hidden=[], log=[]))
        elif f[0] == "PASS":
            plans[-1]["passes"].append((f[1], f[2], f[3].split(","), [float(x) for x in f[4].split(",")]))
        elif f[0] == "OUT":
            plans[-1]["out"] = f[1]
        elif f[0] == "HIDDEN":
            plans[-1]["hidden"] = f[1].split(",") if f[1] else []
        elif f[0] == "INFO":
            info = l[5:]
        elif f[0] == "END":
            ended = True
        elif l.strip() and "Copyright" not in l and "Interpreter" not in l:
            (plans[-1]["log"] if plans and not l.startswith("FAIL") else fails).append(l)
    if not ended:
        fails.append("the Lua host stopped: " + " / ".join((r.stdout + r.stderr).splitlines()[-3:]))
    return plans, info, fails


def upload(a):
    a = np.ascontiguousarray(a[::-1].astype(np.float32))
    b = H.Buf(a.nbytes).put(a.ctypes.data_as(C.c_void_p))
    b.shape = a.shape
    return b


def download(b, w, h):
    a = np.empty((h, w, 4), np.float32)
    H._ck(H.cu.cuMemcpyDtoH_v2(a.ctypes.data_as(C.c_void_p), b.p, C.c_size_t(a.nbytes)), "download")
    return a[::-1]


def play(plan, pics, keep=(), clock=None):
    """runs one pass list; pics: id -> buffer. Returns the output (and the pictures of the passes named in keep)."""
    bufs, left, kept = dict(pics), {}, {}
    for i, (_, _, tex, _) in enumerate(plan["passes"]):
        for t in tex:
            left[t.split("=")[1].split(":")[0]] = i
    size = None
    for i, (name, out, tex, vals) in enumerate(plan["passes"]):
        p = Params()
        for (f, t), v in zip(Params._fields_, vals):
            setattr(p, f, int(v) if t is C.c_int else v)
        pb = H.Buf(C.sizeof(Params)).put(C.byref(p))
        oid, os = out.split(":")
        w, h = map(int, os.split("x"))
        o = H.Buf(w * h * 16)
        args = [C.c_uint64(pb.p.value)]
        for t in tex:
            tid, ts = t.split("=")[1].split(":")
            tw, th = map(int, ts.split("x"))
            args.append(Tex(bufs[tid].p.value, tw, th))
        args.append(Tex(o.p.value, w, h))
        arr = (C.c_void_p * len(args))(*[C.cast(C.byref(a), C.c_void_p) for a in args])
        fn = kernel(name)
        t0 = time.perf_counter()
        H._ck(H.cu.cuLaunchKernel(fn, (w + 7) // 8, (h + 7) // 8, 1, 8, 8, 1, 0, None, arr, None), "launch " + name)
        H._ck(H.cu.cuCtxSynchronize(), "run " + name)
        if clock is not None:
            clock[name] = clock.get(name, 0.0) + (time.perf_counter() - t0) * 1000
        bufs[oid], size = o, (w, h)
        if name[len(B.G.prefix):] in keep:
            kept[name[len(B.G.prefix):]] = download(o, w, h)
        for k in [k for k in bufs if left.get(k, -1) <= i and k not in pics and k != oid]:
            del bufs[k]
    res = download(bufs[plan["out"]], *size)
    return (res, kept) if keep else res


def render(job, src, depth=None, keep=(), clock=None):
    plans, _, fails = record([job])
    assert not fails, fails
    pics = {"src": upload(src)}
    if depth is not None:
        pics["depth"] = upload(depth)
    for k in list(pics):
        pics[k + "-"] = pics[k + "+"] = pics[k]
    return play(plans[0], pics, keep, clock)
