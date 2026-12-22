"""A lamp in endless haze: light of every scattering order by Monte Carlo, and how well a few cheap 'octaves' stand in for it.
Distance to the lamp is 1, tau = optical depth over that distance."""
import json, sys
from pathlib import Path
import numpy as np
from mie import *
T = json.loads(Path(sys.argv[1]).read_text()); rng = np.random.default_rng(7)
par = lambda d: [np.interp(np.log(d), np.log(T["d"]), np.array(T["p"])[:, i]) for i in range(4)]
ANG = np.radians([3, 8, 15, 30, 60, 90, 130]); TAU = (0.25, 0.7, 1.5, 3.0); RMIN = 0.04
MUF = np.cos(np.linspace(0, np.pi, 4001))
def walk(q, tau, th, n=40000, orders=24):
    pdf = hgd(MUF, q) * np.sqrt(1 - MUF ** 2); cdf = np.cumsum(pdf); cdf /= cdf[-1]
    pos = np.zeros((n, 3)); d = np.tile([np.sin(th), 0, np.cos(th)], (n, 1)); out = np.zeros(orders)
    for k in range(orders):
        pos = pos + d * rng.exponential(1 / tau, n)[:, None]
        L = np.array([0, 0, 1.0]) - pos; r = np.sqrt((L * L).sum(1)); L /= r[:, None]; r = np.maximum(r, RMIN)
        out[k] = np.mean(np.minimum(hgd((d * L).sum(1), q), 400) * np.exp(-tau * r) / r ** 2)
        c = np.interp(rng.random(n), cdf, MUF); s = np.sqrt(1 - c * c); f = rng.random(n) * 2 * np.pi
        a = np.where(np.abs(d[:, 2:]) < .9, [[0, 0, 1.0]], [[1.0, 0, 0]]); u = np.cross(a, d); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(d, u)
        d = d * c[:, None] + (u * np.cos(f)[:, None] + v * np.sin(f)[:, None]) * s[:, None]
    return out
t = np.concatenate([np.linspace(0, 3, 3001)[1:], np.geomspace(3.01, 60, 400)])
def march(q, tau, th, a, b, c, n):
    p = t[:, None] * np.array([np.sin(th), np.cos(th)]); L = np.array([0, 1.0]) - p; r = np.sqrt((L * L).sum(1)); mu = (L @ np.array([np.sin(th), np.cos(th)])) / r; r = np.maximum(r, RMIN); s = 0
    for i in range(n):
        k = c ** i; s = s + a ** i * np.trapezoid(tau * np.exp(-b ** i * tau * (t + r)) * np.minimum(hgd(mu, (q[0] * k, q[1] * k, q[2] * k, q[3])), 400) / r ** 2, t)
    return s
D = [float(x) for x in sys.argv[2].split(",")]; M = {}
for d in D:
    q = par(d); print(f"droplet {d} um: all orders / first order, angle from the lamp " + " ".join(f"{np.degrees(a):4.0f}" for a in ANG))
    for tau in TAU:
        o = np.array([walk(q, tau, a) for a in ANG]); M[d, tau] = o; print(f"   tau {tau:4.2f}   " + " ".join(f"{x.sum() / x[0]:5.2f}" for x in o) + "    check, first order by integration: " + " ".join(f"{march(q, tau, a, 1, 1, 1, 1) / x[0]:.2f}" for a, x in zip(ANG, o)), flush=True)
Path(sys.argv[3]).write_text(json.dumps({f"{d} {tau}": M[d, tau].sum(1).tolist() for d in D for tau in TAU})) if len(sys.argv) > 3 else None
