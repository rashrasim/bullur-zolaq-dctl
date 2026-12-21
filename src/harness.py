"""Compiles the generated DCTLs with NVRTC (the CUDA runtime compiler that ships
with Resolve) and runs them on the GPU, outside Resolve."""
import ctypes as C
import os
import re
import struct
import time
import zlib

RESOLVE = r"C:\Program Files\Blackmagic Design\DaVinci Resolve"

PRELUDE = r"""
#define DEVICE_IS_CUDA
#define __DEVICE__ __device__ static inline
struct TexRef { const float* p; int w, h; };
#define __TEXTURE__ TexRef
__DEVICE__ float _tex2D(TexRef t, int x, int y) {
  x = x < 0 ? 0 : (x >= t.w ? t.w - 1 : x); y = y < 0 ? 0 : (y >= t.h ? t.h - 1 : y);
  return t.p[((size_t)y * t.w + x) * 4]; }
#define _fabs fabsf
#define _powf powf
#define _logf logf
#define _log2f log2f
#define _log10f log10f
#define _expf expf
#define _exp2f exp2f
#define _exp10f exp10f
#define _copysignf copysignf
#define _fmaxf fmaxf
#define _fminf fminf
#define _sqrtf sqrtf
#define _floorf floorf
#define _cosf cosf
#define _sinf sinf
#define _asinf asinf
#define _tanf tanf
__DEVICE__ float _clampf(float x, float a, float b) { return fminf(fmaxf(x, a), b); }
__DEVICE__ float _mix(float a, float b, float t) { return a + (b - a) * t; }
struct UiColor { float r, g, b; };
"""

KERNEL = r"""
extern "C" __global__ void run(const float* src, float* dst, int w, int h) {
  int x = blockIdx.x * blockDim.x + threadIdx.x, y = blockIdx.y * blockDim.y + threadIdx.y;
  if (x >= w || y >= h) return;
  TexRef r = {src, w, h}, g = {src + 1, w, h}, b = {src + 2, w, h};
#ifdef WITH_ALPHA
  TexRef a = {src + 3, w, h};
  float4 c = transform(w, h, x, y, r, g, b, a);
#else
  float3 c = transform(w, h, x, y, r, g, b);
#endif
  float* o = dst + ((size_t)y * w + x) * 4; o[0] = c.x; o[1] = c.y; o[2] = c.z; o[3] = 1.0f; }
extern "C" __global__ void curve(const float* src, float* dst, int n, int s) {
  int i = blockIdx.x * blockDim.x + threadIdx.x; if (i >= n) return;
  dst[2 * i] = g_fromLin1(src[i], s); dst[2 * i + 1] = g_toLin1(dst[2 * i], s); }
"""

os.add_dll_directory(RESOLVE)
os.environ["PATH"] = RESOLVE + os.pathsep + os.environ["PATH"]
_builtins = C.WinDLL(os.path.join(RESOLVE, "nvrtc-builtins64_128.dll"))
rtc = C.WinDLL(os.path.join(RESOLVE, "nvrtc64_120_0.dll"))
cu = C.WinDLL("nvcuda.dll")


def _ck(r, what):
    if r:
        raise RuntimeError(f"{what} failed: {r}")


_dev, _ctx = C.c_int(), C.c_void_p()
_ck(cu.cuInit(0), "cuInit")
_ck(cu.cuDeviceGet(C.byref(_dev), 0), "cuDeviceGet")
_ck(cu.cuCtxCreate_v2(C.byref(_ctx), 0, _dev), "cuCtxCreate")


def ui_names(text):
    return re.findall(r"^DEFINE_UI_PARAMS\((\w+), ([^,]+), (\w+), (.*)\)$", text, re.M)


