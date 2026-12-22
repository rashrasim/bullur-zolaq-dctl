"""Tests of DUMAN 3 outside Resolve: the real Fuse (Lua host and kernels), played on the GPU.

  python test_duman3.py host physics spaces stress motion scene template timing      (any of them; run timing alone)"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

import run as R
import scenes

P, B = R.P, R.B
fails = []


def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, info, flush=True)
    if not ok:
        fails.append(name)


def flat(w, h, c):
    a = np.ones((h, w, 4), np.float32)
    a[..., :3] = c
    return a


def grey(d):
    return np.dstack([d, d, d, np.ones_like(d)]).astype(np.float32)


# an air without decoration, so that the numbers can be worked out by hand
BARE = dict(space=0, texAmount=0, glow=0, halo=0, start=0, startSoft=0, attenuation=1, airSat=1, ambient=1, diffusion=0, keepGrain=0, dust=0, edgeSnap=0, qualityCtl=2)


def host():
    names = [n for n, _ in P.LOOKS]
    jobs = [R.Job(1920, 1080, depth=(960, 540), look=n, time=30) for n in names]
    jobs += [R.Job(1080, 1920, depth=d, look="Stage Beam", depthFrom=f, quick=q) for f in range(5) for d, q in ((None, True), ((1080, 1920), False))]
    jobs += [R.Job(w, h, look="Window Shafts", steady=0.5, depth=(w, h)) for w, h in ((3840, 2160), (720, 576), (64, 36), (37, 21), (5, 3), (2, 2))]
    plans, info, bad = R.record(jobs)
    check("the panel is created and every look loads", not bad and len(plans) == len(jobs), f"{info}; {bad[:3]}")
    check("every job gives a picture of its own", all(p["out"] != "src" and not p["log"] for p in plans), [p["log"] for p in plans if p["log"]][:2])
    idx = {n: i for i, (_, n) in enumerate(P.params())}
    worst = 0.0
    for n, p in zip(names, plans):
        v, last = P.look(n), p["passes"][-1][3]
        for _, _, (cid, _, kind, *_r) in P.rows():
            if cid in P.LUA_ONLY:
                continue
            want = zip(P.POINTS[cid], v[cid]) if kind == "point" else (zip((f"{cid}_{k}" for k in "rgb"), v[cid]) if kind == "color" else ((cid, v[cid]),))
            for f, x in want:
                worst = max(worst, abs(last[idx[f]] - x))
    check("the kernels get exactly the numbers of each look", worst < 1e-6, f"largest difference {worst:.1e}")
    size = lambda p: {x[1].split(":")[1] for x in p["passes"] if x[0] == "DumanMarch"}
    check("viewer quality is lighter than render quality", size(plans[len(names)]) == {"540x960"} and size(plans[len(names) + 1]) == {"810x1440"}, (size(plans[len(names)]), size(plans[len(names) + 1])))
    broken, _, _ = R.record([R.Job(640, 360, depth=(640, 360), look="Window Shafts", steady=0.3, fail="Duman" + k) for k in B.NEEDS])
    used = [k for k, p in zip(B.NEEDS, broken) if p["log"]]
    check("a kernel that fails hands the untouched picture on", all(p["out"] == "src" for p in broken if p["log"]) and len(used) >= 8, f"{len(used)} kernels tried")
    hidden = R.record([R.Job(64, 36), R.Job(64, 36, lampMode=2, lampColor=2, airColor=1, ground=0.5)])[0]
    a, b = set(hidden[0]["hidden"]), set(hidden[1]["hidden"])
    check("controls hide and show themselves", {"Aim", "lampPower", "airTemp", "layer"} <= a and not {"Aim", "lampPower", "airTemp", "layer", "lampTintRed"} & b, f"{len(a)} hidden at first")
    helps = [c for _, _, c in P.rows() if len(c[-1]) < 15]
    check("every control has a help line", not helps, helps[:2])


def physics():
    w, h = 320, 180
    C = np.array([0.30, 0.20, 0.10], np.float32)
    dens = 0.5
    sigma = 3 * dens * dens + 0.6 * dens
    near = 0.10
    for d in (0.0, 0.05, 0.3, 1.0):
        z = 1 / (1 + d * (1 / near - 1))
        out = R.render(R.Job(w, h, depth=(w, h), density=dens, nearest=near, ambient=0.5, **{k: v for k, v in BARE.items() if k != "ambient"}), flat(w, h, C), grey(np.full((h, w), d, np.float32)))
        T = np.exp(-sigma * z)
        want = C * T + 0.5 * C * (1 - T)
        got = out[h // 2, w // 2, :3]
        check(f"Koschmieder's law at distance {z:.2f}", np.abs(got / want - 1).max() < 0.01, f"wanted {want.round(4)}, got {got.round(4)}")
    d = np.tile(np.linspace(1, 0, w, dtype=np.float32), (h, 1))
    out = R.render(R.Job(w, h, depth=(w, h), density=dens, view=4, **BARE), flat(w, h, C), grey(d))[h // 2, :, 0]
    check("more distance is always more haze", (np.diff(out) > -1e-4).all() and out[-1] > out[0] + 0.5, f"{out[0]:.3f} to {out[-1]:.3f}")
    sky = flat(w, h, [0.7, 0.72, 0.75])
    r = R.render(R.Job(w, h, depth=(w, h), look="Room Haze", space=0, dust=0, texAmount=0), sky, grey(np.zeros((h, w), np.float32)))
    k = r[h // 2, w // 2, 1] / 0.72
    check("an even sky keeps its brightness in haze", 0.75 < k < 1.35, f"x{k:.2f}")
    lamp = flat(w, h, [0.01, 0.01, 0.01])
    lamp[86:94, 156:164, :3] = 1.0
    r = R.render(R.Job(w, h, depth=(w, h), density=0.5, **{**BARE, "glow": 1, "halo": 0.5, "ambient": 0}), lamp, grey(np.zeros((h, w), np.float32)))
    line = r[90, 168:, 1]                       # from beside the lamp to the edge of the frame
    check("the glow of a lamp falls off smoothly", (np.diff(line) < 2e-4).all() and line[5] > 2 * line[100], f"{line[2]:.4f} {line[20]:.4f} {line[100]:.4f}")
    sym = np.abs(r[90, 60:156, 1][::-1] - r[90, 164:260, 1]).max() / line[2]
    check("and is the same on all sides", sym < 0.12, f"{sym:.3f}")
    for name, kw in (("Mix 0", dict(amount=0, look="Smoke Machine")), ("no air, no lamp", dict(density=0, dust=0, rayPower=0))):
        pic, dep = scenes.scene("street", w, h)
        r = R.render(R.Job(w, h, depth=(w, h), **kw), pic, dep)
        e = np.abs(r - pic).max()
        check(f"{name} leaves the picture alone", e < (1e-7 if "Mix" in name else 2e-4), f"{e:.1e}")


def _enc(x, s):
    return R.np.vectorize(lambda v: {
        0: lambda: v, 3: lambda: v * 10.44426855 if v <= 0.00262409 else (np.log2(v + 0.0075) + 7) * 0.07329248,
        4: lambda: 10.5402377416545 * v + 0.0729055341958355 if v <= 0.0078125 else (np.log2(v) + 9.72) / 17.52,
        5: lambda: 0.247190 * np.log10(5.555556 * v + 0.052272) + 0.385537 if v > 0.010591 else 5.367655 * v + 0.092809,
        6: lambda: (np.log2(2231.826309 * v + 64) - 6) / 14 * 0.9071358749 + 0.0928641251,
        7: lambda: (420 + np.log10((v + 0.01) / 0.19) * 261.5) / 1023 if v >= 0.01125 else (v * 76.2102946929 / 0.01125 + 95) / 1023,
        8: lambda: 5.6 * v + 0.125 if v < 0.01 else 0.241514 * np.log10(v + 0.00873) + 0.598206,
        9: lambda: 0.224282 * np.log10((v + 0.01) * 155.975327 + 1)}[s]())(x)


def spaces():
    w, h = 96, 54
    pic, dep = scenes.scene("room", w, h, grain=0)
    lin = np.clip(pic[..., :3], 0, 1).astype(np.float64) ** 2.4 * 1.5
    ref = None
    kw = dict(look="Room Haze", keepGrain=0, qualityCtl=2)
    for s in (0, 3, 4, 5, 6, 7, 8, 9):
        a = np.ones((h, w, 4), np.float32)
        a[..., :3] = _enc(lin, s)
        r = R.render(R.Job(w, h, depth=(w, h), space=s, **kw), a, dep)[..., :3]
        if s == 0:
            ref = np.maximum(r.astype(np.float64), 0)
            continue
        e = np.abs(r - _enc(ref, s)).max()
        check(f"{P.SPACES[s]}: same light as in linear", e < 4e-3, f"largest difference {e:.1e} of the signal")


def stress():
    rng = np.random.default_rng(5)
    jobs, pics = [], []
    names = [n for n, _ in P.LOOKS]
    for i in range(60):
        w, h = [(160, 90), (90, 160), (37, 21), (64, 64), (5, 3), (200, 40)][i % 6]
        kv = {}
        for _, _, (cid, _, kind, _d, x, _t) in P.rows():
            if rng.random() < 0.35 or cid in ("qualityCtl",):
                continue
            edge = rng.random() < 0.35
            if kind == "num":
                kv[cid] = float(x[int(rng.integers(2))]) if edge else float(rng.uniform(*x))
            elif kind == "int":
                kv[cid] = int(rng.integers(x[0], x[1] + 1))
            elif kind in ("combo", "row"):
                kv[cid] = int(rng.integers(len(x)))
            elif kind == "check":
                kv[cid] = int(rng.integers(2))
            elif kind == "point":
                kv[cid] = tuple(float(v) for v in rng.uniform(-0.6, 1.6, 2))
            else:
                kv[cid] = tuple(float(v) for v in rng.uniform(0, 1, 3))
        kv["qualityCtl"] = int(rng.integers(4))
        a = rng.uniform(-0.1, 1.2, (h, w, 4)).astype(np.float32) if i % 3 else scenes.scene("street", w, h)[0]
        d = grey(rng.uniform(-0.2, 1.3, (h, w)).astype(np.float32))
        jobs.append(R.Job(w, h, depth=(w, h) if i % 4 else None, look=names[i % len(names)], time=int(rng.integers(0, 100000)), **kv))
        pics.append((a, d))
    plans, _, bad = R.record(jobs)
    check("60 random panels are accepted", not bad, bad[:2])
    worst, broken = 0.0, []
    for i, (p, (a, d)) in enumerate(zip(plans, pics)):
        b = {"src": R.upload(a), "depth": R.upload(d)}
        for k in ("src", "depth"):
            b[k + "-"] = b[k + "+"] = b[k]
        r = R.play(p, b)
        if not np.isfinite(r).all():
            broken.append((i, jobs[i].set))
        worst = max(worst, float(np.nanmax(np.abs(r[..., :3]))))
    check("no NaN or infinity in 60 random pictures", not broken, broken[:1])
    pic, dep = scenes.scene("room", 320, 180)
    bad_ = pic.copy()
    bad_[40, 50, :3] = np.nan
    bad_[90, 200, :3] = np.inf
    bad_[120, 100, :3] = -5
    r = R.render(R.Job(320, 180, depth=(320, 180), look="Window Shafts"), bad_, dep)
    n = int((~np.isfinite(r[..., :3]).all(-1)).sum())
    check("broken pixels do not spread", n <= 2 * 9, f"{n} pixels of 57600")


def motion():
    w, h = 640, 360
    pic, dep = scenes.scene("room", w, h)
    up = {"src": R.upload(pic), "depth": R.upload(dep)}
    kw = dict(depth=(w, h), look="Smoke Machine", qualityCtl=1, view=3)
    times = [100, 101, 102, 103, 148, 100]
    plans, _, bad = R.record([R.Job(w, h, time=t, **kw) for t in times])
    f = [R.play(p, up)[..., :3] for p in plans]
    step = [np.abs(b - a).mean() for a, b in zip(f[:3], f[1:4])]
    far = np.abs(f[4] - f[0]).mean()
    check("smoke moves evenly from frame to frame", not bad and max(step) < 1.3 * min(step) and max(step) < 0.012, [round(float(s), 5) for s in step])
    check("after two seconds it is another shape", far > 4 * step[0], f"{far:.4f}")
    check("the same frame is always the same picture", np.array_equal(f[0], f[5]))
    # a pop is as large in an eighth of a frame as in a whole one; movement gets smaller with the time step
    # Seen on the finished picture: the light alone, gamma coded, has an endless slope at black.
    g = [R.play(p, up)[..., :3] for p in R.record([R.Job(w, h, time=t, **{**kw, "view": 0}) for t in (102, 101, 103, 101.875, 102.125)])[0]]
    j1, j2 = (np.percentile(np.abs(g[0] - 0.5 * (a + b)), 99.9) for a, b in ((g[1], g[2]), (g[3], g[4])))
    check("nothing pops", j1 > 4 * j2 and j1 < 0.04, f"{j1:.4f} over a frame, {j2:.4f} over an eighth")
    # an even wall under an even sky: whatever is left of the march jitter would show here
    flat_ = flat(w, h, [0.4, 0.4, 0.4])
    r = R.render(R.Job(w, h, depth=(w, h), look="Smoke Machine", view=3, qualityCtl=1), flat_, grey(np.zeros((h, w), np.float32)))[..., 1]
    lap = np.abs(4 * r[1:-1, 1:-1] - r[:-2, 1:-1] - r[2:, 1:-1] - r[1:-1, :-2] - r[1:-1, 2:]).mean()
    check("smoke is free of grain and grids", lap < 0.004, f"{lap:.5f}")
    a, b = (R.render(R.Job(w, h, depth=(w, h), look="Smoke Machine", view=3, time=0, evolve=0, flowX=0, flowY=0, flowZ=0, Anchor=(0.5 + s, 0.5)), flat_, grey(np.zeros((h, w), np.float32)))[..., 1] for s in (0.0, 0.1))
    move = np.corrcoef(a[:, :-64].ravel(), b[:, 64:].ravel())[0, 1], np.corrcoef(a.ravel(), b.ravel())[0, 1]
    check("smoke stays with the tracked point", move[0] > 0.95 > move[1] + 0.05, f"moved {move[0]:.3f}, in place {move[1]:.3f}")


def scene():
    w, h = 960, 540
    for name in ("room", "street"):
        pic, dep = scenes.scene(name, w, h, grain=0)
        r = R.render(R.Job(w, h, depth=(w, h), look="Room Haze"), pic, dep)
        ch = np.abs(r[..., :3] - pic[..., :3]).mean(-1)
        d = dep[..., 0]
        near, far = ch[d > 0.6].mean(), ch[d < 0.15].mean()
        check(f"{name}: the person in front stays clean", near < 0.02 and far > 4 * near, f"change near {near:.4f}, far {far:.4f}")
        m = d > 0.6
        edge = m & ~(np.roll(m, 3, 0) & np.roll(m, -3, 0) & np.roll(m, 3, 1) & np.roll(m, -3, 1))
        check(f"{name}: no rim of haze on the person", ch[edge].mean() < 0.05, f"{ch[edge].mean():.4f}")
    pic, dep = scenes.scene("street", w, h, grain=0)
    kw = dict(depth=(w, h), look="Backlight", Lamp=(0.62, 0.5), view=3, texAmount=0, glow=0, halo=0, ambient=0)
    lit, cut = (R.render(R.Job(w, h, lampShadow=s, **kw), pic, dep)[..., 1] for s in (0.0, 1.0))
    far = dep[..., 0] < 0.3
    drop = (lit - cut)[far]
    check("the person throws a shadow into the haze", (drop > 0.08).mean() > 0.03 and drop.min() > -0.02, f"{(drop > 0.08).mean() * 100:.0f} % of the air is in shadow")
    pic, dep = scenes.scene("room", w, h, grain=0)
    a = R.render(R.Job(w, h, depth=(w, h), look="Window Shafts", RayFrom=(-0.15, 0.75), view=3), pic, dep)[..., 1]
    b = R.render(R.Job(w, h, depth=(w, h), look="Window Shafts", RayFrom=(-0.15, 0.75), view=3, rayPower=0), pic, dep)[..., 1]
    check("the windows throw shafts", (a - b)[100:400, 200:400].mean() > 0.03, f"{(a - b)[100:400, 200:400].mean():.3f}")
    small = dep[::4, ::4]
    x = R.render(R.Job(w, h, depth=(w, h), look="Room Haze"), pic, dep)
    y = R.render(R.Job(w, h, depth=(small.shape[1], small.shape[0]), look="Room Haze"), pic, small)
    inv = R.render(R.Job(w, h, depth=(w, h), look="Room Haze", depthWhite=1), pic, grey(1 - dep[..., 0]))
    al = pic.copy()
    al[..., 3] = dep[..., 0]
    alp = R.render(R.Job(w, h, look="Room Haze", depthFrom=2), al)
    check("a depth map of a quarter of the size works", np.abs(x - y)[..., :3].mean() < 0.01, f"{np.abs(x - y)[..., :3].mean():.4f}")
    check("white = far and depth in alpha give the same picture", np.abs(x - inv)[..., :3].max() < 2e-3 and np.abs(x - alp)[..., :3].max() < 2e-3)
    pic, dep = scenes.scene("street", w, h, grain=0)
    m = R.render(R.Job(w, h, look="Room Haze", Subject=(0.642, 0.60), subjectSize=0.17), pic)
    ch = np.abs(m[..., :3] - pic[..., :3]).mean(-1)
    core = dep[..., 0] > 0.6
    core &= np.roll(core, 14, 1) & np.roll(core, -14, 1) & np.roll(core, 14, 0)
    check("without a depth map the marked person stays clean", ch[core].mean() < 0.03 and ch[:150].mean() > 2 * ch[core].mean(), f"person {ch[core].mean():.4f}, sky {ch[:150].mean():.4f}")
    d2 = dep.copy()
    d2[..., :3] = np.clip(d2[..., :3] + np.random.default_rng(2).normal(0, 0.06, (h, w, 1)), 0, 1)
    plans, _, _ = R.record([R.Job(w, h, depth=(w, h), look="Clean Depth", steady=s, edgeSnap=0, view=1) for s in (0, 1)])
    up = {"src": R.upload(pic), "depth": R.upload(d2)}
    up.update({"src-": up["src"], "src+": up["src"], "depth-": R.upload(dep), "depth+": R.upload(dep)})
    e = [np.abs(R.play(p, up)[..., 0] - dep[..., 0]).mean() for p in plans]
    check("Calm Flicker takes noise out of the depth", e[1] < 0.75 * e[0], f"{e[0]:.4f} to {e[1]:.4f}")


TEMPLATE = r"""
local ok, err = pcall(function()
ordered = function() return function(t) return t end end
local function ctor(n) return function(t) t.__ctor = n; return t end end
Input, GroupOperator, InstanceInput, InstanceOutput, GroupInfo, OperatorInfo = ctor('In'), ctor('G'), ctor('I'), ctor('O'), ctor('GI'), ctor('OI')
BrightnessContrast, DepthMap = ctor('BrightnessContrast'), ctor('DepthMap')
Fuse = setmetatable({}, { __index = function(_, k) return function(t) t.__ctor = k; return t end end })
local f = assert(io.open(SETTING)); local txt = f:read('*a'); f:close()
local c = assert(loadstring('return ' .. txt)); setfenv(c, getfenv(1)); local s = c()
f = assert(io.open(FUSE)); local fuse = f:read('*a'); f:close()
local ids = {}; for id in fuse:gmatch('self:AddInput%("[^\n]-", "([%w_]+)", {') do ids[id] = true end
local g; for _, v in pairs(s.Tools) do g = v end
local n = 0
for _, v in pairs(g.Inputs) do n = n + 1; local t = assert(g.Tools[v.SourceOp], 'no tool ' .. tostring(v.SourceOp)); if t.__ctor == 'DumanVolume' then assert(ids[v.Source], 'no control ' .. v.Source) end end
for _, t in pairs(g.Tools) do for id, i in pairs(t.Inputs or {}) do assert(i.Value or g.Tools[i.SourceOp], 'link from nowhere'); if t.__ctor == 'DumanVolume' then assert(ids[id], 'link to ' .. id) end end end
print('RESULT ' .. n .. ' ' .. tostring(g.Tools.AIDepth ~= nil))
end)
if not ok then print('RESULT ERROR ' .. tostring(err)) end
"""


def template():
    fx = B.ROOT / "Templates" / "Edit" / "Effects"
    for name, ai in (("DUMAN 3", False), ("DUMAN 3 AI Depth", True)):
        t = Path(tempfile.mkdtemp()) / "t.lua"
        t.write_text(f"SETTING = [[{(fx / (name + '.setting')).as_posix()}]]\nFUSE = [[{R.FUSE.as_posix()}]]\n" + TEMPLATE, encoding="ascii")
        r = subprocess.run([R.FUSCRIPT, "-l", "lua", str(t)], capture_output=True, text=True, timeout=60)
        m = re.search(r"RESULT (\d+) (\w+)", r.stdout + r.stderr)
        check(f"Edit effect {name}", bool(m) and int(m.group(1)) > 70 and (m.group(2) == "true") == ai, (r.stdout + r.stderr).strip()[-160:])


def timing():
    for w, h in ((1920, 1080), (3840, 2160)):
        pic, dep = scenes.scene("street", w, h)
        up = {"src": R.upload(pic), "depth": R.upload(dep)}
        for look in ("Room Haze", "Stage Beam", "Window Shafts"):
            plans, _, _ = R.record([R.Job(w, h, depth=(w, h), look=look, qualityCtl=q) for q in (0, 1, 2)])
            row = []
            for p in plans:
                best = {}
                for i in range(4):
                    c = {}
                    R.play(p, up, clock=c)
                    if i and (not best or sum(c.values()) < sum(best.values())):
                        best = c
                row.append(best)
            print(f"{w}x{h} {look:14s} Draft {sum(row[0].values()):5.0f}  Standard {sum(row[1].values()):5.0f}  Final {sum(row[2].values()):5.0f} ms   " +
                  " ".join(f"{k[5:]} {v:.0f}" for k, v in sorted(row[1].items(), key=lambda x: -x[1])[:5]), flush=True)


if __name__ == "__main__":
    for part in sys.argv[1:] or ["host", "physics", "spaces", "stress", "motion", "scene", "template"]:
        print("==", part)
        globals()[part]()
    print("ALL PASSED" if not fails else f"{len(fails)} FAILED: {fails}")
    sys.exit(bool(fails))
