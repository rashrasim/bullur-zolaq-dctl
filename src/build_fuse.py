"""Builds Fusion Fuse versions of Bullur, Zolaq, Duman, Sinma and Tikis.

The optical code is the very same template the DCTLs are made from; this file
only adds a Fusion host layer: an Inspector with tabs and nests, viewer
widgets, one-click presets and the GPU hand-off (DVIPComputeNode)."""
import re
from pathlib import Path

import build
import build_duman
import build_sinma
import build_tikis
import build_zolaq
import motion
import ui_extras as UX

ROOT = Path(__file__).resolve().parent.parent
VERSION = "5.0"
ASPECT = 16.0 / 9.0      # frame aspect assumed when presets are converted to screen units

UI_RE = re.compile(r"^DEFINE_UI_PARAMS\((\w+), ([^,]+), (\w+), (.*)\)$", re.M)


def parse_ui(text):
    """DEFINE_UI_PARAMS lines -> list of control descriptions."""
    out = []
    for var, label, kind, rest in UI_RE.findall(text):
        c = dict(var=var, label=label.strip(), kind=kind)
        if kind == "DCTLUI_COMBO_BOX":
            c["default"] = int(rest.split(",")[0])
            lists = re.findall(r"\{([^}]*)\}", rest)
            c["enums"] = [s.strip() for s in lists[0].split(",")]
            c["items"] = [s.strip() for s in lists[1].split(",")]
        elif kind == "DCTLUI_COLOR_PICKER":
            c["default"] = [float(v.strip().rstrip("f")) for v in rest.split(",")]
        elif kind == "DCTLUI_CHECK_BOX":
            c["default"] = int(rest.strip())
        else:
            v = [x.strip() for x in rest.split(",")]
            c["default"], c["min"], c["max"] = float(v[0]), float(v[1]), float(v[2])
        out.append(c)
    return out


def is_int(c):
    return c["kind"] in ("DCTLUI_COMBO_BOX", "DCTLUI_CHECK_BOX", "DCTLUI_SLIDER_INT")


def lua_num(v):
    return repr(float(v)) if not isinstance(v, int) else str(v)


def lua_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


# ------------------------------------------------------------------ specs
# Each plugin: pages -> nests -> controls. Special controls are written by hand.
SPECS = {
    "Bullur": dict(
        cls="BullurGlass", name="BULLUR Glass", icon="BLR", category="Fuses\\BULLUR",
        desc="Ray traced optical glass in front of the lens",
        kernel="BullurKernel", params="BullurParams",
        pages=[
            ("Glass", [("Type", ["mode", "fshape", "shape"]),
                       ("Form", ["fstr", "fcount", "fvar", "Size", "thick", "curve", "facets", "core", "hole"]),
                       ("Placement", ["Center", "dist", "tiltX", "tiltY", "roll"]),
                       ("Array", ["count", "layout", "spacing", "arrAngle", "arrRoll", "arrDepth", "scatter"])]),
            ("Optics", [("Material", ["mat", "ior", "disp"]),
                        ("Camera Lens", ["fstop", "blades", "squeeze", "focus"]),
                        ("Surface", ["frost", "smudge", "pattern", "patAmt", "patNum", "patMove"]),
                        ("Coating and Ghosts", ["film", "filmNm", "ghost", "tint"]),
                        ("Highlights", ["boost", "thresh"])]),
            ("Light", [("Reflections", ["refl", "light", "lightH", "lightV", "lightS", "lightC"]),
                       ("Beyond Frame", ["edge", "edgeSoft", "UseEnv"]),
                       ("Mist Filter", ["mist", "mistR"])]),
            ("Motion", [("Animation", ["anim", "animAmt", "animSpd", "animOfs", "shutter"]),
                        ("Motion File", ["MotionFile", "MotionKind", "MotionAmount", "MotionOffset", "MotionLoop"])]),
            ("Output", [("Output", ["space", "quality", "mix", "view"])]),
        ],
        env_label="Environment",
    ),
    "Zolaq": dict(
        cls="ZolaqAnamorphic", name="ZOLAQ Anamorphic", icon="ZLQ", category="Fuses\\ZOLAQ",
        desc="Anamorphic lens: oval bokeh, streaks, mumps and breathing",
        kernel="ZolaqKernel", params="ZolaqParams",
        pages=[
            ("Lens", [("Anamorphic", ["char", "squeeze", "group", "focusM"]),
                      ("Geometry", ["barX", "barY", "bar4", "cyl", "mumps", "breath", "rot", "fill"])]),
            ("Focus", [("Defocus", ["defocus", "mode", "FocusCenter", "FocusSize", "ff"]),
                       ("Depth Map", ["DepthFrom", "dFocus", "dRange", "dInv"]),
                       ("Bokeh", ["astig", "edge", "curv", "cat", "ring", "onion", "fringe", "blades", "boost"]),
                       ("Color Fringing", ["caL", "caA"])]),
            ("Flare", [("Streak", ["thresh", "streak", "sLen", "sThick", "sens", "sLines", "sGap", "sCore", "sRain", "coat", "coatNm", "coatC"]),
                       ("Ghosts and Glow", ["ghost", "cghost", "glow", "veil", "vig"]),
                       ("Extra Lamp", ["lamp", "LampPos", "lampC"])]),
            ("Output", [("Output", ["bars", "space", "quality", "mix", "view"])]),
        ],
        env_label="Depth",
    ),
    "Duman": dict(
        cls="DumanAtmosphere", name="DUMAN Atmosphere", icon="DMN", category="Fuses\\DUMAN",
        desc="Atmospheric light: haze, shafts, beams, dust and sky optics",
        kernel="DumanKernel", params="DumanParams",
        pages=[
            ("Light", [("Source", ["type", "LightPos", "auto", "ldist", "int", "kelvin", "lightC"]),
                       ("Beam", ["AimPos", "aimD", "cone", "coneS"]),
                       ("Shaped Light", ["gobo", "gScale", "gSoft", "gRot", "gMove"]),
                       ("Shafts From Picture", ["shaft", "shLen", "shSoft", "thresh"])]),
            ("Air", [("Haze", ["air", "dens", "g", "dsz", "vis", "ms", "ext", "amb", "ambM", "fogC", "rayl", "hgt"]),
                     ("Smoke", ["nAmt", "nSize", "wind", "turb"]),
                     ("Diffusion", ["diff", "halo"])]),
            ("Particles", [("Dust", ["dust", "dNum", "dSize", "dFocus"]),
                           ("Sky Rings", ["optic", "optA", "drop"])]),
            ("Scene", [("Distance", ["depth", "DepthFrom", "dInv", "near", "far"]),
                       ("Camera", ["mm", "hor", "camH"])]),
            ("Output", [("Output", ["roll", "space", "quality", "mix", "view"])]),
        ],
        env_label="Depth",
    ),
    "Sinma": dict(
        cls="SinmaPrism", name="SINMA Prism", icon="SNM", category="Fuses\\SINMA",
        desc="Prism transitions: pull, glass edge and spectrum cut",
        kernel="SinmaKernel", params="SinmaParams",
        pages=[
            ("Prism", [("Cut", ["mode", "str", "dir", "curve", "rain", "Progress", "len"]),
                       ("Sharp Point", ["Before", "After"]),
                       ("Pull", ["pLen", "pSoft", "band", "bandC", "bandH", "hi", "ret"]),
                       ("Glass", ["gW", "gBend", "gSoft", "gLit", "gNum"]),
                       ("Spectrum", ["sDelay", "sSpread", "sFace"])]),
            ("Hit", [("Negative", ["neg", "negP", "negM"]),
                     ("Exposure", ["flash"])]),
            ("Output", [("Output", ["seed", "space", "quality"])]),
        ],
        env_label="NextShot",
    ),
    "Tikis": dict(
        cls="TikisJoin", name="TIKIS Join", icon="TKS", category="Fuses\\TIKIS",
        desc="Invisible join: light, edge, air and grain of an insert follow the shot",
        kernel="TikisKernel", params="TikisParams",
        pages=[
            ("Edge", [("Insert", ["prem", "inv"]),
                      ("Border", ["choke", "soft", "fix", "blur"])]),
            ("Light", [("Lens Light", ["wrap", "reach", "back"]),
                       ("Haze", ["air"]),
                       ("Contact Shadow", ["shd", "shX", "shY", "shS"])]),
            ("Grain", [("Grain", ["grain", "GrainPos", "gSize"])]),
            ("Output", [("Output", ["space", "quality", "mix", "view"])]),
        ],
        env_label="Insert", template=False,             # needs two pictures: Fusion page only
    ),
}
BUILDERS = {"Bullur": build, "Zolaq": build_zolaq, "Duman": build_duman, "Sinma": build_sinma, "Tikis": build_tikis}