def translate(text, frame=0, **over):
    """Turns the DEFINE_UI_PARAMS lines into constants, as Resolve's UI would."""
    defs = []
    seen = set()
    for var, label, kind, rest in ui_names(text):
        seen.add(var)
        if kind == "DCTLUI_COLOR_PICKER":
            v = over.get(var, [float(t.strip().rstrip("f")) for t in rest.split(",")])
            defs.append(f"__DEVICE__ UiColor get_{var}() {{ UiColor c = {{{v[0]}f, {v[1]}f, {v[2]}f}}; return c; }}\n#define {var} get_{var}()")
            continue
        val = over.get(var, rest.split(",")[0].strip())
        if kind == "DCTLUI_COMBO_BOX":
            names = re.search(r"\{([^}]*)\}", rest).group(1)
            labels = re.findall(r"\{([^}]*)\}", rest)[1]
            assert len(names.split(",")) == len(labels.split(",")), var
            defs.append(f"enum {{{names}}};")
            defs.append(f"#define {var} ((int){val})")
        elif kind == "DCTLUI_SLIDER_INT":
            defs.append(f"#define {var} ((int){val})")
        else:
            defs.append(f"#define {var} ({float(val)!r}f)")
    unknown = set(over) - seen
    assert not unknown, f"unknown parameters {unknown}"
    body = re.sub(r"^DEFINE_UI_\w+\(.*\)$", "", text, flags=re.M)
    alpha = "#define WITH_ALPHA\n" if "p_TexA)" in text else ""
    body = body.replace("DEFINE_DCTL_ALPHA_MODE_STRAIGHT", "")
    return PRELUDE + alpha + f"#define TIMELINE_FRAME_INDEX {int(frame)}\n" + "\n".join(defs) + "\n" + body + KERNEL


def compile_module(source):
    prog = C.c_void_p()
    _ck(rtc.nvrtcCreateProgram(C.byref(prog), source.encode(), b"bullur.cu", 0, None, None), "create")
    opts = [b"--gpu-architecture=compute_75", b"--use_fast_math=false"]
    opts = opts[:1] + [o.encode() for o in os.environ.get("HARNESS_NVRTC_OPTS", "").split()]
    arr = (C.c_char_p * len(opts))(*opts)
    r = rtc.nvrtcCompileProgram(prog, len(opts), arr)
    n = C.c_size_t()
    rtc.nvrtcGetProgramLogSize(prog, C.byref(n))
    log = C.create_string_buffer(n.value + 1)
    rtc.nvrtcGetProgramLog(prog, log)
    if r:
        raise RuntimeError(log.value.decode(errors="replace")[:4000])
    rtc.nvrtcGetPTXSize(prog, C.byref(n))
    ptx = C.create_string_buffer(n.value + 1)
    rtc.nvrtcGetPTX(prog, ptx)
    mod = C.c_void_p()
    _ck(cu.cuModuleLoadData(C.byref(mod), ptx), "module load")
    return mod, log.value.decode(errors="replace").strip()


