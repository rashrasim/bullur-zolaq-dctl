"""Out-of-focus lights as the real lenses draw them, in the desqueezed picture. bokeh.py <out folder> <A|B>"""
import sys
import numpy as np
from optics import *
from measure import chief_at, rays_from

np.seterr(all="ignore")
FIELDS = [(0, 0), (.5, 0), (1, 0), (0, 1), (.7, .7), (1, 1)]


def refocused_b(dist):
    gap, back = 71.3, 43.3
    for _ in range(25):
        f = lambda g, b: (lambda L: np.array([L.bfl("x", dist) - b, L.bfl("y", dist) - b]))(lens_b(g, b))
        e = f(gap, back); h = 1e-3
        s = np.linalg.solve(np.stack([(f(gap + h, back) - e) / h, (f(gap, back + h) - e) / h], 1), e)
        gap -= s[0]; back -= s[1]
    return lens_b(gap, back)


def disc(L, u, v, dist, n, px, lams=(.61, .546, .465)):
    """Picture of one light: density of rays per colour on a px x px tile, tile width in half heights returned."""
    S, h = L.efl("y") / L.efl("x"), L.half[1]
    _, e, f = chief_at(L, np.array([float(u)]), np.array([float(v)]))
    pts = []
    for lam in lams:
        o, p, ok, area = rays_from(L, f[0], e[0], dist, n)
        if lam != .546:                                      # same rays, other colour
            P = e[0] + f[0] * ((-dist - e[0][2]) / f[0][2]) if dist else None
            dd = np.tile(f[0], (len(o), 1)) if dist is None else (o - P) / np.linalg.norm(o - P, axis=1, keepdims=True)
            p, ok = image(L, o - dd * 30, dd, lam)
        pts.append(np.stack([p[ok, 0] * S / h, p[ok, 1] / h], 1))
    c = pts[1].mean(0)
    r = 1.15 * max(np.abs(pts[1] - c).max(0))
    img = np.stack([np.histogram2d(-(q[:, 1] - c[1]), q[:, 0] - c[0], bins=px, range=[[-r, r]] * 2)[0] for q in pts], 2)
    q = pts[1] - c
    return img / len(pts[1]) * px * px, r, np.ptp(q[:, 0]), np.ptp(q[:, 1]), len(pts[1])


if __name__ == "__main__":
    out, which = sys.argv[1:3]
    if which == "A":
        L = lens_a(1); cases = [("background, light 12 m, focus 1.6 m", 12000.), ("foreground, light 0.8 m, focus 1.6 m", 800.)]
    else:
        L = refocused_b(2000.); cases = [("background, light 12 m, focus 2 m", 12000.), ("foreground, light 1 m, focus 2 m", 1000.)]
    res = {}
    for k, (nm, dist) in enumerate(cases):
        print(which, nm)
        for (u, v) in FIELDS:
            img, r, w, hh, n = disc(L, u, v, dist, 321, 72)
            g = img[:, :, 1]; yy, xx = np.mgrid[0:72, 0:72]
            X, Y = (xx - 35.5) / 36 * r, (yy - 35.5) / 36 * r
            e = np.hypot(X / (w / 2), Y / (hh / 2))
            mid = g[e < .45]; mid = mid.mean() if mid.size else 0
            rim = g[(e > .75) & (e < .97)]; rim = rim[rim > 0].mean()
            print(f"  ({u},{v}) width {w:.4f} height {hh:.4f}  height/width {hh / w:.3f}  rim/middle {rim / mid:.2f}  rays {n}")
            res[f"{k}_{u}_{v}"] = img; res[f"{k}_{u}_{v}_r"] = r
    np.savez(f"{out}\\bokeh_{which}.npz", **res)