def first_dctl(plugin):
    b = BUILDERS[plugin]
    first = next(iter(b.PRESETS))
    return b.render(first) if plugin == "Bullur" else b.render(first, fuse=True)


def presets_for(plugin):
    """name -> {var: value} with every DCTL control, from the DCTL builders."""
    if plugin == "Bullur":
        out = {}
        base = parse_ui(build.render(next(iter(build.PRESETS))))
        defaults = {c["var"][3:]: c["default"] for c in base}
        for n in build.PRESETS:
            v = {**defaults, **{k: val for k, val in build.BASE.items()}, **build.PRESETS[n]}
            if isinstance(v["shape"], str):
                v["shape"] = build.SHAPES[v["shape"]]
            out[n] = v
        return out
    out = {}
    b = BUILDERS[plugin]
    defaults = {c["var"][3:]: c["default"] for c in parse_ui(first_dctl(plugin))}
    if plugin == "Zolaq":
        defaults = {k: v for k, v in defaults.items() if not isinstance(v, list)}
    for n in b.PRESETS:
        v = {**defaults, **b.BASE, **b.PRESETS[n]}
        v.pop("depth" if plugin == "Zolaq" else "alpha", None)
        if isinstance(v.get("gobo"), str):
            v["gobo"] = build_duman.OPEN[v["gobo"]]
        out[n] = v
    return out


def screen_values(plugin, v):
    """Preset values for the on-screen controls (Fusion units, 0..1 across the frame)."""
    if plugin == "Bullur":
        return dict(Center=(0.5 + v["posX"] / (2 * ASPECT), 0.5 + v["posY"] / 2),
                    Size=v["size"] / (v["dist"] * ASPECT))
    pt = lambda a, b: (0.5 + v[a] / 2, 0.5 + v[b] / 2)
    if plugin == "Duman":
        return dict(LightPos=pt("lx", "ly"), AimPos=pt("aimX", "aimY"))
    if plugin == "Sinma":
        return dict(Before=(v["ax"], v["ay"]), After=(v["bx"], v["by"]))
    if plugin == "Tikis":
        return dict(GrainPos=pt("gx", "gy"))
    return dict(FocusCenter=pt("fx", "fy"), FocusSize=v["fs"] / ASPECT, LampPos=pt("lx", "ly"))


