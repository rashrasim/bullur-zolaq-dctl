"""Generates one self-contained .dctl per preset from zolaq.template.dctl."""
import re
from pathlib import Path

import dctl_expand

ROOT = Path(__file__).resolve().parent.parent

BASE = dict(squeeze=2.0, group=0, focusM=3.0,
            barX=0.25, barY=0.1, bar4=0.0, cyl=0.0, mumps=0.3, breath=0.5,
            defocus=0.0, mode=0, fx=0.0, fy=0.0, fs=0.5,
            astig=0.15, edge=0.35, cat=0.4, ring=0.2, boost=0.5,
            caL=0.15, caA=0.2,
            thresh=0.6, streak=0.5, sLen=0.35, sThick=1.0, coat=0, ghost=0.3, glow=0.1, veil=0.1, vig=0.25, bars=0,
            curv=0.0, onion=0.0, fringe=0.0, sLines=1, sGap=5.0, sCore=0.0, sRain=0.0, cghost=0.0, lamp=0.0, lx=0.6, ly=0.5,
            char=0, coatNm=620.0, sens=0.35)

PRESETS = {
    "Zolaq 00 Anamorphic 2x": {},
    "Zolaq 01 Clean 1.5x": dict(squeeze=1.5, barX=0.1, barY=0.04, mumps=0.0, breath=0.25, astig=0.05, edge=0.12, cat=0.25, ring=0.0,
                               caL=0.05, caA=0.08, streak=0.2, ghost=0.1, glow=0.0, veil=0.0, vig=0.1),
    "Zolaq 02 Vintage Blue": dict(barX=0.5, barY=0.2, bar4=-0.15, mumps=0.8, breath=1.0, astig=0.35, edge=0.7, cat=0.6, ring=0.45,
                                 caL=0.4, caA=0.45, streak=0.9, sLen=0.6, ghost=0.8, glow=0.3, veil=0.35, vig=0.45),
    "Zolaq 03 Vintage Amber": dict(barX=0.4, barY=0.15, mumps=0.6, breath=0.9, astig=0.3, edge=0.6, cat=0.5, ring=0.3,
                                  caL=0.3, caA=0.35, streak=0.8, sLen=0.5, coat=1, ghost=0.7, glow=0.35, veil=0.4, vig=0.4),
    "Zolaq 04 Night Streak": dict(thresh=0.45, streak=1.8, sLen=1.0, sThick=1.4, ghost=1.2, glow=0.2, veil=0.15),
    "Zolaq 05 Wide Barrel": dict(barX=0.8, barY=0.35, bar4=0.1, cyl=0.6, edge=0.5, vig=0.4, caL=0.3),
    "Zolaq 06 Oval Bokeh Portrait": dict(defocus=0.45, mode=1, fy=0.1, fs=0.45, cat=0.7, ring=0.35, boost=1.2, focusM=1.5, streak=0.35),
    "Zolaq 07 Full Defocus": dict(defocus=0.6, cat=0.6, ring=0.3, boost=1.5, streak=0.3),
    "Zolaq 08 Close Focus Mumps": dict(focusM=0.7, mumps=1.4, breath=1.2, edge=0.5, defocus=0.3, mode=1, fs=0.55, fy=0.1),
    "Zolaq 09 Rear Zoom": dict(group=1, barX=0.1, barY=0.1, mumps=0.1, breath=0.2, cat=0.2, streak=0.12, sLen=0.15, ghost=0.4, defocus=0.35, mode=1, fs=0.6, fy=0.1),
    "Zolaq 10 Depth From Alpha": dict(depth=True, defocus=0.5, mode=2, cat=0.6, ring=0.3, boost=1.0),
    "Zolaq 11 Rainbow Streak": dict(thresh=0.5, streak=1.1, sLen=0.9, sThick=1.6, sLines=3, sGap=5.0, sCore=0.7, sRain=0.9, coat=2, ghost=0.7, cghost=0.8, glow=0.2, veil=0.1),
    "Zolaq 12 Headlight Lines": dict(thresh=0.5, streak=1.2, sLen=0.8, sThick=0.9, sLines=7, sGap=7.0, sCore=0.6, ghost=0.5, cghost=1.6, glow=0.25, veil=0.2),
    "Zolaq 13 Off Frame Lamp": dict(lamp=1.6, lx=1.12, ly=0.55, streak=0.8, sLen=0.8, sLines=3, sCore=0.4, sRain=0.25, ghost=1.6, cghost=1.0, glow=0.25, veil=0.5, vig=0.35),
    "Zolaq 14 Curved Field": dict(defocus=0.3, mode=1, fs=0.35, curv=0.9, astig=0.4, cat=0.9, ring=0.5, boost=1.3, fringe=0.5, edge=0.6, barX=0.45, barY=0.15, streak=0.4),
    "Zolaq 15 Textured Ovals": dict(defocus=0.75, cat=0.5, ring=0.45, onion=0.8, fringe=0.7, boost=1.6, caA=0.35, streak=0.35, thresh=0.5),
    # Traced Lens: numbers follow two published lens prescriptions traced ray by ray (docs/ZOLAQ_PLAN.md)
    "Zolaq 16 Traced Night": dict(char=1, thresh=0.55, streak=1.1, sLen=0.5, sThick=1.0, coat=4, coatNm=690.0, sens=0.35, ghost=0.6, cghost=0.5, glow=0.2, veil=0.2, barX=0.27, barY=0.17,
                                  mumps=1.0, breath=1.0, focusM=5.0, curv=0.25, edge=0.4, cat=0.6, ring=-0.45, vig=0.4),
    "Zolaq 17 Traced Close Up": dict(char=1, defocus=0.45, mode=1, fy=0.15, fs=0.45, focusM=1.2, mumps=1.0, breath=1.0, curv=0.35, edge=0.6, cat=0.7, ring=-0.45, boost=1.2, fringe=0.3,
                                     barX=0.27, barY=0.17, streak=0.4, coat=4, coatNm=690.0, sens=0.2, ghost=0.3, vig=0.4),
    "Zolaq 18 Traced Clean Modern": dict(char=1, barX=0.36, barY=0.3, mumps=0.0, breath=0.0, astig=0.05, curv=0.1, edge=0.15, cat=0.5, ring=-0.25, caL=0.05, caA=0.1, streak=0.2, sLen=0.4,
                                         coat=4, coatNm=550.0, sens=0.12, ghost=0.15, glow=0.0, veil=0.0, vig=0.25),
    "Zolaq 19 Traced Against Light": dict(char=1, lamp=1.4, lx=0.75, ly=0.45, streak=0.8, sLen=0.5, sCore=0.3, coat=4, coatNm=660.0, sens=0.5, ghost=1.6, cghost=0.8, glow=0.3, veil=0.6, barX=0.27, barY=0.17,
                                          curv=0.25, edge=0.4, cat=0.6, ring=-0.45, vig=0.4),
    "Zolaq 20 Traced Uncoated": dict(char=1, thresh=0.6, streak=1.2, sLen=0.6, sThick=1.2, coat=2, sens=0.5, ghost=1.3, cghost=1.0, glow=0.25, veil=0.4, barX=0.27, barY=0.17, mumps=1.0, breath=1.0,
                                     curv=0.4, edge=0.7, cat=0.7, ring=-0.5, vig=0.5),
}
INT_KEYS = {"char", "group", "mode", "coat", "bars", "sLines"}

