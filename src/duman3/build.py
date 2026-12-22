"""Builds DUMAN 3: Fuses/Duman3.fuse and its Edit page effects, with and without AI depth."""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import panel as P

ROOT = HERE.parent.parent
CLS, NAME = "DumanVolume", "DUMAN 3"
NEEDS = {       # helpers each pass is compiled with
    "Prep": "common space depth", "Guess": "common", "Spread": "common", "Join": "common depth", "Refine": "common", "Steady": "common", "Seed": "common atlas", "Pyramid": "common atlas",
    "Rays": "common atlas noise", "March": "common cubic atlas noise air volume", "Clean": "common", "Final": "common cubic atlas space noise air",
}


def sections():
    text = (HERE / "kernels.dctl").read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r"^//@(\w+)(?: (\w+))?(?: ([\w ]+))?\n(.*?)(?=^//@|\Z)", text, re.S | re.M):
        out[m.group(2) if m.group(1) == "pass" else m.group(1)] = (m.group(4).strip() + "\n", (m.group(3) or "").split() if m.group(1) == "pass" else None)
    return out


def kernels():
    """pass -> (source, names of its input textures)"""
    s = sections()
    return {k: ("".join(s[n][0] for n in need.split()) + s[k][0], s[k][1]) for k, need in NEEDS.items()}


def q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def num(v):
    return repr(float(v)) if isinstance(v, float) else str(v)


SOURCES = {m for _, r in P.HIDE for m in re.findall(r"'(\w+)'", r)}


def control(c):
    cid, label, kind, d, x, tip = c
    head = f'    I.{cid} = self:AddInput({q(label)}, "{cid}", {{ INPS_StatusText = {q(tip)}, LINKID_DataType = "{"Point" if kind == "point" else "Number"}",'
    if cid in SOURCES:
        head += " INP_DoNotifyChanged = true,"
    if kind in ("num", "int"):
        return head + f'\n        INPID_InputControl = "SliderControl", INP_Default = {num(d)}, INP_MinScale = {num(x[0])}, INP_MaxScale = {num(x[1])}, INP_MinAllowed = {num(x[0])}, INP_MaxAllowed = {num(x[1])},' + \
            (" INP_Integer = true," if kind == "int" else "") + " })"
    if kind == "combo":
        return head + f'\n        INPID_InputControl = "ComboControl", INP_Integer = true, INP_Default = {d}, CC_LabelPosition = "Horizontal",' + "".join(f"\n        {{ CCS_AddString = {q(s)}, }}," for s in x) + "\n    })"
    if kind == "row":
        return head + f'\n        INPID_InputControl = "MultiButtonControl", INP_Integer = true, INP_Default = {d}, MBTNC_StretchToFit = true,' + \
            "".join(f"\n        {{ MBTNC_AddButton = {q(s)}, MBTNCD_ButtonWidth = {1 / len(x)!r}, }}," for s in x) + "\n    })"
    if kind == "check":
        return head + f' INPID_InputControl = "CheckboxControl", INP_Integer = true, INP_Default = {d}, }})'
    if kind == "point":
        return head + f'\n        INPID_InputControl = "OffsetControl", INPID_PreviewControl = "CrosshairControl", CHC_Style = "NormalCross", INP_DefaultX = {d[0]}, INP_DefaultY = {d[1]}, }})'
    group = 100 + sum(map(ord, cid))
    out = []
    for i, (k, n) in enumerate(zip("rgb", ("Red", "Green", "Blue"))):
        first = f"ICS_Name = {q(label)}, CLRC_ShowWheel = false, " if i == 0 else ""
        out.append(f'    I.{cid}_{k} = self:AddInput("{n}", "{cid}{n}", {{ {first}INPS_StatusText = {q(tip)}, LINKID_DataType = "Number",\n        INPID_InputControl = "ColorControl", '
                   f"INP_Default = {d[i]}, INP_MinScale = 0.0, INP_MaxScale = 1.0, IC_ControlGroup = {group}, IC_ControlID = {i}, }})")
    return "\n".join(out)


