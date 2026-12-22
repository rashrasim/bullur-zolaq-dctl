"""Real droplets against DUMAN's formula, the published formula and an own fit for small droplets."""
import json, sys, time
from pathlib import Path
import numpy as np
from mie import *

def nelder(f, x, step, n=500):
    s = [np.array(x, float)] + [np.array(x, float) + np.eye(len(x))[i] * step[i] for i in range(len(x))]; v = [f(q) for q in s]
    for _ in range(n):
        o = np.argsort(v); s = [s[i] for i in o]; v = [v[i] for i in o]; c = np.mean(s[:-1], 0)
        r = c + (c - s[-1]); fr = f(r)
        if fr < v[0]:
            e = c + 2 * (c - s[-1]); fe = f(e); s[-1], v[-1] = (e, fe) if fe < fr else (r, fr)
        elif fr < v[-2]: s[-1], v[-1] = r, fr
        else:
            k = c + 0.5 * (s[-1] - c); fk = f(k)
            if fk < v[-1]: s[-1], v[-1] = k, fk
            else: s = [s[0]] + [s[0] + 0.5 * (q - s[0]) for q in s[1:]]; v = [v[0]] + [f(q) for q in s[1:]]
    return s[0], v[0]

def fit(ref, start):
    sg = lambda t: 1 / (1 + np.exp(-t)); lo = lambda p: np.log(p / (1 - p))
    un = lambda t: (sg(t[0]) * .999, sg(t[1]) * .98, np.exp(np.clip(t[2], -6, 5)), sg(t[3]))
    w = np.gradient(TH) * np.sin(TH) * (0.15 + np.abs(MU)); lr = np.log(ref)
    f = lambda t: float((w * (np.log(hgd(MU, un(t))) - lr) ** 2).sum())
    t0 = [lo(start[0] / .999), lo(start[1] / .98), np.log(start[2]), lo(start[3])]
    best = min((nelder(f, np.array(t0) + d, [.4, .4, .6, .6]) for d in (np.zeros(4), np.array([.8, -.6, -1, .5]), np.array([-.8, .3, 1, -.8]))), key=lambda r: r[1])
    return un(best[0])

if __name__ == "__main__":
    out = {}; t = time.time()
    print("  d um |  g   | red  blue ext/green | miss: DUMAN  2023 paper  own fit |  side/fwd30: Mie  DUMAN | fit gHG gD alpha wD")
    q = (0.6, 0.3, 1.0, 0.9)
    for d in (0.2, 0.35, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 8.0, 12.0, 20.0, 40.0):
        b = droplets(d); ref = norm(sum(b[k][1] for k in "rgb") / 3); g = mean_cos(ref)
        # DUMAN's own slider at its best for this droplet
        gd = min(np.linspace(0, .95, 96), key=lambda s: error(norm(duman1(MU, s)), ref)); du = norm(duman1(MU, gd))
        q = fit(ref, q); at = lambda p, a: float(np.interp(np.radians(a), TH, p))
        pe = error(hgd(MU, paper(d)), ref) if d >= 5 else float("nan")
        print(f"{d:6.2f} | {g:.3f} | {b['r'][0] / b['g'][0]:.2f} {b['b'][0] / b['g'][0]:.2f}            | x{1 + error(du, ref):.2f} (g {gd:.2f})  x{1 + pe:.2f}  x{1 + error(hgd(MU, q), ref):.2f} | {at(ref, 90) / at(ref, 30):.4f} {at(du, 90) / at(du, 30):.4f} | " + " ".join(f"{k:.4f}" for k in q), flush=True)
        out[d] = dict(g=float(g), red=float(b["r"][0] / b["g"][0]), blue=float(b["b"][0] / b["g"][0]), fit=[float(k) for k in q], ref=[at(ref, a) for a in range(0, 181, 5)], duman=[at(du, a) for a in range(0, 181, 5)], dg=float(gd))
    Path(sys.argv[1]).write_text(json.dumps(out)) if len(sys.argv) > 1 else None
    print(f"{time.time() - t:.0f} s")
