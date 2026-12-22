"""What the real lenses do: distortion, squeeze over the field and over distance, breathing, bokeh, sharpness, light fall-off."""
import sys
import numpy as np
from optics import *

np.seterr(all="ignore")
np.set_printoptions(precision=4, suppress=True, linewidth=160)
A, B = lens_a(0), lens_b()


def chief_at(L, u, v, lam=0.58756):
    """Scene slope that lands on the sensor at (u, v) of the half frame: Newton on the stop slopes."""
    tx, ty = u * L.half[0], v * L.half[1]
    X, Y = np.zeros_like(tx), np.zeros_like(ty)
    for _ in range(12):
        p, e, f, ok = chief(L, X, Y, lam)
        h = 1e-4
        px = chief(L, X + h, Y, lam)[0]; py = chief(L, X, Y + h, lam)[0]
        X = X - (p[:, 0] - tx) / ((px[:, 0] - p[:, 0]) / h)
        Y = Y - (p[:, 1] - ty) / ((py[:, 1] - p[:, 1]) / h)
    p, e, f, ok = chief(L, X, Y, lam)
    return p, e, f


def geometry(L):
    u, v = [a.ravel() for a in np.meshgrid(np.linspace(-1, 1, 21), np.linspace(-1, 1, 21))]
    p, e, f = chief_at(L, u, v)
    fx, fy = L.efl("x"), L.efl("y")
    sx, sy = f[:, 0] / f[:, 2], f[:, 1] / f[:, 2]
    # picture position (desqueezed, half height = 1) and where a perfect lens of the same centre scale would put it
    h = L.half[1]; S = L.efl("y") / L.efl("x")
    x, y = p[:, 0] * S / h, p[:, 1] / h                      # what we see
    X, Y = sx * fx * S / h, sy * fy / h                      # straight picture
    asp = L.half[0] * S / h
    print(f"\n== {L.name}: geometry, picture {asp:.2f}:1")
    for a, b in ((1, 0), (0, 1), (1, 1), (.5, 0), (0, .5), (.7, .7)):
        i = np.argmin((u - a) ** 2 + (v - b) ** 2)
        print(f"  field ({a},{b}): scene/picture  x {X[i] / x[i] if a else 0:.4f}  y {Y[i] / y[i] if b else 0:.4f}")
    r2x, r2y = x * x, y * y
    q = asp * asp + 1
    keep = (np.abs(u) > .05)
    for nm, tgt, w in (("x", X / np.where(np.abs(x) < 1e-6, 1, x) - 1, np.abs(u) > .05), ("y", Y / np.where(np.abs(y) < 1e-6, 1, y) - 1, np.abs(v) > .05)):
        for tag, M in (("k r^2 (ZOLAQ now)", [(r2x + r2y) / q]), ("a x^2 + b y^2", [r2x / q, r2y / q]),
                       ("a x^2 + b y^2 + quartic", [r2x / q, r2y / q, r2x * r2x / q / q, r2x * r2y / q / q, r2y * r2y / q / q])):
            M = np.stack([m[w] for m in M], 1)
            k, *_ = np.linalg.lstsq(M, tgt[w], rcond=None)
            print(f"    {nm}: {tag:26s} coef {k}  error rms {np.std(M @ k - tgt[w]) * 100:.3f}%  max {np.abs(M @ k - tgt[w]).max() * 100:.3f}%")
    # local squeeze: how wide a small face looks against its height, relative to the centre
    e = 1e-3
    for a in (0, .25, .5, .75, 1):
        o = np.array([a, a + e if a < 1 else a - e, a]); vv = np.array([0, 0, e])
        _, _, g = chief_at(L, o, vv)
        s = g[:, :2] / g[:, 2:]
        dx = (o[1] - o[0]) * L.half[0] * S / abs(s[1, 0] - s[0, 0]) / fx / S
        dy = e * h / (s[2, 1] - s[0, 1]) / fy
        print(f"    face at x={a}: width {abs(dx):.4f} height {dy:.4f}  width/height {abs(dx) / dy:.4f}")
    # lateral colour in x and y at the edges, parts of the half height
    for a, b in ((1, 0), (0, 1), (1, 1)):
        pos = []
        for lam in (.4358, .4861, .5461, .6563):
            _, e0, f0 = chief_at(L, np.array([a * 1.]), np.array([b * 1.]))
            # same scene direction, other colour: shift found by Newton on the sensor point
            uu, vv = np.array([a * 1.]), np.array([b * 1.])
            for _ in range(6):
                _, _, g = chief_at(L, uu, vv, lam)
                _, _, gx = chief_at(L, uu + 1e-3, vv, lam); _, _, gy = chief_at(L, uu, vv + 1e-3, lam)
                S0 = f0[0, :2] / f0[0, 2]; s = g[0, :2] / g[0, 2]
                uu = uu + (S0[0] - s[0]) / ((gx[0, 0] / gx[0, 2] - s[0]) / 1e-3); vv = vv + (S0[1] - s[1]) / ((gy[0, 1] / gy[0, 2] - s[1]) / 1e-3)
            pos.append((uu[0] * L.half[0] * S / h, vv[0]))
        pos = np.array(pos) - np.array(pos[2])
        print(f"    lateral colour at ({a},{b}) for 436 486 546 656 nm, x {pos[:, 0] * 1080} y {pos[:, 1] * 1080} px of a 2160 high frame")