# ------------------------------------------------------------------ kernel
def kernel_source(plugin, dctl, ui, spec):
    body = re.sub(r"^DEFINE_UI_\w+\(.*\)$\n?", "", dctl, flags=re.M)
    body = body.replace("DEFINE_DCTL_ALPHA_MODE_STRAIGHT", "")
    head = ["#define G_HOST_DEFINED",
            "#define G_TEXPARAMS __TEXTURE2D__ p_Src, __TEXTURE2D__ p_Env",
            "#define G_TEXARGS p_Src, p_Env",
            "#define G_PIX(x, y, h) g_pixf(p_Src, x, (h) - 1 - (y))",
            "#define G_ENVPIX(x, y, h) g_pixf(p_Env, x, (h) - 1 - (y))",
            "#define G_HAS_ENV 1",
            "#define G_USE_ENV (params->useEnv)",
            "#define G_DEPTH(x, y, h) g_depthf(p_Env, x, (h) - 1 - (y), params->depthChan)",
            "#define TIMELINE_FRAME_INDEX (params->frame)",
            "__DEVICE__ float3 g_f3(float a, float b, float c) { float3 r; r.x = a; r.y = b; r.z = c; return r; }",
            "__DEVICE__ float2 g_f2(float a, float b) { float2 r; r.x = a; r.y = b; return r; }",
            "__DEVICE__ float3 g_pixf(__TEXTURE2D__ t, int x, int y) { float4 c = _tex2DVec4(t, x, y); return g_f3(c.x, c.y, c.z); }",
            "__DEVICE__ float g_depthf(__TEXTURE2D__ t, int x, int y, int chan)",
            "{",
            "    float4 c = _tex2DVec4(t, x, y);",
            "    return chan == 3 ? c.w : 0.2126f * c.x + 0.7152f * c.y + 0.0722f * c.z;",
            "}",
            "typedef struct { float r, g, b; } GUiColor;",
            "__DEVICE__ GUiColor g_uic(float r, float g, float b) { GUiColor c; c.r = r; c.g = g; c.b = b; return c; }"]
    if plugin == "Tikis":
        head += ["#define G_CUT(x, y, h) (J.two ? _tex2DVec4(p_Env, x, (h) - 1 - (y)) : _tex2DVec4(p_Src, x, (h) - 1 - (y)))",
                 "__DEVICE__ float4 g_f4(float a, float b, float c, float d) { float4 r; r.x = a; r.y = b; r.z = c; r.w = d; return r; }"]
    if plugin == "Sinma":
        head += ["#define G_FROM(x, y, h) _tex2DVec4(p_Src, x, (h) - 1 - (y))",
                 "#define G_TO(x, y, h) _tex2DVec4(p_Env, x, (h) - 1 - (y))",
                 "#define G_PROGRESS (params->prog)",
                 "__DEVICE__ float4 g_f4(float a, float b, float c, float d) { float4 r; r.x = a; r.y = b; r.z = c; r.w = d; return r; }"]
    for c in ui:
        if c["kind"] == "DCTLUI_COMBO_BOX":
            head += [f"#define {e} {i}" for i, e in enumerate(c["enums"])]
        if c["kind"] == "DCTLUI_COLOR_PICKER":
            v = c["var"]
            head.append(f"#define {v} g_uic(params->{v}_r, params->{v}_g, params->{v}_b)")
        else:
            head.append(f"#define {c['var']} (params->{c['var']})")
    body = body.replace("make_float3(", "g_f3(").replace("make_float2(", "g_f2(")
    rgba = plugin == "Sinma"                # a transition moves the alpha too
    if rgba or plugin == "Tikis":
        body = body.replace("make_float4(", "g_f4(")
    sig = re.search(r"__DEVICE__ float[34] trans(form|ition)\(int p_Width, int p_Height, int p_X, int p_Y, G_TEXPARAMS\)", body)
    assert sig, "entry point not found"
    body = body.replace(sig.group(0), f"__DEVICE__ {'float4' if rgba else 'float3'} g_transform(int p_Width, int p_Height, int p_X, int p_Y, G_TEXPARAMS, __CONSTANTREF__ {spec['params']} *params)")
    kernel = f"""
__KERNEL__ void {spec['kernel']}(__CONSTANTREF__ {spec['params']} *params, __TEXTURE2D__ p_Src, __TEXTURE2D__ p_Env, __TEXTURE2D_WRITE__ dst)
{{
    DEFINE_KERNEL_ITERATORS_XY(x, y)
    if (x < params->imgW && y < params->imgH)
    {{
        const {"float4" if rgba else "float3"} c = g_transform(params->imgW, params->imgH, x, params->imgH - 1 - y, p_Src, p_Env, params);
        const float4 s = _tex2DVec4(p_Src, x, y);
        _tex2DVec4Write(dst, x, y, to_float4(c.x, c.y, c.z, {"c.w" if rgba else "s.w"}));
    }}
}}
"""
    src = "\n".join(head) + "\n" + body + kernel
    assert "]==]" not in src
    return src


def params_decl(ui, plugin=None):
    lines = ["int imgW;", "int imgH;", "int frame;", "int useEnv;", "int depthChan;"] + (["float prog;"] if plugin == "Sinma" else [])
    for c in ui:
        if c["kind"] == "DCTLUI_COLOR_PICKER":
            lines += [f"float {c['var']}_{k};" for k in "rgb"]
        else:
            lines.append(f"{'int' if is_int(c) else 'float'} {c['var']};")
    return "\n".join(lines)


# ------------------------------------------------------------------ Lua UI
def lua_control(c, default=None, plugin=None):
    """One AddInput for an ordinary DCTL control."""
    v, d = c["var"][3:], c["default"] if default is None else default
    lab = lua_str(c["label"])
    buttons = UX.MULTI.get(plugin, {}).get(v)
    if c["kind"] == "DCTLUI_COMBO_BOX" and buttons:
        n = len(c["items"]) + (1 if v == "quality" else 0)
        assert len(buttons) == n, (v, buttons, c["items"])
        if v == "quality":
            d = len(c["items"])
        rows = "".join(f"\n        {{ MBTNC_AddButton = {lua_str(b)}, MBTNCD_ButtonWidth = {1.0 / n!r}, }}," for b in buttons)
        return f"""    I.{v} = self:AddInput({lab}, "{v}", {{
        LINKID_DataType = "Number", INPID_InputControl = "MultiButtonControl",
        INP_Default = {d}, INP_Integer = true, MBTNC_StretchToFit = true,{rows}
    }})"""
    if c["kind"] == "DCTLUI_COMBO_BOX":
        items = "".join(f"\n        {{ CCS_AddString = {lua_str(s.replace('Rec709', 'Rec.709').replace('Depth In Alpha', 'Depth Map'))}, }}," for s in c["items"])
        extra = ""
        if v == "quality":
            items += '\n        { CCS_AddString = "Auto: Standard in viewer, Final on render", },'
            d = len(c["items"])
        return f"""    I.{v} = self:AddInput({lab}, "{v}", {{
        LINKID_DataType = "Number", INPID_InputControl = "ComboControl",
        INP_Default = {d}, INP_Integer = true, CC_LabelPosition = "Horizontal",{items}{extra}
    }})"""
    if c["kind"] == "DCTLUI_CHECK_BOX":
        return f"""    I.{v} = self:AddInput({lab}, "{v}", {{
        LINKID_DataType = "Number", INPID_InputControl = "CheckboxControl", INP_Integer = true, INP_Default = {int(d)},
    }})"""
    if c["kind"] == "DCTLUI_COLOR_PICKER":
        g = 100 + sum(ord(ch) for ch in v)
        parts = []
        for i, (k, name) in enumerate(zip("rgb", ("Red", "Green", "Blue"))):
            first = f'ICS_Name = {lab}, CLRC_ShowWheel = false, ' if i == 0 else ""
            parts.append(f"""    I.{v}_{k} = self:AddInput("{name}", "{v}{name}", {{
        {first}LINKID_DataType = "Number", INPID_InputControl = "ColorControl",
        INP_Default = {lua_num(float(d[i]))}, INP_MinScale = 0.0, INP_MaxScale = 1.0, IC_ControlGroup = {g}, IC_ControlID = {i},
    }})""")
        return "\n".join(parts)
    integer = "INP_Integer = true, " if c["kind"] == "DCTLUI_SLIDER_INT" else ""
    return f"""    I.{v} = self:AddInput({lab}, "{v}", {{
        LINKID_DataType = "Number", INPID_InputControl = "SliderControl", {integer}
        INP_Default = {lua_num(int(d) if integer else float(d))}, INP_MinScale = {lua_num(c['min'])}, INP_MaxScale = {lua_num(c['max'])},
        INP_MinAllowed = {lua_num(c['min'])}, INP_MaxAllowed = {lua_num(c['max'])},
    }})"""


