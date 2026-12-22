"""Tests of the SINMA transitions on the GPU.
  ends     first and last value of the progress give the untouched shots; the sharp side stays sharp
  neutral  grey stays grey, brightness is kept, alpha is kept
  motion   the strength rises and falls smoothly; the negative lasts the asked number of frames
  stress   extreme settings, odd frame sizes, broken input pixels, every gamma
  timing   milliseconds per frame"""
import ctypes as C
import struct
import sys

import build_sinma as S
import harness as H
from sinma_gpu import Transition

GEN = r"""
#define XY int x = blockIdx.x * blockDim.x + threadIdx.x, y = blockIdx.y * blockDim.y + threadIdx.y; if (x >= w || y >= h) return; size_t i = (size_t)y * w + x;
extern "C" __global__ void flat(float4* d, int w, int h, int v) { XY float g = v / 1000.f; d[i] = make_float4(g, g, g, 1.f); }
extern "C" __global__ void other(const float4* s, float4* d, int w, int h) { XY float4 c = s[(size_t)(h - 1 - y) * w + (w - 1 - x)]; d[i] = make_float4(c.y, c.x * .8f + .1f, c.z, 1.f); }
extern "C" __global__ void broken(const float4* s, float4* d, int w, int h) { XY float4 c = s[i]; int k = (x * 7 + y * 13) % 997;
  if (k == 0) c.x = 0.f / 0.f; if (k == 1) c.y = 1.f / 0.f; if (k == 2) c.z = -1.f / 0.f; if (k == 3) c = make_float4(500.f, 500.f, 500.f, 1.f); d[i] = c; }
extern "C" __global__ void leftmask(float4* d, int w, int h, int edge) { XY float v = x < edge ? 0.f : 1.f; d[i] = make_float4(v, v, v, 1.f); }
extern "C" __global__ void sum(const float4* s, double* o, int w, int h) { XY float4 c = s[i]; if (isfinite(c.x + c.y + c.z + c.w)) { atomicAdd(o, (double)c.x); atomicAdd(o + 1, (double)c.y); atomicAdd(o + 2, (double)c.z); atomicAdd(o + 3, (double)c.w); } }
"""
gen, _ = H.compile_module(GEN)
fails = []


def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, info, flush=True)
    if not ok:
        fails.append(name)


def flat(v, w, h):
    b = H.Buf(w * h * 16)
    H.launch(gen, b"flat", [b, w, h, int(v * 1000)], w, h)
    return b


def via(name, src, w, h):
    b = H.Buf(w * h * 16)
    H.launch(gen, name, [src, b, w, h], w, h)
    return b


def mean(b, w, h):
    s = H.Buf(32).put((C.c_double * 4)())
    H.launch(gen, b"sum", [b, s, w, h], w, h)
    return [v / (w * h) for v in s.get(C.c_double * 4)]


def shots(w, h):
    a = H.make(b"scene", w, h)
    return a, via(b"other", a, w, h)


def ends():
    for w, h in ((1280, 720), (720, 1280), (960, 720)):
        a, b = shots(w, h)
        worst = 0.0
        for n in S.PRESETS:
            T = Transition(S.render(n))
            worst = max(worst, H.compare(T(a, b, w, h, 0.0), a, w, h)["max"], H.compare(T(a, b, w, h, 1.0), b, w, h)["max"])
        check(f"progress 0 and 1 return the shots bit for bit, {w}x{h}", worst == 0.0, f"max difference {worst}")
    w, h = 720, 1280
    a, b = shots(w, h)
    for p, src, side in ((.4, a, "before"), (.6, b, "after")):
        T = Transition(S.render("Sinma 11 Clean Pull"), ui_dir=0.0, ui_ax=.5, ui_bx=.5)
        o = T(a, b, w, h, p)
        m = H.Buf(w * h * 16)
        if side == "before":                                # sharp left of the point, a softness margin away from it
            H.launch(gen, b"leftmask", [m, w, h, int(.5 * w - .06 * w)], w, h)
            r = H.compare(o, src, w, h, m)
        else:                                               # after the cut the right side is the sharp one: look through a mirror
            flip = lambda s: via(b"other", s, w, h)
            H.launch(gen, b"leftmask", [m, w, h, int(.5 * w - .06 * w)], w, h)
            r = H.compare(flip(o), flip(src), w, h, m)
        check(f"sharp side is untouched {side} the cut", r["changed"] == 0 and r["outside"] > .3 * w * h, f"{r['changed']} of {r['outside']} pixels changed")


