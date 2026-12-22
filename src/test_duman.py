"""Checks the Duman atmosphere on the GPU. Parts: sheet, physics, motion, stress, timing.
  sheet [day|night|both] [quality]   contact sheet of every preset"""
import ctypes as C
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_duman as build
import harness as H

ROOT = build.ROOT
W, HH = 1920, 1080
fails = []

# an original synthetic daylight picture: bright sky, hills, tree trunks, a figure, ground (Rec.709 gamma 2.4)
DAY = r"""
__device__ float h1(int i, int k) { unsigned int h = (unsigned)i * 1597334677u ^ (unsigned)k * 3812015801u;
  h = h * 747796405u + 2891336453u; h = ((h >> ((h >> 28) + 4u)) ^ h) * 277803737u; return (float)(((h >> 22) ^ h) >> 8) / 16777216.0f; }
__device__ float ss(float a, float b, float x) { float t = fminf(fmaxf((x - a) / (b - a), 0.f), 1.f); return t * t * (3.f - 2.f * t); }
extern "C" __global__ void day(float4* dst, int w, int h) {
  int x = blockIdx.x * blockDim.x + threadIdx.x, y = blockIdx.y * blockDim.y + threadIdx.y; if (x >= w || y >= h) return;
  float u = (x + .5f - w * .5f) / (h * .5f), v = (h * .5f - y - .5f) / (h * .5f), px = 2.f / h;
  float s = ss(-.3f, 1.f, v), c[3] = {.62f - .38f * s, .60f - .26f * s, .55f - .05f * s}, near = 0.f;
  float hill = -.12f + .07f * sinf(u * 2.1f + .6f) + .03f * sinf(u * 5.3f);
  float m = ss(hill + px, hill - px, v); float a[3] = {.12f, .15f, .15f}; for (int j = 0; j < 3; j++) c[j] += (a[j] - c[j]) * m; near = fmaxf(near, .06f * m);
  m = ss(-.28f + px, -.28f - px, v); float gd = (-.28f - v) / .72f; float g[3] = {.055f + .05f * gd, .06f + .045f * gd, .035f + .02f * gd};
  for (int j = 0; j < 3; j++) c[j] += (g[j] - c[j]) * m; if (m > .5f) near = .08f + .5f * gd;
  for (int k = 0; k < 9; k++) { float cx = -1.75f + .43f * k + .22f * (h1(k, 1) - .5f), r = .022f + .05f * h1(k, 2), d = fabsf(u - cx + .03f * v * (h1(k, 3) - .5f));
    float rr = r * (1.15f - .25f * v), foot = -.34f - 3.0f * r * h1(k, 4); m = ss(rr + px, rr - px, d) * ss(foot - px, foot + px, v);
    float sh = .02f + .03f * (d < rr ? sqrtf(1.f - d * d / rr / rr) : 0.f); float t[3] = {sh * 1.15f, sh, sh * .85f};
    for (int j = 0; j < 3; j++) c[j] += (t[j] - c[j]) * m; near = fmaxf(near, m * (.12f + 2.f * r)); }
  float leaf = 0.f; for (int k = 0; k < 260; k++) { float cx = h1(k, 11) * 3.9f - 1.95f, cy = 1.05f - .42f * h1(k, 12) * h1(k, 13), r = .02f + .05f * h1(k, 14); leaf = fmaxf(leaf, ss(r + px, r - px, hypotf(u - cx, (v - cy) * 1.4f))); }
  float lf[3] = {.035f, .05f, .02f}; for (int j = 0; j < 3; j++) c[j] += (lf[j] - c[j]) * leaf; near = fmaxf(near, .25f * leaf);
  float e = hypotf((u + .32f) / .065f, (v - .10f) / .085f), b = fmaxf(fabsf(u + .32f) / (.13f - .05f * v), fmaxf((v - .02f) / .001f * .001f + 1.f, -(v + .62f) / .001f * .001f + 0.f));
  m = fmaxf(ss(1.02f, .98f, e), ss(.13f + px, .13f - px, fabsf(u + .32f) - .03f * v * -1.f) * ss(.03f + px, .03f - px, v) * ss(-.62f - px, -.62f + px, v));
  float f[3] = {.05f, .035f, .03f}; for (int j = 0; j < 3; j++) c[j] += (f[j] - c[j]) * m; near = fmaxf(near, .5f * m);
  size_t i = (size_t)y * w + x; dst[i] = make_float4(powf(fmaxf(c[0], 0.f), 1.f / 2.4f), powf(fmaxf(c[1], 0.f), 1.f / 2.4f), powf(fmaxf(c[2], 0.f), 1.f / 2.4f), near); }
"""
_day, _ = H.compile_module(DAY)


