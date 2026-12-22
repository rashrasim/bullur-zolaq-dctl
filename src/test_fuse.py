"""Tests the generated Fuses.
  lua <plugin>     run the Lua part in Resolve's fuscript against a stand-in Fusion API
  gpu <plugin>     compile the Fuse kernel as Fusion would hand it to CUDA and compare
                   it, picture for picture, with the DCTL of the same preset"""
import ctypes as C
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build
import build_fuse as BF
import build_zolaq
import harness as H
import motion

ROOT = BF.ROOT
FUSCRIPT = r"C:\Program Files\Blackmagic Design\DaVinci Resolve\fuscript.exe"
fails = []


def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, info, flush=True)
    if not ok:
        fails.append(name)


def preset_texts(plugin):
    b = BF.BUILDERS[plugin]
    return {n: b.render(n) for n in b.PRESETS}


def expected_params(plugin):
    """What the kernel must receive for each preset, from the DCTL builders."""
    ui = BF.parse_ui(BF.first_dctl(plugin))
    rows = []
    for name, v in BF.presets_for(plugin).items():
        vals = {}
        for c in ui:
            k = c["var"][3:]
            if c["kind"] == "DCTLUI_COLOR_PICKER" and plugin == "Duman":
                vals.update({f"{c['var']}_{ch}": float(x) for ch, x in zip("rgb", v[k])})
            if c["kind"] == "DCTLUI_COLOR_PICKER" or k == "quality":
                continue
            vals[c["var"]] = float(v[k])
        rows.append((name.split(" ", 2)[2], vals))
    return rows


def run_lua(plugin):
    fuse = ROOT / "Fuses" / f"{plugin}.fuse"
    tmp = Path(tempfile.mkdtemp())
    exp = tmp / "expected.lua"
    lines = ["return {"]
    for name, vals in expected_params(plugin):
        body = ", ".join(f"{k} = {v!r}" for k, v in vals.items())
        lines.append(f'  {{ name = "{name}", values = {{ {body} }} }},')
    lines.append("}")
    exp.write_text("\n".join(lines), encoding="ascii")
    driver = tmp / "driver.lua"
    stub = (Path(__file__).parent / "fuse_stub_test.lua").as_posix()
    # one top-level script: fuscript gives every dofile'd file a sandbox of its own
    body = Path(stub).read_text(encoding="ascii")
    cases = []
    if plugin == "Bullur":
        folder = motion.make_samples()
        for fname, kind in (("handheld_walk.csv", 0), ("gyro_example.csv", 1)):
            m = motion.load(folder / fname, kind)
            for frame, amount, offset in ((0, 1.0, 0.0), (7, 1.5, 0.25), (130, 0.7, 2.0), (2900, 1.0, 0.0)):
                v = motion.at(m, frame / 24.0 + offset, amount)
                cases.append(f'{{ name = "{fname}", path = [[{(folder / fname).as_posix()}]], kind = {kind}, frame = {frame}, '
                             f'amount = {amount}, offset = {offset}, rx = {v["rx"]!r}, ry = {v["ry"]!r}, rz = {v["rz"]!r}, '
                             f'x = {v["x"]!r}, y = {v["y"]!r} }}')
    expect = "MOTION_EXPECT = {\n" + ",\n".join(cases) + "\n}\n" if cases else ""
    driver.write_text(f'FUSE_PATH = [[{fuse.as_posix()}]]\nEXPECTED_PATH = [[{exp.as_posix()}]]\n' + expect + body, encoding="ascii")
    r = subprocess.run([FUSCRIPT, "-l", "lua", str(driver)], capture_output=True, text=True, timeout=60)
    out = [l for l in (r.stdout + r.stderr).splitlines() if l.strip() and "Copyright" not in l and "Interpreter" not in l]
    for l in out:
        print("   ", l)
    check(f"{plugin} Lua: Create, Load Look, Process", any("ALL PASSED" in l for l in out))