def create_lua():
    L = [f"""    I.Title = self:AddInput({q(f'<font color="#c9d4de"><b>DUMAN {P.VERSION}</b></font> <font color="#8d969e">volumetric air, light and smoke</font>')}, "Title", {{
        LINKID_DataType = "Text", INPID_InputControl = "LabelControl", INP_External = false, INP_Passive = true, }})
    I.Look = self:AddInput("Look", "Look", {{ INPS_StatusText = "A starting point for all pages. Depth and Output keep your settings.", LINKID_DataType = "Number",
        INPID_InputControl = "ComboControl", INP_Integer = true, INP_Default = 0, INP_External = false, INP_Passive = true, CC_LabelPosition = "Horizontal","""]
    L += [f"        {{ CCS_AddString = {q(n)}, }}," for n, _ in P.LOOKS]
    L.append("""    })
    I.LoadLook = self:AddInput("Load Look", "LoadLook", { INPS_StatusText = "Copies the chosen look into the controls.", LINKID_DataType = "Number",
        INPID_InputControl = "ButtonControl", INP_External = false, INP_DoNotifyChanged = true, INP_InitialNotify = false, ICD_Width = 1.0, })""")
    for i, (page, intro, nests) in enumerate(P.PAGES):
        if i:
            L.append(f'    self:AddControlPage("{page}")')
        L.append(f"""    I.{page}Intro = self:AddInput({q('<font color="#8d969e"><i>' + intro + '</i></font>')}, "{page}Intro", {{
        LINKID_DataType = "Text", INPID_InputControl = "LabelControl", INP_External = false, INP_Passive = true, }})""")
        for nest, cs in nests:
            L.append(f'    self:BeginControlNest({q(nest)}, "{page}{re.sub("[^A-Za-z]", "", nest)}Nest", true)')
            L += [control(c) for c in cs]
            L.append("    self:EndControlNest()")
    return "\n".join(L)


def looks_lua():
    out = []
    for name, _ in P.LOOKS:
        v = P.look(name)
        vals = []
        for _, _, (cid, _, kind, *_r) in P.rows():
            if cid in P.KEEP:
                continue
            if kind == "color":
                vals += [f"{cid}_{k} = {x}" for k, x in zip("rgb", v[cid])]
            elif kind == "point":
                vals.append(f"{cid} = {{ {v[cid][0]}, {v[cid][1]} }}")
            else:
                vals.append(f"{cid} = {num(v[cid])}")
        out.append(f"    {{ name = {q(name)}, values = {{ {', '.join(vals)} }} }},")
    return "LOOKS = {\n" + "\n".join(out) + "\n}"


def fill_lua():
    """copies the panel into the parameter block"""
    L = []
    for _, _, (cid, _, kind, *_r) in P.rows():
        if cid in P.LUA_ONLY:
            continue
        if kind == "point":
            a, b = P.POINTS[cid]
            L.append(f"    pt = I.{cid}:GetValue(req); base.{a}, base.{b} = pt.X, pt.Y")
        elif kind == "color":
            L += [f"    base.{cid}_{k} = I.{cid}_{k}:GetValue(req).Value" for k in "rgb"]
        elif kind == "num":
            L.append(f"    base.{cid} = I.{cid}:GetValue(req).Value")
        else:
            L.append(f"    base.{cid} = math.floor(I.{cid}:GetValue(req).Value + 0.5)")
    return "\n".join(L)


