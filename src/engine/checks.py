"""Checks every plugin of the engine has to pass, played outside Resolve on the GPU. Call R.use(PLUGIN) before."""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

import run as R
import scenes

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


def host(look, heavy, passes):
    """look: one that is tried in every size; heavy: the pass whose size tells the quality; passes: how many kernels must fail safely"""
    P, B = R.P, R.B
    pre = B.G.prefix
    names = [n for n, _ in P.LOOKS]
    jobs = [R.Job(1920, 1080, depth=(960, 540), look=n, time=30) for n in names]
    jobs += [R.Job(1080, 1920, depth=d, look=look, depthFrom=f, quick=q) for f in range(5) for d, q in ((None, True), ((1080, 1920), False))]
    jobs += [R.Job(w, h, look=look, steady=0.5, depth=(w, h)) for w, h in ((3840, 2160), (720, 576), (64, 36), (37, 21), (5, 3), (2, 2))]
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
    size = lambda p: {x[1].split(":")[1] for x in p["passes"] if x[0] == pre + heavy}
    check("viewer quality is lighter than render quality", size(plans[len(names)]) == {"540x960"} and size(plans[len(names) + 1]) == {"810x1440"}, (size(plans[len(names)]), size(plans[len(names) + 1])))
    broken, _, _ = R.record([R.Job(640, 360, depth=(640, 360), look=look, steady=0.3, fail=pre + k) for k in B.G.needs])
    used = [k for k, p in zip(B.G.needs, broken) if p["log"]]
    check("a kernel that fails hands the untouched picture on", all(p["out"] == "src" for p in broken if p["log"]) and len(used) >= passes, f"{len(used)} kernels tried")
    helps = [c for _, _, c in P.rows() if len(c[-1]) < 15]
    check("every control has a help line", not helps, helps[:2])


def encode(x, s):
    return np.vectorize(lambda v: {
        0: lambda: v, 3: lambda: v * 10.44426855 if v <= 0.00262409 else (np.log2(v + 0.0075) + 7) * 0.07329248,
        4: lambda: 10.5402377416545 * v + 0.0729055341958355 if v <= 0.0078125 else (np.log2(v) + 9.72) / 17.52,
        5: lambda: 0.247190 * np.log10(5.555556 * v + 0.052272) + 0.385537 if v > 0.010591 else 5.367655 * v + 0.092809,
        6: lambda: (np.log2(2231.826309 * v + 64) - 6) / 14 * 0.9071358749 + 0.0928641251,
        7: lambda: (420 + np.log10((v + 0.01) / 0.19) * 261.5) / 1023 if v >= 0.01125 else (v * 76.2102946929 / 0.01125 + 95) / 1023,
        8: lambda: 5.6 * v + 0.125 if v < 0.01 else 0.241514 * np.log10(v + 0.00873) + 0.598206,
        9: lambda: 0.224282 * np.log10((v + 0.01) * 155.975327 + 1)}[s]())(x)


def spaces(limit=4e-3, mean=None, **kw):
    P = R.P
    w, h = 96, 54
    pic, dep = scenes.scene("room", w, h, grain=0)
    lin = np.clip(pic[..., :3], 0, 1).astype(np.float64) ** 2.4 * 1.5
    ref = None
    for s in (0, 3, 4, 5, 6, 7, 8, 9):
        a = np.ones((h, w, 4), np.float32)
        a[..., :3] = encode(lin, s)
        r = R.render(R.Job(w, h, depth=(w, h), space=s, **kw), a, dep)[..., :3]
        if s == 0:
            ref = np.maximum(r.astype(np.float64), 0)
            continue
        e = np.abs(r - encode(ref, s))
        e, limit_, word = (e.max(), limit, "largest") if mean is None else (e.mean(), mean, "mean")
        check(f"{P.SPACES[s]}: same light as in linear", e < limit_, f"{word} difference {e:.1e} of the signal")


def stress(look):
    P = R.P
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
    r = R.render(R.Job(320, 180, depth=(320, 180), look=look), bad_, dep)
    n = int((~np.isfinite(r[..., :3]).all(-1)).sum())
    check("broken pixels do not spread", n <= 2 * 9, f"{n} pixels of 57600")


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
for _, v in pairs(g.Inputs) do n = n + 1; local t = assert(g.Tools[v.SourceOp], 'no tool ' .. tostring(v.SourceOp)); if t.__ctor == CLS then assert(ids[v.Source], 'no control ' .. v.Source) end end
for _, t in pairs(g.Tools) do for id, i in pairs(t.Inputs or {}) do assert(i.Value or g.Tools[i.SourceOp], 'link from nowhere'); if t.__ctor == CLS then assert(ids[id], 'link to ' .. id) end end end
print('RESULT ' .. n .. ' ' .. tostring(g.Tools.AIDepth ~= nil))
end)
if not ok then print('RESULT ERROR ' .. tostring(err)) end
"""


def template():
    P, B = R.P, R.B
    fx = B.ROOT / "Templates" / "Edit" / "Effects"
    for name, ai in ((B.G.name, False), (B.G.name + " AI Depth", True)):
        t = Path(tempfile.mkdtemp()) / "t.lua"
        t.write_text(f"CLS = '{B.G.cls}'\nSETTING = [[{(fx / (name + '.setting')).as_posix()}]]\nFUSE = [[{R.FUSE.as_posix()}]]\n" + TEMPLATE, encoding="ascii")
        r = subprocess.run([R.FUSCRIPT, "-l", "lua", str(t)], capture_output=True, text=True, timeout=60)
        m = re.search(r"RESULT (\d+) (\w+)", r.stdout + r.stderr)
        check(f"Edit effect {name}", bool(m) and int(m.group(1)) > 70 and (m.group(2) == "true") == ai, (r.stdout + r.stderr).strip()[-160:])


def timing(looks, scene="street"):
    for w, h in ((1920, 1080), (3840, 2160)):
        pic, dep = scenes.scene(scene, w, h)
        up = {"src": R.upload(pic), "depth": R.upload(dep)}
        for look in looks:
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
                  " ".join(f"{k[len(R.B.G.prefix):]} {v:.0f}" for k, v in sorted(row[1].items(), key=lambda x: -x[1])[:5]), flush=True)


def main(parts):
    """parts: name -> function; the names on the command line, or all but timing"""
    for part in sys.argv[1:] or [p for p in parts if p != "timing"]:
        print("==", part)
        parts[part]()
    print("ALL PASSED" if not fails else f"{len(fails)} FAILED: {fails}")
    sys.exit(bool(fails))