def neutral():
    w, h = 720, 1280
    g = flat(.5, w, h)
    for n in S.PRESETS:
        T = Transition(S.render(n), ui_neg=0, ui_gLit=0.0)
        d = max(H.compare(T(g, g, w, h, p), g, w, h)["max"] for p in (.1, .3, .49, .51, .8))
        check(f"grey stays grey: {n}", d < 2e-4, f"{d:.1e}")
    a, b = shots(w, h)
    ma, mb = (sum(mean(x, w, h)[:3]) / 3 for x in (H.render(LIN, x, w, h)[0] for x in (a, b)))
    for n in ("Sinma 00 Signature", "Sinma 08 Color Cut", "Sinma 04 Light Tails"):
        T = Transition(S.render(n), ui_neg=0, ui_space=2)
        la, lb = H.render(LIN, a, w, h)[0], H.render(LIN, b, w, h)[0]
        for p in (.3, .7):
            m = sum(mean(T(la, lb, w, h, p), w, h)[:3]) / 3
            lo, hi = min(ma, mb), max(ma, mb)
            lim = 1.6 if "Light" in n else 1.25             # Light Tails brightens on purpose
            check(f"brightness is kept: {n} at {p}", lo / lim < m < hi * lim, f"{m:.4f} between {lo:.4f} and {hi:.4f}")
    o = Transition(S.render("Sinma 00 Signature"))(a, b, w, h, .45)
    check("opaque stays opaque", abs(mean(o, w, h)[3] - 1) < 1e-5)
    clear = H.Buf(w * h * 16).put(bytes(w * h * 16))
    al = [mean(Transition(S.render("Sinma 10 Title Entry"))(clear, b, w, h, p), w, h)[3] for p in (.3, .6)]
    check("a transparent shot stays transparent before the cut", al[0] == 0 and abs(al[1] - 1) < 1e-4, f"{al}")


LIN = """DEFINE_UI_PARAMS(ui_x, X, DCTLUI_SLIDER_FLOAT, 0.0, 0.0, 1.0, 0.1)
__DEVICE__ float g_fromLin1(float x, int s) { return x; }
__DEVICE__ float g_toLin1(float x, int s) { return x; }
__DEVICE__ float3 transform(int p_Width, int p_Height, int p_X, int p_Y, __TEXTURE__ p_TexR, __TEXTURE__ p_TexG, __TEXTURE__ p_TexB)
{ return make_float3(_powf(_tex2D(p_TexR, p_X, p_Y), 2.4f), _powf(_tex2D(p_TexG, p_X, p_Y), 2.4f), _powf(_tex2D(p_TexB, p_X, p_Y), 2.4f)); }
"""


def motion():
    w, h = 720, 1280
    a, b = shots(w, h)
    for n in S.PRESETS:
        T = Transition(S.render(n), ui_neg=0)
        L = 48
        fr = [T(a, b, w, h, i / L) for i in range(L + 1)]
        d = [H.compare(fr[i], fr[i + 1], w, h)["mean"] for i in range(L)]
        cut = L // 2 - 1
        around = [x for i, x in enumerate(d) if i != cut]
        full = H.compare(a, b, w, h)["mean"]
        check(f"no jump except on the cut: {n}", max(around) < .35 * full, f"largest step {max(around) / full:.2f} of a hard cut")
    g = flat(.2, w, h)
    for conv, f in (("i/N", lambda i, N: i / N), ("(i+.5)/N", lambda i, N: (i + .5) / N), ("(i+1)/(N+1)", lambda i, N: (i + 1) / (N + 1)), ("i/(N-1)", lambda i, N: i / (N - 1))):
        bad = []
        for N in (4, 6, 8, 10, 12, 20):
            for neg in (2, 4):
                for posn in (0, 1, 2):
                    T = _neg(N, neg, posn)
                    k = [i for i in range(N) if mean(T(g, g, 16, 16, f(i, N)), 16, 16)[0] > .5]
                    first = N // 2 - (neg // 2 if posn == 0 else (neg if posn == 1 else 0))
                    want = [i for i in range(first, first + neg) if 0 <= i < N and 0 < f(i, N) < 1]     # a short transition has no room for more
                    if k != want:
                        bad.append((N, neg, posn, k, want))
        ok = not bad if conv in ("(i+.5)/N", "i/N") else not [x for x in bad if abs(len(x[3]) - len(x[4])) > 1]
        check(f"negative lasts the asked frames when progress runs {conv}", ok, f"{len(bad)} off by one" if ok and bad else str(bad[:4]) if bad else "")


