"""Real anamorphic lenses, traced ray by ray.

Surface data come from two published patents:
  A  US 2014/0300973 A1, table 1: 42.47 / 21.47 mm, f/2.4, cylinders in the middle, three focus positions
  B  US 6310731 B1, example 1:   60.6 / 31.5 mm, f/2, cylinders in front (a projection lens, classic layout)
x is the squeezed direction, z points from the scene to the sensor, millimetres.
"""
import numpy as np

INF = 0.0                                                   # curvature 0 = flat
GLASS = {"S-LAL8": (1.71300, 53.87), "S-LAL59": (1.73400, 51.47), "S-BSL7": (1.51633, 64.14), "S-FPL51": (1.49700, 81.54),
         "SF57": (1.84666, 23.83), "S-LAL12": (1.67790, 55.34), "S-LAH58": (1.88300, 40.76), "ZF7": (1.80518, 25.50),
         "S-BSM71": (1.64850, 53.02), "ZLAF55A": (1.83481, 42.70)}


def index(g, lam):
    """Two-term dispersion fixed by the d, F and C lines. lam in micrometres."""
    if g is None:
        return 1.0
    nd, vd = GLASS[g] if isinstance(g, str) else g
    b = (nd - 1) / vd / (1 / 0.48613 ** 2 - 1 / 0.65627 ** 2)
    return nd + b * (1 / lam ** 2 - 1 / 0.58756 ** 2)


class Lens:
    """surf: list of (kind, radius, thickness after, glass after, half diameter); kind s, x, y, p or stop."""

    def __init__(self, surf, half, squeeze, name):
        self.kind = [s[0] for s in surf]
        self.c = np.array([0.0 if s[1] in (0, None) else 1.0 / s[1] for s in surf])
        self.t = np.array([float(s[2]) for s in surf])
        self.g = [s[3] for s in surf]
        self.a = np.array([s[4] if s[4] else 1e3 for s in surf], float)
        self.z = np.concatenate([[0.0], np.cumsum(self.t)])  # the last one is the sensor
        self.stop = self.kind.index("stop")
        self.half, self.S, self.name = half, squeeze, name
        self.n = len(surf)

    def mask(self, i):
        return np.array({"s": (1, 1, 1), "x": (1, 0, 1), "y": (0, 1, 1)}.get(self.kind[i], (1, 1, 1)), float)

    def matrix(self, ax, i0=0, i1=None, lam=0.58756):
        """Paraxial matrix from just before surface i0 to just after surface i1 - 1 (thickness after the last not included)."""
        i1 = self.n if i1 is None else i1
        M = np.eye(2)
        for i in range(i0, i1):
            c = self.c[i] if self.kind[i] in ("s", ax) else 0.0
            n1, n2 = index(self.g[i - 1] if i else None, lam), index(self.g[i], lam)
            M = np.array([[1, 0], [-(n2 - n1) * c / n2, n1 / n2]]) @ M
            if i < i1 - 1:
                M = np.array([[1, self.t[i]], [0, 1]]) @ M
        return M

    def efl(self, ax, lam=0.58756):
        return -1 / self.matrix(ax, lam=lam)[1, 0]

    def bfl(self, ax, obj=None, lam=0.58756):
        """Distance from the last surface to the focus for an object obj millimetres in front of surface 1."""
        M = self.matrix(ax, lam=lam)
        v = M @ (np.array([1.0, 0.0]) if obj is None else np.array([obj, 1.0]))
        return -v[0] / v[1]


def hit(L, i, o, d, zs=None):
    z = L.z[i] if zs is None else zs
    c = 0.0 if i >= L.n else L.c[i]
    m = np.ones(3) if i >= L.n else L.mask(i)
    p = o - np.array([0, 0, z])
    b = d[:, 2] - c * (p * d) @ m
    k = c * (p * p) @ m - 2 * p[:, 2]
    a = c * (d * d) @ m
    q = b * b - a * k
    ok = q > 0
    t = k / (b + np.where(b < 0, -1.0, 1.0) * np.sqrt(np.maximum(q, 0)))
    p = p + t[:, None] * d
    N = -c * p * m
    N[:, 2] += 1.0
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    return p + np.array([0, 0, z]), N, ok