TEMPLATE_CHECK = r"""
local ok, err = pcall(function()
ordered = function() return function(t) return t end end
local function ctor(name) return function(t) t.__ctor = name; return t end end
LUTLookup, LUTBezier, Input = ctor('LUTLookup'), ctor('LUTBezier'), ctor('In')
FuID = function(t) return t end
GroupOperator, InstanceInput, InstanceOutput, GroupInfo, OperatorInfo = ctor('G'), ctor('I'), ctor('O'), ctor('GI'), ctor('OI')
Fuse = setmetatable({}, { __index = function(_, k) return function(t) t.__fuse = k; return t end end })
local f = assert(io.open(SETTING, 'r')); local txt = f:read('*a'); f:close()
local chunk = assert(loadstring('return ' .. txt)); setfenv(chunk, getfenv(1))
local s = chunk()
local f2 = assert(io.open(FUSE, 'r')); local fuse = f2:read('*a'); f2:close()
local ids = {}
for id in fuse:gmatch('self:AddInput%("[^"]*", "([%w_]+)"') do ids[id] = true end
local cls = fuse:match('FuRegisterClass%("([%w_]+)"')
local bad, n, group = 0, 0, nil
for k, v in pairs(s.Tools) do group = v end
for k, v in pairs(group.Tools) do
    assert(v.__fuse == cls or v.__ctor == 'LUTLookup' or v.__ctor == 'LUTBezier', 'tool class mismatch')
    for id, i in pairs(v.Inputs or {}) do                  -- every link inside the macro ends at a tool that exists
        if v.__fuse then assert(ids[id], 'link to a missing control ' .. id) end
        if i.SourceOp then assert(group.Tools[i.SourceOp], 'link from a missing tool ' .. i.SourceOp) end
    end
end
if DRIVE then assert(group.Tools.SinmaTime.Inputs.Source.Value[1] == DRIVE and group.Tools[cls .. '1'].Inputs.Progress.SourceOp == 'SinmaTime', 'progress is not driven') end
if DRIVE == 'Transition' then assert(group.Inputs.MainInput2.Source == 'NextShot') end
for k, v in pairs(group.Inputs) do n = n + 1; if not ids[v.Source] then bad = bad + 1 end end
assert(group.Outputs.MainOutput1.Source == 'Output' and group.Inputs.MainInput1.Source == 'Input')
print(string.format('RESULT %d %d', n, bad))
end)
if not ok then print('RESULT ERROR ' .. tostring(err)) end
"""


def run_template(plugin):
    """The Edit page macro must parse and point only at controls the Fuse creates."""
    one_template(plugin, "Effects", "Duration" if plugin == "Sinma" else None)
    if plugin == "Sinma":
        one_template(plugin, "Transitions", "Transition")


def one_template(plugin, folder, drive):
    setting = ROOT / "Templates" / "Edit" / folder / f"{BF.SPECS[plugin]['name']}.setting"
    fuse = ROOT / "Fuses" / f"{plugin}.fuse"
    tmp = Path(tempfile.mkdtemp()) / "tpl.lua"
    tmp.write_text((f"DRIVE = '{drive}'\n" if drive else "") + f"SETTING = [[{setting.as_posix()}]]\nFUSE = [[{fuse.as_posix()}]]\n" + TEMPLATE_CHECK, encoding="ascii")
    r = subprocess.run([FUSCRIPT, "-l", "lua", str(tmp)], capture_output=True, text=True, timeout=60)
    line = next((l for l in (r.stdout + r.stderr).splitlines() if l.startswith("RESULT")), "RESULT none")
    parts = line.split()
    ok = len(parts) == 3 and parts[1].isdigit() and int(parts[1]) > 10 and parts[2] == "0"
    check(f"{plugin} Edit page template in {folder}", ok, line[7:])


# ------------------------------------------------------------------ GPU
PRELUDE = H.PRELUDE.replace("#define __TEXTURE__ TexRef", "") + r"""
#define __TEXTURE2D__ TexRef
struct TexOut { float* p; int w, h; };
#define __TEXTURE2D_WRITE__ TexOut
#define __KERNEL__ extern "C" __global__
#define __CONSTANTREF__ const
#define DEFINE_KERNEL_ITERATORS_XY(x, y) int x = blockIdx.x * blockDim.x + threadIdx.x, y = blockIdx.y * blockDim.y + threadIdx.y;
#define to_float4 make_float4
#define _tanf tanf
__DEVICE__ float4 _tex2DVec4(TexRef t, float fx, float fy) {
  int x = (int)floorf(fx), y = (int)floorf(fy);
  x = x < 0 ? 0 : (x >= t.w ? t.w - 1 : x); y = y < 0 ? 0 : (y >= t.h ? t.h - 1 : y);
  const float* q = t.p + ((size_t)y * t.w + x) * 4; return make_float4(q[0], q[1], q[2], q[3]); }
__DEVICE__ void _tex2DVec4Write(TexOut t, int x, int y, float4 c) {
  float* q = t.p + ((size_t)y * t.w + x) * 4; q[0] = c.x; q[1] = c.y; q[2] = c.z; q[3] = c.w; }
"""

