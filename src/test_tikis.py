"""Checks the Tikis join by measuring it. Parts: join, light, grain, stress, presets, timing."""
import ctypes as C
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import build_tikis as build
import harness as H

ROOT = build.ROOT
W, HH = 1920, 1080
OFF = {f"ui_{k}": 0 for k in ("choke", "soft", "fix", "blur", "wrap", "back", "air", "shd", "grain")}
fails = []
YY, XX = np.mgrid[0:HH, 0:W].astype(np.float32)


def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, info, flush=True)
    if not ok:
        fails.append(name)


def put(rgb, a):
    """rgb: number, 3 numbers or picture; a: mask picture"""
    buf = np.empty((HH, W, 4), np.float32); buf[..., :3] = rgb if np.ndim(rgb) != 2 else rgb[..., None]; buf[..., 3] = a
    return H.Buf(W * HH * 16).put((C.c_float * (W * HH * 4)).from_buffer(buf))


def get(buf):
    out = np.empty((HH, W, 4), np.float32)
    H._ck(H.cu.cuMemcpyDtoH_v2((C.c_float * (W * HH * 4)).from_buffer(out), buf.p, C.c_size_t(W * HH * 16)), "download")
    return out[..., :3]


def disc(r, cx=960, cy=540):
    return np.clip(r + .5 - np.hypot(XX - cx, YY - cy), 0, 1)


def run(src, frame=0, **ov):
    return get(H.render(build.render("Tikis 00 Natural Join"), src, W, HH, frame=frame, **{**OFF, "ui_space": 2, "ui_quality": 3, **ov})[0])


