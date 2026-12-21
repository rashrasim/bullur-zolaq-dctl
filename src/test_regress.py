"""Renders every .dctl in an older folder and the same file now; reports the largest difference.
usage: test_regress.py OLD_DIR NEW_DIR [tolerance]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import ctypes as C
import harness as H

old, new = Path(sys.argv[1]), Path(sys.argv[2])
tol = float(sys.argv[3]) if len(sys.argv) > 3 else 1e-5
W, HH = 1280, 720
img = H.make(b"scene", W, HH)
alpha = H.make(b"ramp", W, HH)      # a depth ramp for the alpha variants
fails = 0
for f in sorted(old.glob("*.dctl")):
    a_txt, b_txt = f.read_text(), (new / f.name).read_text()
    src = alpha if "p_TexA)" in a_txt else img
    a, _ = H.render(a_txt, src, W, HH, ui_quality=1)
    b, _ = H.render(b_txt, src, W, HH, ui_quality=1)
    c = H.compare(a, b, W, HH)
    ok = c["max"] <= tol and not c["bad"]
    fails += not ok
    print(("PASS " if ok else "FAIL ") + f.stem, f"max difference {c['max']:.1e}", flush=True)
print("ALL IDENTICAL" if not fails else f"{fails} CHANGED")
sys.exit(bool(fails))