def fresnel(n1, n2, ci, ct, lam, coat):
    """Reflectance of a surface. coat: None = bare glass, a number = one quarter-wave MgF2 layer centred there (micrometres)."""
    def amp(na, nb, ca, cb):
        return (na * ca - nb * cb) / (na * ca + nb * cb), (nb * ca - na * cb) / (nb * ca + na * cb)
    if coat is None:
        s, p = amp(n1, n2, ci, ct)
        return 0.5 * (s * s + p * p)
    nf = 1.38
    si = n1 * np.sqrt(np.maximum(0, 1 - ci * ci)) / nf
    cf = np.sqrt(np.maximum(1e-9, 1 - si * si))
    ph = np.pi * coat / lam * cf                             # round trip in a layer coat / 4 / nf thick
    e = np.exp(-1j * ph)
    r = 0
    for a, b in zip(amp(n1, nf, ci, cf), amp(nf, n2, cf, ct)):
        q = (a + b * e) / (1 + a * b * e)
        r = r + 0.5 * np.abs(q) ** 2
    return r


def run(L, o, d, path, lam=0.58756, coat=None, power=False, clip=True):
    """Follow rays through path, a list of (surface, 'T' or 'R'). Ends on the sensor. Returns points, directions, alive, weight."""
    o, d = o.copy(), d.copy()
    ok = np.ones(len(o), bool)
    w = np.ones(len(o))
    for i, what in path:
        o, N, h = hit(L, i, o, d)
        ok &= h
        if i < L.n:
            if clip:
                ok &= (o[:, 0] ** 2 + o[:, 1] ** 2) < L.a[i] ** 2
            before, after = index(L.g[i - 1] if i else None, lam), index(L.g[i], lam)
        else:
            before, after = 1.0, 1.5
        fwd = d[:, 2] > 0
        n1, n2 = np.where(fwd, before, after), np.where(fwd, after, before)
        N = np.where((np.sum(d * N, 1) > 0)[:, None], -N, N)
        ci = np.clip(-np.sum(d * N, 1), 0, 1)
        r = n1 / n2
        k = 1 - r * r * (1 - ci * ci)
        tir = k <= 0
        ct = np.sqrt(np.maximum(k, 0))
        if power and i < L.n:
            cem = i > 0 and L.g[i - 1] is not None and L.g[i] is not None
            R = fresnel(n1, n2, ci, ct, lam, None if cem else coat)
            w = w * (np.where(tir, 1.0, R) if what == "R" else 1 - R)
        if what == "R":
            d = d + 2 * ci[:, None] * N
        else:
            ok &= ~tir
            d = r[:, None] * d + (r * ci - ct)[:, None] * N
        d /= np.linalg.norm(d, axis=1, keepdims=True)
    return o, d, ok, w


def straight(L, a=0, b=None):
    return [(i, "T") for i in range(a, L.n if b is None else b)] + ([(L.n, "T")] if b is None else [])


def land(L, o, d):
    return o + ((L.z[-1] - o[:, 2]) / d[:, 2])[:, None] * d


def image(L, o, d, lam=0.58756, clip=True):
    o, d, ok, _ = run(L, o, d, [(i, "T") for i in range(L.n)], lam, clip=clip)
    return land(L, o, d), ok


def chief(L, X, Y, lam=0.58756):
    """Sensor position and scene direction of rays through the middle of the stop. X, Y = slopes at the stop."""
    d = np.stack([X, Y, np.ones_like(X)], 1)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    o = np.tile([0.0, 0.0, L.z[L.stop]], (len(X), 1))
    p, q, ok, _ = run(L, o, d, [(i, "T") for i in range(L.stop + 1, L.n)], lam, clip=False)
    p = land(L, p, q)
    e, f, ok2, _ = run(L, o, -d, [(i, "T") for i in range(L.stop - 1, -1, -1)], lam, clip=False)
    return p[:, :2], e, -f, ok & ok2


