"""Tests of ZOLAQ 3 outside Resolve: the real Fuse (Lua host and kernels), played on the GPU.

  python test_zolaq3.py host physics spaces stress motion scene template timing      (any of them; run timing alone)"""
import numpy as np

import build
import checks as T
import run as R
import scenes
from checks import check, flat, grey

R.use(build.PLUGIN)

# a perfect lens, so that the numbers can be worked out by hand
BARE = dict(space=0, barX=0, barY=0, breath=0, mumps=0, edge=0, curv=0, caL=0, vig=0, recover=0, ovals=0, cat=0, ring=0, onion=0, fringe=0, blades=0, streak=0, ghosts=0, cylGhosts=0,
            glow=0, veil=0, lamp=0, keepGrain=0, edgeSnap=0, qualityCtl=2)
W, H = 960, 540


def depth_at(z, near, far):
    """value of the depth map for z metres (white = near, 1 / distance)"""
    return (far / z - 1) / (far / near - 1)


def lamp(w, h, cx, cy, r, c=1.0, back=0.0):
    y, x = np.mgrid[0:h, 0:w]
    a = flat(w, h, back)
    m = np.clip(r + 0.5 - np.hypot(x + 0.5 - cx, y + 0.5 - cy), 0, 1)[..., None]
    a[..., :3] += m * (np.asarray(c, np.float32) - back)
    return a


def moments(a):
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]] + 0.5
    s = a.sum()
    mx, my = (a * x).sum() / s, (a * y).sum() / s
    return s, mx, my, np.sqrt((a * (x - mx) ** 2).sum() / s), np.sqrt((a * (y - my) ** 2).sum() / s)


def host():
    T.host("Night Street", "Far", 14)
    hidden = R.record([R.Job(64, 36), R.Job(64, 36, focusFrom=1, coat=3, lamp=1, sLines=3, depthFrom=1)])[0]
    a, b = set(hidden[0]["hidden"]), set(hidden[1]["hidden"])
    check("controls hide and show themselves", {"coatNm", "sGap", "LampAt", "coatTintRed"} <= a and not {"sGap", "LampAt", "coatTintRed"} & b and {"FocusA", "Subject"} <= b, f"{len(a)} hidden at first")


