"""Best of three timings: fixed sample count against adaptive, HD frame. Run alone."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import ctypes as C
import harness as H

ROOT = Path(__file__).resolve().parent.parent
W, HH = 1920, 1080
img = H.make(b"scene", W, HH)


def best(text, **ov):
    mod, _ = H.compile_module(H.translate(text, 0, **ov))
    out = H.Buf(W * HH * 16)
    ms = min(H.launch(mod, b"run", [img, out, W, HH], W, HH) for _ in range(3))
    H.cu.cuModuleUnload(mod)
    return ms


for name in sys.argv[1:]:
    t = (ROOT / "Bullur" / f"{name}.dctl").read_text()
    for q, label in ((2, "High"), (3, "Final")):
        a = best("#define G_ADAPTIVE 0\n" + t, ui_quality=q)
        b = best(t, ui_quality=q)
        print(f"{name:28s} {label:5s} fixed {a:6.0f} ms   adaptive {b:6.0f} ms   x{a / b:.2f}", flush=True)
