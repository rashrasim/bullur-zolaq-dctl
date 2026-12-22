"""Breathing and field dependence at close focus of the front-cylinder lens; where each direction is in focus over the field. more.py b|focus"""
import sys
import numpy as np
from optics import *
from measure import chief_at, rays_from
from bokeh import refocused_b
np.seterr(all="ignore")
if sys.argv[1] == "b":
    b0 = None
    for dist in (None, 3000., 1500., 1000.):
        L = lens_b(71.11, 43.35) if dist is None else refocused_b(dist)
        S = 1.921
        # scene point in the focus plane, seen from the plane itself: size there per picture size
        u = np.array([.02, .25, .5, .75, 1., 0, 0]); v = np.array([0, 0, 0, 0, 0, .02, 1.])
        _, e, f = chief_at(L, u, v)
        D = dist or 1e7
        X = e[:, 0] + f[:, 0] / f[:, 2] * (-D - e[:, 2]); Y = e[:, 1] + f[:, 1] / f[:, 2] * (-D - e[:, 2])
        X, Y = -X / D, -Y / D
        if b0 is None: b0 = (X, Y)
        gx, gy = b0[0][:5] / X[:5], b0[1][5:] / Y[5:]
        print(f"focus {dist}: picture against far focus, width {np.round(gx, 4)} at x=0 .25 .5 .75 1; height {np.round(gy, 4)} at y=0 1;  width/height in the centre {gx[0] / gy[0]:.4f}, local at the edge {((b0[0][4]-b0[0][3])/(X[4]-X[3]))/gy[0]:.4f}")
else:
    for L in (lens_a(0), lens_b(71.11, 43.35)):
        S, h = L.efl("y") / L.efl("x"), L.half[1]; s0 = L.z[-1]
        print(L.name, "sensor shift that is sharpest for x and for y (mm); blur slope at the centre per mm")
        for (a, b) in ((0, 0), (.5, 0), (1, 0), (0, 1), (.7, .7), (1, 1)):
            _, e, f = chief_at(L, np.array([float(a)]), np.array([float(b)]))
            r = []
            for dz in np.linspace(-.4, .4, 9):
                L.z[-1] = s0 + dz; _, p, ok, _ = rays_from(L, f[0], e[0], None, 61); r.append((dz, p[ok, 0].var(), p[ok, 1].var()))
            L.z[-1] = s0; r = np.array(r); q = [np.polyfit(r[:, 0], r[:, k], 2) for k in (1, 2)]
            print(f"  ({a},{b}) x {-q[0][1] / 2 / q[0][0]:+.3f}  y {-q[1][1] / 2 / q[1][0]:+.3f}   blur per mm: x {np.sqrt(q[0][0]) * S / h:.4f} y {np.sqrt(q[1][0]) / h:.4f} (desqueezed) ratio {np.sqrt(q[0][0] / q[1][0]) * S:.2f}")