FLIP = r"""
extern "C" __global__ void flip(const float4* s, float4* d, int w, int h) {
  int x = blockIdx.x * blockDim.x + threadIdx.x, y = blockIdx.y * blockDim.y + threadIdx.y;
  if (x < w && y < h) d[(size_t)(h - 1 - y) * w + x] = s[(size_t)y * w + x]; }
extern "C" __global__ void scenea(float4* d, int w, int h) {
  int x = blockIdx.x * blockDim.x + threadIdx.x, y = blockIdx.y * blockDim.y + threadIdx.y;
  if (x < w && y < h) { size_t i = (size_t)y * w + x; d[i].w = (float)x / (w - 1); } }
"""
_flip, _ = H.compile_module(FLIP)


class Tex(C.Structure):
    _fields_ = [("p", C.c_uint64), ("w", C.c_int), ("h", C.c_int)]


def fuse_parts(plugin):
    text = (ROOT / "Fuses" / f"{plugin}.fuse").read_text(encoding="utf-8")
    decl = re.search(r"ParamsDecl = \[==\[\n(.*?)\]==\]", text, re.S).group(1)
    src = re.search(r"KernelSource = \[==\[\n(.*?)\]==\]", text, re.S).group(1)
    return decl, src


def flipped(buf, w, h):
    out = H.Buf(w * h * 16)
    H.launch(_flip, b"flip", [buf, out, w, h], w, h)
    return out


