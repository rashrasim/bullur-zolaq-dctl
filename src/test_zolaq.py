"""Checks the Zolaq lens model on the GPU by measuring what it does to point
lights, grids and flat fields. Parts: lens, traced, flare, extras, stress, presets, timing."""
import ctypes as C
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_zolaq as build
import harness as H

ROOT = build.ROOT
W, HH = 1920, 1080
fails = []
OFF = dict(ui_barX=0, ui_barY=0, ui_bar4=0, ui_cyl=0, ui_mumps=0, ui_breath=0, ui_defocus=0, ui_mode=0, ui_astig=0, ui_edge=0, ui_cat=0,
           ui_ring=0, ui_boost=0, ui_caL=0, ui_caA=0, ui_streak=0, ui_ghost=0, ui_glow=0, ui_veil=0, ui_vig=0, ui_bars=0,
           ui_curv=0, ui_onion=0, ui_fringe=0, ui_sLines=1, ui_sCore=0, ui_sRain=0, ui_cghost=0, ui_lamp=0)


def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, info, flush=True)
    if not ok:
        fails.append(name)


def dots(points, w=W, h=HH, r=2, value=1.0, back=0.0):
    """Linear test picture: small square lights at pixel positions."""
    buf = (C.c_float * (w * h * 4))(*([back, back, back, 1.0] * (w * h)))
    for cx, cy in points:
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                for k in range(3):
                    buf[(yy * w + xx) * 4 + k] = value
    return H.Buf(w * h * 16).put(buf)


def grab(buf, x0, x1, y0, y1, w=W, h=HH):
    """rows of (r, g, b) inside a window"""
    out = []
    for y in range(y0, y1):
        row = (C.c_float * ((x1 - x0) * 4))()
        H._ck(H.cu.cuMemcpyDtoH_v2(row, C.c_uint64(buf.p.value + (y * w + x0) * 16), C.c_size_t(C.sizeof(row))), "download")
        out.append(list(row))
    return out


def moments(buf, x0, x1, y0, y1, ch=1):
    """centroid and RMS half-widths of the light inside a window"""
    s = sx = sy = sxx = syy = 0.0
    for j, row in enumerate(grab(buf, x0, x1, y0, y1)):
        for i in range(x1 - x0):
            v = row[i * 4 + ch]
            s += v; sx += v * i; sy += v * j; sxx += v * i * i; syy += v * j * j
    mx, my = sx / s, sy / s
    return x0 + mx, y0 + my, math.sqrt(max(sxx / s - mx * mx, 0)), math.sqrt(max(syy / s - my * my, 0)), s