def physics():
    far, near = 40.0, 1.5
    # one small lamp at 10 m, the lens is focused at 2 m: the blur must have the size of the thin-lens formula
    for f, N, zf, z, S in ((85, 1.4, 2.0, 10.0, 2.0), (50, 1.4, 1.5, 20.0, 1.5), (85, 2.0, 8.0, 2.5, 2.0), (100, 1.4, 3.0, 30.0, 1.33)):
        src = lamp(W, H, 480, 270, 2)
        d = grey(np.full((H, W), depth_at(z, near, far), np.float32))
        r = R.render(R.Job(W, H, depth=(W, H), tele=f, tstop=N, focusFrom=1, focusM=zf, nearM=near, farM=far, squeeze=S, maxBlur=0.08, **BARE), src, d)[..., 1]
        want = (f / 1000) ** 2 / N * abs(1 / zf - 1 / z) / 0.036 * W
        s0, _, _, sx0, sy0 = moments(src[..., 1])
        s, mx, my, sx, sy = moments(np.where(r > 1e-6, r, 0))
        hgt, wid = 4 * np.sqrt(max(sy ** 2 - sy0 ** 2, 0)), 4 * np.sqrt(max(sx ** 2 - sx0 ** 2, 0))
        check(f"{f} mm T{N} focused at {zf} m: a lamp at {z} m", abs(hgt / want - 1) < 0.07 and abs(hgt / wid / S - 1) < 0.08, f"height {hgt:.1f} px, formula {want:.1f}; {hgt / wid:.2f} times taller than wide, squeeze {S}")
        check("  its light is neither lost nor moved", abs(s / s0 - 1) < 0.05 and abs(mx - 480) < 0.6 and abs(my - 270) < 0.6, f"x{s / s0:.3f}, {mx:.1f} {my:.1f}")
    pic, dep = scenes.scene("room", W, H)
    r = R.render(R.Job(W, H, depth=(W, H), tele=85, focusFrom=1, focusM=3, nearM=2.99, farM=3.0, **BARE), pic, grey(np.zeros((H, W), np.float32)))
    check("what is in focus is untouched", np.abs(r - pic).max() < 2e-4, f"{np.abs(r - pic).max():.1e}")
    r = R.render(R.Job(W, H, depth=(W, H), look="Vintage Blue", amount=0), pic, dep)
    check("Mix 0 leaves the picture alone", np.abs(r - pic).max() < 1e-7)
    # round lights that are already in the shot
    for rad in (12, 28):
        src = lamp(W, H, 300, 270, rad, 0.5, 0.05)
        r = R.render(R.Job(W, H, look=None, depthFrom=4, blur=0, **{**BARE, "ovals": 1}), src)[..., 1] - 0.05
        _, mx, my, sx, sy = moments(np.where(r > 0.02, r, 0))
        check(f"a round light of {2 * rad} px becomes an exact 2:1 oval", abs(sy / sx - 2) < 0.12 and abs(sx / (rad / 2) - 1) < 0.08 and abs(mx - 300) < 0.6 and abs(my - 270) < 0.6, f"{4 * sx:.1f} x {4 * sy:.1f} px")
    box = flat(W, H, 0.05)
    box[200:340, 300:380, :3] = 0.5
    r = R.render(R.Job(W, H, depthFrom=4, blur=0, **{**BARE, "ovals": 1}), box)
    check("a window is not a round light and stays", np.abs(r - box)[..., :3].mean() < 1e-3, f"{np.abs(r - box)[..., :3].mean():.1e}")
    # a line per lamp
    got = []
    for rad in (4, 9, 20):
        src = lamp(W, H, 480, 180.3, rad)
        r = R.render(R.Job(W, H, depthFrom=4, blur=0, view=4, **{**BARE, "streak": 1}, traced=0, sCore=0, coat=2, sThick=2, sLen=0.4), src)[..., 1]
        col = r[:, 700]
        s = col.sum()
        cy = (col * (np.arange(H) + 0.5)).sum() / s
        got.append((cy, (col > col.max() / 2).sum()))
        side = r[int(cy), 500:940]
        check(f"lamp of {2 * rad} px: the line runs through its middle and fades", abs(cy - 180.3) < 0.8 and (np.diff(side) < 1e-4 * side[0] + 1e-6).all() and side[0] > 3 * side[-1], f"row {cy:.1f}, {side[0]:.3f} to {side[-1]:.3f}")
    check("the line is as thin for a large lamp as for a small one", max(g[1] for g in got) - min(g[1] for g in got) <= 1, [int(g[1]) for g in got])
    # the frame is filled, whatever bends it
    rng = np.random.default_rng(4)
    worst = 1.0
    for i in range(12):
        w, h = ((960, 540), (540, 960), (640, 640))[i % 3]
        kv = dict(barX=rng.uniform(-0.5, 1), barY=rng.uniform(-0.5, 1), breath=rng.uniform(0, 2), mumps=rng.uniform(0, 2), rot=rng.uniform(-5, 5), squeeze=rng.uniform(1, 2), focusM=rng.uniform(0.3, 9))
        r = R.render(R.Job(w, h, depthFrom=4, blur=0, **{**BARE, **{k: float(v) for k, v in kv.items()}, "qualityCtl": 0}), flat(w, h, 1.0))
        worst = min(worst, float(r.min()))
    check("no black edge at any distortion", worst > 0.999, f"darkest value {worst:.4f}")
    big, small = (R.render(R.Job(W, H, depthFrom=4, blur=0, focusFrom=1, focusM=m, fill=0, **{**BARE, "breath": 1.0}), lamp(W, H, 720, 270, 6))[..., 1] for m in (50.0, 1.0))
    k = (moments(small)[1] - 480) / (moments(big)[1] - 480)
    check("the picture breathes with the focus as in the traced lens", abs(k - (1 + 0.061 / 1.04)) < 0.004, f"x{k:.4f} at 1 m")


def spaces():
    # places between two pixels are read from the signal as it is coded (log rings less than linear), so exact without them ...
    T.spaces(look="Classic 2x", keepGrain=0, qualityCtl=2, barX=0, barY=0, breath=0, caL=0, blur=0, edge=0)
    # ... and close to it with everything on
    T.spaces(mean=8e-3, look="Classic 2x", keepGrain=0, qualityCtl=2)


def motion():
    w, h = 640, 360
    pic, dep = scenes.scene("street", w, h, grain=0)
    kw = dict(depth=(w, h), look="Portrait T1.3", tele=50, nearM=2.3, farM=60, FocusA=(0.642, 0.6), FocusB=(0.25, 0.45), qualityCtl=1)
    up = {"src": R.upload(pic), "depth": R.upload(dep)}
    f = [R.play(p, up)[..., :3] for p in R.record([R.Job(w, h, rack=x, **kw) for x in (0.40, 0.41, 0.42, 0.405, 0.415, 0.40)])[0]]
    j1, j2 = (np.percentile(np.abs(m - 0.5 * (a + b)), 99.9) for m, a, b in ((f[1], f[0], f[2]), (f[1], f[3], f[4])))
    check("nothing pops while the focus is pulled", j1 < 0.03, f"{j1:.4f}, half the step {j2:.4f}")
    check("the same frame is always the same picture", np.array_equal(f[0], f[5]))
    # a noisy depth map must not make focus or frame tremble
    out = []
    for s in range(3):
        d = dep.copy()
        d[..., :3] = np.clip(d[..., :3] + np.random.default_rng(s).normal(0, 0.02, (h, w, 1)), 0, 1)
        out.append(R.render(R.Job(w, h, **{**kw, "look": "Classic 2x"}), pic, d)[..., :3])
    e = max(np.abs(out[0] - o).mean() for o in out[1:])
    check("noise in the depth map hardly shows", e < 0.004, f"{e:.4f}")
    # lamps that travel through the frame by fractions of a pixel: no flicker in their lines
    e = [R.render(R.Job(w, h, depthFrom=4, blur=0, view=4, **{**BARE, "streak": 1}, traced=0.5), lamp(w, h, 300 + 0.37 * i, 150 + 0.29 * i, 5))[..., 1].sum() for i in range(8)]
    check("the lines of a moving lamp do not flicker", max(e) / min(e) < 1.12, f"{min(e):.1f} to {max(e):.1f}")


