"""Generates one self-contained .dctl per preset from duman.template.dctl."""
import re
from pathlib import Path

import build_zolaq
import dctl_expand

ROOT = Path(__file__).resolve().parent.parent

SUN, LAMP, BEAM = 0, 1, 2
OPEN = {k: i for i, k in enumerate(("none", "window", "blinds", "leaves", "clouds", "slits", "holes", "fan"))}
ICE, CORONA, BOW = 1, 2, 3
WHITE = (1.0, 1.0, 1.0)

BASE = dict(type=SUN, lx=0.55, ly=0.75, auto=0, ldist=12.0, int=1.0, kelvin=5200.0, lightC=WHITE,
            aimX=0.0, aimY=-0.6, aimD=8.0, cone=30.0, coneS=0.35,
            gobo=0, gScale=1.0, gSoft=0.3, gRot=0.0, gMove=0.3,
            shaft=0.6, shLen=0.7, shSoft=0.35, thresh=0.35,
            dens=0.35, g=0.6, ext=0.7, amb=0.4, ambM=0.8, fogC=WHITE, rayl=0.25, air=0, dsz=1.2, vis=200.0, ms=1.0, hgt=30.0,
            nAmt=0.35, nSize=2.0, wind=0.25, turb=0.4, diff=0.2, halo=0.3,
            optic=0, optA=1.0, drop=12.0,
            dust=0.0, dNum=1.0, dSize=1.0, dFocus=2.5,
            depth=0, near=2.0, far=40.0, mm=35.0, hor=-0.2, camH=1.6, roll=0.65)