def join():
    m = disc(200)
    ramp = np.stack([.05 + .5 * XX / W, .1 + .3 * YY / HH, .4 - .2 * XX / W], -1)
    full = dict(ui_choke=.5, ui_soft=1.0, ui_fix=1.0, ui_wrap=2.0, ui_back=2.0, ui_reach=.1, ui_blur=1.0)
    d = np.abs(run(put(ramp, m), **full) - ramp).max()
    check("a piece of the same picture changes nothing", d < 8e-3, f"largest change {d:.1e} with the light at several times its usual strength")
    d = np.abs(run(put(.3, m), **full) - .3).max()
    check("a flat picture stays flat", d < 1e-5, f"{d:.1e}")
    d = np.abs(run(put(1.0, m), **full, ui_air=1.0) - 1).max()
    check("white stays white", d < 1e-5, f"{d:.1e}")
    d = np.abs(run(put(ramp, m)) - ramp).max()
    check("everything off returns the source", d < 1e-6, f"{d:.1e}")
    area = lambda **ov: math.sqrt(run(put(.2, m), ui_view=2, ui_gx=.95, ui_gy=.95, ui_gSize=24, **ov)[100:, :1800, 0].sum() / .9 / math.pi)
    r0 = area()
    out = [(c, r0 - area(ui_choke=c, ui_soft=.6)) for c in (-3.0, -1.0, .5, 1.0, 3.0)]
    check("edge moves by the pixels asked for", max(abs(a - b) for a, b in out) < .25, " ".join(f"{a:+.1f}:{b:+.2f}" for a, b in out))
    # an insert that still carries a green fringe from its old background
    r = np.hypot(XX - 960, YY - 540)
    fringe = np.clip(1 - np.abs(r - 199) / 2.5, 0, 1)[..., None]
    pic = np.where((r < 200.5)[..., None], np.float32([.5, .1, .1]), np.float32([.2, .2, .2])) * (1 - .8 * fringe) + np.float32([.05, .7, .05]) * .8 * fringe
    ex = lambda q: np.clip(q[..., 1] - q[..., 0], 0, None)[(r < 200) & (r > 194)].mean()
    a, b = ex(run(put(pic, m))), ex(run(put(pic, m), ui_fix=1.0, ui_choke=1.0, ui_soft=.6))
    check("old background colour leaves the edge", b < .25 * a, f"green excess {a:.3f} -> {b:.3f}")
    # sharpness: a fine pattern inside gets soft, the background outside does not
    chk = np.where(((XX // 3 + YY // 3) % 2) > 0, .8, .1).astype(np.float32)
    q = run(put(chk, m), ui_blur=5.0)[..., 0]
    check("softness touches the insert only", q[500:580, 900:1000].std() < .2 * chk.std() and np.abs(q[:200] - chk[:200]).max() < 1e-6, f"contrast inside {q[500:580, 900:1000].std() / chk.std():.2f}")


def light():
    half = (XX >= 960).astype(np.float32)                      # insert on the right half, bright background on the left
    pic = np.where(half > 0, .0, .8).astype(np.float32)
    s = .1 * HH / math.sqrt(3)
    def beyond(d):                                             # light of a bright half plane at distance d: integral over the rings of the spread function
        v = 1 - .917 * (np.arange(200000) + .5) / 200000; r = s * np.sqrt(1 / v ** 2 - 1)
        return np.array([.3 * .8 * np.where(r > x, np.arccos(np.minimum(x / r, 1)) / math.pi, 0).mean() for x in d])
    q = run(put(pic, half), ui_wrap=1.0, ui_reach=.1)[300:780, :, 0].mean(0)
    d = np.array([5, 20, 60, 120, 250]); want = beyond(d); got = q[960 + d]
    check("light on the insert follows the spread function", np.abs(got - want).max() < .004, " ".join(f"{a:.4f}/{b:.4f}" for a, b in zip(got, want)))
    check("background gets nothing from a dark insert", np.abs(q[:900] - .8).max() < 1e-5)
    q = run(put(.8 - pic, half), ui_back=1.0, ui_reach=.1)[300:780, :, 0].mean(0)
    check("a bright insert lights the background the same way", np.abs(q[960 - d] - want).max() < .004)
    q = run(put(np.where(half > 0, .6, .8), half), ui_wrap=1.0, ui_reach=.1)[540, 965, 0] - .6
    check("a bright insert takes less", 0 < q < .4 * want[0], f"{q:.4f} against {want[0]:.4f} on black")
    m = disc(200)
    q = run(put(np.where(m > .5, 0.0, .5), m), ui_air=.5)[540, 960]
    check("air: a black insert becomes background haze", abs(q[0] - .5 * .6 * .5) < .002, f"{q[0]:.3f}")
    q = run(put(np.where(m > .5, .1, .5), m), ui_shd=.8, ui_shX=.1, ui_shY=-.1, ui_shS=.02)[..., 0]
    check("shadow falls to the lower right", q[540 + 190, 960 + 190] < .2 and abs(q[540 - 190, 960 - 190] - .5) < 1e-5, f"{q[730, 1150]:.3f} / {q[350, 770]:.3f}")


def grain():
    rng = np.random.default_rng(7); m = disc(200)
    def field(sig, seed):
        n = np.random.default_rng(seed).normal(0, 1, (HH, W, 3)).astype(np.float32); n = (n + np.roll(n, 1, 0) + np.roll(n, 1, 1) + np.roll(n, (1, 1), (0, 1))) / 2      # grain larger than a pixel
        return (n * .8 + n.mean(-1, keepdims=True) * .6) * sig
    for level in (.4, .15):
        n = field(.02, 7); pic = np.where((m > .5)[..., None], level, .4 + n)
        q = run(put(pic, m), ui_space=0, ui_grain=1.0, ui_gx=-.7, ui_gy=.5, ui_gSize=120)
        a, b = q[440:640, 860:1060] - q[440:640, 860:1060].mean((0, 1)), n[100:300, 100:300]
        want = 1 if level == .4 else (.3 + 2.8 * .15 * .85) / (.3 + 2.8 * .4 * .6)
        lag = lambda f: float((f[:, 1:, 1] * f[:, :-1, 1]).mean() / (f[..., 1] ** 2).mean()); cor = lambda f: float(np.corrcoef(f[..., 0].ravel(), f[..., 1].ravel())[0, 1])
        k = a.std() / b.std()
        check(f"grain of the insert equals the background at level {level}", abs(k / want - 1) < .1, f"strength {k:.2f} (wanted {want:.2f}), size {lag(a):.2f}/{lag(b):.2f}, colour link {cor(a):.2f}/{cor(b):.2f}")
        if level == .4:
            check("same grain size and colour", abs(lag(a) - lag(b)) < .15 and abs(cor(a) - cor(b)) < .08)
            tile = np.array([[a[y:y + 40, x:x + 40, 1].std() for x in range(0, 200, 40)] for y in range(0, 200, 40)])
            peak = np.abs(a).max() / a.std()
            check("no stray pixels in the grain", peak < 1.25 * np.abs(b).max() / b.std(), f"largest {peak:.1f} times the strength, background {np.abs(b).max() / b.std():.1f}")
            check("no tiles visible in the grain", tile.std() / tile.mean() < .12, f"strength varies by {100 * tile.std() / tile.mean():.0f}% (background itself {100 * np.array([[b[y:y + 40, x:x + 40, 1].std() for x in range(0, 200, 40)] for y in range(0, 200, 40)]).std() / b[..., 1].std():.0f}%)")
            z = run(put(pic, m), frame=1, ui_space=0, ui_grain=1.0, ui_gx=-.7, ui_gy=.5, ui_gSize=120)[440:640, 860:1060]; z = z - z.mean((0, 1))
            check("grain moves from frame to frame", abs(float((z * a).mean() / (a * a).mean())) < .1)
            check("background is not touched", np.abs(q[:300] - pic[:300]).max() < 1e-5)
    # noise that the light sampling itself leaves, in the fastest viewer setting
    pic = np.where(m > .5, .02, np.where((XX // 90 + YY // 90) % 2 > 0, .9, .05)).astype(np.float32)
    for ql, lim in ((1, .02), (3, .008)):
        q = run(put(pic, m), ui_space=0, ui_wrap=1.0, ui_back=.5, ui_reach=.06, ui_quality=ql)[440:640, 860:1060, 1]
        r = q - (np.roll(q, 1, 0) + np.roll(q, -1, 0) + np.roll(q, 1, 1) + np.roll(q, -1, 1)) / 4
        check(f"added light is smooth, quality {ql}", r[2:-2, 2:-2].std() < lim, f"{r[2:-2, 2:-2].std():.4f}")


def stress():
    t = build.render("Tikis 00 Natural Join"); ui = H.ui_names(t); w, h = 480, 270
    check("UI variables and labels unique", len({a[0] for a in ui}) == len(ui) == len({a[1] for a in ui}), f"{len(ui)} controls")
    hi = {v: float(r.split(",")[2]) for v, _, k, r in ui if "SLIDER" in k}; lo = {v: float(r.split(",")[1]) for v, _, k, r in ui if "SLIDER" in k}
    small = H.make(b"scene", w, h); bad = []
    import test_fuse as TF
    H.launch(TF._flip, b"scenea", [small, w, h], w, h)
    for i, ov in enumerate((hi, lo, {**hi, "ui_choke": -6.0, "ui_mix": .5}, {**lo, "ui_mix": 1.0, "ui_grain": 3.0, "ui_wrap": 3.0})):
        for sp in (0, 2, 3, 7):
            for inv in (0, 1):
                r, _ = H.render(t, small, w, h, **{**ov, "ui_space": sp, "ui_inv": inv})
                if H.compare(r, small, w, h)["bad"]:
                    bad.append((i, sp, inv))
    check("32 extreme settings stay finite", not bad, str(bad[:3]) if bad else "")
    for k, name in enumerate(("plain join", "mask", "added light", "grain", "blacks"), 1):
        d = H.compare(H.render(t, small, w, h, ui_view=k, ui_grain=1.0)[0], small, w, h)
        check(f"view: {name}", d["bad"] == 0 and (d["max"] < 1e-5 if k == 1 else d["mean"] > .01))
    c = H.compare(H.render(t, small, w, h, ui_mix=0.0, ui_grain=1.0, ui_air=1.0)[0], small, w, h)
    check("mix 0 returns the source", c["max"] < 1e-5, f"{c['max']:.1e}")


def presets():
    m = np.clip(disc(170, 960, 380) + (np.abs(XX - 960) < 260) * (YY > 560), 0, 1).astype(np.float32)
    src = put(np.stack([np.where(m > .5, .30 + .1 * (XX / W), .75 - .5 * YY / HH), np.where(m > .5, .2, .7 - .4 * YY / HH), np.where(m > .5, .16, .8 - .5 * YY / HH)], -1), m)
    for n in build.PRESETS:
        r, _ = H.render(build.render(n), src, W, HH, ui_quality=2); c = H.compare(r, src, W, HH)
        check(n, not c["bad"] and c["max"] < .6 and (c["mean"] > 1e-5 or "Grain" in n), f"mean change {c['mean']:.4f}")


def timing():
    """Run alone: other GPU work would distort the numbers."""
    src = put(.4, disc(300))
    for n in build.PRESETS:
        t = build.render(n); ms = [min(H.render(t, src, W, HH, ui_quality=q)[1] for _ in range(2)) for q in (0, 1, 3)]
        print(f"{n:32s} HD draft {ms[0]:5.0f}   standard {ms[1]:5.0f}   final {ms[2]:6.0f} ms", flush=True)


if __name__ == "__main__":
    part = sys.argv[1] if len(sys.argv) > 1 else "all"
    for k, f in dict(join=join, light=light, grain=grain, stress=stress, presets=presets, timing=timing).items():
        if part in ("all", k):
            f()
    print(f"\n{part}: " + ("ALL PASSED" if not fails else f"{len(fails)} FAILED: {fails}"))
    sys.exit(bool(fails))