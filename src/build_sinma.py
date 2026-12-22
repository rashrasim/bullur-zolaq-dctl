"""Generates one self-contained transition .dctl per preset from sinma.template.dctl."""
import re
from pathlib import Path

import build_zolaq

ROOT = Path(__file__).resolve().parent.parent

PULL, EDGE, SPEC = 0, 1, 2
HIT, SOFT, LATE = 0, 1, 2

BASE = dict(mode=PULL, str=0.6, dir=6.0, curve=HIT, len=8, rain=0.65, ax=0.45, ay=0.6, bx=0.5, by=0.6,
            pLen=1.0, pSoft=0.35, band=9.0, bandC=1.0, bandH=0.0, hi=0.4, ret=0,
            gW=0.4, gBend=0.42, gSoft=0.35, gLit=0.5, gNum=1,
            sDelay=0.95, sSpread=0.37, sFace=0.35,
            neg=2, negP=0, negM=1.0, flash=0.0, seed=0)

_EDGE = dict(mode=EDGE, dir=166.0, neg=0, rain=0.35)
_SPEC = dict(mode=SPEC, dir=-8.0, neg=0, rain=1.0)

PRESETS = {
    "Sinma 00 Signature": {},
    "Sinma 01 Quick Hit": dict(len=4, str=0.5, neg=0, band=7.0, rain=0.25),
    "Sinma 02 Vertical Drop": dict(dir=-82.0, pLen=1.15, band=12.0, neg=0, ay=0.62, by=0.62),
    "Sinma 03 Long Breath": dict(len=20, curve=SOFT, str=0.42, neg=0, bandC=0.6, pSoft=0.7, rain=0.5),
    "Sinma 04 Light Tails": dict(len=10, hi=2.4, pLen=1.35, neg=0, rain=0.6, band=16.0),
    "Sinma 05 Glass Passes": dict(_EDGE, len=12),
    "Sinma 06 Thin Edge": dict(_EDGE, len=8, gW=0.16, gBend=0.25, gSoft=0.2, dir=172.0),
    "Sinma 07 Two Glasses": dict(_EDGE, len=16, gNum=2, gW=0.26, dir=160.0),
    "Sinma 08 Color Cut": dict(_SPEC, len=10),
    "Sinma 09 Spectrum Breath": dict(_SPEC, len=24, curve=SOFT, sSpread=0.22, sDelay=1.3, sFace=0.55),
    "Sinma 10 Title Entry": dict(len=6, dir=0.0, str=0.7, ax=0.1, bx=0.9, ay=0.5, by=0.5, pSoft=0.8, band=20.0),
    "Sinma 11 Clean Pull": dict(len=6, rain=0.0, neg=0, hi=0.0),
}
INT_KEYS = {"mode", "curve", "len", "ret", "gNum", "neg", "negP", "seed"}

FROM_TO = ("__TEXTURE__ p_FromTexR, __TEXTURE__ p_FromTexG, __TEXTURE__ p_FromTexB, __TEXTURE__ p_FromTexA, "
           "__TEXTURE__ p_ToTexR, __TEXTURE__ p_ToTexG, __TEXTURE__ p_ToTexB, __TEXTURE__ p_ToTexA")
ARGS = FROM_TO.replace("__TEXTURE__ ", "")
SIG = "__DEVICE__ float4 transition(int p_Width, int p_Height, int p_X, int p_Y, " + FROM_TO + ")"
FUSE_SIG = "__DEVICE__ float4 transition(int p_Width, int p_Height, int p_X, int p_Y, G_TEXPARAMS)"


def render(name, fuse=False):
    """fuse=True keeps the texture macros, which the Fuse host defines."""
    vals = {**BASE, **PRESETS[name]}
    assert set(vals) == set(BASE), name
    text = (ROOT / "src" / "sinma.template.dctl").read_text(encoding="ascii")
    for k, v in {"PRESET": f"[{name}]", "COMMON": build_zolaq.common(), "SIGNATURE": FUSE_SIG if fuse else SIG}.items():
        text = text.replace(f"@@{k}@@", v)
    for k, v in vals.items():
        assert f"@@{k}@@" in text, k
        text = text.replace(f"@@{k}@@", str(int(v)) if k in INT_KEYS else repr(float(v)))
    left = re.findall(r"@@\w+@@", text)
    if left:
        raise SystemExit(f"unfilled placeholders in {name}: {left}")
    if not fuse:                    # Resolve reads the signature as text, so no macros in it (see dctl_expand.py)
        text = text.replace("G_TEXPARAMS", FROM_TO).replace("G_TEXARGS", ARGS)
        text = text.replace("#define G_PROGRESS TRANSITION_PROGRESS\n", "").replace("G_PROGRESS", "TRANSITION_PROGRESS")       # the keyword stands in the entry point itself, as in Resolve's sample
        assert text.count("transition(int") == 1 and "transform" not in text and text.count("TRANSITION_PROGRESS") == 1
    return text


if __name__ == "__main__":
    out = ROOT / "Sinma"
    out.mkdir(exist_ok=True)
    for name in PRESETS:
        (out / f"{name}.dctl").write_text(render(name), encoding="ascii", newline="\n")
    print(len(PRESETS), "files ->", out.name)