PRESETS = {
    "Duman 00 Morning Haze": {},
    "Duman 01 Tall Windows": dict(depth=1, lx=-1.35, ly=1.15, gobo="window", gScale=1.0, gSoft=0.1, gMove=0.0, int=6.5, kelvin=4100.0, dens=0.5, g=0.45, shaft=0.0,
                                  nAmt=0.45, nSize=1.2, wind=0.12, far=9.0, near=2.5, dust=0.8, amb=0.12, ext=0.8),
    "Duman 02 Forest Rays": dict(lx=0.25, ly=1.15, gobo="leaves", gScale=1.3, gSoft=0.3, int=2.6, kelvin=4700.0, dens=0.40, g=0.5, shaft=0.35, amb=0.12,
                                 nAmt=0.4, far=30.0, fogC=(0.96, 1.0, 0.9), dust=0.5),
    "Duman 03 Broken Clouds": dict(lx=-0.35, ly=1.25, gobo="clouds", gScale=5.0, gSoft=0.45, int=1.6, kelvin=5000.0, dens=0.17, g=0.45, shaft=0.3, amb=0.15, far=90.0, nAmt=0.2, nSize=8.0, camH=6.0),
    "Duman 04 Noir Blinds": dict(depth=1, lx=1.45, ly=0.8, gobo="blinds", gScale=1.6, gSoft=0.08, gMove=0.0, gRot=0.0, int=8.0, kelvin=5600.0, dens=0.7, g=0.35, shaft=0.0,
                                 nAmt=0.75, nSize=0.9, wind=0.08, turb=0.6, far=4.5, near=2.0, amb=0.15, ext=0.7, rayl=0.1),
    "Duman 05 Street Lamp Fog": dict(depth=1, type=LAMP, lx=0.45, ly=0.62, ldist=7.0, int=2.2, kelvin=2300.0, dens=0.56, g=0.55, shaft=0.0, nAmt=0.45, nSize=1.8, wind=0.35,
                                     amb=0.35, halo=0.8, diff=0.45, rayl=0.35, far=30.0),
    "Duman 06 Stage Beam": dict(depth=1, type=BEAM, lx=-0.65, ly=1.25, ldist=9.0, aimX=0.25, aimY=-0.7, aimD=7.0, cone=17.0, coneS=0.25, int=5.5, kelvin=6200.0, dens=0.42, g=0.3, shaft=0.0,
                                nAmt=0.7, nSize=1.1, wind=0.2, turb=0.7, amb=0.12, far=16.0, dust=0.5),
    "Duman 07 Film Projector": dict(depth=1, type=BEAM, lx=0.42, ly=0.5, ldist=11.0, aimX=0.2, aimY=0.1, aimD=1.2, cone=30.0, coneS=0.15, gobo="holes", gScale=0.42, gSoft=0.25, gMove=1.0,
                                    int=2.4, kelvin=5800.0, dens=0.46, g=0.6, shaft=0.0, nAmt=0.7, nSize=0.8, turb=0.8, amb=0.08, far=24.0, dust=1.0),
    "Duman 08 Ground Mist": dict(int=0.9, dens=0.85, hgt=0.45, g=0.35, shaft=0.15, nAmt=0.9, nSize=1.6, wind=0.45, turb=0.6, kelvin=6500.0, camH=1.5, hor=0.0, amb=0.8, far=30.0),
    "Duman 09 Golden Dust": dict(lx=0.75, ly=0.7, int=1.9, kelvin=3000.0, dens=0.30, g=0.6, shaft=0.6, dust=2.6, dNum=1.4, nAmt=0.3, amb=0.3),
    "Duman 10 Moonlight": dict(lx=-0.6, ly=0.95, gobo="clouds", gScale=3.0, int=0.9, kelvin=9500.0, lightC=(0.72, 0.86, 1.0), dens=0.36, g=0.6, shaft=0.4, thresh=0.2, amb=0.25,
                               rayl=0.6, nAmt=0.5, nSize=3.0, ext=0.8),
    "Duman 11 Thick Fog": dict(int=0.25, dens=0.78, g=0.4, shaft=0.3, nAmt=0.3, nSize=5.0, amb=1.5, diff=0.9, halo=1.4, far=35.0, near=2.0, rayl=0.15),
    "Duman 12 Neon Haze": dict(int=0.0, dens=0.5, shaft=0.0, amb=0.7, ambM=1.0, halo=2.6, diff=0.5, nAmt=0.6, nSize=1.5, rayl=0.3),
    "Duman 13 Deep Water": dict(lx=0.1, ly=1.4, gobo="clouds", gScale=0.8, gSoft=0.3, gMove=1.5, int=2.2, kelvin=7500.0, lightC=(0.35, 0.8, 1.0), fogC=(0.18, 0.62, 0.9), dens=0.55, g=0.4,
                                shaft=0.0, nAmt=0.25, amb=0.22, ambM=0.3, diff=0.45, dust=0.9, wind=0.1, far=22.0, rayl=0.0, ext=0.9),
    "Duman 14 Ice Halo": dict(lx=0.0, ly=0.25, mm=22.0, int=0.45, kelvin=5800.0, dens=0.14, g=0.85, shaft=0.1, amb=0.2, optic=ICE, optA=7.0, nAmt=0.15, dust=0.4, far=80.0),
    "Duman 15 Rainbow Mist": dict(lx=0.0, ly=-0.9, mm=20.0, int=0.8, optic=BOW, optA=3.2, dens=0.2, g=0.1, shaft=0.0, nAmt=0.3, amb=0.5, far=80.0),
    "Duman 16 Lamp Corona": dict(lx=0.35, ly=0.35, mm=50.0, int=0.5, kelvin=6500.0, optic=CORONA, optA=7.0, drop=9.0, amb=0.2, dens=0.14, g=0.85, shaft=0.0, nAmt=0.2, far=60.0),
    "Duman 17 Turning Fan": dict(depth=1, type=LAMP, lx=0.1, ly=0.35, ldist=9.0, aimX=0.0, aimY=-0.1, aimD=1.0, cone=55.0, gobo="fan", gScale=1.0, gSoft=0.2, gMove=0.6, int=2.4, kelvin=4300.0,
                                 dens=0.52, g=0.5, shaft=0.0, nAmt=0.5, nSize=1.2, amb=0.15, far=14.0),
    "Duman 18 Old Barn": dict(depth=1, lx=1.2, ly=1.3, gobo="holes", gScale=1.1, gSoft=0.15, gMove=0.0, int=7.0, kelvin=4000.0, dens=0.45, g=0.45, shaft=0.0, nAmt=0.55, nSize=0.8, amb=0.2,
                              dust=1.6, far=14.0),
    "Duman 19 Depth From Alpha": dict(alpha=True, depth=3, dens=0.5, amb=0.8, shaft=0.8),
    # Real Droplets: density is set as visibility in metres, colour and direction follow from the particle size
    "Duman 20 Real Hazer Windows": dict(air=1, dsz=1.2, vis=110.0, depth=1, lx=-1.2, ly=0.95, gobo="window", gScale=1.0, gSoft=0.12, gMove=0.0, int=4.5, kelvin=4300.0, shaft=0.0,
                                        nAmt=0.4, nSize=1.2, wind=0.1, far=9.0, near=2.5, dust=0.6, amb=0.1, rayl=0.0, halo=0.3),
    "Duman 21 Real Street Fog": dict(air=1, dsz=10.0, vis=60.0, depth=1, type=LAMP, lx=0.45, ly=0.62, ldist=7.0, int=1.6, kelvin=2300.0, shaft=0.0, nAmt=0.35, nSize=2.5, wind=0.3,
                                     amb=0.3, halo=0.8, diff=0.45, rayl=0.0, far=30.0),
    "Duman 22 Real Smoke Beam": dict(air=1, dsz=0.4, vis=60.0, depth=1, type=BEAM, lx=-0.65, ly=1.25, ldist=9.0, aimX=0.25, aimY=-0.7, aimD=7.0, cone=17.0, coneS=0.25, int=9.0, kelvin=6200.0,
                                     shaft=0.0, nAmt=0.75, nSize=1.1, wind=0.2, turb=0.7, amb=0.08, rayl=0.0, far=16.0, dust=0.3),
    "Duman 23 Real Morning Mist": dict(air=1, dsz=8.0, vis=260.0, lx=0.45, ly=0.7, int=0.32, kelvin=4300.0, shaft=0.35, nAmt=0.3, nSize=4.0, amb=0.5, rayl=0.0, far=60.0, diff=0.25, halo=0.3),
    "Duman 24 Real Backlight Haze": dict(air=1, dsz=1.2, vis=160.0, depth=1, lx=0.15, ly=0.85, gobo="leaves", gScale=1.0, gSoft=0.25, int=0.8, kelvin=4800.0, shaft=0.2, nAmt=0.35, amb=0.1, rayl=0.0, far=25.0),
}
INT_KEYS = {"air", "type", "auto", "gobo", "optic", "depth"}