def scene():
    w, h = 960, 540
    P = R.P
    for name, at, kw in (("street", (0.642, 0.60), dict(nearM=2.3, farM=60)), ("room", (0.63, 0.56), dict(nearM=1.75, farM=14))):
        pic, dep = scenes.scene(name, w, h, grain=0)
        base = {**BARE, "space": 1}
        r = R.render(R.Job(w, h, depth=(w, h), tele=50, tstop=1.4, FocusA=at, **kw, **base), pic, dep)
        ch, d = np.abs(r[..., :3] - pic[..., :3]).mean(-1), dep[..., 0]
        v = d[int((1 - at[1]) * h), int(at[0] * w)]
        m = np.abs(d - v) < 0.06
        core = m & np.roll(m, 4, 0) & np.roll(m, -4, 0) & np.roll(m, 4, 1) & np.roll(m, -4, 1)
        check(f"{name}: the person in focus stays sharp", ch[core].mean() < 0.004, f"{ch[core].mean():.4f}")
        ring = ~m & (np.roll(m, 8, 1) | np.roll(m, -8, 1)) & (d < v)
        own = np.median(pic[m][:, :3].mean(-1))
        lum0, lum1 = pic[ring][:, :3].mean(), r[ring][:, :3].mean()
        check(f"{name}: the person does not leak into the blur", abs(lum1 - lum0) < 0.25 * abs(lum0 - own) + 0.01, f"beside the person {lum0:.3f}, blurred {lum1:.3f}, person {own:.3f}")
    # focus on the back wall: the near person melts, the wall gets sharp
    pic, dep = scenes.scene("room", w, h, grain=0)
    r = R.render(R.Job(w, h, depth=(w, h), tele=85, tstop=1.4, FocusA=(0.42, 0.62), nearM=1.75, farM=14, **{**BARE, "space": 1}), pic, dep)
    lap = lambda a: np.abs(4 * a[1:-1, 1:-1] - a[:-2, 1:-1] - a[2:, 1:-1] - a[1:-1, :-2] - a[1:-1, 2:])
    near = dep[1:-1, 1:-1, 0] > 0.9 * dep[..., 0].max()
    check("focus on the back melts the person in front", lap(r[..., 1])[near].mean() < 0.35 * lap(pic[..., 1])[near].mean(), f"{lap(pic[..., 1])[near].mean():.4f} to {lap(r[..., 1])[near].mean():.4f}")
    x = R.render(R.Job(w, h, depth=(w, h), look="Portrait T1.3"), pic, dep)
    y = R.render(R.Job(w, h, depth=(240, 135), look="Portrait T1.3"), pic, dep[::4, ::4])
    inv = R.render(R.Job(w, h, depth=(w, h), look="Portrait T1.3", depthWhite=1), pic, grey(1 - dep[..., 0]))
    al = pic.copy()
    al[..., 3] = dep[..., 0]
    alp = R.render(R.Job(w, h, look="Portrait T1.3", depthFrom=2), al)
    check("a depth map of a quarter of the size works", np.abs(x - y)[..., :3].mean() < 0.01, f"{np.abs(x - y)[..., :3].mean():.4f}")
    check("white = far and depth in alpha give the same picture", np.abs(x - inv)[..., :3].max() < 4e-3 and np.abs(x - alp)[..., :3].max() < 4e-3, f"{np.abs(x - inv)[..., :3].max():.1e} {np.abs(x - alp)[..., :3].max():.1e}")
    q = [R.render(R.Job(w, h, depth=(w, h), look="Night Street", qualityCtl=k), pic, dep)[..., :3] for k in (0, 1, 2)]
    check("Draft, Standard and Final show the same picture", np.abs(q[0] - q[2]).mean() < 0.012 and np.abs(q[1] - q[2]).mean() < 0.008, f"{np.abs(q[0] - q[2]).mean():.4f} {np.abs(q[1] - q[2]).mean():.4f}")


if __name__ == "__main__":
    T.main(dict(host=host, physics=physics, spaces=spaces, stress=lambda: T.stress("Vintage Blue"), motion=motion, scene=scene,
                template=T.template, timing=lambda: T.timing(("Classic 2x", "Portrait T1.3", "Oval City Lights"))))