UTIL = r"""
__device__ float hsh(int i, int k) { unsigned int h = (unsigned)i * 1597334677u ^ (unsigned)k * 3812015801u;
  h = h * 747796405u + 2891336453u; h = ((h >> ((h >> 28) + 4u)) ^ h) * 277803737u; return (float)(((h >> 22) ^ h) >> 8) / 16777216.0f; }
__device__ float sst(float a, float b, float x) { float t = fminf(fmaxf((x - a) / (b - a), 0.f), 1.f); return t * t * (3.f - 2.f * t); }
#define XY int x = blockIdx.x * blockDim.x + threadIdx.x, y = blockIdx.y * blockDim.y + threadIdx.y; if (x >= w || y >= h) return; size_t i = (size_t)y * w + x;
// an original synthetic night scene: defocused street lights behind a figure
extern "C" __global__ void scene(float4* dst, int w, int h) { XY
  float u = (x + .5f - w * .5f) / (h * .5f), v = (h * .5f - y - .5f) / (h * .5f), g = (v + 1.f) * .5f;
  float gl = .9f * expf(-powf((v + .15f) / .25f, 2.f));
  float c[3] = {.03f + (.012f - .03f) * g + .1f * gl, .02f + (.035f - .02f) * g + .045f * gl, .028f + (.06f - .028f) * g + .02f * gl};
  const float pal[6][3] = {{1,.45f,.12f},{1,.75f,.4f},{.15f,.55f,1},{1,.12f,.1f},{.2f,.9f,.6f},{1,.9f,.8f}};
  for (int k = 0; k < 90; k++) {
    float cx = hsh(k, 1) * 3.6f - 1.8f, cy = .05f + (hsh(k, 2) + hsh(k, 3) - 1.f) * .85f, r = .015f + .07f * hsh(k, 4);
    float d = hypotf(u - cx, v - cy), q = fminf(d / r, 1.f), a = (1.f - sst(r - .006f, r + .006f, d)) * (.55f + .45f * q * q * q) * (.15f + .75f * hsh(k, 5));
    int p = (int)(hsh(k, 6) * 5.99f); for (int j = 0; j < 3; j++) c[j] += a * pal[p][j]; }
  float e = hypotf((u - .05f) / .21f, (v - .18f) / .28f), b = hypotf((u - .05f) / .62f, (v + 1.05f) / .78f);
  float m = fmaxf(1.f - sst(.98f, 1.02f, e), 1.f - sst(.99f, 1.01f, b));
  if (v < 0.f && v > -.35f) m = fmaxf(m, 1.f - sst(.08f, .09f, fabsf(u - .05f)));
  float s = .35f + .9f * sst(-.15f, .25f, u), t = .5f + sst(-.4f, .5f, u);
  float f[3] = {.22f * s, .115f * s, .075f * s}; if (v < -.3f) { f[0] = .035f * t; f[1] = .045f * t; f[2] = .07f * t; }
  float o[3]; for (int j = 0; j < 3; j++) o[j] = powf(fminf(c[j] * (1.f - m) + f[j] * m, 1.f), 1.f / 2.4f);
  dst[i] = make_float4(o[0], o[1], o[2], 1.f); }
extern "C" __global__ void ramp(float4* dst, int w, int h) { XY float r = (float)x / (w - 1); dst[i] = make_float4(r, r, r, 1.f); }
extern "C" __global__ void white(float4* dst, int w, int h) { XY dst[i] = make_float4(1.f, 1.f, 1.f, 1.f); }
struct Stats { double sum; unsigned int maxbits, bad, outside, changed; };
extern "C" __global__ void stats(const float4* a, const float4* b, const float4* m, Stats* s, int w, int h) { XY
  float4 p = a[i], q = b[i];
  if (!(isfinite(p.x) && isfinite(p.y) && isfinite(p.z))) { atomicAdd(&s->bad, 1u); return; }
  float d0 = fabsf(p.x - q.x), d1 = fabsf(p.y - q.y), d2 = fabsf(p.z - q.z), mx = fmaxf(d0, fmaxf(d1, d2));
  atomicAdd(&s->sum, (double)(d0 + d1 + d2) / 3.0); atomicMax(&s->maxbits, __float_as_uint(mx));
  if (m[i].x == 0.f) { atomicAdd(&s->outside, 1u); if (mx != 0.f) atomicAdd(&s->changed, 1u); } }
// f x f box downsample into 8-bit RGB
extern "C" __global__ void to8(const float4* src, unsigned char* dst, int w, int h, int f) {
  int x = blockIdx.x * blockDim.x + threadIdx.x, y = blockIdx.y * blockDim.y + threadIdx.y; if (x >= w / f || y >= h / f) return;
  float r = 0, g = 0, b = 0; for (int j = 0; j < f; j++) for (int k = 0; k < f; k++) { float4 p = src[(size_t)(y * f + j) * w + x * f + k]; r += p.x; g += p.y; b += p.z; }
  unsigned char* o = dst + ((size_t)y * (w / f) + x) * 3; float n = 1.f / (f * f);
  o[0] = (unsigned char)(fminf(fmaxf(r * n, 0.f), 1.f) * 255.f + .5f); o[1] = (unsigned char)(fminf(fmaxf(g * n, 0.f), 1.f) * 255.f + .5f); o[2] = (unsigned char)(fminf(fmaxf(b * n, 0.f), 1.f) * 255.f + .5f); }
"""


