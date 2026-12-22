"""Fits the two curves of ZOLAQ 2 (breathing, mumps) to the traced front-cylinder lens."""
import numpy as np
from optics import *
from measure import chief_at
from bokeh import refocused_b
np.seterr(all="ignore")
def scale(L, D=None):
    """angle seen per unit of picture near the centre: at infinity, or in the plane D in front of the lens"""
    u, v = np.array([.02, 0]), np.array([0, .02]); _, e, f = chief_at(L, u, v)
    if D is None: return abs(f[0, 0] / f[0, 2]), abs(f[1, 1] / f[1, 2])
    X = e[0, 0] + f[0, 0] / f[0, 2] * (-D - e[0, 2]); Y = e[1, 1] + f[1, 1] / f[1, 2] * (-D - e[1, 2]); return abs(X), abs(Y)
far = lens_b(71.11, 43.35); fx, fy = scale(far); rows = []
for D in (10000., 5000., 3000., 2000., 1500., 1000.):
    L = refocused_b(D); bx, by = scale(L); X, Y = scale(L, D)
    rows.append((1000 / D, fx / bx - 1, fy / by - 1, (Y / X) / (fy / fx) - 1))
R = np.array(rows); p = R[:, 0]
def fit(y):
    best = min(((np.abs(a * p / (1 + b * p) - y).max(), a, b) for b in np.linspace(-.3, 1.5, 181) for a in [np.linalg.lstsq((p / (1 + b * p))[:, None], y, rcond=None)[0][0]]))
    return best
for n, y in (("background height", R[:, 2]), ("face width against height", R[:, 3])):
    e, a, b = fit(y); print(f"{n}: {np.round(100 * y, 2)} %  ->  {a:.4f} p / (1 + {b:.2f} p), worst {100 * e:.2f}%   per (S-1): {a / .921:.4f}")
print("background width:", np.round(100 * R[:, 1], 2), "%")