def day(w=W, h=HH):
    b = H.Buf(w * h * 16)
    H.launch(_day, b"day", [b, w, h], w, h)
    return b


def flat(v, w=W, h=HH):
    c = list(v) if isinstance(v, (tuple, list)) else [v] * 3
    return H.Buf(w * h * 16).put((C.c_float * (w * h * 4))(*((c + [1.0]) * (w * h))))


def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, info, flush=True)
    if not ok:
        fails.append(name)


def texts():
    return {n: build.render(n) for n in build.PRESETS}


def sheet(kind="day", quality="2", only=""):
    out = ROOT / "test_output"
    out.mkdir(exist_ok=True)
    src = day() if kind == "day" else H.make(b"scene", W, HH)
    f = 3 if not only else 2
    tiles = [H.to8(src, W, HH, f)] if not only else []
    for n, t in texts().items():
        if only and n.split()[1] not in only.split(","):
            continue
        r, ms = H.render(t, src, W, HH, frame=40, ui_quality=int(quality))
        c = H.compare(r, src, W, HH)
        check(n, c["mean"] > 1e-3 and not c["bad"], f"{ms:.0f} ms")
        tiles.append(H.to8(r, W, HH, f))
    tw, th, cols = W // f, HH // f, 3 if not only else 2
    rows = (len(tiles) + cols - 1) // cols
    blank = bytes(tw * th * 3)
    tiles += [blank] * (rows * cols - len(tiles))
    H.save_png(out / f"duman_{kind}.png", b"".join(tiles[a * cols + b][y * tw * 3:(y + 1) * tw * 3] for a in range(rows) for y in range(th) for b in range(cols)), tw * cols, th * rows)


OFF = dict(ui_type=0, ui_lx=0, ui_ly=0, ui_auto=0, ui_int=0, ui_kelvin=6600, ui_gobo=0, ui_shaft=0, ui_dens=0, ui_amb=0, ui_rayl=0, ui_hgt=50, ui_nAmt=0, ui_diff=0, ui_halo=0,
           ui_optic=0, ui_dust=0, ui_depth=1, ui_near=1, ui_far=20, ui_mm=35, ui_hor=0, ui_camH=0.1, ui_roll=0, ui_space=2, ui_ext=1, ui_lightC=(1.0, 1.0, 1.0), ui_fogC=(1.0, 1.0, 1.0), ui_g=0)


def run(t, src, **ov):
    return H.render(t, src, W, HH, **{**OFF, **ov})[0]


def bumps(row):
    """second differences: noise shows, slopes do not"""
    return sum(abs(row[i - 1] - 2 * row[i] + row[i + 1]) for i in range(1, len(row) - 1)) / (len(row) - 2) / max(sum(row) / len(row), 1e-9)


def line(buf, y, ch=1, x0=0, x1=W):
    out = (C.c_float * ((x1 - x0) * 4))()
    H._ck(H.cu.cuMemcpyDtoH_v2(out, C.c_uint64(buf.p.value + (y * W + x0) * 16), C.c_size_t(C.sizeof(out))), "download")
    return list(out)[ch::4]