class Stats(C.Structure):
    _fields_ = [("sum", C.c_double), ("maxbits", C.c_uint), ("bad", C.c_uint), ("outside", C.c_uint), ("changed", C.c_uint)]


class Buf:
    """GPU memory, freed with the object."""
    def __init__(self, nbytes):
        self.p, self.n = C.c_uint64(), nbytes
        _ck(cu.cuMemAlloc_v2(C.byref(self.p), C.c_size_t(nbytes)), "alloc")

    def put(self, data):
        _ck(cu.cuMemcpyHtoD_v2(self.p, data, C.c_size_t(self.n)), "upload")
        return self

    def get(self, ctype):
        out = ctype()
        _ck(cu.cuMemcpyDtoH_v2(C.byref(out), self.p, C.c_size_t(self.n)), "download")
        return out

    def __del__(self):
        cu.cuMemFree_v2(self.p)


def launch(mod, name, args, w, h=1, block=(8, 8)):
    fn = C.c_void_p()
    _ck(cu.cuModuleGetFunction(C.byref(fn), mod, name), "get function")
    vals = [a.p if isinstance(a, Buf) else C.c_int(a) for a in args]
    arr = (C.c_void_p * len(vals))(*[C.cast(C.byref(v), C.c_void_p) for v in vals])
    cu.cuCtxSynchronize()
    t = time.perf_counter()
    _ck(cu.cuLaunchKernel(fn, (w + block[0] - 1) // block[0], (h + block[1] - 1) // block[1], 1, block[0], block[1], 1, 0, None, arr, None), "launch")
    _ck(cu.cuCtxSynchronize(), "run")
    return (time.perf_counter() - t) * 1000


_util, _ = compile_module(UTIL)


def make(kind, w, h):
    b = Buf(w * h * 16)
    launch(_util, kind, [b, w, h], w, h)
    return b


def render(text, src, w, h, frame=0, **over):
    mod, _ = compile_module(translate(text, frame, **over))
    out = Buf(w * h * 16)
    try:
        ms = launch(mod, b"run", [src, out, w, h], w, h)
    finally:
        cu.cuModuleUnload(mod)
    return out, ms


def compare(a, b, w, h, mask=None):
    """mean and max absolute difference, non-finite pixels, pixels outside the mask, changed pixels outside"""
    s = Buf(C.sizeof(Stats)).put(C.byref(Stats()))
    launch(_util, b"stats", [a, b, mask or a, s, w, h], w, h)
    r = s.get(Stats)
    return dict(mean=r.sum / (w * h), max=struct.unpack("f", struct.pack("I", r.maxbits))[0], bad=r.bad, outside=r.outside, changed=r.changed)


def pixel(buf, w, x, y):
    out = (C.c_float * 4)()
    _ck(cu.cuMemcpyDtoH_v2(out, C.c_uint64(buf.p.value + (y * w + x) * 16), C.c_size_t(16)), "download")
    return list(out)[:3]


def to8(buf, w, h, f=1):
    n = (w // f) * (h // f) * 3
    out = Buf(n)
    launch(_util, b"to8", [buf, out, w, h, f], w // f, h // f)
    return bytes(out.get(C.c_ubyte * n))


def save_png(path, rgb, w, h):
    raw = b"".join(b"\0" + rgb[y * w * 3:(y + 1) * w * 3] for y in range(h))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def curve(text, xs, space):
    mod, _ = compile_module(translate(text))
    n = len(xs)
    src = Buf(4 * n).put((C.c_float * n)(*xs))
    dst = Buf(8 * n)
    launch(mod, b"curve", [src, dst, n, space], n, 1, (64, 1))
    cu.cuModuleUnload(mod)
    v = list(dst.get(C.c_float * (2 * n)))
    return v[0::2], v[1::2]