def fuse():
    ks = kernels()
    nl = "\n"
    for k, (src, _) in ks.items():
        assert "]==]" not in src
    return f'''--[[
  DUMAN {P.VERSION}: volumetric air, light and smoke for DaVinci Resolve.
  GENERATED FILE: edit src/duman3 and run build.py there.
]]

FuRegisterClass("{CLS}", CT_Tool, {{
    REGS_Name = "{NAME}",
    REGS_Category = "Fuses\\\\DUMAN",
    REGS_OpIconString = "DUM",
    REGS_OpDescription = "Volumetric air, light and smoke",
    REG_OpNoMask = false,
    REG_NoBlendCtrls = false,
    REG_NoObjMatCtrls = true,
    REG_NoMotionBlurCtrls = true,
    REG_Fuse_NoEdit = false,
    REG_Fuse_NoReload = false,
    REG_Version = 300,
}})

ParamsDecl = [==[
{nl.join(f"    {t} {n};" for t, n in P.params())}
]==]

KERNELS = {{
{nl.join(f"{k} = [==[{nl}{src}]==]," for k, (src, _) in ks.items())}
}}
TEXTURES = {{ {", ".join(f"{k} = {{ {', '.join(q(t) for t in tx)} }}" for k, (_, tx) in ks.items())} }}

{looks_lua()}

I = {{}}

-- Controls that only matter for some settings hide themselves.
HIDE = {{
{nl.join(f'    {{ "{t}", function(n, x) return {r} end }},' for t, r in P.HIDE)}
}}
local function parts(name)
    if I[name] then return {{ I[name] }} end
    return {{ I[name .. "_r"], I[name .. "_g"], I[name .. "_b"] }}
end
function UpdateVisibility(time, inp, param)
    local function x(name)
        if I[name] == inp and inp ~= nil and param ~= nil then return param.Value or 0 end
        local v = I[name]:GetSource(time)
        return v and v.Value or 0
    end
    local function n(name) return math.floor(x(name) + 0.5) end
    for _, r in ipairs(HIDE) do
        local ok, show = pcall(r[2], n, x)
        show = not ok or (show and true or false)
        for _, c in ipairs(parts(r[1])) do c:SetAttrs({{ IC_Visible = show, PC_Visible = show }}) end
    end
end

function Create()
{create_lua()}

    InImage = self:AddInput("Input", "Input", {{ LINKID_DataType = "Image", LINK_Main = 1 }})
    InDepth = self:AddInput("Depth", "Depth", {{ LINKID_DataType = "Image", LINK_Main = 2, INP_Required = false }})
    OutImage = self:AddOutput("Output", "Output", {{ LINKID_DataType = "Image", LINK_Main = 1 }})
end

function OnAddToFlow()
    UpdateVisibility(0)
end

function NotifyChanged(inp, param, time)
    if inp == nil then return end
    if param ~= nil and inp == I.LoadLook then
        local look = LOOKS[math.floor(I.Look:GetSource(time).Value + 0.5) + 1]
        for k, v in pairs(look and look.values or {{}}) do
            if type(v) == "table" then I[k]:SetSource(Point(v[1], v[2]), time) else I[k]:SetSource(Number(v), time) end
        end
        UpdateVisibility(time)
    else
        UpdateVisibility(time, inp, param)
    end
end

-- One GPU pass: kernel, size of its output, input pictures, parameters that differ from the panel.
local function pass(req, base, name, w, h, inputs, extra, out)
    local node = DVIPComputeNode(req, "Duman" .. name, KERNELS[name], "DumanParams", ParamsDecl)
    if not node then error("kernel " .. name .. " could not be created") end
    local p = node:GetParamBlock(ParamsDecl)
    for k, v in pairs(base) do p[k] = v end
    p.dw, p.dh = w, h
    for k, v in pairs(extra or {{}}) do p[k] = v end
    node:SetParamBlock(p)
    out = out or Image({{
        IMG_Document = self.Comp, IMG_Width = w, IMG_Height = h, IMG_Depth = 8, IMG_ProxyScale = 1,
        IMAT_OriginalWidth = w, IMAT_OriginalHeight = h, IMG_Quality = true, IMG_MotionBlurQuality = true,
    }})
    for i, t in ipairs(TEXTURES[name]) do node:AddInput(t, inputs[i]) end
    node:AddOutput("dst", out)
    if not node:RunSession(req) then error("kernel " .. name .. " failed") end
    return out
end

-- frame and depth -> working picture with a clean distance channel
local function working(req, base, img, depth)
    local w, h = base.lw, base.lh
    local set = {{ sw = img.DataWindow:Width(), sh = img.DataWindow:Height(), zw = 1, zh = 1 }}
    if depth then set.zw, set.zh = depth.DataWindow:Width(), depth.DataWindow:Height() end
    local low = pass(req, base, "Prep", w, h, {{ img, depth or img }}, set)
    if base.depthMode == 0 then
        local cue, unit = pass(req, base, "Guess", w, h, {{ low }}), math.max(w, h) / 960
        for _, s in ipairs({{ 32, 16, 8, 24, 12, 4, 16, 8, 2, 1 }}) do cue = pass(req, base, "Spread", w, h, {{ low, cue }}, {{ lv = math.max(1, math.floor(s * unit + 0.5)) }}) end
        low = pass(req, base, "Join", w, h, {{ low, cue }})
    elseif base.depthMode < 3 and (base.edgeSnap > 0 or base.grow ~= 0) then
        for _, s in ipairs({{ 4, 2, 1 }}) do low = pass(req, base, "Refine", w, h, {{ low }}, {{ lv = s }}) end
    end
    return low
end

local function render(req, img, out)
    local W, H = img.DataWindow:Width(), img.DataWindow:Height()
    local base = {{ sw = W, sh = H, zw = 1, zh = 1, lv = 0, levels = 1, frame = math.floor(req.Time + 0.5) }}
    local pt
{fill_lua()}
    base.aspect = (W * (img.XScale or 1)) / (H * (img.YScale or 1))
    -- the long side of the frame is 36 mm of film; tanf is the height of the view at distance 1
    base.tanf = 36.0 / math.max(I.tele:GetValue(req).Value, 1) / math.max(base.aspect, 1)
    local rate = 24
    pcall(function() rate = tonumber(self.Comp:GetPrefs("Comp.FrameFormat.Rate")) or 24 end)
    if rate <= 0 then rate = 24 end
    base.time = req.Time / rate
    base.seed = math.floor(I.seedCtl:GetValue(req).Value + 0.5)

    local quality = math.floor(I.qualityCtl:GetValue(req).Value + 0.5)
    if quality > 2 then quality = req:IsQuick() and 1 or 2 end
    base.quality = quality

    local depth = InDepth:GetValue(req)
    local from = math.floor(I.depthFrom:GetValue(req).Value + 0.5)
    if from == 0 then from = depth and 1 or 3 end
    if from == 1 and not depth then from = 3 end
    base.depthMode = ({{ 1, 2, 0, 3 }})[from]
    if from ~= 1 then depth = nil end

    -- the air is soft: it is worked out on a smaller picture and brought back along the edges
    local long = math.min(math.max(W, H), ({{ 640, 960, 1440 }})[quality + 1])
    base.lw = math.max(2, math.floor(W * long / math.max(W, H) / 2 + 0.5) * 2)
    base.lh = math.max(2, math.floor(H * long / math.max(W, H) / 2 + 0.5) * 2)
    base.aw, base.ah = base.lw / 2, base.lh / 2
    local n, m = 1, math.max(base.aw, base.ah)
    while m > 1 do m = math.ceil(m / 2); n = n + 1 end
    base.levels = math.min(n, 12)

    local low = working(req, base, img, depth)
    if base.steady > 0 and base.depthMode < 3 then
        pcall(function()
            local near = {{}}
            for i, d in ipairs({{ -1, 1 }}) do
                local im = InImage:GetSource(req.Time + d, req:GetFlags())
                local dp = depth and InDepth:GetSource(req.Time + d, req:GetFlags()) or nil
                near[i] = (im and (dp or not depth)) and working(req, base, im, dp) or low
            end
            low = pass(req, base, "Steady", base.lw, base.lh, {{ low, near[1], near[2] }})
        end)
    end

    local atw, ath = 2 * (base.aw + math.floor((base.aw + 1) / 2) + 2), base.ah + 24
    local atlas = pass(req, base, "Seed", atw, ath, {{ low }})
    for k = 1, base.levels - 1 do atlas = pass(req, base, "Pyramid", atw, ath, {{ atlas }}, {{ lv = k }}) end

    local rays = atlas
    if base.rayPower > 0 then
        for k = 0, 2 do rays = pass(req, base, "Rays", base.aw, base.ah, {{ rays }}, {{ lv = k }}) end
    end

    local vol = pass(req, base, "March", base.lw, base.lh, {{ low, atlas }})
    for _, s in ipairs({{ 1, 2 }}) do vol = pass(req, base, "Clean", base.lw, base.lh, {{ vol, low }}, {{ lv = s }}) end
    return pass(req, base, "Final", W, H, {{ img, low, vol, rays, atlas }}, nil, out)
end

function Process(req)
    local img = InImage:GetValue(req)
    local out = Image({{ IMG_Like = img }})
    local ok, res = pcall(render, req, img, out)
    if ok then
        OutImage:Set(req, res)
    else
        print("DUMAN: " .. tostring(res))
        OutImage:Set(req, img)
    end
end
'''


