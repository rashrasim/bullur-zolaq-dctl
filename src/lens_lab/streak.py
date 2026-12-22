"""The horizontal streak of the real lenses, piece by piece. streak.py <out folder> <A|B> <lamp u>"""
import sys
import numpy as np
from optics import *
from measure import chief_at
import ghosts

np.seterr(all="ignore")
out, which, u = sys.argv[1], sys.argv[2], float(sys.argv[3])
L = lens_a(0) if which == "A" else lens_b()
S, h = L.efl("y") / L.efl("x"), L.half[1]; asp = L.half[0] * S / h; v = .3
_, e, f = chief_at(L, np.array([u]), np.array([v]))
a = L.a[0]; nx, ny = 700, 40
gx, gy = np.meshgrid((np.arange(nx) + .5) / nx * 2 * a - a, (np.arange(ny) + .5) / ny * 2 * a - a); gx, gy = gx.ravel(), gy.ravel(); m = np.hypot(gx, gy) < a
o = np.stack([gx[m], gy[m], np.zeros(m.sum())], 1); d = np.tile(f[0], (len(o), 1)); o = o - 30 * d
base = ghosts.follow(L, o, d, straight(L), .55); main = base[2].sum(0); mx = base[0][:, 0].mean() * S / h
flat = [i for i in range(L.n) if L.kind[i] in ("x", "p")]
B = 236; prof = {}
print(f"{which} lamp x {mx:.3f}")
for coat in (.55, .65):
    own, mir = np.zeros((B, 3)), np.zeros((B, 3))
    for i, j in [(i, j) for i in flat for j in flat if j < i] + [(L.n, j) for j in flat]:
        path = [(k, "T") for k in range(0, i)] + [(i, "R")] + [(k, "T") for k in range(i - 1, j, -1)] + [(j, "R")] + [(k, "T") for k in range(j + 1, L.n + 1)]
        r = ghosts.follow(L, o, d, path, coat)
        if r is None:
            continue
        p, _, w = r; x, y = p[:, 0] * S / h, p[:, 1] / h
        k = w[:, 1] > 0
        if k.sum() < 5:
            continue
        cx, cy = np.average(x, weights=w[:, 1]), np.average(y, weights=w[:, 1]); q = np.sort(x)
        lo, hi = q[int(.02 * len(q))], q[int(.98 * len(q))]
        t = own if cy > 0 else mir
        for c in range(3):
            t[:, c] += np.histogram(x, bins=B, range=(-asp, asp), weights=w[:, c] / main[c])[0]
        if coat == .65:
            print(f"  s{i + 1}-s{j + 1}{'(sensor)' if i == L.n else ''}: from {lo:+.3f} to {hi:+.3f}, height {cy:+.3f} thick {np.std(y) * 2160:.1f} px, energy r g b {np.round(w.sum(0) / main * 1e5, 2)}e-5")
    prof[f"own{coat}"], prof[f"mir{coat}"] = own, mir
np.savez(f"{out}\\st_{which}_{u}.npz", mx=mx, asp=asp, **prof)