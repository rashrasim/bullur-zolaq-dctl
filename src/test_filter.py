"""Lens Filter mode of BULLUR: thin glass just in front of the lens."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build
import harness as H

ROOT = build.ROOT
fails = []


def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, info, flush=True)
    if not ok:
        fails.append(name)


def main(part="all"):
    W, HH = 1280, 720
    img = H.make(b"scene", W, HH)
    white = H.make(b"white", W, HH)
    text = {n: (ROOT / "Bullur" / f"{n}.dctl").read_text() for n in build.FILTERS}
    t = lambda k: text[next(n for n in text if n.startswith(f"Bullur F{k:02d}"))]
    R = lambda name, src=img, frame=0, **ov: H.render(t(name), src, W, HH, frame=frame, ui_quality=1, **ov)[0]
    diff = lambda a, b: H.compare(a, b, W, HH)["mean"]

    if part in ("all", "physics"):
        cone = R(7)
        check("clear centre is bit-exact", H.pixel(cone, W, W // 2, HH // 2) == H.pixel(img, W, W // 2, HH // 2))
        check("focus on the filter blurs the clear centre", H.pixel(R(7, ui_focus=1.0), W, W // 2, HH // 2) != H.pixel(img, W, W // 2, HH // 2))

        quiet = dict(ui_boost=0.0, ui_refl=0.0, ui_ghost=0.0, ui_frost=0.0)
        d = diff(R(3, ui_fstr=0.0, **quiet), img)
        check("strength 0 leaves the picture", d < 1.5e-3, f"mean {d:.1e}")
        for k in (1, 3, 7, 14, 16):
            m = H.compare(R(k, white, **quiet), white, W, HH)["max"]
            check(f"F{k:02d} keeps a white field white", m < 2e-3, f"max {m:.1e}")
        m = H.compare(R(3, white, ui_boost=0.0, ui_refl=0.0, ui_ghost=4.0), white, W, HH)["max"]
        check("ghosts keep a white field white", m < 2e-3, f"max {m:.1e}")

        def blur_width(**ov):
            m = R(7, ui_view=2, **ov)
            row = [H.pixel(m, W, x, HH // 2)[0] for x in range(W // 2, W, 4)]
            return sum(1 for v in row if 0.03 < v < 0.97)
        near, far = blur_width(ui_dist=1.0), blur_width(ui_dist=6.0)
        check("a filter nearer the lens has softer edges", near > far, f"{near} vs {far} samples in the edge")
        wide, shut = blur_width(ui_fstop=2.0), blur_width(ui_fstop=22.0)
        check("a wider aperture softens the filter edge", wide > shut, f"{wide} vs {shut}")

        check("dispersion adds colour", diff(R(2, ui_disp=1.0), R(2, ui_disp=0.0)) > 1e-3)
        check("ghosts add an image", diff(R(10, ui_ghost=6.0), R(10, ui_ghost=0.0)) > 5e-4)
        check("reflections add light", diff(R(3, ui_refl=4.0), R(3, ui_refl=0.0)) > 5e-4)
        check("tilt changes the look", diff(R(3, ui_tiltY=30.0), R(3)) > 2e-3)
        check("roll turns the pattern", diff(R(1, ui_roll=30.0), R(1)) > 2e-3)
        check("moving drops move", diff(R(14, frame=48, ui_patMove=0.5), R(14, ui_patMove=0.5)) > 1e-3)
        moving, still = diff(R(14, frame=48, ui_patMove=0.5), R(14, ui_patMove=0.5)), diff(R(14, frame=48, ui_patMove=0.0), R(14, ui_patMove=0.0))
        check("still drops only change by sampling noise", still < moving / 3, f"{still:.1e} vs moving {moving:.1e}")

        shapes = [R(1, ui_fshape=k, ui_hole=0.5 if k == 9 else 0.0) for k in range(16)]   # a ghost ring needs its clear centre
        gaps = [(diff(shapes[i], shapes[j]), i, j) for i in range(16) for j in range(i)]
        g = min(gaps)
        check("16 filter shapes all differ", g[0] > 2e-3, f"closest {g[1]} and {g[2]}: {g[0]:.4f}")
        flat = [k for k in range(16) if diff(shapes[k], img) < 3e-3]
        check("every filter shape changes the picture", not flat, str(flat))

    if part in ("all", "sheet"):
        out = ROOT / "test_output"
        out.mkdir(exist_ok=True)
        tiles = [H.to8(img, W, HH, 2)] + [H.to8(H.render(text[n], img, W, HH, ui_quality=2)[0], W, HH, 2) for n in text]
        tw, th = W // 2, HH // 2
        while len(tiles) % 3:
            tiles.append(bytes(tw * th * 3))
        rows = len(tiles) // 3
        sheet = b"".join(tiles[r * 3 + c][y * tw * 3:(y + 1) * tw * 3] for r in range(rows) for y in range(th) for c in range(3))
        H.save_png(out / "filters.png", sheet, tw * 3, th * rows)
        print("sheet", out / "filters.png")

    print("\n" + part + ": " + ("ALL PASSED" if not fails else f"{len(fails)} FAILED: {fails}"))
    return bool(fails)


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:2]))