def lens(t):
    R = lambda src, **ov: H.render(t, src, W, HH, **{**OFF, "ui_space": 2, **ov})[0]
    img = H.make(b"scene", W, HH)
    c = H.compare(H.render(t, img, W, HH, **OFF)[0], img, W, HH)
    check("everything off returns the source", c["max"] < 1e-4, f"max error {c['max']:.1e}")

    mid = dots([(960, 540)])
    for S in (1.33, 1.5, 2.0):
        _, _, wx, wy, _ = moments(R(mid, ui_squeeze=S, ui_defocus=.8, ui_quality=3), 840, 1080, 420, 660)
        check(f"front {S}x bokeh is {S} times taller than wide", abs(wy / wx - S) < .05 * S, f"measured {wy / wx:.3f}")
    _, _, wx, wy, _ = moments(R(mid, ui_squeeze=2.0, ui_defocus=.8, ui_group=1, ui_quality=3), 840, 1080, 420, 660)
    check("rear bokeh is round", abs(wy / wx - 1) < .04, f"measured {wy / wx:.3f}")
    a = moments(R(mid, ui_defocus=.4, ui_astig=1.0, ui_quality=3), 840, 1080, 420, 660)
    b = moments(R(mid, ui_defocus=.4, ui_astig=-1.0, ui_quality=3), 840, 1080, 420, 660)
    check("astigmatism changes width, not height", a[2] > b[2] * 1.1 and abs(a[3] / b[3] - 1) < .03, f"width {a[2]:.1f} / {b[2]:.1f}, height {a[3]:.1f} / {b[3]:.1f}")

    # magnification at the centre and the edge, from pairs of lights
    def span(**ov):
        r = R(dots([(860, 540), (1060, 540), (960, 440), (960, 640)]), ui_fill=0, **ov)
        l, rr = moments(r, 800, 910, 500, 580), moments(r, 1010, 1120, 500, 580)
        u, d = moments(r, 920, 1000, 380, 490), moments(r, 920, 1000, 590, 700)
        return (rr[0] - l[0]) / 200, (d[1] - u[1]) / 200
    near, far = span(ui_mumps=1.0, ui_focusM=1.0), span(ui_mumps=1.0, ui_focusM=30.0)
    check("mumps widens the centre at close focus only", near[0] > 1.05 and abs(near[1] - 1) < .005 and abs(far[0] - 1) < .01, f"1 m: {near[0]:.3f} wide, 30 m: {far[0]:.3f}")
    br = span(ui_breath=1.0, ui_focusM=1.0)
    check("breathing is stronger vertically, ratio squeeze squared", br[1] > br[0] > 1 and abs((br[1] - 1) / (br[0] - 1) - 4) < .6, f"x {br[0]:.4f}, y {br[1]:.4f}")

    # a cylinder turned by a against the sensor shears the picture; compare with the matrix
    rot = R(dots([(960, 340), (1360, 540)]), ui_rot=2.0, ui_fill=0, ui_squeeze=2.0)
    v, hz = moments(rot, 920, 1000, 300, 380), moments(rot, 1320, 1400, 500, 580)
    an, q = math.radians(2), .5
    wantx, wanty = 2 * math.cos(an) * math.sin(an) * (q - 1) * 200, math.cos(an) * math.sin(an) * (q - 1) * 400
    check("misaligned cylinder shears as predicted", abs((v[0] - 960) - wantx) < .6 and abs(-(hz[1] - 540) - wanty) < .6,
          f"dx {v[0] - 960:.2f} ({wantx:.2f}), dy {-(hz[1] - 540):.2f} ({wanty:.2f})")

    # fill frame: a white picture must stay white to the corners under heavy distortion
    white = H.make(b"white", W, HH)
    heavy = dict(ui_barX=1.0, ui_barY=.6, ui_bar4=.5, ui_cyl=1.0, ui_mumps=2.0, ui_breath=2.0, ui_focusM=.5, ui_rot=3.0)
    grid = H.render(t, white, W, HH, **{**OFF, "ui_space": 2, **heavy})[0]
    check("flat field stays flat under distortion", H.compare(grid, white, W, HH)["max"] < 1e-3)
    # Fill Frame on: no black; off: black corners exist only where the lens sees outside
    full = H.render(t, dots([], back=.5), W, HH, **{**OFF, "ui_space": 2, **heavy})[0]
    check("fill leaves no empty corners", min(H.pixel(full, W, x, y)[1] for x in (0, W - 1) for y in (0, HH - 1)) > .49)

    edge = dots([(1800, 540), (960, 540)])
    r = R(edge, ui_caL=1.0, ui_fill=0, ui_quality=3)
    red, blue = moments(r, 1760, 1840, 500, 580, 0), moments(r, 1760, 1840, 500, 580, 2)
    cr, cb = moments(r, 920, 1000, 500, 580, 0), moments(r, 920, 1000, 500, 580, 2)
    check("lateral colour grows towards the edge", abs(red[0] - blue[0]) > 3 and abs(cr[0] - cb[0]) < .2, f"edge {abs(red[0] - blue[0]):.1f}px, centre {abs(cr[0] - cb[0]):.2f}px")
    e0 = moments(R(edge, ui_defocus=.8, ui_quality=3), 1690, 1910, 420, 660)
    e1 = moments(R(edge, ui_defocus=.8, ui_cat=1.0, ui_quality=3), 1690, 1910, 420, 660)
    check("cat eye narrows bokeh at the edge", e1[2] < .85 * e0[2], f"{e0[2]:.1f} -> {e1[2]:.1f}px")