def lua_special(plugin, name, base, sv):
    if name == "Center":
        x, y = sv["Center"]
        return f"""    I.Center = self:AddInput("Glass Center", "Center", {{
        LINKID_DataType = "Point", INPID_InputControl = "OffsetControl", INPID_PreviewControl = "CrosshairControl",
        INP_DefaultX = {x!r}, INP_DefaultY = {y!r}, PC_GrabPriority = 2,
    }})"""
    if name == "Size":
        return f"""    I.Size = self:AddInput("Size on Screen", "Size", {{
        LINKID_DataType = "Number", INPID_InputControl = "SliderControl",
        INP_Default = {sv['Size']!r}, INP_MinScale = 0.01, INP_MaxScale = 1.5, INP_MinAllowed = 0.002, INP_MaxAllowed = 6.0,
    }})"""
    if name == "FocusCenter":
        x, y = sv["FocusCenter"]
        return f"""    I.FocusCenter = self:AddInput("Focus Center", "FocusCenter", {{
        LINKID_DataType = "Point", INPID_InputControl = "OffsetControl", INPID_PreviewControl = "CrosshairControl",
        INP_DefaultX = {x!r}, INP_DefaultY = {y!r}, CHC_Style = "Circle", PC_GrabPriority = 2,
    }})"""
    if name == "FocusSize":
        return f"""    I.FocusSize = self:AddInput("Focus Size", "FocusSize", {{
        LINKID_DataType = "Number", INPID_InputControl = "SliderControl",
        INP_Default = {sv['FocusSize']!r}, INP_MinScale = 0.01, INP_MaxScale = 1.2, INP_MinAllowed = 0.005, INP_MaxAllowed = 3.0,
    }})"""
    if name in ("Before", "After"):
        x, y = sv[name]
        label, style = {"Before": ("Sharp Point Before Cut", "Circle"), "After": ("Sharp Point After Cut", "NormalCross")}[name]
        return f"""    I.{name} = self:AddInput("{label}", "{name}", {{
        LINKID_DataType = "Point", INPID_InputControl = "OffsetControl", INPID_PreviewControl = "CrosshairControl",
        INP_DefaultX = {x!r}, INP_DefaultY = {y!r}, CHC_Style = "{style}", PC_GrabPriority = 3,
    }})"""
    if name == "Progress":
        return """    I.Progress = self:AddInput("Progress", "Progress", {
        LINKID_DataType = "Number", INPID_InputControl = "SliderControl",
        INP_Default = 0.45, INP_MinScale = 0.0, INP_MaxScale = 1.0, INP_MinAllowed = 0.0, INP_MaxAllowed = 1.0,
    })"""
    if name in ("LightPos", "AimPos", "LampPos", "GrainPos"):
        x, y = sv[name]
        label, style = {"LightPos": ("Light Position", "Circle"), "AimPos": ("Beam Aims At", "NormalCross"), "LampPos": ("Lamp Position", "Circle"), "GrainPos": ("Grain Patch", "NormalCross")}[name]
        return f"""    I.{name} = self:AddInput("{label}", "{name}", {{
        LINKID_DataType = "Point", INPID_InputControl = "OffsetControl", INPID_PreviewControl = "CrosshairControl",
        INP_DefaultX = {x!r}, INP_DefaultY = {y!r}, CHC_Style = "{style}", PC_GrabPriority = 3,
    }})"""
    if name == "UseEnv":
        return """    I.UseEnv = self:AddInput("Use Environment Input", "UseEnv", {
        LINKID_DataType = "Number", INPID_InputControl = "CheckboxControl", INP_Integer = true, INP_Default = 1,
    })"""
    if name == "DepthFrom":
        return """    I.DepthFrom = self:AddInput("Depth From", "DepthFrom", {
        LINKID_DataType = "Number", INPID_InputControl = "ComboControl", INP_Integer = true, INP_Default = 0,
        { CCS_AddString = "Depth Input Brightness", },
        { CCS_AddString = "Alpha of Main Input", },
    })"""
    if name == "MotionFile":
        return """    I.MotionFile = self:AddInput("Motion File", "MotionFile", {
        LINKID_DataType = "Text", INPID_InputControl = "FileControl", FC_IsSaver = false,
        FCS_FilterString = "Motion data (*.csv;*.txt)|*.csv;*.txt|All Files (*.*)|*.*||",
    })"""
    if name == "MotionKind":
        return """    I.MotionKind = self:AddInput("File Holds", "MotionKind", {
        LINKID_DataType = "Number", INPID_InputControl = "ComboControl", INP_Integer = true, INP_Default = 0,
        { CCS_AddString = "Angles in degrees", },
        { CCS_AddString = "Gyroscope rate in rad/s", },
    })"""
    if name == "MotionAmount":
        return """    I.MotionAmount = self:AddInput("Motion Amount", "MotionAmount", {
        LINKID_DataType = "Number", INPID_InputControl = "SliderControl",
        INP_Default = 1.0, INP_MinScale = 0.0, INP_MaxScale = 3.0, INP_MinAllowed = 0.0, INP_MaxAllowed = 20.0,
    })"""
    if name == "MotionOffset":
        return """    I.MotionOffset = self:AddInput("Start Offset (s)", "MotionOffset", {
        LINKID_DataType = "Number", INPID_InputControl = "SliderControl",
        INP_Default = 0.0, INP_MinScale = -30.0, INP_MaxScale = 30.0,
    })"""
    if name == "MotionLoop":
        return """    I.MotionLoop = self:AddInput("Loop Motion", "MotionLoop", {
        LINKID_DataType = "Number", INPID_InputControl = "CheckboxControl", INP_Integer = true, INP_Default = 1,
    })"""
    raise KeyError(name)