DEPTH_UI = "DEFINE_UI_PARAMS(ui_dInv, White Is Near, DCTLUI_CHECK_BOX, 1)"
DEPTH_READ = """    if (ui_depth == DP_MAP)                                 // depth maps hold 1 / distance
    {
        const float v = _clampf(G_DEPTH(p_X, p_Y, p_Height), 0.0f, 1.0f);
        zs = 1.0f / _mix(1.0f / S.farM, 1.0f / S.nearM, ui_dInv ? v : 1.0f - v);
    }
"""
SHAFT_DEPTH = """            if (ui_depth == DP_MAP)                         // with a depth map only the far distance lets the light in
            {
                const float v = G_DEPTH(max(0, min((int)_floorf(0.5f * (float)p_Width + px * S.hh), p_Width - 1)), max(0, min((int)_floorf(0.5f * (float)p_Height - py * S.hh), p_Height - 1)), p_Height);
                open *= 1.0f - g_smooth(0.05f, 0.25f, ui_dInv ? v : 1.0f - v);
            }"""


def render(name, fuse=False):
    """fuse=True: depth map on, RGB entry point; the Fuse host supplies G_DEPTH."""
    vals = {**BASE, **PRESETS[name]}
    alpha = vals.pop("alpha", False) and not fuse
    depth = alpha or fuse
    if fuse is False and not alpha:
        assert vals["depth"] < 3, name
    if isinstance(vals["gobo"], str):
        vals["gobo"] = OPEN[vals["gobo"]]
    text = (ROOT / "src" / "duman.template.dctl").read_text(encoding="ascii")
    ret = (lambda c: f"make_float4({c}.x, {c}.y, {c}.z, _tex2D(p_TexA, p_X, p_Y))") if alpha else (lambda c: c)
    blocks = {
        "PRESET": f"[{name}]", "COMMON": build_zolaq.common(), "SIGNATURE": build_zolaq.RGBA_SIG if alpha else build_zolaq.RGB_SIG,
        "ALPHA_MODE": "DEFINE_DCTL_ALPHA_MODE_STRAIGHT\n#define G_DEPTH(x, y, h) _tex2D(p_TexA, x, y)" if alpha else "",
        "DP_ENUM": ", DP_MAP" if depth else "", "DP_LABEL": ", Depth In Alpha" if depth else "",
        "DEPTH_UI": DEPTH_UI if depth else "", "DEPTH_READ": DEPTH_READ if depth else "", "SHAFT_DEPTH": SHAFT_DEPTH if depth else "",
        "DEPTHV": ret("dc"), "HAZEV": ret("tc3"), "RESULT": ret("fin"),
    }
    for k, v in blocks.items():
        text = text.replace(f"@@{k}@@", v)
    for k, v in vals.items():
        s = str(int(v)) if k in INT_KEYS else (", ".join(f"{c!r}f" for c in v) if isinstance(v, tuple) else repr(float(v)))
        assert f"@@{k}@@" in text or k == "depth", k
        text = text.replace(f"@@{k}@@", s)
    left = re.findall(r"@@\w+@@", text)
    if left:
        raise SystemExit(f"unfilled placeholders in {name}: {left}")
    return text


if __name__ == "__main__":
    out = ROOT / "Duman"
    out.mkdir(exist_ok=True)
    for name in PRESETS:
        (out / f"{name}.dctl").write_text(dctl_expand.expand(render(name)), encoding="ascii", newline="\n")
    print(len(PRESETS), "files ->", out.name)
