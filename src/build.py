"""Generates one self-contained .dctl per preset from bullur.template.dctl."""
import re
from pathlib import Path

import dctl_expand

ROOT = Path(__file__).resolve().parent.parent
SHAPES = dict(lens=0, split=1, cyl=2, cone=3, kaleido=4, strips=5, wedge=6, prism=7, ball=8, pane=9,
              diamond=10, rod=11, cube=12, tube=13)

BASE = dict(shape=0, size=0.8, thick=0.12, curve=0.12, facets=6, core=0.3, hole=0.0,
            posX=0.0, posY=0.0, dist=1.2, tiltX=0.0, tiltY=0.0, roll=0.0,
            ior=1.5, disp=0.3, fstop=8.0, focus=0.0, frost=0.0, boost=0.3,
            pattern=0, patAmt=0.3, patNum=12.0, light=0.0,
            mat=0, blades=0, squeeze=1.0, smudge=0.0, film=0.0, filmNm=420.0, ghost=0.0,
            patMove=0.0, shutter=0.5, mist=0.0, mistR=0.35,
            count=1, layout=0, spacing=1.1, arrAngle=0.0, arrRoll=0.0, scatter=0.0, arrDepth=0.0,
            mode=1, fshape=0, fstr=1.0, fcount=8.0, fvar=0.0)

# Lens filter looks: thin glass held just in front of the lens (Glass Distance x 0.25).
FILTER = dict(mode=0, dist=3.2, fstop=5.6, disp=0.3, boost=0.3)
FILTERS = {
    "Bullur F01 Fluted Glass": dict(fshape=0, fcount=7.0, fstr=0.8),
    "Bullur F02 Multi Image": dict(fshape=1, fcount=4.5, fstr=0.9),
    "Bullur F03 Honeycomb": dict(fshape=2, fcount=5.0, fstr=0.9),
    "Bullur F04 Faceted Dome": dict(fshape=3, fcount=6.0, fstr=0.9, fvar=0.3),
    "Bullur F05 Gem Facets": dict(fshape=4, fcount=8.0, fstr=0.8, disp=0.6, boost=0.8),
    "Bullur F06 Radial Facets": dict(fshape=5, fcount=7.0, fstr=0.8),
    "Bullur F07 Cone Halo": dict(fshape=6, hole=0.55, fstr=1.0, fstop=2.8, disp=0.5, boost=0.6),
    "Bullur F08 Spherical Ring": dict(fshape=7, hole=0.5, fstr=0.9, fstop=2.8),
    "Bullur F09 Ripple Rings": dict(fshape=8, hole=0.35, fcount=6.0, fstr=0.7, patMove=0.2),
    "Bullur F10 Ghost Ring": dict(fshape=9, hole=0.6, fcount=6.0, fstr=1.0, ghost=2.0),
    "Bullur F11 Stretch Bar": dict(fshape=10, fstr=1.0, fstop=4.0),
    "Bullur F12 Half Ghost": dict(fshape=11, fstr=1.0, fstop=2.8, posX=0.2),
    "Bullur F13 Split Diopter": dict(fshape=12, fstr=0.6, fstop=2.8),
    "Bullur F14 Water Beads": dict(fshape=13, fcount=5.0, fstr=1.5, mat=5, dist=6.0),
    "Bullur F15 Melted Glass": dict(fshape=14, fcount=2.5, fstr=0.5, patMove=0.1, disp=0.4),
    "Bullur F16 Vaseline Edges": dict(fshape=15, hole=0.5, fstr=0.8, fstop=4.0),
}