RGB_SIG = "__DEVICE__ float3 transform(int p_Width, int p_Height, int p_X, int p_Y, G_TEXPARAMS)"
RGBA_SIG = "__DEVICE__ float4 transform(int p_Width, int p_Height, int p_X, int p_Y, __TEXTURE__ p_TexR, __TEXTURE__ p_TexG, __TEXTURE__ p_TexB, __TEXTURE__ p_TexA)"

DEPTH_UI = """DEFINE_UI_PARAMS(ui_dFocus, Depth In Focus, DCTLUI_SLIDER_FLOAT, 0.5, 0.0, 1.0, 0.005)
DEFINE_UI_PARAMS(ui_dRange, Depth Range, DCTLUI_SLIDER_FLOAT, 0.5, 0.02, 1.0, 0.01)
DEFINE_UI_PARAMS(ui_dInv, White Is Near, DCTLUI_CHECK_BOX, 1)"""
DEPTH_D = """    const float2 dp = z_toPx(L, m.x, m.y);
    const float dSign = ui_dInv ? -1.0f : 1.0f;
    if (ui_mode == FM_DEPTH)
        D = ui_defocus * _clampf(dSign * (G_DEPTH(max(0, min((int)_floorf(dp.x + 0.5f), p_Width - 1)), max(0, min((int)_floorf(dp.y + 0.5f), p_Height - 1)), p_Height) - ui_dFocus) / ui_dRange, -1.0f, 1.0f);
"""
DEPTH_W = """        if (ui_mode == FM_DEPTH && !sharp)                  // sharp things must not smear into the blur
        {
            const float2 dq = z_toPx(L, qx, qy);
            const float ds = ui_defocus * _clampf(dSign * (G_DEPTH(max(0, min((int)_floorf(dq.x + 0.5f), p_Width - 1)), max(0, min((int)_floorf(dq.y + 0.5f), p_Height - 1)), p_Height) - ui_dFocus) / ui_dRange, -1.0f, 1.0f);
            w *= 0.002f + g_smooth(0.1f, 0.8f, _fabs(ds) / _fmaxf(_fabs(D), 1.0e-4f));
        }
"""


