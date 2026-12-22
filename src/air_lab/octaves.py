"""Three octaves (single scattering again with less light, thinner haze and a rounder phase function) fitted to the Monte Carlo.
octaves.py knots.json mc1.json mc2.json ..."""
import json, sys, runpy
from pathlib import Path
import numpy as np
argv = sys.argv; sys.argv = ["multiple.py", argv[1], ""]; src = (Path(__file__).parent / "multiple.py").read_text().split("D = [float")[0]; exec(src)
from fit import nelder
MC = {}
for f in argv[2:]: MC.update({tuple(map(float, k.split())): np.array(v) for k, v in json.loads(Path(f).read_text()).items()})
t = np.concatenate([np.linspace(0, 3, 601)[1:], np.geomspace(3.05, 60, 120)])
W8 = {0.25: 1.0, 0.7: 1.0, 1.5: 0.7, 3.0: 0.3}
def miss(a, b, c, n=3): return {k: np.array([np.log(march(par(k[0]), k[1], x, a, b, c, n) / v[i]) for i, x in enumerate(ANG)]) for k, v in MC.items()}
sg = lambda x: 1 / (1 + np.exp(-x))
def f(p):
    m = miss(np.exp(p[0]), sg(p[1]), sg(p[2])); return sum(W8[k[1]] * (v ** 2).mean() for k, v in m.items()) / sum(W8[k[1]] for k in m)
p, v = min((nelder(f, np.array(s), [.5, .5, .5], 60) for s in ([-1, -1.5, 0.3], [-0.5, 0, 0.8])), key=lambda r: r[1])
a, b, c = np.exp(p[0]), sg(p[1]), sg(p[2]); print(f"three octaves: light {a:.3f}  haze {b:.3f}  roundness {c:.3f}")
one, three = miss(1, 1, 1, 1), miss(a, b, c)
for k in MC: print(f"  droplet {k[0]:4.1f} tau {k[1]:4.2f}   typical miss, first order only x{np.exp(np.sqrt((one[k] ** 2).mean())):7.2f}    three octaves x{np.exp(np.sqrt((three[k] ** 2).mean())):.2f}   by angle " + " ".join(f"{np.exp(q):.2f}" for q in three[k]))