PRESETS = {
    **{n: {**FILTER, **v} for n, v in FILTERS.items()},
    "Bullur 00 Glass": {},
    "Bullur 01 Split Diopter": dict(shape="split", size=1.8, curve=0.5, posX=0.1, fstop=2.8, disp=0.2, boost=0.0),
    "Bullur 02 Halo Cone": dict(shape="cone", size=0.95, curve=0.7, hole=0.25, fstop=8.0, disp=0.5, boost=0.8),
    "Bullur 03 Kaleido": dict(shape="kaleido", size=1.4, curve=0.35, facets=6, core=0.4, fstop=5.6, disp=0.3),
    "Bullur 04 Linear Ghost": dict(shape="strips", size=1.6, curve=0.5, facets=5, fstop=5.6, disp=0.25),
    "Bullur 05 Prism Bar": dict(shape="prism", size=0.6, posX=-0.75, tiltY=20.0, roll=8.0, fstop=5.6, disp=0.7, boost=0.6, light=0.5),
    "Bullur 06 Crystal Ball": dict(shape="ball", size=0.55, posX=0.35, posY=-0.2, fstop=8.0, disp=0.25, light=2.0),
    "Bullur 07 Streak Ring": dict(shape="lens", size=0.85, curve=0.9, thick=0.05, hole=0.25, ior=1.7, fstop=8.0, disp=0.5, boost=1.0),
    "Bullur 08 Ribbed Pane": dict(shape="pane", size=1.3, curve=0.1, core=0.9, pattern=1, patAmt=0.4, patNum=16.0, fstop=5.6, disp=0.2),
    "Bullur 09 Liquid Dream": dict(shape="pane", size=1.6, curve=0.05, core=0.9, pattern=2, patAmt=0.25, patNum=5.0, fstop=2.0, disp=0.6, boost=0.8),
    "Bullur 10 Anamorphic Streak": dict(shape="cyl", size=1.5, curve=-0.6, fstop=2.8, disp=0.4, boost=1.0),
    "Bullur 11 Brilliant": dict(shape="diamond", size=0.75, mat=7, tiltX=12.0, tiltY=18.0, fstop=11.0, disp=0.5, light=0.12, boost=1.2),
    "Bullur 12 Crystal Rod": dict(shape="rod", size=0.75, mat=2, roll=20.0, tiltY=12.0, fstop=8.0, disp=0.35, ghost=2.0, boost=0.8),
    "Bullur 13 Glass Cube": dict(shape="cube", size=0.75, mat=1, tiltX=24.0, tiltY=38.0, fstop=11.0, disp=0.4, ghost=3.0, light=0.06),
    "Bullur 14 Glass Tube": dict(shape="tube", size=1.1, mat=1, core=0.7, roll=72.0, fstop=8.0, disp=0.4, light=0.6),
    "Bullur 15 Rain Window": dict(shape="pane", size=2.2, curve=0.02, core=0.95, mat=5, pattern=3, patAmt=0.8, patNum=11.0, patMove=0.5, fstop=11.0, disp=0.15, smudge=0.25),
    "Bullur 16 Cracked Glass": dict(shape="pane", size=2.2, curve=0.02, core=0.95, mat=1, pattern=4, patAmt=0.3, patNum=14.0, fstop=11.0, disp=0.5),
    "Bullur 17 Hammered Glass": dict(shape="pane", size=2.2, curve=0.02, core=0.95, mat=1, pattern=5, patAmt=0.5, patNum=18.0, fstop=8.0, disp=0.3),
    "Bullur 18 Fresnel Lens": dict(shape="lens", size=1.1, curve=0.1, pattern=6, patAmt=0.45, patNum=14.0, fstop=8.0, disp=0.6, boost=0.8),
    "Bullur 19 Iridescent": dict(shape="kaleido", size=1.2, curve=0.45, facets=7, core=0.35, film=0.9, filmNm=520.0, fstop=8.0, disp=0.5, boost=0.6, light=1.0),
    "Bullur 21 Prism Row": dict(shape="prism", size=0.35, count=4, spacing=1.0, arrRoll=12.0, tiltY=24.0, mat=2, fstop=8.0, disp=0.5, boost=0.8, ghost=1.0),
    "Bullur 22 Crystal Ring": dict(shape="ball", size=0.18, count=6, layout=1, spacing=1.25, fstop=11.0, mat=1, disp=0.3, light=1.5, boost=0.6),
    "Bullur 23 Floating Shards": dict(shape="wedge", size=0.5, curve=0.7, thick=0.08, count=6, layout=2, scatter=0.8, spacing=1.0, fstop=11.0, mat=2, disp=0.5, ghost=1.5, boost=0.8, light=0.3),
    "Bullur 24 Double Diopter": dict(shape="lens", size=0.6, curve=0.35, count=2, spacing=0.95, fstop=4.0, disp=0.25),
    "Bullur 20 Dream Mist": dict(shape="cone", size=1.5, curve=0.3, hole=0.35, fstop=4.0, disp=0.6, boost=1.0, frost=0.25, mist=0.6, mistR=0.45),
}

INT_KEYS = {"shape", "facets", "pattern", "mat", "blades", "count", "layout", "mode", "fshape"}


def render(name):
    vals = {**BASE, **PRESETS[name]}
    if isinstance(vals["shape"], str):
        vals["shape"] = SHAPES[vals["shape"]]
    text = (ROOT / "src" / "bullur.template.dctl").read_text(encoding="ascii")
    text = text.replace("@@PRESET@@", "[" + name + "]")
    for k, v in vals.items():
        text = text.replace(f"@@{k}@@", str(int(v)) if k in INT_KEYS else repr(float(v)))
    left = re.findall(r"@@\w+@@", text)
    if left:
        raise SystemExit(f"unfilled placeholders in {name}: {left}")
    return text


if __name__ == "__main__":
    out = ROOT / "Bullur"
    out.mkdir(exist_ok=True)
    for name in PRESETS:
        (out / f"{name}.dctl").write_text(dctl_expand.expand(render(name)), encoding="ascii", newline="\n")
    print(len(PRESETS), "files ->", out.name)
