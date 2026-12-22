"""The ZOLAQ 2 distortion formula against both traced lenses: joint fit of its shape, the Barrel values each lens needs, and the error left."""
import numpy as np
from optics import *
from measure import chief_at
np.seterr(all="ignore")
g = [(a, b) for a in (0.02, .2, .4, .6, .8, 1.) for b in (0.02, .2, .4, .6, .8, 1.)]
u, v = np.array(g).T
NOW = (np.array([.93, .41, .24, -.13, -.72]), np.array([.92, .28, .25, 0, 0]))
data = []
for L in (lens_a(0), lens_b(71.11, 43.35)):
    _, e, f = chief_at(L, u, v); X, Y = f[:, 0] / f[:, 2], f[:, 1] / f[:, 2]
    asp = L.half[0] / L.half[1] * L.efl("y") / L.efl("x"); q = 1 / (asp ** 2 + 1); ax, ay = (u * asp) ** 2 * q, v ** 2 * q
    data.append((L.name, asp, np.stack([ax, ay, ax * ax, ax * ay, ay * ay], 1), X / (u * X[0] / u[0]) - 1, Y / (v * Y[0] / v[0]) - 1))
def joint(axis):
    w = (u, v)[axis]; c = NOW[axis].copy(); k = [1, 1]
    for _ in range(400):                       # shape shared, strength per lens
        k = [((d[2] @ c) * d[3 + axis] * w * w).sum() / (((d[2] @ c) * w) ** 2).sum() for d in data]
        A = np.concatenate([d[2] * (kk * w / abs(kk))[:, None] for d, kk in zip(data, k)]); b = np.concatenate([d[3 + axis] * w / abs(kk) for d, kk in zip(data, k)])
        c = np.linalg.lstsq(A, b, rcond=None)[0]; c /= c[0] / .93
    return c
def report(tag, cs):
    for name, asp, P, mx, my in data:
        out = []
        for n, c, m, w in (("horizontal", cs[0], mx, u), ("vertical", cs[1], my, v)):
            p = P @ c; k = (p * m * w * w).sum() / ((p * w) ** 2).sum(); out.append(f"{n} Barrel {k / .35:+.3f} worst {100 * (np.abs(k * p - m) * w).max():.2f}%")
        print(f"{tag:8s}{name} {asp:.2f}:1  " + "; ".join(out))
report("old", (np.array([1, 1, 0, 0, 0.]), np.array([1, 1, 0, 0, 0.]))); report("written", NOW); new = joint(0), joint(1); report("joint", new)
print("x", np.round(new[0], 3), " y", np.round(new[1], 3))