SPECIAL = {"Before", "After", "Progress", "Center", "Size", "FocusCenter", "FocusSize", "UseEnv", "DepthFrom", "LightPos", "AimPos", "LampPos", "GrainPos",
           "MotionFile", "MotionKind", "MotionAmount", "MotionOffset", "MotionLoop"}
REPLACED = {"Bullur": {"posX", "posY", "size"}, "Zolaq": {"fx", "fy", "fs", "lx", "ly"}, "Duman": {"lx", "ly", "aimX", "aimY"},
            "Sinma": {"ax", "ay", "bx", "by"}, "Tikis": {"gx", "gy"}}


def lua_process_lines(plugin, ui):
    """Lua that fills the parameter block p from the controls."""
    L = ["    local mo = MotionAt(req)"] if plugin == "Bullur" else []
    motion_add = {"tiltX": " + mo.rx", "tiltY": " + mo.ry", "roll": " + mo.rz"} if plugin == "Bullur" else {}
    replaced = REPLACED[plugin]
    for c in ui:
        v = c["var"][3:]
        if v in replaced:
            continue
        if c["kind"] == "DCTLUI_COLOR_PICKER":
            L += [f"    p.{c['var']}_{k} = I.{v}_{k}:GetValue(req).Value" for k in "rgb"]
        elif v == "quality":
            n = len(c["items"])
            L += ["    local q = math.floor(I.quality:GetValue(req).Value + 0.5)",
                  f"    if q >= {n} then q = req:IsQuick() and 1 or 3 end",
                  "    p.ui_quality = q"]
        elif is_int(c):
            L.append(f"    p.{c['var']} = math.floor(I.{v}:GetValue(req).Value + 0.5)")
        else:
            L.append(f"    p.{c['var']} = I.{v}:GetValue(req).Value{motion_add.get(v, '')}")
    if plugin == "Bullur":
        L += ["    local center = I.Center:GetValue(req)",
              "    p.ui_posX = (center.X - 0.5) * 2.0 * aspect + 2.0 * mo.x",
              "    p.ui_posY = (center.Y - 0.5) * 2.0 + 2.0 * mo.y",
              "    p.ui_size = I.Size:GetValue(req).Value * I.dist:GetValue(req).Value * aspect"]
    elif plugin == "Sinma":
        L += ["    local ba, bb = I.Before:GetValue(req), I.After:GetValue(req)",
              "    p.ui_ax, p.ui_ay, p.ui_bx, p.ui_by = ba.X, ba.Y, bb.X, bb.Y",
              "    p.prog, p.ui_len = ProgressAt(req)"]
    elif plugin == "Tikis":
        L += ["    local gp = I.GrainPos:GetValue(req)",
              "    p.ui_gx, p.ui_gy = (gp.X - 0.5) * 2.0, (gp.Y - 0.5) * 2.0"]
    elif plugin == "Duman":
        L += ["    local lp, ap = I.LightPos:GetValue(req), I.AimPos:GetValue(req)",
              "    p.ui_lx, p.ui_ly = (lp.X - 0.5) * 2.0, (lp.Y - 0.5) * 2.0",
              "    p.ui_aimX, p.ui_aimY = (ap.X - 0.5) * 2.0, (ap.Y - 0.5) * 2.0"]
    else:
        L += ["    local lp = I.LampPos:GetValue(req)",
              "    p.ui_lx, p.ui_ly = (lp.X - 0.5) * 2.0, (lp.Y - 0.5) * 2.0"]
        L += ["    local fc = I.FocusCenter:GetValue(req)",
              "    p.ui_fx = (fc.X - 0.5) * 2.0",
              "    p.ui_fy = (fc.Y - 0.5) * 2.0",
              "    p.ui_fs = I.FocusSize:GetValue(req).Value * aspect"]
    return "\n".join(L)


def lua_presets(plugin, ui, presets):
    """Preset table: name and the value of every control in Fusion units."""
    rows = []
    for name, v in presets.items():
        sv = screen_values(plugin, v)
        vals = []
        for c in ui:
            k = c["var"][3:]
            if k in REPLACED[plugin] or k not in v:
                continue
            if c["kind"] == "DCTLUI_COLOR_PICKER":
                if plugin == "Duman":               # its looks have colours of their own
                    vals += [f"{k}_{ch} = {lua_num(float(x))}" for ch, x in zip("rgb", v[k])]
                continue
            if k in ("quality", "space", "view", "mix", "bars"):
                continue                        # presets leave the render and colour settings alone
            vals.append(f"{k} = {lua_num(int(v[k]) if is_int(c) else float(v[k]))}")
        for k, val in sv.items():
            vals.append(f"{k} = {{ {val[0]!r}, {val[1]!r} }}" if isinstance(val, tuple) else f"{k} = {val!r}")
        rows.append(f"    {{ name = {lua_str(name.split(' ', 2)[2])}, values = {{ {', '.join(vals)} }} }},")
    return "PRESETS = {\n" + "\n".join(rows) + "\n}"


# The Edit page drives Progress from 0 on the first frame to 1 on the last one. The slope tells how many
# frames there are; the value is then moved to the middle of each frame, so that the first and the last
# frame of a short Adjustment Clip work as well instead of standing still.
SINMA_LUA = r"""
function ProgressAt(req)
    local P = I.Progress:GetValue(req).Value
    local n = math.floor(I.len:GetValue(req).Value + 0.5)
    local step = 0
    for _, d in ipairs({ -1, 1 }) do
        local ok, v = pcall(function() return I.Progress:GetSource(req.Time + d).Value end)
        if ok and type(v) == "number" then step = math.max(step, math.abs(v - P)) end
    end
    if step > 0.002 and step <= 1.0 then
        n = math.max(2, math.floor(1.0 / step + 1.5))
        P = 0.5 + (P - 0.5) * (1.0 - 1.0 / n)
    end
    return math.max(0.0, math.min(1.0, P)), n
end
"""


