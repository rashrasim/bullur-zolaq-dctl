"""Runs every generated DCTL on the GPU and checks it against known results."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build
import harness as H

ROOT = build.ROOT
fails = []


def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, info, flush=True)
    if not ok:
        fails.append(name)


def main(part="all"):
    run = lambda p: part in ("all", p)
    texts = {n: (ROOT / "Bullur" / f"{n}.dctl").read_text() for n in build.PRESETS}
    base = texts["Bullur 00 Glass"]
    W, HH = 1920, 1080
    img = H.make(b"scene", W, HH)
    out = ROOT / "test_output"
    out.mkdir(exist_ok=True)

    if run("optics"):
        optics(base, img, W, HH)
    if run("stress"):
        stress(texts, base)
    if run("effects"):
        effects(base, img, W, HH)
    if part == "regress":
        regress(texts, img, W, HH, Path(sys.argv[2]))
    names = list(texts)
    for i, half in enumerate((names[k:k + 11] for k in range(0, len(names), 11)), 1):
        if run(f"presets{i}"):
            presets({n: texts[n] for n in half}, img, W, HH, out, i)
    if run("timing"):
        timing({n: t for n, t in texts.items() if n >= (sys.argv[2] if len(sys.argv) > 2 else "")}, img, W, HH)
    print("\n" + part + ": " + ("ALL PASSED" if not fails else f"{len(fails)} FAILED: {fails}"))
    return bool(fails)


def timing(texts, img, W, HH):
    """Run alone: other GPU work would distort the numbers."""
    for name, t in texts.items():
        ms = [H.render(t, img, W, HH, ui_quality=q)[1] for q in (0, 1, 3)]
        print(f"{name:28s} HD draft {ms[0]:5.0f}   standard {ms[1]:5.0f}   final {ms[2]:6.0f} ms", flush=True)


def optics(base, img, W, HH):
    ui = H.ui_names(base)
    check("UI variables and labels unique", len({a[0] for a in ui}) == len(ui) == len({a[1] for a in ui}), f"{len(ui)} controls")

    # published code value of 18% grey for each curve, and round trips
    grey = {0: .18 ** (1 / 2.4), 1: .4614, 2: .18, 3: .3360, 4: .4135, 5: .3910, 6: .2784, 7: .4106, 8: .4233, 9: .3333}
    xs = [.18] + [-.005 + .055 * i / 400 for i in range(400)] + [.05 * 800 ** (i / 600) for i in range(600)]
    for s, want in grey.items():
        enc, back = H.curve(base, xs, s)
        rel = max(abs(b - x) / (abs(x) + .01) for b, x in zip(back, xs))
        check(f"curve {s}", abs(enc[0] - want) < 6e-4 and rel < 2e-3, f"grey={enc[0]:.4f} (ref {want:.4f}) roundtrip={rel:.1e}")

    r, _ = H.render(base, img, W, HH, ui_ior=1.0, ui_disp=0.0, ui_refl=0.0, ui_boost=0.0, ui_quality=2, ui_fstop=32.0)
    c = H.compare(r, img, W, HH)
    check("IOR 1.0 is invisible", c["mean"] < 4e-3, f"mean error {c['mean']:.1e}")
    r, _ = H.render(base, img, W, HH, ui_size=0.3)
    m, _ = H.render(base, img, W, HH, ui_size=0.3, ui_view=2)
    c = H.compare(r, img, W, HH, m)
    check("pixels outside glass are bit-exact", c["changed"] == 0 and c["outside"] > 0, f"{c['outside'] / W / HH:.0%} of frame")
    r, _ = H.render(base, img, W, HH, ui_mix=0.0)
    c = H.compare(r, img, W, HH)
    check("Mix 0 returns source", c["max"] < 1e-4, f"max error {c['max']:.1e}")

    # thin wedge: centre ray against two-surface Snell and Fresnel, on a linear ramp
    ramp = H.make(b"ramp", W, HH)
    s, n = .2, 1.5
    r, _ = H.render(base, ramp, W, HH, ui_shape=6, ui_curve=s, ui_size=1.0, ui_thick=.05, ui_ior=n, ui_disp=0.0, ui_refl=0.0,
                    ui_boost=0.0, ui_fstop=32.0, ui_space=2, ui_quality=3)
    a = math.atan(s)
    inner = math.asin(math.sin(a) / n)
    dev = math.asin(n * math.sin(a - inner))

    def fres(ci, n1, n2):
        ct = math.sqrt(1 - (n1 / n2) ** 2 * (1 - ci * ci))
        return .5 * (((n1 * ci - n2 * ct) / (n1 * ci + n2 * ct)) ** 2 + ((n1 * ct - n2 * ci) / (n1 * ct + n2 * ci)) ** 2)
    T = (1 - fres(math.cos(a), 1, n)) * (1 - fres(math.cos(a - inner), n, 1))
    px = (H.pixel(r, W, W // 2, HH // 2)[0] / T - .5) * (W - 1)
    want = math.tan(dev) * (8 - 1.2) / (8 * .4) * HH / 2
    check("wedge deflection matches Snell", abs(abs(px) - want) < 4, f"traced {abs(px):.1f}px, analytic {want:.1f}px")



def stress(texts, base):
    w, h = 480, 270
    small = H.make(b"scene", w, h)
    bad = []
    for shape in range(14):
        for ov in (dict(), dict(ui_curve=.95, ui_thick=.01, ui_ior=2.6, ui_disp=1.0, ui_light=10.0, ui_hole=.5, ui_frost=1.0, ui_facets=8),
                   dict(ui_curve=-.95, ui_tiltX=77.0, ui_tiltY=-133.0, ui_fstop=.7, ui_focus=1.0, ui_dist=.5, ui_size=4.0, ui_pattern=2, ui_facets=2),
                   dict(ui_curve=0.0, ui_hole=.95, ui_core=0.0, ui_tiltY=90.0, ui_edge=1, ui_film=1.0, ui_ghost=10.0, ui_mist=1.0, ui_smudge=1.0,
                        ui_mat=7, ui_blades=3, ui_squeeze=2.0, ui_pattern=shape % 7, ui_patAmt=1.0, ui_anim=5, ui_shutter=2.0)):
            r, _ = H.render(base, small, w, h, ui_shape=shape, **ov)
            if H.compare(r, small, w, h)["bad"]:
                bad.append((shape, ov))
    check("56 extreme settings stay finite", not bad, str(bad[:2]) if bad else "")

    moves = []
    for an in range(1, 6):
        f0, f1 = (H.render(texts["Bullur 03 Kaleido"], small, w, h, frame=f, ui_anim=an)[0] for f in (0, 30))
        moves.append(H.compare(f1, f0, w, h)["mean"])
    check("all 5 animations move", min(moves) > 2e-3, " ".join(f"{v:.3f}" for v in moves))



def effects(base, img, W, HH):
    R = lambda src=img, **ov: H.render(base, src, W, HH, **ov)[0]
    diff = lambda a, b: H.compare(a, b, W, HH)["mean"]

    # dense flint wedge: the material menu must bend exactly as n = 1.7847 does
    kw = dict(ui_shape=6, ui_curve=.15, ui_size=1.0, ui_fstop=32.0, ui_disp=0.0, ui_quality=2)
    check("material SF11 equals IOR 1.7847", diff(R(ui_mat=2, **kw), R(ui_ior=1.7847, **kw)) < 1e-6)

    # a uniform white world can never get brighter than itself, whatever the coating does
    white = H.make(b"white", W, HH)
    kw = dict(ui_space=2, ui_boost=0.0, ui_disp=0.0, ui_size=2.5, ui_light=0.0)
    plain = H.pixel(R(white, ui_refl=0.0, **kw), W, W // 2, HH // 2)
    coat = H.pixel(R(white, ui_refl=0.0, ui_film=1.0, ui_filmNm=420.0, **kw), W, W // 2, HH // 2)
    want = (1 - .04) ** 2
    check("uncoated glass transmits 92 percent", max(abs(v - want) for v in plain) < .005, f"{plain[0]:.4f} (theory {want:.4f})")
    check("coating only removes light and splits colour", max(coat) <= plain[0] + 1e-4 and max(coat) - min(coat) > .03, " ".join(f"{v:.3f}" for v in coat))
    full = H.pixel(R(white, ui_refl=2.0, ui_film=1.0, ui_filmNm=420.0, **kw), W, W // 2, HH // 2)
    check("reflection + transmission <= 1", max(full) <= 1.001, " ".join(f"{v:.3f}" for v in full))

    ref = R(ui_fstop=2.0)
    for name, ov in {"aperture blades": dict(ui_fstop=2.0, ui_blades=5), "anamorphic bokeh": dict(ui_fstop=2.0, ui_squeeze=2.0),
                     "smudges": dict(ui_fstop=2.0, ui_smudge=1.0), "coating": dict(ui_fstop=2.0, ui_film=1.0)}.items():
        check(f"{name} has an effect", diff(R(**ov), ref) > 2e-4)
    cube = dict(ui_shape=12, ui_tiltY=35.0, ui_tiltX=20.0)
    check("internal ghosts add light", diff(R(ui_ghost=6.0, **cube), R(**cube)) > 1e-3)
    spin = dict(ui_shape=4, ui_anim=2, ui_animAmt=2.0, ui_animSpd=3.0)
    check("motion blur has an effect", diff(R(ui_shutter=1.0, **spin), R(ui_shutter=0.0, **spin)) > 1e-3)
    still = diff(R(ui_shutter=2.0), R(ui_shutter=0.0))
    check("motion blur is off without animation", still == 0.0)

    flat = R(white, ui_mist=1.0, ui_size=0.05, ui_posX=2.5, ui_space=2)
    check("mist keeps a flat field flat", H.compare(flat, white, W, HH)["max"] < 2e-3)
    check("mist has an effect", diff(R(ui_mist=1.0), R()) > 3e-3)

    pats = [R(ui_shape=9, ui_size=1.5, ui_pattern=k, ui_patAmt=.6) for k in range(7)]
    gaps = [diff(pats[i], pats[j]) for i in range(7) for j in range(i)]
    check("7 surface patterns all differ", min(gaps) > 2e-3, f"smallest difference {min(gaps):.4f}")
    still = [k for k in range(1, 7) if diff(H.render(base, img, W, HH, frame=48, ui_shape=9, ui_size=1.5, ui_pattern=k, ui_patAmt=.6, ui_patMove=1.0)[0], pats[k]) < 2e-3]
    check("patterns move", not still, str(still) if still else "")


def regress(texts, img, W, HH, old):
    """Version 1 files against the same presets now: nodes already in use must not change."""
    for f in sorted(old.glob("*.dctl")):
        a, _ = H.render(f.read_text(), img, W, HH, ui_quality=2)
        b, _ = H.render(texts[f.stem], img, W, HH, ui_quality=2)
        c = H.compare(a, b, W, HH)
        check(f"unchanged: {f.stem}", c["mean"] < 1e-3, f"mean {c['mean']:.1e}")


def presets(texts, img, W, HH, out, sheet_no):
    tiles = [H.to8(img, W, HH, 3)]
    for name, t in texts.items():
        r, _ = H.render(t, img, W, HH, ui_quality=2)
        c = H.compare(r, img, W, HH)
        check(name, c["mean"] > 2e-3 and not c["bad"])
        tiles.append(H.to8(r, W, HH, 3))
        H.save_png(out / f"{name}.png", H.to8(r, W, HH), W, HH)
    tw, th = W // 3, HH // 3
    while len(tiles) < 12:
        tiles.append(bytes(tw * th * 3))
    sheet = b"".join(tiles[row * 3 + col][y * tw * 3:(y + 1) * tw * 3] for row in range(4) for y in range(th) for col in range(3))
    H.save_png(out / f"contact_sheet_{sheet_no}.png", sheet, tw * 3, th * 4)


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:2]))