def breathing():
    print("\n== A: angle of view over focus (scene slope at the frame edge, relative to far focus)")
    base = None
    for k in range(3):
        L = lens_a(k)
        _, _, f = chief_at(L, np.array([1., 0]), np.array([0., 1]))
        s = np.array([f[0, 0] / f[0, 2], f[1, 1] / f[1, 2]])
        base = s if base is None else base
        print(f"  focus {('far', '1.59 m', '0.74 m')[k]}: width x{s[0] / base[0]:.4f}  height x{s[1] / base[1]:.4f}  squeeze {L.efl('y') / L.efl('x'):.3f}")


def close_focus_b():
    print("\n== B: focus by moving the cylinders and the main lens until both directions are sharp")
    for dist in (None, 10000., 5000., 3000., 2000., 1500., 1200., 1000.):
        gap, back = 71.3, 43.3
        def err(g, b):
            L = lens_b(g, b)
            return np.array([L.bfl("x", dist) - b, L.bfl("y", dist) - b])
        for _ in range(30):
            e = err(gap, back); h = 1e-3
            J = np.stack([(err(gap + h, back) - e) / h, (err(gap, back + h) - e) / h], 1)
            s = np.linalg.solve(J, e); gap -= s[0]; back -= s[1]
        L = lens_b(gap, back)
        # magnification of a small object at that distance
        def mag(ax):
            M = L.matrix(ax); M = np.array([[1, back], [0, 1]]) @ M
            return M[0, 0] if dist else L.efl(ax)
        s = mag("y") / mag("x")
        S0 = s if dist is None else S0
        fixed = lens_b()                                     # nothing moves: how blurred would each direction be
        print(f"  {'far' if dist is None else str(dist / 1000) + ' m':>7}: gap {gap:.2f}  back {back:.2f}  real squeeze {s:.3f}  -> faces {S0 / s * 1.0:.4f} x wider after a fixed desqueeze")


def rays_from(L, target_dir, chief_o, dist, n):
    """Rays of one scene point: dist = None for infinity. A square of n x n over the area of the front glass that gets through."""
    a = L.a[0]
    lim = [-a, a, -a, a]
    for k in (81, n):
        gx, gy = np.meshgrid(np.linspace(lim[0], lim[1], k), np.linspace(lim[2], lim[3], k))
        o = np.stack([gx.ravel(), gy.ravel(), np.zeros(k * k)], 1)
        if dist is None:
            d = np.tile(target_dir, (k * k, 1))
        else:
            P = chief_o + target_dir * ((-dist - chief_o[2]) / target_dir[2])
            d = o - P
            d /= np.linalg.norm(d, axis=1, keepdims=True)
        o2 = o - d * 30.0
        p, ok = image(L, o2, d)
        if k == n:
            return o, p, ok, (lim[1] - lim[0]) * (lim[3] - lim[2]) / (k * k)
        s = (lim[1] - lim[0]) / 80
        lim = [o[ok, 0].min() - s, o[ok, 0].max() + s, o[ok, 1].min() - s, o[ok, 1].max() + s]


def sharp(L):
    print(f"\n== {L.name}: point of light at far focus, blur in the desqueezed picture (rms, 1/1000 of the half height) and light that arrives")
    S = L.efl("y") / L.efl("x")
    h = L.half[1]
    f0 = None
    fields = [(0, 0), (.35, 0), (.7, 0), (1, 0), (0, .5), (0, 1), (.7, .7), (1, 1)]
    best = None
    for (u, v) in fields:
        _, e, f = chief_at(L, np.array([float(u)]), np.array([float(v)]))
        o, p, ok, area = rays_from(L, f[0], e[0], None, 201)
        flux = ok.sum() * area * f[0, 2]
        f0 = flux if f0 is None else f0
        q = p[ok, :2] - p[ok, :2].mean(0)
        print(f"  ({u},{v}): x {np.std(q[:, 0]) * S / h * 1000:.2f}  y {np.std(q[:, 1]) / h * 1000:.2f}   light {flux / f0:.3f}")


def through_focus(L):
    print(f"\n== {L.name}: sensor moved, blur width (x, desqueezed) and height (y) in 1/1000 of the half height, full size")
    S = L.efl("y") / L.efl("x"); h = L.half[1]
    for (u, v) in ((0, 0), (1, 0), (.7, .7)):
        _, e, f = chief_at(L, np.array([float(u)]), np.array([float(v)]))
        a = L.a[0]
        n = 161
        s0 = L.z[-1]
        row = []
        for dz in np.array([-.6, -.3, -.15, -.05, 0, .05, .15, .3, .6]):
            L.z[-1] = s0 + dz
            o, p, ok, _ = rays_from(L, f[0], e[0], None, n)
            q = p[ok, :2]
            row.append((dz, 4 * np.std(q[:, 0]) * S / h * 1000, 4 * np.std(q[:, 1]) / h * 1000))
        L.z[-1] = s0
        print(f"  field ({u},{v}) " + "  ".join(f"{r[0]:+.2f}: {r[1]:.1f}/{r[2]:.1f}" for r in row))


if __name__ == "__main__":
    for L in (A, B):
        geometry(L)
    breathing()
    close_focus_b()
    for L in (A, B):
        sharp(L)
        through_focus(L)