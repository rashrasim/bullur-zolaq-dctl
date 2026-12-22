"""Light scattered by a round droplet, from Maxwell's equations (Mie 1908; recurrences as in Bohren & Huffman 1983).
Used to check DUMAN's haze against real droplets and to fit the small formula the plugin can afford."""
import numpy as np

TH = np.radians(np.concatenate([np.linspace(0, 5, 101)[:-1], np.linspace(5, 180, 351)]))   # fine near the forward peak
MU = np.cos(TH)
BANDS = dict(r=(590, 610, 630), g=(520, 540, 560), b=(440, 460, 480))                      # nm, the middle of a camera's channels


def mie(x, m=1.333, mu=MU):
    """x: size parameters (pi * diameter / wavelength). -> Qext, Qsca, g, phase[x, mu] with mean 1 over the sphere"""
    x = np.atleast_1d(np.asarray(x, float)); mx = m * x
    stop = np.ceil(x + 4 * np.cbrt(x) + 2).astype(int); N = stop.max(); down = int(max(N, np.abs(mx).max()) + 16)
    D = np.zeros((down + 1, x.size), complex)
    for n in range(down, 0, -1):
        D[n - 1] = n / mx - 1 / (D[n] + n / mx)
    p0, p1, c0, c1 = np.cos(x), np.sin(x), -np.sin(x), np.cos(x)
    pi0, pi1 = np.zeros_like(mu), np.ones_like(mu)
    S1 = np.zeros((x.size, mu.size), complex); S2 = S1.copy()
    qe = np.zeros(x.size); qs = qe.copy(); gs = qe.copy(); ao = bo = np.zeros(x.size, complex)
    with np.errstate(over="ignore", invalid="ignore"):
        for n in range(1, N + 1):
            on = n <= stop
            p, c = (2 * n - 1) * p1 / x - p0, (2 * n - 1) * c1 / x - c0
            xi, xi1 = p - 1j * c, p1 - 1j * c1
            u, v = D[n] / m + n / x, D[n] * m + n / x
            a = np.where(on, (u * p - p1) / (u * xi - xi1), 0); b = np.where(on, (v * p - p1) / (v * xi - xi1), 0)
            pi = pi1; tau = n * mu * pi - (n + 1) * pi0
            f = (2 * n + 1) / (n * (n + 1))
            S1 += f * (a[:, None] * pi + b[:, None] * tau); S2 += f * (a[:, None] * tau + b[:, None] * pi)
            qe += (2 * n + 1) * (a + b).real; qs += (2 * n + 1) * (abs(a) ** 2 + abs(b) ** 2)
            gs += f * (a * b.conj()).real + ((n - 1) * (n + 1) / n * (ao * a.conj() + bo * b.conj()).real if n > 1 else 0)
            ao, bo, p0, p1, c0, c1 = a, b, p1, p, c1, c
            pi0, pi1 = pi1, ((2 * n + 1) * mu * pi1 - (n + 1) * pi0) / n
    k = 2 / x ** 2
    return k * qe, k * qs, 4 / x ** 2 * gs / (k * qs), 2 * (abs(S1) ** 2 + abs(S2) ** 2) / (x ** 2 * k * qs)[:, None]


def droplets(d, m=1.333, spread=0.25, waves=BANDS, n=31):
    """A cloud of droplets around d micrometres (log-normal). -> {band: (extinction per unit of glass cross-section, phase)}"""
    s = np.exp(np.linspace(-3 * spread, 3 * spread, n)) * d
    w = np.exp(-0.5 * (np.log(s / d) / spread) ** 2) * s ** 2
    out = {}
    for k, lam in waves.items():
        qe = 0; ph = 0
        for l in lam:
            e, q, g, p = mie(np.pi * s / (l / 1000), m)
            qe = qe + (w * e).sum() / w.sum() / len(lam); ph = ph + ((w * q)[:, None] * p).sum(0) / (w * q).sum() / len(lam)
        out[k] = (qe, ph)
    return out


def norm(p): return p / np.trapezoid(p * np.sin(TH) / 2, TH)
def mean_cos(p): return np.trapezoid(norm(p) * MU * np.sin(TH) / 2, TH)
def hg(c, g): return (1 - g * g) / (1 + g * g - 2 * g * c) ** 1.5
def draine(c, g, a): return hg(c, g) * (1 + a * c * c) / (1 + a * (1 + 2 * g * g) / 3)
def hgd(c, q): return (1 - q[3]) * hg(c, q[0]) + q[3] * draine(c, q[1], q[2])
def paper(d):
    """Jendersie & d'Eon 2023, equations 4-7: 5 < d < 50 micrometres"""
    return (np.exp(-0.0990567 / (d - 1.67154)), np.exp(-2.20679 / (d + 3.91029) - 0.428934),
            np.exp(3.62489 - 8.29288 / (d + 5.52825)), np.exp(-0.599085 / (d - 0.641583) - 0.665888))
def duman1(c, g):
    p = 0.82 * hg(c, g) + 0.18 * hg(c, -0.25 * g)
    return p / (1 + 0.10 * p)
def error(p, ref):
    """typical factor by which p misses ref, every direction counted by its share of the sphere"""
    l = np.log(p / ref); w = np.gradient(TH) * np.sin(TH)
    return float(np.exp(np.sqrt((w * l * l).sum() / w.sum())) - 1)


if __name__ == "__main__":
    e, s, g, p = mie(2 * np.pi * 0.525 / 0.6328, 1.55, np.array([-1.0]))
    print(f"check, Bohren & Huffman appendix A: Qext {e[0]:.5f} (3.10543)")
    e, s, g, p = mie(0.01); q = 8 / 3 * 0.01 ** 4 * ((1.333 ** 2 - 1) / (1.333 ** 2 + 2)) ** 2
    print(f"check, tiny particle against Rayleigh's formula: ratio {s[0] / q:.4f}")
    e, s, g, p = mie([1, 10, 100]); print("check, phase functions average", [round(float(np.trapezoid(k * np.sin(TH) / 2, TH)), 4) for k in p])