_cache = {}


def _neg(N, neg, posn):
    k = (N, neg, posn)
    if k not in _cache:
        _cache[k] = Transition(S.render("Sinma 11 Clean Pull"), ui_len=N, ui_neg=neg, ui_negP=posn, ui_str=0.0)
    return _cache[k]


def stress():
    base = S.render("Sinma 00 Signature")
    ui = {v: r for v, _, k, r in H.ui_names(base) if k.startswith("DCTLUI_SLIDER")}
    lo = {v: float(r.split(",")[1]) for v, r in ui.items()}
    hi = {v: float(r.split(",")[2]) for v, r in ui.items()}
    for m, name in enumerate(("Pull", "Edge", "Spectrum")):
        bad = []
        for tag, vals in (("lowest", lo), ("highest", hi)):
            for curve in (0, 1, 2):
                T = Transition(base, ui_mode=m, ui_curve=curve, ui_ret=curve % 2, **{k: (int(v) if "SLIDER_INT" in dict((a, c) for a, _, c, _ in H.ui_names(base))[k] else v) for k, v in vals.items()})
                for w, h in ((640, 360), (361, 643), (37, 19)):
                    a, b = shots(w, h)
                    A, B = via(b"broken", a, w, h), b
                    for p in (.001, .499, .5, .999):
                        r = H.compare(T(a, b, w, h, p), a, w, h)
                        if r["bad"]:
                            bad.append((tag, curve, w, h, p, r["bad"]))
        check(f"extreme settings give no broken pixels: {name}", not bad, str(bad[:3]))
        w, h = 640, 360
        a, b = shots(w, h)
        A = via(b"broken", a, w, h)
        nb = H.compare(A, a, w, h)["bad"]
        r = max(H.compare(Transition(base, ui_mode=m, ui_neg=0)(A, b, w, h, p), a, w, h)["bad"] for p in (.2, .45))
        check(f"broken source pixels do not spread: {name}", r <= nb, f"{r} of {nb} in the source")
        spaces = [H.compare(Transition(base, ui_mode=m, ui_space=s)(a, b, w, h, .45), a, w, h)["bad"] for s in range(10)]
        check(f"all ten gammas: {name}", not any(spaces), str(spaces) if any(spaces) else "")


def timing():
    for w, h, lim in ((1920, 1080, 100), (2160, 3840, 400)):
        a, b = shots(w, h)
        for n in ("Sinma 00 Signature", "Sinma 05 Glass Passes", "Sinma 08 Color Cut"):
            ms = []
            for q in range(4):
                T = Transition(S.render(n), ui_quality=q, ui_neg=0)
                T(a, b, w, h, .48)
                T(a, b, w, h, .48)
                ms.append(T.ms)
            check(f"{w}x{h} {n}", ms[1] < lim, "Draft %.0f, Standard %.0f, High %.0f, Final %.0f ms" % tuple(ms))


if __name__ == "__main__":
    for m in sys.argv[1:]:
        {"ends": ends, "neutral": neutral, "motion": motion, "stress": stress, "timing": timing}[m]()
    print(f"\n{' '.join(sys.argv[1:])}: " + ("ALL PASSED" if not fails else f"{len(fails)} FAILED: {fails}"))
    sys.exit(bool(fails))