def flare(t):
    R = lambda src, **ov: H.render(t, src, W, HH, **{**OFF, "ui_space": 2, "ui_view": 2, "ui_thresh": .5, **ov})[0]
    one = dots([(700, 400)], r=6)
    s = R(one, ui_streak=1.0, ui_quality=3)
    near, far, above = (H.pixel(s, W, *p) for p in ((800, 400), (1500, 400), (700, 460)))
    check("streak is horizontal, blue and fades", near[2] > far[2] > 1e-4 and above[2] < 1e-6 and near[2] > 2 * near[0], f"near {near[2]:.3f}, far {far[2]:.4f}, above {above[2]:.1e}")
    left, right = H.pixel(s, W, 600, 400)[2], H.pixel(s, W, 800, 400)[2]
    check("streak is symmetric about the light", abs(left / right - 1) < .02, f"{left:.4f} / {right:.4f}")
    row = [r for r in grab(s, 720, 1300, 400, 401)][0][2::4]
    check("streak is smooth, no noise", all(a >= b - 1e-6 for a, b in zip(row, row[1:])))
    d, f = H.pixel(R(one, ui_streak=1.0, ui_quality=1), W, 800, 400)[2], right
    check("standard streak matches final", abs(d / f - 1) < .35, f"{d / f:.2f}")
    dim = dots([(700, 400)], r=6, value=.3)
    check("dim lights do not flare", H.pixel(R(dim, ui_streak=3.0, ui_ghost=3.0), W, 800, 400)[2] == 0)
    am = H.pixel(R(one, ui_streak=1.0, ui_coat=1, ui_quality=3), W, 800, 400)
    check("amber coating", am[0] > 2 * am[2])
    # mirrored ghost: light at (-260, 140) px from centre -> first ghost near that / -1.35
    g = R(one, ui_ghost=3.0, ui_quality=3)
    cx, cy, wx, wy, e = moments(g, 1105, 1200, 600, 690)
    check("ghost is mirrored and oval", abs(cx - (960 + 260 / 1.35)) < 8 and abs(cy - (540 + 140 / 1.35)) < 8 and wy > 1.3 * wx, f"at ({cx:.0f}, {cy:.0f}), {wy / wx:.2f} times taller")
    white = H.make(b"white", W, HH)
    fl = H.render(t, white, W, HH, **{**OFF, "ui_space": 2, "ui_glow": 1.0, "ui_defocus": 1.0, "ui_cat": 1.0, "ui_ring": 1.0, "ui_caA": 1.0, "ui_caL": 1.0})[0]
    check("blur and glow conserve energy", H.compare(fl, white, W, HH)["max"] < 2e-3)


def extras(t):
    """Streak lines, rainbow, cylinder ghosts, extra lamp, bokeh colour and field curvature."""
    R = lambda src, **ov: H.render(t, src, W, HH, **{**OFF, "ui_space": 2, "ui_thresh": .5, **ov})[0]
    one = dots([(700, 400)], r=6)
    F = dict(ui_view=2, ui_quality=3)
    s = R(dots([(700, 400)], r=1), ui_streak=3.0, ui_sLines=5, ui_sGap=12.0, **F)
    col = [H.pixel(s, W, 800, y)[2] for y in range(340, 461)]
    peaks = [y + 340 for y in range(1, 120) if col[y] > col[y - 1] and col[y] >= col[y + 1] and col[y] > 1e-5]
    check("five streak lines, brightest through the lamp", len(peaks) == 5 and max(range(121), key=lambda i: col[i]) + 340 == 400, str(peaks))
    r = R(one, ui_streak=1.0, ui_sRain=1.0, ui_coat=2, **F)
    row = [grab(r, 700, 1900, 400, 401)][0][0]
    ratio = [row[i * 4 + 2] / max(row[i * 4], 1e-9) for i in (30, 1000)]
    check("rainbow streak ends blue", ratio[1] > 2 * ratio[0], f"blue/red {ratio[0]:.2f} near, {ratio[1]:.2f} far")
    g = R(one, ui_cghost=3.0, **F)
    cx, cy, wx, wy, _ = moments(g, 1150, 1240, 300, 500)
    check("cylinder ghost stays on the lamp's row", abs(cx - (960 + 260 / 1.1)) < 8 and abs(cy - 400) < 3 and wy > 2.5 * wx, f"at ({cx:.0f}, {cy:.0f}), {wy / wx:.2f} times taller")
    black = dots([])
    lamp = dict(ui_lamp=1.0, ui_lx=1.2, ui_ly=.5, ui_streak=1.0, ui_ghost=1.0, ui_cghost=1.0)
    a = R(black, **lamp, **F)
    row = H.pixel(a, W, 1800, 270), H.pixel(a, W, 1800, 330)
    check("lamp outside the frame still streaks across it", row[0][2] > 5 * row[1][2] and row[0][2] > .02, f"{row[0][2]:.3f} / {row[1][2]:.3f}")
    b = R(black, **{**lamp, "ui_lx": 0.0, "ui_ly": 0.0, "ui_ghost": 0, "ui_cghost": 0}, **F)
    check("lamp flare is symmetric", abs(H.pixel(b, W, 700, 540)[2] / H.pixel(b, W, 1219, 540)[2] - 1) < 1e-3)
    q = H.compare(R(black, **lamp, ui_view=2, ui_quality=0), a, W, HH)["max"]
    check("lamp flare has no sampling noise", q < 1e-6, f"draft against final {q:.1e}")
    white = H.make(b"white", W, HH)
    f = R(white, ui_defocus=.8, ui_fringe=1.0, ui_onion=1.0, ui_curv=1.0, ui_ring=.5, ui_caA=1.0)
    check("bokeh colour, texture and curvature keep white white", H.compare(f, white, W, HH)["max"] < 2e-3)
    mid = dots([(960, 540)], r=3, value=4.0)
    fr = R(mid, ui_defocus=.8, ui_fringe=1.0, ui_quality=3)
    c0, c1 = H.pixel(fr, W, 960, 540), H.pixel(fr, W, 960, 540 - 47)
    check("background bokeh has a green rim", c1[1] / max(c1[0], 1e-9) > 1.25 * c0[1] / max(c0[0], 1e-9), f"green/red centre {c0[1] / max(c0[0], 1e-9):.2f}, rim {c1[1] / max(c1[0], 1e-9):.2f}")
    two = dots([(960, 540), (1800, 540)])
    cu = R(two, ui_curv=1.0, ui_fill=0, ui_quality=3)
    m0, m1 = moments(cu, 900, 1020, 480, 600), moments(cu, 1700, 1900, 440, 640)
    check("field curvature blurs the edge, not the centre", m1[3] > 5 * m0[3], f"{m0[3]:.1f} -> {m1[3]:.1f}px")


