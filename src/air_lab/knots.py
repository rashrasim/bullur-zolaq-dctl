"""One smooth table of phase parameters over droplet size: every knot starts from its neighbour, and the
values between two knots are judged too, because the plugin interpolates."""
import json, sys
from pathlib import Path
import numpy as np
from mie import *
from fit import nelder

K = [0.3, 0.5, 0.8, 1.2, 1.8, 2.6, 3.6, 5.0, 8.0, 14.0, 25.0, 50.0]
sg = lambda t: 1 / (1 + np.exp(-t)); lo = lambda p: np.log(p / (1 - p))
un = lambda t: (sg(t[0]) * .999, sg(t[1]) * .98, np.exp(np.clip(t[2], -4, 4)), sg(t[3]))
W = np.gradient(TH) * np.sin(TH) * (0.15 + np.abs(MU))
def ref(d): b = droplets(d, n=21); return norm(sum(b[k][1] for k in "rgb") / 3), b
R = {d: ref(d) for d in K}; mid = {np.sqrt(a * b): ref(np.sqrt(a * b))[0] for a, b in zip(K, K[1:])}
T = {}; t = np.array([lo(.9721 / .999), lo(.5173 / .98), np.log(14.3), lo(.4532)])
def solve(d, t0, near):
    lr = np.log(R[d][0]); f = lambda t: float((W * (np.log(hgd(MU, un(t))) - lr) ** 2).sum() + 0.004 * ((t - near) ** 2).sum())
    return nelder(f, t0, [.3, .3, .3, .3], 260)[0]
s = t
for d in [k for k in K if k >= 5]: s = T[d] = solve(d, s, s)
s = T[5.0]
for d in [k for k in K if k < 5][::-1]: s = T[d] = solve(d, s, s)
print("   d    gHG    gD   alpha   wD    miss | red blue ext/green")
for d in K:
    b = R[d][1]; print(f"{d:5.1f}  {un(T[d])[0]:.4f} {un(T[d])[1]:.4f} {un(T[d])[2]:6.2f} {un(T[d])[3]:.4f}  x{1 + error(hgd(MU, un(T[d])), R[d][0]):.2f} | {b['r'][0] / b['g'][0]:.3f} {b['b'][0] / b['g'][0]:.3f}")
P = np.array([un(T[d]) for d in K])
print("between the knots:", " ".join(f"{d:.1f}:x{1 + error(hgd(MU, [np.interp(np.log(d), np.log(K), P[:, i]) for i in range(4)]), p):.2f}" for d, p in mid.items()))
Path(sys.argv[1]).write_text(json.dumps(dict(d=K, p=P.tolist(), red=[R[d][1]["r"][0] / R[d][1]["g"][0] for d in K], blue=[R[d][1]["b"][0] / R[d][1]["g"][0] for d in K])))