def lens_a(focus=0):
    """focus 0 = far, 1 = 1.59 m, 2 = 0.74 m from the front glass."""
    g = (36.814, 26.599, 16.553)[focus], (6.883, 17.097, 27.144)[focus]
    s = [("s", 126.302, 5.2, "S-LAL8", 44.81), ("s", 97.245, g[0], None, 41.68), ("s", 353.064, 3.8, "S-LAL59", 33.93), ("s", 92.759, g[1], None, 31.40),
         ("p", 0, 3.5, "S-BSL7", 25.26), ("x", 42.117, 14.839, None, 24.37), ("x", -32.150, 3.45, "S-FPL51", 22.90), ("p", 0, 5.746, None, 22.76),
         ("y", -173.155, 27.94, "SF57", 22.59), ("y", -162.219, 0.63, None, 23.30), ("p", 0, 12.51, "S-LAL12", 23.21), ("x", -61.868, 0.653, None, 22.89),
         ("y", 50.915, 9.576, "S-LAH58", 22.28), ("y", 46.847, 1.26, None, 20.82), ("s", 53.607, 7.688, "SF57", 20.27), ("s", 31.937, 2.459, None, 17.95),
         ("s", 33.809, 10.712, "S-LAL8", 18.17), ("s", -417.944, 0.25, None, 17.14), ("s", 34.017, 13.716, "ZF7", 15.42), ("s", 26.110, 13.684, None, 10.05),
         ("stop", 0, 8.868, None, 7.51), ("s", -18.475, 2.64, "ZF7", 6.73), ("s", 82.967, 8.997, "S-BSM71", 8.20), ("s", -31.527, 0.14, None, 10.85),
         ("s", -121.596, 3.432, "ZLAF55A", 11.49), ("s", -38.403, 0.1, None, 12.03), ("s", 84.972, 3.447, "ZLAF55A", 12.67), ("s", -179.044, 36.067, None, 13.20)]
    return Lens(s, (10.65, 8.91), 2.0, "A")


OBJ_A = (None, 1588.0, 740.0)


def lens_b(gap=71.3, back=43.3, stop=None):
    v = [("x", -101.3, 4.0, (1.591, 61.0)), ("x", 50.0, 7.7, (1.762, 27.2)), ("x", 87.3, gap, None), ("x", 0, 4.4, (1.711, 30.3)),
         ("x", 122.4, 9.5, (1.716, 53.8)), ("x", -122.4, 2.0, None), ("s", 38.4, 6.0, (1.681, 54.9)), ("s", -783.3, 0.1, None), ("s", 35.9, 3.8, (1.758, 52.3)),
         ("s", 55.5, 2.2, None), ("s", -575.3, 9.2, (1.624, 36.4)), ("s", 18.8, 3.0, None), ("stop", 0, 3.1, None), ("s", -18.5, 1.5, (1.704, 30.1)),
         ("s", 70.7, 1.7, None), ("s", 99.6, 4.4, (1.792, 47.5)), ("s", -26.0, 0.3, None), ("s", 115.2, 3.9, (1.732, 54.7)), ("s", -53.2, back, None)]
    L = Lens([s + (None,) for s in v], (10.65, 9.05), 1.923, "B")
    M = L.matrix("y", 0, L.stop)                             # stop size for f/2, then glass just large enough for 75% of the field
    h = L.efl("y") / 4 * (M[0, 0])
    k = L.stop - 1
    h = L.efl("y") / 4 * (M[0, 0] + M[1, 0] * L.t[k])
    L.a[L.stop] = abs(h)
    for i in range(L.n):
        r = 0
        for ax, f in (("x", 0.75 * L.half[0] / L.efl("x")), ("y", 0.75 * L.half[1] / L.efl("y"))):
            m = lambda j: np.array([[1, L.t[j - 1]], [0, 1]]) @ L.matrix(ax, 0, j) if j else np.eye(2)
            Ms = m(L.stop)
            y0 = -Ms[0, 1] * f / Ms[0, 0]                    # chief ray start height
            Mi = m(i)
            r = max(r, abs(Mi @ np.array([y0, f]))[0] + 0.6 * abs(Mi[0, 0] / Ms[0, 0] * L.a[L.stop]), abs(Mi[0, 0] / Ms[0, 0] * L.a[L.stop]))
        if i != L.stop:
            L.a[i] = r * 1.03
    return L


if __name__ == "__main__":
    print("A focal length y, x, squeeze (patent 42.47 21.47 1.978 | 41.13 20.59 1.998 | 39.94 19.81 2.016)")
    for f in range(3):
        L = lens_a(f)
        print("  F%d  %.2f  %.2f  %.3f   focus error y %.3f x %.3f mm" % (f + 1, L.efl("y"), L.efl("x"), L.efl("y") / L.efl("x"), L.bfl("y", OBJ_A[f]) - 36.067, L.bfl("x", OBJ_A[f]) - 36.067))
    B = lens_b()
    print("B (patent 60.6 31.5 1.923, back 43.3): %.2f %.2f %.3f  back y %.2f x %.2f" % (B.efl("y"), B.efl("x"), B.efl("y") / B.efl("x"), B.bfl("y"), B.bfl("x")))
    print("B half diameters", np.round(B.a, 1))