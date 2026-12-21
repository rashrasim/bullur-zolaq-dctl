"""Glass arrays and adaptive sampling.  parts: array, adaptive"""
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


def coverage(buf, w, h):
    """share of the frame the glass mask covers"""
    s = H.Buf(w * h * 16)
    c = H.compare(buf, H.make(b"white", w, h), w, h)   # mask is 0..1 grey: 1 - mean difference
    return 1.0 - c["mean"]


def array(base):
    w, h = 960, 540
    img = H.make(b"scene", w, h)
    R = lambda **ov: H.render(base, img, w, h, **ov)[0]
    one = coverage(R(ui_view=2, ui_shape=8, ui_size=0.2), w, h)
    for n, layout in ((2, 0), (4, 0), (6, 1)):
        m = coverage(R(ui_view=2, ui_shape=8, ui_size=0.2, ui_count=n, ui_layout=layout, ui_spacing=1.6), w, h)
        check(f"{n} copies ({'ring' if layout else 'line'}) cover {n} times the area", abs(m / one - n) < 0.15 * n, f"{m / one:.2f}")
    # copies must not change the picture where none of them is
    a, b = R(ui_shape=8, ui_size=0.2), R(ui_shape=8, ui_size=0.2, ui_count=3, ui_spacing=1.6, ui_arrAngle=90.0)
    m = R(ui_view=2, ui_shape=8, ui_size=0.2, ui_count=3, ui_spacing=1.6, ui_arrAngle=90.0)
    c = H.compare(b, img, w, h, m)
    check("pixels outside every copy stay bit-exact", c["changed"] == 0 and c["outside"] > 0)
    # light passing through one copy into the next: two slabs stacked along the view axis
    # bend twice as much as one (two thin wedges in series)
    ramp = H.make(b"ramp", w, h)
    kw = dict(ui_shape=6, ui_curve=0.15, ui_size=1.0, ui_thick=0.05, ui_disp=0.0, ui_refl=0.0, ui_boost=0.0, ui_fstop=32.0,
              ui_space=2, ui_quality=2)
    one_w, _ = H.render(base, ramp, w, h, **kw)
    two_w, _ = H.render(base, ramp, w, h, **kw, ui_count=2, ui_spacing=0.2, ui_arrDepth=0.4)
    x1 = (H.pixel(one_w, w, w // 2, h // 2)[0] - 0.5)
    x2 = (H.pixel(two_w, w, w // 2, h // 2)[0] - 0.5)
    check("a ray goes through two stacked copies and bends twice", 1.6 < x2 / x1 < 2.4, f"shift {x1:+.4f} -> {x2:+.4f}")
    bad = []
    for layout in range(3):
        for shape in (0, 4, 8, 10, 13):
            r, _ = H.render(base, img, 320, 180, ui_shape=shape, ui_count=6, ui_layout=layout, ui_scatter=1.0, ui_spacing=0.2,
                            ui_anim=5, ui_shutter=1.0, ui_ghost=3.0, ui_frost=1.0)
            if H.compare(r, H.make(b"scene", 320, 180), 320, 180)["bad"]:
                bad.append((layout, shape))
    check("15 dense arrays stay finite", not bad, str(bad))


def adaptive(texts):
    w, h = 960, 540
    img = H.make(b"scene", w, h)
    for name in ("Bullur 03 Kaleido", "Bullur 09 Liquid Dream", "Bullur 13 Glass Cube", "Bullur 20 Dream Mist"):
        t = texts[name]
        fixed_t = "#define G_ADAPTIVE 0\n" + t
        for q, label, tol in ((3, "Final", 0.004), (2, "High", 0.008)):
            ref, ms_ref = H.render(fixed_t, img, w, h, ui_quality=q)
            ada, ms_ada = H.render(t, img, w, h, ui_quality=q)
            # the same render with another noise pattern tells how far two fixed renders differ anyway
            other, _ = H.render(fixed_t, img, w, h, ui_quality=q, frame=1)
            d = H.compare(ada, ref, w, h)["mean"]
            noise = H.compare(other, ref, w, h)["mean"]
            check(f"{label} adaptive {name[11:]}", d <= max(1.5 * noise, 1e-4) and d < tol,
                  f"difference {d:.5f} (noise between two renders {noise:.5f}), {ms_ref:.0f} -> {ms_ada:.0f} ms")


if __name__ == "__main__":
    part = sys.argv[1]
    texts = {n: (ROOT / "Bullur" / f"{n}.dctl").read_text() for n in build.PRESETS}
    if part == "array":
        array(texts["Bullur 00 Glass"])
    else:
        adaptive(texts)
    print(f"\n{part}: " + ("ALL PASSED" if not fails else f"{len(fails)} FAILED"))
    sys.exit(bool(fails))
