"""Tests of DUMAN 3 outside Resolve: the real Fuse (Lua host and kernels), played on the GPU.

  python test_duman3.py host physics spaces stress motion scene template timing      (any of them; run timing alone)"""
import numpy as np

import build
import checks as T
import run as R
import scenes
from checks import check, flat, grey

R.use(build.PLUGIN)

# an air without decoration, so that the numbers can be worked out by hand
BARE = dict(space=0, texAmount=0, glow=0, halo=0, start=0, startSoft=0, attenuation=1, airSat=1, ambient=1, diffusion=0, keepGrain=0, dust=0, edgeSnap=0, qualityCtl=2)


def host():
    T.host("Window Shafts", "March", 8)
    hidden = R.record([R.Job(64, 36), R.Job(64, 36, lampMode=2, lampColor=2, airColor=1, ground=0.5)])[0]
    a, b = set(hidden[0]["hidden"]), set(hidden[1]["hidden"])
    check("controls hide and show themselves", {"Aim", "lampPower", "airTemp", "layer"} <= a and not {"Aim", "lampPower", "airTemp", "layer", "lampTintRed"} & b, f"{len(a)} hidden at first")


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


if __name__ == "__main__":
    T.main(dict(host=host, physics=physics, spaces=lambda: T.spaces(look="Room Haze", keepGrain=0, qualityCtl=2), stress=lambda: T.stress("Window Shafts"), motion=motion, scene=scene,
                template=T.template, timing=lambda: T.timing(("Room Haze", "Stage Beam", "Window Shafts"))))