def traced(t):
    """Traced Lens against the ray traced prescription itself (src/lens_lab)."""
    import numpy as np
    sys.path.insert(0, str(Path(__file__).parent / "lens_lab"))
    from optics import lens_b
    from measure import chief_at
    np.seterr(all="ignore")
    T = {**OFF, "ui_space": 2, "ui_char": 1, "ui_squeeze": 1.921, "ui_quality": 3}
    R = lambda src, **ov: H.render(t, src, W, HH, **{**T, **ov})[0]
    four = dots([(860, 540), (1060, 540), (960, 440), (960, 640)])
    real = {10.0: (.61, 1.59), 3.0: (2.00, 5.06), 1.5: (3.95, 9.50), 1.0: (5.86, 13.44)}
    out = []
    for m, (height, face) in real.items():
        r = R(four, ui_fill=0, ui_mumps=1.0, ui_breath=1.0, ui_focusM=m)
        w = (moments(r, 1000, 1130, 500, 580)[0] - moments(r, 790, 920, 500, 580)[0]) / 200
        h = (moments(r, 920, 1000, 590, 700)[1] - moments(r, 920, 1000, 380, 490)[1]) / 200
        out.append((100 * (h - 1) - height, 100 * (w / h - 1) - face))
    check("breathing and mumps follow the traced lens", max(abs(v) for p in out for v in p) < .3, "difference in % " + " ".join(f"{a:+.2f}/{b:+.2f}" for a, b in out))
    # lights at known places of the scene: where the plugin shows them against where the real lens images them
    L = lens_b(71.11, 43.35); h = 850
    pts = [(1300, 425), (1700, 425), (960, 700), (1300, 700), (1700, 700), (1820, 780)]
    r = H.render(t, dots(pts, W, h), W, h, **{**T, "ui_fill": 0, "ui_barX": .268, "ui_barY": .168})[0]
    err = []
    _, _, f0 = chief_at(L, np.array([.02, 0]), np.array([0, .02])); sx, sy = f0[0, 0] / f0[0, 2] / .02, f0[1, 1] / f0[1, 2] / .02
    for x, y in pts:
        m = moments(r, x - 95, min(x + 30, W), y - 60, min(y + 30, h))
        u, v = (m[0] + .5 - W / 2) / (W / 2), (m[1] + .5 - h / 2) / (h / 2)
        _, _, f = chief_at(L, np.array([u]), np.array([v]))
        err.append(max(abs(f[0, 0] / f[0, 2] / sx * W / 2 - (x + .5 - W / 2)), abs(f[0, 1] / f[0, 2] / sy * h / 2 - (y + .5 - h / 2))))
    check("distortion follows the traced lens", max(err) < 5, "off by " + " ".join(f"{e:.1f}" for e in err) + " px of 1920")
    F = dict(ui_view=2, ui_thresh=.5)
    one = dots([(1344, 324)], r=6)                             # 0.4 to the right, 0.4 above the middle
    s = R(one, ui_streak=1.0, ui_sens=.35, ui_coat=2, **F)
    a, b, c = (grab(s, 0, W, y, y + 1)[0][1::4] for y in (324, HH - 1 - 324, 440))
    check("streak has a second line on the mirrored row", sum(b) > .1 * sum(a) and max(c) < 1e-6, f"second line {sum(b) / sum(a):.2f} of the first")
    left, right = max(range(0, 1200), key=lambda i: a[i]), sum(a[1344 + 300:1344 + 304]) / max(sum(a[1344 - 304:1344 - 300]), 1e-9)
    check("streak pieces are not symmetric about the light", abs(right - 1) > .1, f"right/left at 300 px {right:.2f}, brightest piece on the other side at x {(left - 960) / 960:+.2f}")
    none = R(one, ui_streak=1.0, ui_sens=0.0, ui_coat=2, **F)
    check("no sensor reflection, no second line", max(grab(none, 0, W, HH - 1 - 324, HH - 324)[0][1::4]) < 1e-6)
    k = {nm: H.pixel(R(one, ui_streak=1.0, ui_coat=4, ui_coatNm=float(nm), **F), W, 1500, 324) for nm in (475, 550, 650)}
    check("coating layer sets the streak colour", k[475][0] > 1.5 * k[475][2] and k[550][1] < min(k[550][0], k[550][2]) and k[650][2] > 1.5 * k[650][0], " ".join(f"{n}: {v[0]:.4f} {v[1]:.4f} {v[2]:.4f}" for n, v in k.items()))
    g = R(dots([(700, 400)], r=6), ui_ghost=3.0, **F)
    _, _, wx, wy, _ = moments(g, 1090, 1215, 590, 700)
    check("round-surface ghost is wide", 1.3 < wx / wy < 2.2, f"{wx / wy:.2f} times wider (traced 1.6-1.8)")
    lp = [H.pixel(R(dots([]), ui_lamp=1.0, ui_lx=.4, ui_ly=.4, ui_streak=1.0, ui_sens=.35, **F), W, 960, y)[2] for y in (324, HH - 1 - 324, 440)]
    check("lamp outside the footage gives both lines too", lp[0] > 5 * lp[2] and lp[1] > 2 * lp[2], " ".join(f"{v:.4f}" for v in lp))
    mid = dots([(960, 540)])
    _, _, wx, wy, _ = moments(R(mid, ui_defocus=.8), 840, 1080, 420, 660)
    check("defocus stays tall in the middle", abs(wy / wx - 1.921) < .1, f"{wy / wx:.2f}")
    white = H.make(b"white", W, HH)
    full = R(white, ui_defocus=.8, ui_cat=1.0, ui_edge=1.0, ui_curv=1.0, ui_ring=-.5, ui_caA=1.0, ui_glow=1.0, ui_barX=1.0, ui_barY=.6, ui_mumps=2.0, ui_breath=2.0, ui_focusM=.5)
    check("white stays white", H.compare(full, white, W, HH)["max"] < 2e-3)
    q = [sum(sum(row[2::4]) for row in grab(R(one, ui_streak=1.0, ui_quality=k, ui_coat=2, **F), 0, W, 320, 328)) for k in (1, 3)]
    check("standard streak carries the same light as final", abs(q[0] / q[1] - 1) < .1, f"{q[0] / q[1]:.3f}")