def physics():
    t = build.render("Duman 00 Morning Haze")
    img, white, black, px = day(), flat(1.0), flat(0.0), lambda b, x, y: H.pixel(b, W, x, y)
    c = H.compare(H.render(t, img, W, HH, **OFF)[0], img, W, HH)
    check("everything off returns the source", c["max"] < 1e-5, f"max error {c['max']:.1e}")

    # Beer-Lambert: exp(-sigma * path), sigma = 0.22 * density^2 per metre, haze layer lifted out of the way by hgt
    for dens, far in ((0.3, 20), (0.6, 20), (0.6, 40)):
        got = px(run(t, white, ui_dens=dens, ui_far=far, ui_hgt=50.0, ui_camH=0.1), 960, 540)[1]
        want = math.exp(-0.22 * dens ** 2 * far * math.exp(-0.1 / 50))
        check(f"extinction at density {dens}, {far} m", abs(got - want) < 2e-3, f"{got:.4f}, formula {want:.4f}")
    # white furnace: haze lit as brightly as the scene behind it must disappear
    f = run(t, white, ui_dens=0.7, ui_amb=1.0, ui_ambM=1.0, ui_nAmt=0.8, ui_hgt=2.0)
    check("white furnace: haze as bright as the scene is invisible", H.compare(f, white, W, HH)["max"] < 6e-3, f"max error {H.compare(f, white, W, HH)['max']:.1e}")
    # quality levels agree
    lamp = dict(ui_type=1, ui_ldist=8, ui_int=1, ui_dens=0.5, ui_g=0.5, ui_lx=0.3, ui_ly=0.3)
    d, h = run(t, black, **lamp, ui_quality=1), run(t, black, **lamp, ui_quality=3)
    cc = H.compare(d, h, W, HH)
    check("lamp: standard matches final", cc["mean"] < 0.02 * sum(px(h, 960, 540)) / 3, f"mean difference {cc['mean']:.1e}")
    # the lamp's glow: single scattering from a point lamp falls about as 1 / distance on screen
    lamp = dict(ui_type=1, ui_ldist=8, ui_int=1, ui_dens=0.05, ui_g=0.0, ui_lx=0, ui_ly=0, ui_quality=3, ui_far=60)
    r = run(t, black, **lamp)
    a, b = px(r, 960 + 100, 540)[1], px(r, 960 + 200, 540)[1]
    check("lamp glow falls as 1 / distance in thin haze", 1.8 < a / b < 2.35, f"ratio {a / b:.2f} at double the distance")
    # forward scattering
    def ratio(g):
        r = run(t, black, ui_int=1, ui_dens=0.3, ui_g=g, ui_lx=-0.9, ui_ly=0)
        return px(r, 96, 540)[1] / px(r, 1824, 540)[1]
    r0, r8 = ratio(0.0), ratio(0.8)
    check("forward scatter gathers light around the sun", abs(r0 - 1) < 0.05 and r8 > 5, f"g 0: {r0:.2f}, g 0.8: {r8:.1f}")
    # blue scatters more: a white lamp seen through deep haze turns warm, white scene too
    w = px(run(t, white, ui_dens=0.6, ui_rayl=1.0), 960, 540)
    check("blue scatter reddens what lies behind", w[0] > w[1] > w[2], "%.3f %.3f %.3f" % tuple(w))

    # beam: axis against outside
    beam = dict(ui_type=2, ui_lx=-0.8, ui_ly=0, ui_ldist=8, ui_aimX=0.8, ui_aimY=0, ui_aimD=8, ui_cone=12, ui_coneS=0.1, ui_int=1, ui_dens=0.4)
    r = run(t, black, **beam)
    check("beam lights a cone and nothing else", px(r, 960, 540)[1] > 0.01 and px(r, 960, 200)[1] < 1e-6, f"{px(r, 960, 540)[1]:.3f} / {px(r, 960, 200)[1]:.1e}")
    wide = [sum(v > 0.15 * max(col) for v in col) for col in ([px(r, x, y)[1] for y in range(100, 980, 8)] for x in (500, 1300))]
    check("beam widens away from the lamp", wide[1] > 2 * wide[0], str(wide))

    # sky optics at their real angles: brightest red ring around a sun in the centre
    def ring(op, ch, lo, hi, ly=0.0, mm=20):
        r = line(run(t, black, ui_optic=op, ui_optA=1, ui_int=1, ui_mm=mm, ui_ly=ly, ui_quality=3), 540, ch)
        best = max((v, i) for i, v in enumerate(r) if i > 960 and lo < math.degrees(math.atan((i + 0.5 - 960) / 960 * 18 / mm)) < hi)
        return math.degrees(math.atan((best[1] + 0.5 - 960) / 960 * 18 / mm))
    ice, bow_r, bow_b = ring(1, 0, 15, 30), ring(3, 0, 38, 41.9, mm=18), ring(3, 2, 38, 44, mm=18)
    check("ice halo at 22 degrees", 21.4 < ice < 22.4, f"red at {ice:.2f}")
    bow_r = ring(3, 0, 38, 46, mm=16)
    check("rainbow at 42 red, 40.6 blue", abs(bow_r - 42.3) < 0.4 and abs(bow_b - 40.6) < 0.4, f"red {bow_r:.2f}, blue {bow_b:.2f}")

    # shafts cut by the picture: a dark bar in front of a bright sky throws a shadow away from the light
    buf = (C.c_float * (W * HH * 4))()
    for y in range(HH):
        for x in range(W):
            v = 0.0 if (200 <= y < 560 and x >= 960) or y >= 560 else 1.0
            o = (y * W + x) * 4
            buf[o] = buf[o + 1] = buf[o + 2] = v
    sky = H.Buf(W * HH * 16).put(buf)
    r = run(t, sky, ui_shaft=1, ui_shLen=1, ui_int=1, ui_lx=0, ui_ly=0.9, ui_view=1, ui_quality=3)
    check("picture shafts: open sky throws light, the dark bar a shadow", px(r, 700, 700)[1] > 2 * px(r, 1219, 700)[1], f"{px(r, 700, 700)[1]:.3f} / {px(r, 1219, 700)[1]:.3f}")

    # depth from alpha: near stays clear
    d = build.render("Duman 19 Depth From Alpha")
    for i in range(3, W * HH * 4, 4):
        buf[i] = 1.0 if (i // 4) % W < W // 2 else 0.0
    half = H.Buf(W * HH * 16).put(buf)
    v = H.render(d, half, W, HH, **{**OFF, "ui_depth": 3, "ui_dens": 0.6, "ui_view": 3, "ui_far": 40})[0]
    check("depth map: near is clear, far is hazy", px(v, 400, 540)[0] < 0.1 and px(v, 1500, 540)[0] > 0.9, f"{px(v, 400, 540)[0]:.3f} / {px(v, 1500, 540)[0]:.3f}")
    # follow the brightest area
    spot = flat(0.02)
    row = (C.c_float * (200 * 4))(*([1.0] * 800))
    for y in range(150, 300):
        H._ck(H.cu.cuMemcpyHtoD_v2(C.c_uint64(spot.p.value + (y * W + 1300) * 16), row, C.c_size_t(C.sizeof(row))), "upload")
    r = run(t, spot, ui_auto=1, ui_type=1, ui_ldist=8, ui_int=1, ui_dens=0.3, ui_view=1)
    top = max((px(r, x, y)[1], x, y) for x in range(100, 1900, 40) for y in range(20, 1080, 40))
    check("light follows the brightest area", abs(top[1] - 1400) <= 60 and abs(top[2] - 225) <= 60, f"found at {top[1:]}")


def real():
    """Real Droplets against an independent integral of the same physics, and against the Monte Carlo of all scattering orders."""
    import json, numpy as np
    sys.path.insert(0, str(Path(__file__).parent / "air_lab"))
    from mie import droplets, hgd, norm, error, MU, TH
    K = json.loads((Path(__file__).parent / "air_lab" / "knots.json").read_text())
    par = lambda d: [float(np.interp(math.log(d), np.log(K["d"]), np.array(K["p"])[:, i])) for i in range(4)]
    def blunt(q, s):
        a = ((1 - q[0]) ** 2 + s * s) / q[0]
        return [1 + a / 2 - math.sqrt(a + a * a / 4)] + q[1:]
    for d in (0.4, 1.2, 10.0):
        b = droplets(d, n=21)
        e = error(hgd(MU, par(d)), norm(sum(b[k][1] for k in "rgb") / 3))
        check(f"phase function of {d} um droplets", e < 0.45, f"typical miss {100 * e:.0f}% (the original formula misses by 200-500%)")
    t = build.render("Duman 00 Morning Haze")
    white, black, px = flat(1.0), flat(0.0), lambda b, x, y: H.pixel(b, W, x, y)
    w = px(run(t, white, ui_air=1, ui_vis=50, ui_far=50, ui_dsz=5.0), 960, 540)
    check("contrast falls to 2% at the visibility", abs(w[1] - 0.02) < 5e-4, f"{100 * w[1]:.2f}%")
    c = [px(run(t, white, ui_air=1, ui_vis=80, ui_far=40, ui_dsz=d), 960, 540) for d in (0.3, 1.2, 20.0)]
    check("fine smoke reddens the scene behind, fog leaves it neutral", c[0][0] > 1.3 * c[0][2] and abs(c[2][0] / c[2][2] - 1) < 0.03, " ".join(f"r/b {v[0] / v[2]:.2f}" for v in c))
    far, L, power = 60.0, 8.0, 0.25 * 64 * 0.35 + 0.5
    z = np.concatenate([np.linspace(0, 16, 8001), np.linspace(16.01, far, 1000)])
    for d, vis in ((1.2, 120.0), (10.0, 40.0)):
        s = 3.912 / vis; q = blunt(par(d), 0.06); out = []
        for x in (1000, 1100, 1400, 1800):
            th = math.atan((x + 0.5 - 960) / 960 * 18 / 35); zz = z / math.cos(th) * 1.0
            u = np.array([math.sin(th), math.cos(th)]); l = np.array([0, L]) - zz[:, None] * u; r = np.sqrt((l * l).sum(1)); mu = l @ u / r
            f = lambda k: hgd(mu, (q[0] * k, q[1] * k, q[2] * k, q[3])) / (r * r + 0.01)
            one = power * np.trapezoid(s * np.exp(-s * (zz + r)) * f(1), zz); more = power * np.trapezoid(s * (0.187 * f(0.661) + 0.035 * f(0.437)), zz)
            a, b = (px(run(t, black, ui_air=1, ui_vis=vis, ui_dsz=d, ui_type=1, ui_ldist=L, ui_int=1, ui_ms=m, ui_far=far, ui_quality=3), x, 540)[1] for m in (0, 1))
            out.append((a / one, b / (one + more)))
        check(f"lamp in {d} um haze, visibility {vis:.0f} m: kernel against the integral", all(0.93 < v < 1.07 for p in out for v in p), " ".join(f"{p[0]:.3f}/{p[1]:.3f}" for p in out))
    # The same haze must not change the exposure when only the steps change
    a, b = (run(t, black, ui_air=1, ui_vis=80, ui_type=1, ui_ldist=8, ui_int=1, ui_lx=0.3, ui_ly=0.3, ui_quality=q) for q in (1, 3))
    cc = H.compare(a, b, W, HH)
    check("real droplets: standard matches final", cc["mean"] < 0.03 * sum(px(b, 960, 540)) / 3, f"mean difference {cc['mean']:.1e} of {sum(px(b, 960, 540)) / 3:.3f}")


def motion():
    """Smoke and openings must move smoothly: close frames alike, distant frames different, no flicker with nothing moving."""
    t = build.render("Duman 02 Forest Rays")
    img = day(960, 540)
    R = lambda fr, **ov: H.render(t, img, 960, 540, frame=fr, **{"ui_quality": 3, "ui_dust": 0, "ui_shaft": 0, **ov})[0]
    a, b, z = R(100), R(101), R(400)
    near, far = H.compare(a, b, 960, 540)["mean"], H.compare(a, z, 960, 540)["mean"]
    check("smoke and leaves drift", far > 3 * near and near > 0, f"next frame {near:.4f}, 12 s later {far:.4f}")
    still = dict(ui_wind=0, ui_turb=0, ui_gMove=0)
    s = H.compare(R(100, **still), R(101, **still), 960, 540)["mean"]
    check("nothing moves when wind, billowing and motion are 0", s < 2.5e-3, f"sampling noise {s:.5f}")
    d = dict(ui_dust=2.0, ui_dens=0, ui_view=1)
    p, q = R(100, **d), R(101, **d)
    check("dust drifts", 0 < H.compare(p, q, 960, 540)["mean"] < H.compare(p, R(400, **d), 960, 540)["mean"])


def noise():
    """Grain left in smooth haze, measured on a black picture."""
    black = flat(0.0)
    for n in ("00", "02", "05", "06", "11", "17", "18", "20", "21", "22", "24"):
        name = next(k for k in build.PRESETS if k.split()[1] == n)
        t = build.render(name)
        v = []
        for q in (1, 3):
            r = H.render(t, black, W, HH, frame=40, ui_quality=q, ui_dust=0)[0]
            v.append(bumps(line(r, 700, x0=600, x1=1500)))
        check(f"{name}: haze is smooth", v[1] < 0.02 and v[0] < 0.05, f"grain standard {v[0]:.4f}, final {v[1]:.4f}")


def stress():
    w, h = 480, 270
    img = day(w, h)
    t = build.render("Duman 19 Depth From Alpha")
    ui = H.ui_names(t)
    check("UI variables and labels unique", len({a[0] for a in ui}) == len(ui) == len({a[1] for a in ui}), f"{len(ui)} controls")
    hi = {v: float(r.split(",")[2]) for v, _, k, r in ui if "SLIDER" in k}
    lo = {v: float(r.split(",")[1]) for v, _, k, r in ui if "SLIDER" in k}
    hi["ui_mix"] = lo["ui_mix"] = 1.0
    bad, n = [], 0
    for i, base in enumerate((hi, lo, {**hi, "ui_lx": 0.0, "ui_ly": 0.0, "ui_mm": 10.0, "ui_g": -0.5}, {**lo, "ui_dens": 1.0, "ui_int": 10.0, "ui_lx": 0.0, "ui_ly": 0.0})):
        for k in range(12):
            ov = {**base, "ui_type": k % 3, "ui_gobo": k % 8, "ui_optic": k % 4, "ui_depth": k % 4, "ui_air": k // 2 % 2, "ui_space": (0, 2, 3, 7)[k // 3], "ui_auto": k % 2, "ui_quality": 0}
            r, _ = H.render(t, img, w, h, frame=100000 if k % 5 == 0 else k, **ov)
            n += 1
            c = H.compare(r, img, w, h)
            if c["bad"]:
                bad.append((i, k, c["bad"]))
    check(f"{n} extreme settings stay finite", not bad, str(bad[:4]))
    base = build.render("Duman 00 Morning Haze")
    for v, name in ((1, "light only"), (2, "depth"), (3, "haze")):
        check(f"view: {name}", H.compare(H.render(base, img, w, h, ui_view=v)[0], img, w, h)["mean"] > 0.01)
    check("mix 0 returns the source", H.compare(H.render(base, img, w, h, ui_mix=0)[0], img, w, h)["max"] < 1e-4)


def timing():
    img = day()
    for name in list(build.PRESETS)[::3]:
        t = build.render(name)
        ms = [H.render(t, img, W, HH, ui_quality=q)[1] for q in (0, 1, 3)]
        print(f"{name:28s} HD draft {ms[0]:5.0f}   standard {ms[1]:5.0f}   final {ms[2]:6.0f} ms", flush=True)


if __name__ == "__main__":
    part = sys.argv[1] if len(sys.argv) > 1 else "all"
    if part == "sheet":
        sheet(*sys.argv[2:])
    for k, f in dict(physics=physics, real=real, motion=motion, noise=noise, stress=stress, timing=timing).items():
        if part in ("all", k):
            f()
    print(f"\n{part}: " + ("ALL PASSED" if not fails else f"{len(fails)} FAILED: {fails}"))
    sys.exit(bool(fails))