def setting(ai):
    """Edit page effect: a macro with every control. With ai it holds Resolve's own Depth Map node."""
    tool, group = "Duman3", "DUMAN_3_AI_Depth" if ai else "DUMAN_3"
    rows = [("Look", "Haze"), ("LoadLook", "Haze")]
    for page, _, (cid, _, kind, *_r) in P.rows():
        if ai and cid in ("depthFrom",):
            continue
        rows += [(cid + n, page) for n in ("Red", "Green", "Blue")] if kind == "color" else [(cid, page)]
    first = "Split" if ai else tool
    L = [f'\t\t\t\tMainInput1 = InstanceInput {{ SourceOp = "{first}", Source = "Input", }},']
    if not ai:
        L.append(f'\t\t\t\tMainInput2 = InstanceInput {{ SourceOp = "{tool}", Source = "Depth", }},')
    L += [f'\t\t\t\tInput{i} = InstanceInput {{ SourceOp = "{tool}", Source = "{s}", Page = "{p}", }},' for i, (s, p) in enumerate(rows, 1)]
    inner, link = "", ""
    if ai:
        inner = """\t\t\t\tSplit = BrightnessContrast {
\t\t\t\t\tNameSet = true,
\t\t\t\t\tViewInfo = OperatorInfo { Pos = { -220, 0 } },
\t\t\t\t},
\t\t\t\tAIDepth = DepthMap {
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = { Input = Input { SourceOp = "Split", Source = "Output", }, DepthMapPreview = Input { Value = 1, }, },
\t\t\t\t\tViewInfo = OperatorInfo { Pos = { -110, 66 } },
\t\t\t\t},
"""
        link = 'Inputs = {\n\t\t\t\t\t\tInput = Input { SourceOp = "Split", Source = "Output", },\n\t\t\t\t\t\tDepth = Input { SourceOp = "AIDepth", Source = "Output", },\n\t\t\t\t\t},\n\t\t\t\t\t'
    nl = "\n"
    return f"""{{
\tTools = ordered() {{
\t\t{group} = GroupOperator {{
\t\t\tInputs = ordered() {{
{nl.join(L)}
\t\t\t}},
\t\t\tOutputs = {{ MainOutput1 = InstanceOutput {{ SourceOp = "{tool}", Source = "Output", }} }},
\t\t\tViewInfo = GroupInfo {{ Pos = {{ 0, 0 }} }},
\t\t\tTools = ordered() {{
{inner}\t\t\t\t{tool} = Fuse.{CLS} {{
\t\t\t\t\tCtrlWShown = false,
\t\t\t\t\tNameSet = true,
\t\t\t\t\t{link}ViewInfo = OperatorInfo {{ Pos = {{ 0, 0 }} }},
\t\t\t\t\tVersion = 300
\t\t\t\t}}
\t\t\t}},
\t\t}}
\t}},
\tActiveTool = "{group}"
}}
"""


if __name__ == "__main__":
    out = ROOT / "Fuses" / "Duman3.fuse"
    out.write_text(fuse(), encoding="ascii", newline="\n")
    fx = ROOT / "Templates" / "Edit" / "Effects"
    (fx / "DUMAN 3.setting").write_text(setting(False), encoding="ascii", newline="\n")
    (fx / "DUMAN 3 AI Depth.setting").write_text(setting(True), encoding="ascii", newline="\n")
    print(out.name, out.stat().st_size // 1024, "KB,", len(list(P.rows())), "controls,", len(P.params()), "parameters,", len(P.LOOKS), "looks")
