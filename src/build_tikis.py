"""Generates one self-contained .dctl per preset from tikis.template.dctl."""
import re
from pathlib import Path

import build_zolaq
import dctl_expand

ROOT = Path(__file__).resolve().parent.parent

BASE = dict(choke=0.3, soft=0.6, fix=0.7, blur=0.0, wrap=0.6, reach=0.06, back=0.3, air=0.0,
            shd=0.0, shX=0.03, shY=-0.03, shS=0.05, grain=0.0, gx=-0.8, gy=0.75, gSize=96.0)

PRESETS = {
    "Tikis 00 Natural Join": {},
    "Tikis 01 Bright Window Behind": dict(wrap=1.6, reach=0.14, back=0.2, air=0.03),
    "Tikis 02 Night Street": dict(wrap=0.8, reach=0.09, back=0.7, blur=0.4),
    "Tikis 03 Haze Between": dict(air=0.1, blur=0.9, soft=0.9, wrap=0.7, reach=0.12),
    "Tikis 04 Hair And Fine Edges": dict(choke=0.0, soft=0.0, fix=1.0, wrap=0.8, reach=0.05),
    "Tikis 05 Hard Object": dict(choke=0.6, soft=0.4, fix=0.6, wrap=0.35, reach=0.04),
    "Tikis 06 Far Away Insert": dict(blur=2.2, air=0.25, wrap=0.4, reach=0.08, choke=0.8),
    "Tikis 07 Screen Replacement": dict(choke=0.2, soft=1.0, fix=0.3, wrap=0.15, back=1.2, reach=0.1, blur=0.5),
    "Tikis 08 Sky Replacement": dict(choke=0.0, soft=0.7, fix=0.6, wrap=0.0, back=1.6, reach=0.12),
    "Tikis 09 Standing On Ground": dict(shd=0.45, shX=0.04, shY=-0.02, shS=0.04, wrap=0.6),
    "Tikis 10 Sign On Wall": dict(choke=0.0, soft=0.9, fix=0.0, blur=0.9, wrap=0.1, back=0.0, air=0.02),
    "Tikis 11 Grain Only": dict(choke=0.0, soft=0.0, fix=0.0, wrap=0.0, back=0.0, grain=1.0),
}
INT_KEYS = set()

PARAMS = "__TEXTURE__ p_TexR, __TEXTURE__ p_TexG, __TEXTURE__ p_TexB, __TEXTURE__ p_TexA"
ARGS = PARAMS.replace("__TEXTURE__ ", "")
TWO_UI = "DEFINE_UI_PARAMS(ui_prem, Insert Colors, DCTLUI_COMBO_BOX, 1, { CU_STRAIGHT, CU_PREMULT }, { Straight, Premultiplied })"


def render(name, fuse=False):
    """fuse=True: two pictures and the texture macros, which the Fuse host defines."""
    vals = {**BASE, **PRESETS[name]}
    assert set(vals) == set(BASE), name
    text = (ROOT / "src" / "tikis.template.dctl").read_text(encoding="ascii")
    ret = (lambda a, b, c: f"make_float3({a}, {b}, {c})") if fuse else (lambda a, b, c: f"make_float4({a}, {b}, {c}, _tex2D(p_TexA, p_X, p_Y))")
    blocks = {
        "PRESET": f"[{name}]", "COMMON": build_zolaq.common(), "TWO_UI": TWO_UI if fuse else "",
        "ALPHA_MODE": "" if fuse else "DEFINE_DCTL_ALPHA_MODE_STRAIGHT",
        "SIGNATURE": build_zolaq.RGB_SIG if fuse else build_zolaq.RGBA_SIG,
        "GRAIN": ret("0.5f + 8.0f * g.x", "0.5f + 8.0f * g.y", "0.5f + 8.0f * g.z"),
        "MASK": ret("box ? 1.0f : 0.9f * A", "box ? 0.4f : 0.9f * A", "box ? 0.1f : 0.9f * A"),
        "RESULT": ret("fin.x", "fin.y", "fin.z"),
    }
    for k, v in blocks.items():
        text = text.replace(f"@@{k}@@", v)
    for k, v in vals.items():
        assert f"@@{k}@@" in text, k
        text = text.replace(f"@@{k}@@", repr(float(v)))
    left = re.findall(r"@@\w+@@", text)
    if left:
        raise SystemExit(f"unfilled placeholders in {name}: {left}")
    if not fuse:                    # Resolve reads the signature as text, so no macros in it (see dctl_expand.py)
        text = re.sub(r"^#define G_TEX(PARAMS|ARGS) .*\n", "", text, flags=re.M).replace("G_TEXPARAMS", PARAMS).replace("G_TEXARGS", ARGS)
        dctl_expand.check(text)
    return text


if __name__ == "__main__":
    out = ROOT / "Tikis"
    out.mkdir(exist_ok=True)
    for name in PRESETS:
        (out / f"{name}.dctl").write_text(render(name), encoding="ascii", newline="\n")
    print(len(PRESETS), "files ->", out.name)