def build_fuse(plugin):
    spec = SPECS[plugin]
    first, dctl = next(iter(BUILDERS[plugin].PRESETS)), first_dctl(plugin)
    ui = parse_ui(dctl)
    by_var = {c["var"][3:]: c for c in ui}
    presets = presets_for(plugin)
    base = presets[first]
    sv = screen_values(plugin, base)

    placed = set()
    create = [f"""    I.PresetLabel = self:AddInput({lua_str(UX.HEADER[plugin].format(v=VERSION))}, "PresetLabel", {{
        LINKID_DataType = "Text", INPID_InputControl = "LabelControl", INP_External = false, INP_Passive = true,
    }})
    I.Preset = self:AddInput("Look", "Preset", {{
        LINKID_DataType = "Number", INPID_InputControl = "ComboControl", INP_Integer = true, INP_Default = 0,
        INP_External = false, INP_Passive = true, CC_LabelPosition = "Horizontal",""" ]
    for p in presets:
        create.append(f"        {{ CCS_AddString = {lua_str(p.split(' ', 2)[2])}, }},")
    create.append("""    })
    I.Load = self:AddInput("Load Look", "Load", {
        LINKID_DataType = "Number", INPID_InputControl = "ButtonControl", INP_External = false,
        INP_DoNotifyChanged = true, INP_InitialNotify = false, ICD_Width = 1.0,
    })
    I.Surprise = self:AddInput("Surprise Me", "Surprise", {
        LINKID_DataType = "Number", INPID_InputControl = "ButtonControl", INP_External = false,
        INP_DoNotifyChanged = true, INP_InitialNotify = false, ICD_Width = 0.5,
    })
    I.ResetPos = self:AddInput("Reset Placement", "ResetPos", {
        LINKID_DataType = "Number", INPID_InputControl = "ButtonControl", INP_External = false,
        INP_DoNotifyChanged = true, INP_InitialNotify = false, ICD_Width = 0.5,
    })""")
    for pi, (page, nests) in enumerate(spec["pages"]):
        if pi > 0:
            create.append(f'    self:AddControlPage("{page}")')
        intro = '<font color="#8d969e"><i>' + UX.INTRO[plugin][page] + '</i></font>'
        create.append(f"""    I.{page}Intro = self:AddInput({lua_str(intro)}, "{page}Intro", {{
        LINKID_DataType = "Text", INPID_InputControl = "LabelControl", INP_External = false, INP_Passive = true,
    }})""")
        for nest, names in nests:
            create.append(f'    self:BeginControlNest("{nest}", "{re.sub("[^A-Za-z]", "", nest)}Nest", true)')
            for n in names:
                if n in SPECIAL:
                    create.append(lua_special(plugin, n, base, sv))
                else:
                    create.append(lua_control(by_var[n], base.get(n), plugin))
                placed.add(n)
            create.append("    self:EndControlNest()")
    missing = set(by_var) - placed - REPLACED[plugin]
    assert not missing, f"{plugin}: controls without a place in the panel: {missing}"

    # widgets that refer to other inputs are linked once everything exists
    if plugin == "Bullur":
        create.append("""    I.Size:SetAttrs({ INPID_PreviewControl = "RectangleControl", RCP_Center = I.Center, RCP_Angle = I.roll, RCD_LockAspect = 1.0 })
    I.roll:SetAttrs({ INPID_PreviewControl = "AngleControl", ACP_Center = I.Center, ACP_Radius = I.Size, PC_GrabPriority = 1 })""")
    elif plugin == "Zolaq":
        create.append("""    I.FocusSize:SetAttrs({ INPID_PreviewControl = "RectangleControl", RCP_Center = I.FocusCenter, RCD_LockAspect = 1.0 })""")

    help_ = UX.HELP[plugin]
    sources = {s for _, ex in UX.VISIBILITY[plugin] for s in re.findall(r'[nxt]"(\w+)"', ex)}

    def decorate(m):
        cid = m.group(2)
        key = re.sub("(Red|Green|Blue)$", "", cid) if cid not in help_ else cid
        extra = ""
        if key in help_:
            extra += f" INPS_StatusText = {lua_str(help_[key])},"
        if cid in sources:
            extra += " INP_DoNotifyChanged = true,"
        return m.group(0) + extra
    text = "\n".join(create)
    text = re.sub(r'self:AddInput\(("(?:[^"\\]|\\.)*"), "(\w+)", \{', decorate, text)
    missing_help = {m for m in re.findall(r'self:AddInput\("(?:[^"\\]|\\.)*", "(\w+)", \{(?! INPS_StatusText)', text)
                    if not m.endswith(("Intro", "Label"))}
    assert not missing_help, f"{plugin}: controls without help: {missing_help}"
    create = [text]

    vis_rows = [f'    {{ "{target}", function(n, x, t) return {ex} end }},' for target, ex in UX.VISIBILITY[plugin]]
    vis_src = ", ".join(f'"{s}"' for s in sorted(sources))
    surprise = "\n".join(f"        {k} = {e}," for k, e in UX.SURPRISE[plugin].items())
    reset = ('    I.Center:SetSource(Point(0.5, 0.5), time)\n    I.tiltX:SetSource(Number(0), time)\n'
             '    I.tiltY:SetSource(Number(0), time)\n    I.roll:SetSource(Number(0), time)') if plugin == "Bullur" else \
            ('    I.FocusCenter:SetSource(Point(0.5, 0.5), time)\n    I.LampPos:SetSource(Point(0.8, 0.75), time)' if plugin == "Zolaq" else
             ('    I.Before:SetSource(Point(0.5, 0.5), time)\n    I.After:SetSource(Point(0.5, 0.5), time)' if plugin == "Sinma" else
              ('    I.GrainPos:SetSource(Point(0.1, 0.875), time)' if plugin == "Tikis" else
               '    I.LightPos:SetSource(Point(0.5, 0.5), time)\n    I.AimPos:SetSource(Point(0.5, 0.2), time)')))
    ui_lua = f"""
-- Controls that only matter for some settings hide themselves: (control, rule).
-- In a rule n"x" is control x rounded, x"x" its value and t"x" its text.
local function isin(v, list) for _, k in ipairs(list) do if v == k then return true end end return false end
VISIBILITY = {{
{chr(10).join(vis_rows)}
}}
VIS_SOURCE_NAMES = {{ {vis_src} }}

local function vis_targets(name)
    if I[name] then return {{ I[name] }} end
    local t = {{}}
    for _, k in ipairs({{ "_r", "_g", "_b" }}) do if I[name .. k] then t[#t + 1] = I[name .. k] end end
    return t
end

function UpdateVisibility(time, inp, param)
    local cache = {{}}
    local function value(name)
        if cache[name] == nil then
            local src, v = I[name], nil
            if src ~= nil and src == inp and param ~= nil then
                v = param.Value
            elseif src ~= nil then
                local p = src:GetSource(time)
                v = p and p.Value
            end
            cache[name] = v == nil and false or v
        end
        return cache[name]
    end
    local function n(name) local v = value(name); if type(v) == "number" then return math.floor(v + 0.5) end return -1 end
    local function x(name) local v = value(name); if type(v) == "number" then return v end return 0 end
    local function t(name) local v = value(name); if type(v) == "string" then return v end return "" end
    for _, r in ipairs(VISIBILITY) do
        local ok, res = pcall(r[2], n, x, t)
        local show = (not ok) or (res and true or false)
        for _, c in ipairs(vis_targets(r[1])) do c:SetAttrs({{ IC_Visible = show, PC_Visible = show }}) end
    end
end

local function rnd(a, b) return a + (b - a) * math.random() end
local function irnd(a, b) return math.random(a, b) end
local function pick(t) return t[math.random(#t)] end
local function chance(p) return math.random() < p end

-- A random look that still makes sense: every value stays inside its slider.
function SurpriseMe(time)
    pcall(function() math.randomseed(os.time() + math.floor((os.clock() * 1000003) % 100000)) end)
    local v = {{
{surprise}
    }}
    for k, x in pairs(v) do
        local t = I[k]
        if t then
            if type(x) == "table" then t:SetSource(Point(x[1], x[2]), time) else t:SetSource(Number(x), time) end
        end
    end
end

function ResetPlacement(time)
{reset}
end
"""

    params = params_decl(ui, plugin)
    kernel = kernel_source(plugin, dctl, ui, spec)
    nl = "\n"
    lua = f'''--[[
  {spec["name"]} v{VERSION}
  {spec["desc"]}.
  GENERATED FILE: edit src/*.template.dctl or src/build_fuse.py and rebuild.
  The optical model is the same code as the DCTL version of this plugin.
]]

FuRegisterClass("{spec["cls"]}", CT_Tool, {{
    REGS_Name = "{spec["name"]}",
    REGS_Category = "{spec["category"].replace(chr(92), chr(92) * 2)}",
    REGS_OpIconString = "{spec["icon"]}",
    REGS_OpDescription = "{spec["desc"]}",
    REG_OpNoMask = false,
    REG_NoBlendCtrls = false,
    REG_NoObjMatCtrls = true,
    REG_NoMotionBlurCtrls = true,
    REG_Fuse_NoEdit = false,
    REG_Fuse_NoReload = false,
    REG_Version = 200,
}})

ParamsDecl = [==[
{params}
]==]

KernelSource = [==[
{kernel}
]==]

{lua_presets(plugin, ui, presets)}

I = {{}}
{motion.LUA if plugin == "Bullur" else (SINMA_LUA if plugin == "Sinma" else "")}{ui_lua}
function Create()
{nl.join(create)}

    InImage = self:AddInput("Input", "Input", {{ LINKID_DataType = "Image", LINK_Main = 1 }})
    InEnv = self:AddInput("{spec["env_label"]}", "{spec["env_label"]}", {{ LINKID_DataType = "Image", LINK_Main = 2, INP_Required = false }})
    OutImage = self:AddOutput("Output", "Output", {{ LINKID_DataType = "Image", LINK_Main = 1 }})

    VIS_SOURCES = {{}}
    for _, name in ipairs(VIS_SOURCE_NAMES) do if I[name] then VIS_SOURCES[I[name]] = true end end
end

function OnAddToFlow()
    UpdateVisibility(0)
end

-- Buttons, and controls that show or hide others.
function NotifyChanged(inp, param, time)
    if inp == nil then return end
    if param ~= nil and inp == I.Load then LoadLook(time)
    elseif param ~= nil and inp == I.Surprise then SurpriseMe(time)
    elseif param ~= nil and inp == I.ResetPos then ResetPlacement(time) end
    if (VIS_SOURCES and VIS_SOURCES[inp]) or inp == I.Load or inp == I.Surprise then UpdateVisibility(time, inp, param) end
end

-- "Load Look" copies the chosen preset into every control, as a keyframe if the control is animated.
function LoadLook(time)
    local choice = PRESETS[math.floor(I.Preset:GetSource(time).Value + 0.5) + 1]
    if not choice then return end
    for k, v in pairs(choice.values) do
        local target = I[k]
        if target then
            if type(v) == "table" then
                target:SetSource(Point(v[1], v[2]), time)
            else
                target:SetSource(Number(v), time)
            end
        end
    end
end

function Process(req)
    local img = InImage:GetValue(req)
    local env = InEnv:GetValue(req)
    local W = img.DataWindow:Width()
    local H = img.DataWindow:Height()
    local aspect = (W * (img.XScale or 1)) / (H * (img.YScale or 1))
    local useEnv = 0
    if env then
        if env.Width ~= img.Width or env.Height ~= img.Height then
            local fit = Image({{ IMG_Like = img }})
            env:Resize(fit, {{ RSZ_Filter = "BiLinear", RSZ_Width = img.Width, RSZ_Height = img.Height }})
            env = fit
        end
        useEnv = 1
    end

    local node = DVIPComputeNode(req, "{spec["kernel"]}", KernelSource, "{spec["params"]}", ParamsDecl)
    if not node then
        print("{spec["name"]}: GPU kernel could not be created")
        OutImage:Set(req, img)
        return
    end
    local p = node:GetParamBlock(ParamsDecl)
    p.imgW = W
    p.imgH = H
    p.frame = math.floor(req.Time + 0.5)
{lua_process_lines(plugin, ui)}
{"    p.useEnv = useEnv * I.UseEnv:GetValue(req).Value" if plugin == "Bullur" else "    p.useEnv = useEnv"}
{"    p.depthChan = 0" if plugin in ("Bullur", "Sinma", "Tikis") else "    p.depthChan = (useEnv == 0 or I.DepthFrom:GetValue(req).Value > 0.5) and 3 or 0"}
    node:SetParamBlock(p)

    local out = Image({{ IMG_Like = img }})
    node:AddInput("p_Src", img)
    node:AddInput("p_Env", (useEnv == 1 and env) or img)
    node:AddOutput("dst", out)
    if node:RunSession(req) then
        OutImage:Set(req, out)
    else
        print("{spec["name"]}: GPU kernel failed, see the console above")
        OutImage:Set(req, img)
    end
end
'''
    return lua