def fuse_render(plugin, decl, mod, values, src, env, w, h):
    """values: field -> number. src/env are top-down buffers; Fusion's are bottom-up."""
    fields = re.findall(r"(int|float) (\w+);", decl)
    Params = type("Params", (C.Structure,), {"_fields_": [(n, C.c_int if t == "int" else C.c_float) for t, n in fields]})
    p = Params()
    for t, n in fields:
        setattr(p, n, int(values[n]) if t == "int" else float(values[n]))
    pbuf = H.Buf(C.sizeof(Params)).put(C.byref(p))
    s, e = flipped(src, w, h), flipped(env, w, h)
    out = H.Buf(w * h * 16)
    fn = C.c_void_p()
    H._ck(H.cu.cuModuleGetFunction(C.byref(fn), mod, BF.SPECS[plugin]["kernel"].encode()), "function")
    ts, te, to = Tex(s.p.value, w, h), Tex(e.p.value, w, h), Tex(out.p.value, w, h)
    pp = C.c_uint64(pbuf.p.value)
    args = (C.c_void_p * 4)(*[C.cast(C.byref(a), C.c_void_p) for a in (pp, ts, te, to)])
    H._ck(H.cu.cuLaunchKernel(fn, (w + 7) // 8, (h + 7) // 8, 1, 8, 8, 1, 0, None, args, None), "launch")
    H._ck(H.cu.cuCtxSynchronize(), "run")
    return flipped(out, w, h)


def run_gpu_sinma():
    """Both hosts, the DCTL transition and the Fuse, must give the same picture."""
    from sinma_gpu import Transition
    __import__("os").environ["HARNESS_NVRTC_OPTS"] = "--fmad=false"
    decl, src = fuse_parts("Sinma")
    mod, log = H.compile_module(PRELUDE + f"typedef struct {{\n{decl}\n}} SinmaParams;\n" + src)
    check("Sinma kernel compiles in the Fuse dialect", True, log[:200])
    w, h = 720, 1280
    a, b = H.make(b"scene", w, h), H.make(b"ramp", w, h)
    for n, t in preset_texts("Sinma").items():
        vals = {c["var"]: c["default"] for c in BF.parse_ui(t)}
        vals.update(ui_quality=1, imgW=w, imgH=h, frame=0, useEnv=1, depthChan=0)
        T, worst = Transition(t), 0.0
        for p in (0.0, 0.2, 0.45, 0.55, 0.8, 1.0):
            r = H.compare(fuse_render("Sinma", decl, mod, {**vals, "prog": p}, a, b, w, h), T(a, b, w, h, p), w, h)
            worst = max(worst, r["max"], float(r["bad"]))
        check(f"Sinma Fuse = DCTL: {n}", worst < 2e-5, f"max difference {worst:.1e}")


def run_gpu(plugin):
    if plugin == "Sinma":
        return run_gpu_sinma()
    # both sides without fused multiply-add, so equal code must give equal bits
    __import__("os").environ["HARNESS_NVRTC_OPTS"] = "--fmad=false"
    decl, src = fuse_parts(plugin)
    name = BF.SPECS[plugin]["params"]
    mod, log = H.compile_module(PRELUDE + f"typedef struct {{\n{decl}\n}} {name};\n" + src)
    check(f"{plugin} kernel compiles in the Fuse dialect", True, log[:200])
    w, h = 1280, 720
    img = H.make(b"scene", w, h)
    H.launch(_flip, b"scenea", [img, w, h], w, h)          # alpha = horizontal ramp, for depth
    texts = preset_texts(plugin)
    picks = list(texts)[:: max(1, len(texts) // 6)] + [list(texts)[-1]]
    for n in dict.fromkeys(picks):
        ui = BF.parse_ui(texts[n])
        vals = {c["var"]: c["default"] for c in ui if c["kind"] != "DCTLUI_COLOR_PICKER"}
        for c in ui:
            if c["kind"] == "DCTLUI_COLOR_PICKER":
                for k, d in zip("rgb", c["default"]):
                    vals[f"{c['var']}_{k}"] = d
        vals.update(ui_quality=1, imgW=w, imgH=h, frame=0, useEnv=0, depthChan=3)
        if plugin == "Duman":
            vals.setdefault("ui_dInv", 1)
        if plugin == "Zolaq":
            for k, d in (("ui_dFocus", 0.5), ("ui_dRange", 0.5), ("ui_dInv", 1)):
                vals.setdefault(k, d)
        if plugin == "Tikis":
            vals["ui_prem"] = 0
        a = fuse_render(plugin, decl, mod, vals, img, img, w, h)
        b, _ = H.render(texts[n], img, w, h, ui_quality=1)
        c = H.compare(a, b, w, h)
        tol = float(__import__("os").environ.get("FUSE_TOL", "2e-5"))
        check(f"{plugin} Fuse = DCTL: {n}", c["max"] < tol and not c["bad"], f"max difference {c['max']:.1e}")

    if plugin == "Tikis":
        return tikis_two(decl, mod, texts, w, h)

    # second input: Bullur sees it beyond the frame, Zolaq reads it as depth
    white = H.make(b"white", w, h)
    n = list(texts)[{"Bullur": 6, "Zolaq": 10, "Duman": 19}[plugin]]
    ui = BF.parse_ui(texts[n])
    vals = {c["var"]: c["default"] for c in ui if c["kind"] != "DCTLUI_COLOR_PICKER"}
    for c in ui:
        if c["kind"] == "DCTLUI_COLOR_PICKER":
            for k, d in zip("rgb", c["default"]):
                vals[f"{c['var']}_{k}"] = d
    vals.update(ui_quality=1, imgW=w, imgH=h, frame=0, depthChan=0, useEnv=0)
    if plugin == "Bullur":
        vals.update(ui_refl=3.0, ui_size=1.2)
        off = fuse_render(plugin, decl, mod, vals, img, white, w, h)
        vals["useEnv"] = 1
        on = fuse_render(plugin, decl, mod, vals, img, white, w, h)
        d = H.compare(on, off, w, h)
        check("Bullur environment input reaches the glass", d["mean"] > 1e-3 and d["changed"] == 0, f"mean change {d['mean']:.4f}")
    elif plugin == "Duman":
        vals.update(ui_shaft=0, ui_view=3, useEnv=1)
        near = fuse_render(plugin, decl, mod, vals, img, white, w, h)
        far = fuse_render(plugin, decl, mod, {**vals, "ui_dInv": 0}, img, white, w, h)
        a, b = H.pixel(near, w, 640, 200)[0], H.pixel(far, w, 640, 200)[0]
        check("Duman depth input: near is clear, far is hazy", a < 0.35 * b, f"{a:.3f} vs {b:.3f}")
    else:
        for k in ("barX", "barY", "bar4", "cyl", "mumps", "breath", "astig", "edge", "cat", "ring", "boost", "caL", "caA",
                  "streak", "ghost", "glow", "veil", "vig"):
            vals["ui_" + k] = 0
        near = fuse_render(plugin, decl, mod, {**vals, "useEnv": 1, "ui_dFocus": 1.0}, img, white, w, h)
        far = fuse_render(plugin, decl, mod, {**vals, "useEnv": 1, "ui_dFocus": 0.0}, img, white, w, h)
        dn, df = H.compare(near, img, w, h)["mean"], H.compare(far, img, w, h)["mean"]
        check("Zolaq depth input: in focus stays, out of focus blurs", dn < 0.25 * df, f"{dn:.4f} vs {df:.4f}")


def tikis_two(decl, mod, texts, w, h):
    """Background and cut out insert as two pictures."""
    import numpy as np
    def pic(a):
        a = np.ascontiguousarray(a, np.float32)
        return H.Buf(w * h * 16).put((C.c_float * (w * h * 4)).from_buffer(a))
    def back(b):
        out = np.empty((h, w, 4), np.float32); H._ck(H.cu.cuMemcpyDtoH_v2((C.c_float * (w * h * 4)).from_buffer(out), b.p, C.c_size_t(w * h * 16)), "download"); return out
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    m = np.clip((180.5 - np.hypot(x - 700, y - 300)) / 20, 0, 1)[..., None]
    bg = np.concatenate([np.stack([.2 + .5 * x / w, .3 + .2 * y / h, .6 - .3 * x / w], -1), np.ones((h, w, 1), np.float32)], -1)
    fg = np.concatenate([np.broadcast_to(np.float32([.6, .25, .1]), (h, w, 3)) * m, m], -1)
    ui = BF.parse_ui(BF.first_dctl("Tikis")); vals = {c["var"]: c["default"] for c in ui}
    off = {f"ui_{k}": 0 for k in ("choke", "soft", "fix", "blur", "wrap", "back", "air", "shd", "grain")}
    vals.update(ui_quality=1, imgW=w, imgH=h, frame=0, useEnv=1, depthChan=0, ui_space=2, ui_prem=1)
    r = back(fuse_render("Tikis", decl, mod, {**vals, **off}, pic(bg), pic(fg), w, h))
    check("Tikis with two pictures and everything off is the ordinary over", np.abs(r[..., :3] - (fg[..., :3] + bg[..., :3] * (1 - m))).max() < 1e-5)
    straight = np.concatenate([np.broadcast_to(np.float32([.6, .25, .1]), (h, w, 3)), m], -1)
    s = back(fuse_render("Tikis", decl, mod, {**vals, **off, "ui_prem": 0}, pic(bg), pic(straight), w, h))
    check("Tikis straight and premultiplied inserts agree", np.abs(r - s).max() < 1e-5)
    dark = np.concatenate([np.zeros((h, w, 3), np.float32), m], -1)
    q = back(fuse_render("Tikis", decl, mod, {**vals, **off, "ui_wrap": 1.0, "ui_reach": .1}, pic(bg), pic(dark), w, h))
    check("Tikis background light reaches the insert", q[300, 700 - 150, 2] > q[300, 700, 2] > 0 and np.abs(q[600:, :, :3] - bg[600:, :, :3]).max() < 1e-5, f"{q[300, 550, 2]:.4f} at the edge, {q[300, 700, 2]:.4f} in the middle")


if __name__ == "__main__":
    mode, plugin = sys.argv[1], sys.argv[2]
    {"lua": run_lua, "gpu": run_gpu, "tpl": run_template}[mode](plugin)
    print(f"\n{mode} {plugin}: " + ("ALL PASSED" if not fails else f"{len(fails)} FAILED"))
    sys.exit(bool(fails))
