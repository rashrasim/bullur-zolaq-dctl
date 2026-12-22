"""Every double reflection inside the real lenses for one distant lamp. ghosts.py <out folder> <A|B> <lamp u> <lamp v> <coat|bare> [design wavelength]
Energy is measured against the light of the lamp's own image."""
import sys, time
import numpy as np
from optics import *
from measure import chief_at, rays_from

np.seterr(all="ignore")
LAM = np.array([.61, .546, .465])


def follow(L, o, d, path, coat):
    ok = np.ones(len(o), bool); w = np.ones((len(o), 3)); lam = .58756
    keep = np.arange(len(o))
    for i, what in path:
        o, N, h = hit(L, i, o, d)
        ok = h & (np.hypot(o[:, 0], o[:, 1]) < (L.a[i] if i < L.n else 60))
        if not ok.all():
            o, d, N, w = o[ok], d[ok], N[ok], w[ok]
            if len(o) < 4:
                return None
        b, a = (index(L.g[i - 1] if i else None, lam), index(L.g[i], lam)) if i < L.n else (1.0, 1.5)
        fwd = d[:, 2] > 0
        n1, n2 = np.where(fwd, b, a), np.where(fwd, a, b)
        N = np.where((np.sum(d * N, 1) > 0)[:, None], -N, N)
        ci = np.clip(-np.sum(d * N, 1), 0, 1); r = n1 / n2; k = 1 - r * r * (1 - ci * ci); tir = k <= 0; ct = np.sqrt(np.maximum(k, 0))
        if i >= L.n:
            R = np.full((len(o), 3), SENSOR)
        elif i == L.stop:
            R = np.zeros((len(o), 3))
        else:
            cem = i > 0 and L.g[i - 1] is not None and L.g[i] is not None
            c1 = None if cem else coat                       # colour matters for the two reflections, green is enough for the passes
            R = np.stack([fresnel(n1, n2, ci, ct, l, c1) for l in LAM], 1) if what == "R" else np.repeat(fresnel(n1, n2, ci, ct, .546, c1)[:, None], 3, 1)
            R[tir] = 1
        if what == "R":
            w = w * R; d = d + 2 * ci[:, None] * N
        else:
            w = w * (1 - R); w[tir] = 0
            d = r[:, None] * d + (r * ci - ct)[:, None] * N
        d = d / np.linalg.norm(d, axis=1, keepdims=True)
    return o, d, w


SENSOR = 0.05                                                # assumed mirror-like part of the cover glass and sensor

if __name__ == "__main__":
    out, which, u, v, mode = sys.argv[1:6]
    u, v = float(u), float(v)
    coat = None if mode == "bare" else float(sys.argv[6]) if len(sys.argv) > 6 else .55
    L = lens_a(0) if which == "A" else lens_b()
    S, h = L.efl("y") / L.efl("x"), L.half[1]; asp = L.half[0] * S / h
    _, e, f = chief_at(L, np.array([u]), np.array([v]))
    n = 70; a = L.a[0]
    g = (np.arange(n) + .5) / n * 2 * a - a
    gx, gy = np.meshgrid(g, g); gx = gx.ravel(); gy = gy.ravel(); m = np.hypot(gx, gy) < a
    o = np.stack([gx[m], gy[m], np.zeros(m.sum())], 1); d = np.tile(f[0], (len(o), 1)); o = o - 30 * d
    base = follow(L, o, d, straight(L), coat)
    main = base[2].sum(0); mx, my = base[0][:, 0].mean() * S / h, base[0][:, 1].mean() / h
    BX, BY = 480, 200
    pic = {"line": np.zeros((BY, BX, 3)), "round": np.zeros((BY, BX, 3))}
    surf = [i for i in range(L.n) if i != L.stop]
    pairs = [(i, j) for i in surf for j in surf if j < i] + [(L.n, j) for j in surf]
    rows = []
    for i, j in pairs:
        path = [(k, "T") for k in range(0, i)] + [(i, "R")] + [(k, "T") for k in range(i - 1, j, -1)] + [(j, "R")] + [(k, "T") for k in range(j + 1, L.n + 1)]
        r = follow(L, o, d, path, coat)
        if r is None:
            continue
        p, _, w = r
        x, y = p[:, 0] * S / h, p[:, 1] / h
        W = w[:, 1]
        in_ = (np.abs(x) < asp) & (np.abs(y) < 1)
        if not in_.any():
            continue
        E = w.sum(0) / main
        cy = np.average(y, weights=W); sy = np.sqrt(np.average((y - cy) ** 2, weights=W)); cx = np.average(x, weights=W); sx = np.sqrt(np.average((x - cx) ** 2, weights=W))
        line = sy < .02 and sx > 4 * sy
        for c in range(3):
            H = np.histogram2d(-y, x, bins=(BY, BX), range=[[-1, 1], [-asp, asp]], weights=w[:, c] / main[c])[0]
            pic["line" if line else "round"][:, :, c] += H
        rows.append((E[1], i + 1, j + 1, "".join(L.kind[k] if k < L.n else "#" for k in (i, j)), cx, cy, sx, sy, E, line))
    rows.sort(key=lambda r: -r[0])
    print(f"{which} lamp ({u},{v}) at x {mx:.3f} y {my:.3f}  {mode} {coat}")
    print("  thin horizontal lines, total energy (r g b)", np.round(sum((r[8] for r in rows if r[9]), np.zeros(3)) * 1e5, 2), "e-5, count", sum(r[9] for r in rows))
    print("  other ghosts, total", np.round(sum((r[8] for r in rows if not r[9]), np.zeros(3)) * 1e5, 2), "e-5, count", sum(not r[9] for r in rows))
    for r in [r for r in rows if r[9]][:9] + [r for r in rows if not r[9]][:5]:
        print(f"   {'LINE ' if r[9] else 'ghost'} s{r[1]}-s{r[2]} {r[3]}  centre ({r[4]:+.3f},{r[5]:+.3f}) spread x {r[6]:.3f} y {r[7]:.4f}  energy {np.round(r[8] * 1e5, 2)}e-5")
    np.savez(f"{out}\\gh_{which}_{u}_{v}_{mode}{coat or ''}.npz", line=pic["line"], round=pic["round"], mx=mx, my=my, asp=asp, main=main)