def common():
    """Random numbers and transfer curves are shared with the Bullur template."""
    t = (ROOT / "src" / "bullur.template.dctl").read_text(encoding="ascii")
    cut = lambda a, b: t[t.index(a):t.index(b)]
    return cut("__DEVICE__ float g_frac", "typedef struct { float3 x, y, z; } GBasis;") + cut("// ------------------------------------------------------ transfer", "// --------------------------------------------------------- glass geometry")


def render(name, fuse=False):
    """fuse=True: depth blocks on, RGB entry point; the Fuse host supplies G_DEPTH."""
    vals = {**BASE, **PRESETS[name]}
    depth = vals.pop("depth", False) or fuse
    alpha = depth and not fuse
    text = (ROOT / "src" / "zolaq.template.dctl").read_text(encoding="ascii")
    ret = (lambda c: f"make_float4({c}.x, {c}.y, {c}.z, _tex2D(p_TexA, p_X, p_Y))") if alpha else (lambda c: c)
    blocks = {
        "PRESET": f"[{name}]", "COMMON": common(), "SIGNATURE": RGBA_SIG if alpha else RGB_SIG,
        "ALPHA_MODE": "DEFINE_DCTL_ALPHA_MODE_STRAIGHT\n#define G_DEPTH(x, y, h) _tex2D(p_TexA, x, y)" if alpha else "",
        "FM_ENUM": ", FM_DEPTH" if depth else "", "FM_LABEL": ", Depth In Alpha" if depth else "",
        "DEPTH_UI": DEPTH_UI if depth else "", "DEPTH_D": DEPTH_D if depth else "", "DEPTH_W": DEPTH_W if depth else "",
        "BLACK": "make_float4(0.0f, 0.0f, 0.0f, 1.0f)" if alpha else "make_float3(0.0f, 0.0f, 0.0f)",
        "GRID": ret("gc"), "FOCUS": ret("fc"), "RESULT": ret("fin"),
    }
    for k, v in blocks.items():
        text = text.replace(f"@@{k}@@", v)
    for k, v in vals.items():
        text = text.replace(f"@@{k}@@", str(int(v)) if k in INT_KEYS else repr(float(v)))
    left = re.findall(r"@@\w+@@", text)
    if left:
        raise SystemExit(f"unfilled placeholders in {name}: {left}")
    return text


if __name__ == "__main__":
    out = ROOT / "Zolaq"
    out.mkdir(exist_ok=True)
    for name in PRESETS:
        (out / f"{name}.dctl").write_text(dctl_expand.expand(render(name)), encoding="ascii", newline="\n")
    print(len(PRESETS), "files ->", out.name)