def stress(texts):
    w, h = 480, 270
    small = H.make(b"scene", w, h)
    t = texts["Zolaq 00 Anamorphic 2x"]
    ui = H.ui_names(t)
    check("UI variables and labels unique", len({a[0] for a in ui}) == len(ui) == len({a[1] for a in ui}), f"{len(ui)} controls")
    hi = {v: float(r.split(",")[2]) for v, _, k, r in ui if "SLIDER" in k}
    lo = {v: float(r.split(",")[1]) for v, _, k, r in ui if "SLIDER" in k}
    as_int = {v for v, _, k, _ in ui if k == "DCTLUI_SLIDER_INT"}
    fix = lambda d: {k: int(v) if k in as_int else v for k, v in d.items()}
    bad = []
    for i, ov in enumerate([fix(hi), fix(lo), {**fix(hi), "ui_fill": 0, "ui_rot": -5.0}, {**fix(lo), "ui_focusM": .4, "ui_defocus": 1.0, "ui_mix": 1.0}]):
        for sp in (0, 2, 3, 7):
            for mode in (0, 1, 3):
                r, _ = H.render(t, small, w, h, **{**ov, "ui_space": sp, "ui_mode": mode % 2, "ui_char": mode // 2})
                if H.compare(r, small, w, h)["bad"]:
                    bad.append((i, sp, mode))
    check("48 extreme settings stay finite", not bad, str(bad[:3]) if bad else "")
    for k, name in enumerate(("focus map", "flare only", "grid"), 1):
        r, _ = H.render(t, small, w, h, ui_view=k, ui_defocus=.5, ui_mode=1)
        check(f"view: {name}", H.compare(r, small, w, h)["mean"] > .01)
    r, _ = H.render(t, small, w, h, ui_bars=1)
    check("2.39 mask", H.pixel(r, w, 240, 5) == [0, 0, 0] and H.pixel(r, w, 240, 135) != [0, 0, 0])

    # depth file: left half near (alpha 1), right half far (alpha 0), focus on near
    d = texts["Zolaq 10 Depth From Alpha"]
    n = W * HH
    buf = (C.c_float * (n * 4))()
    for y in range(HH):
        for x in range(W):
            o = (y * W + x) * 4
            v = 1.0 if (x // 8 + y // 8) % 2 else 0.0
            buf[o] = buf[o + 1] = buf[o + 2] = v
            buf[o + 3] = 1.0 if x < W // 2 else 0.0
    src = H.Buf(n * 16).put(buf)
    r, _ = H.render(d, src, W, HH, **{**OFF, "ui_space": 2, "ui_mode": 2, "ui_defocus": .6, "ui_dFocus": 1.0, "ui_dRange": 1.0})
    near = [row[1::4] for row in grab(r, 400, 416, 540, 541)][0]
    far = [row[1::4] for row in grab(r, 1400, 1416, 540, 541)][0]
    check("alpha depth: near sharp, far blurred", max(near) - min(near) > .95 and max(far) - min(far) < .5, f"contrast {max(near) - min(near):.2f} / {max(far) - min(far):.2f}")


def presets(texts):
    img = H.make(b"scene", W, HH)
    out = ROOT / "test_output"
    out.mkdir(exist_ok=True)
    tiles = [H.to8(img, W, HH, 3)]
    for name, t in texts.items():
        r, _ = H.render(t, img, W, HH, ui_quality=2)
        c = H.compare(r, img, W, HH)
        check(name, c["mean"] > 2e-3 and not c["bad"])
        tiles.append(H.to8(r, W, HH, 3))
        H.save_png(out / f"{name}.png", H.to8(r, W, HH), W, HH)
    tw, th = W // 3, HH // 3
    rows = (len(tiles) + 2) // 3
    sheet = b"".join((tiles[a * 3 + b] if a * 3 + b < len(tiles) else bytes(tw * th * 3))[y * tw * 3:(y + 1) * tw * 3] for a in range(rows) for y in range(th) for b in range(3))
    H.save_png(out / "zolaq_sheet.png", sheet, tw * 3, th * rows)


def timing(texts):
    """Run alone: other GPU work would distort the numbers."""
    img = H.make(b"scene", W, HH)
    for name, t in texts.items():
        ms = [H.render(t, img, W, HH, ui_quality=q)[1] for q in (0, 1, 3)]
        print(f"{name:30s} HD draft {ms[0]:5.0f}   standard {ms[1]:5.0f}   final {ms[2]:6.0f} ms", flush=True)


if __name__ == "__main__":
    part = sys.argv[1] if len(sys.argv) > 1 else "all"
    texts = {n: (ROOT / "Zolaq" / f"{n}.dctl").read_text() for n in build.PRESETS}
    base = texts["Zolaq 00 Anamorphic 2x"]
    jobs = dict(lens=lambda: lens(base), traced=lambda: traced(base), flare=lambda: flare(base), extras=lambda: extras(base), stress=lambda: stress(texts), presets=lambda: presets(texts), timing=lambda: timing(texts))
    for k, f in jobs.items():
        if part in ("all", k):
            f()
    print(f"\n{part}: " + ("ALL PASSED" if not fails else f"{len(fails)} FAILED: {fails}"))
    sys.exit(bool(fails))