def build_setting(plugin, lua, drive=None):
    """Edit page effect: a macro around the Fuse that shows every control, page by page.
    drive: "Duration" (effect on a clip) or "Transition" lets Resolve run the Progress control."""
    spec = SPECS[plugin]
    tool = spec["cls"] + "1"
    create = lua[lua.index("function Create()"):lua.index("    InImage = self:AddInput")]
    page, rows = spec["pages"][0][0], []
    for m in re.finditer(r'self:AddControlPage\("([^"]+)"\)|I\.\w+ = self:AddInput\("[^"]*", "(\w+)"', create):
        if m.group(1):
            page = m.group(1)
        elif m.group(2) != "PresetLabel" and not (drive and m.group(2) == "Progress"):
            rows.append((m.group(2), page))
    inputs = [f'\t\t\t\tMainInput1 = InstanceInput {{\n\t\t\t\t\tSourceOp = "{tool}",\n\t\t\t\t\tSource = "Input",\n\t\t\t\t}},']
    for i, (src, pg) in enumerate(rows, 1):
        inputs.append(f'\t\t\t\tInput{i} = InstanceInput {{\n\t\t\t\t\tSourceOp = "{tool}",\n\t\t\t\t\tSource = "{src}",\n\t\t\t\t\tPage = "{pg}",\n\t\t\t\t}},')
    if drive == "Transition":
        inputs.insert(1, f'\t\t\t\tMainInput2 = InstanceInput {{\n\t\t\t\t\tSourceOp = "{tool}",\n\t\t\t\t\tSource = "{spec["env_label"]}",\n\t\t\t\t}},')
    link, curve = "", ""
    if drive:
        link = '\n\t\t\t\t\tInputs = {\n\t\t\t\t\t\tProgress = Input {\n\t\t\t\t\t\t\tSourceOp = "SinmaTime",\n\t\t\t\t\t\t\tSource = "Value",\n\t\t\t\t\t\t},\n\t\t\t\t\t},'
        curve = f""",
\t\t\t\tSinmaTime = LUTLookup {{
\t\t\t\t\tCtrlWZoom = false,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tSource = Input {{ Value = FuID {{ "{drive}" }}, }},
\t\t\t\t\t\tLookup = Input {{
\t\t\t\t\t\t\tSourceOp = "SinmaTimeLookup",
\t\t\t\t\t\t\tSource = "Value",
\t\t\t\t\t\t}},
\t\t\t\t\t}},
\t\t\t\t}},
\t\t\t\tSinmaTimeLookup = LUTBezier {{
\t\t\t\t\tKeyColorSplines = {{
\t\t\t\t\t\t[0] = {{
\t\t\t\t\t\t\t[0] = {{ 0, RH = {{ 0.333333333333333, 0.333333333333333 }}, Flags = {{ Linear = true }} }},
\t\t\t\t\t\t\t[1] = {{ 1, LH = {{ 0.666666666666667, 0.666666666666667 }}, Flags = {{ Linear = true }} }}
\t\t\t\t\t\t}}
\t\t\t\t\t}},
\t\t\t\t\tSplineColor = {{ Red = 255, Green = 255, Blue = 255 }},
\t\t\t\t}}"""
    group = spec["name"].replace(" ", "_")
    nl = "\n"
    return f"""{{
\tTools = ordered() {{
\t\t{group} = GroupOperator {{
\t\t\tInputs = ordered() {{
{nl.join(inputs)}
\t\t\t}},
\t\t\tOutputs = {{
\t\t\t\tMainOutput1 = InstanceOutput {{
\t\t\t\t\tSourceOp = "{tool}",
\t\t\t\t\tSource = "Output",
\t\t\t\t}}
\t\t\t}},
\t\t\tViewInfo = GroupInfo {{ Pos = {{ 0, 0 }} }},
\t\t\tTools = ordered() {{
\t\t\t\t{tool} = Fuse.{spec["cls"]} {{
\t\t\t\t\tCtrlWShown = false,
\t\t\t\t\tNameSet = true,{link}
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 0, 0 }} }},
\t\t\t\t\tVersion = 200
\t\t\t\t}}{curve}
\t\t\t}},
\t\t}}
\t}},
\tActiveTool = "{group}"
}}
"""


if __name__ == "__main__":
    out = ROOT / "Fuses"
    out.mkdir(exist_ok=True)
    tpl = ROOT / "Templates" / "Edit" / "Effects"
    tpl.mkdir(parents=True, exist_ok=True)
    tra = ROOT / "Templates" / "Edit" / "Transitions"
    tra.mkdir(parents=True, exist_ok=True)
    for plugin in SPECS:
        lua = build_fuse(plugin)
        path = out / f"{plugin}.fuse"
        path.write_text(lua, encoding="utf-8", newline="\n")
        if not SPECS[plugin].get("template", True):
            print(path.name, path.stat().st_size // 1024, "KB, Fusion page only")
            continue
        setting = tpl / f"{SPECS[plugin]['name']}.setting"
        setting.write_text(build_setting(plugin, lua, "Duration" if plugin == "Sinma" else None), encoding="ascii", newline="\n")
        if plugin == "Sinma":
            (tra / setting.name).write_text(build_setting(plugin, lua, "Transition"), encoding="ascii", newline="\n")
        print(path.name, path.stat().st_size // 1024, "KB,", setting.name, setting.read_text().count("InstanceInput"), "controls")
