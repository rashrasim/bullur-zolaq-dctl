-- Runs a .fuse inside Resolve's own LuaJIT with a stand-in for the Fusion API.
-- Checks Create, the preset button and Process, and that every GPU parameter
-- is filled with the value the DCTL preset would use.
-- Expects globals FUSE_PATH and EXPECTED_PATH (set by the caller).

local fails, checks = 0, 0
local function check(ok, what)
    checks = checks + 1
    if not ok then fails = fails + 1; print("FAIL " .. what) end
end

CT_Tool = 1
TEX_FILTER_MODE_POINT, TEX_FILTER_MODE_LINEAR = 0, 1
TEX_ADDRESS_MODE_CLAMP, TEX_NORMALIZED_COORDS_FALSE = 0, 0
function FuRegisterClass(name, kind, attrs) REG = { name = name, attrs = attrs } end

local inputs, order = {}, {}
local Input = {}
Input.__index = Input
function Input:GetValue(req)
    local t = self.attrs.LINKID_DataType
    if t == "Point" then return { X = self.x, Y = self.y } end
    if t == "Image" then return self.img end
    return { Value = self.v }
end
function Input:GetSource(time) return self:GetValue(nil) end
function Input:SetSource(val, time)
    if val.X then self.x, self.y = val.X, val.Y else self.v = val.Value end
    self.keyed = (self.keyed or 0) + 1
end
function Input:SetAttrs(a) for k, v in pairs(a) do self.attrs[k] = v end end

self = { Comp = {} }
local pages, depth = 1, 0
function self:AddInput(label, id, attrs)
    check(inputs[id] == nil, "duplicate control id " .. id)
    check(id:match("^[A-Za-z_][A-Za-z0-9_]*$") ~= nil, "bad control id " .. id)
    local o = setmetatable({ label = label, id = id, attrs = attrs, page = pages }, Input)
    if attrs.LINKID_DataType == "Point" then
        o.x, o.y = attrs.INP_DefaultX, attrs.INP_DefaultY
        check(o.x and o.y, "point without default " .. id)
    else
        o.v = attrs.INP_Default
        if attrs.INP_MinAllowed and o.v then
            check(o.v >= attrs.INP_MinAllowed and o.v <= attrs.INP_MaxAllowed, "default outside range " .. id)
        end
        if attrs.INPID_InputControl == "MultiButtonControl" then
            local n = 0
            for _, e in ipairs(attrs) do if e.MBTNC_AddButton then n = n + 1 end end
            check(n > 1 and o.v < n, "button row default out of range " .. id)
        end
        if attrs.INPID_InputControl == "ComboControl" then
            local n = 0
            for _, e in ipairs(attrs) do if e.CCS_AddString then n = n + 1 end end
            check(n > 0 and o.v < n, "combo default out of list " .. id)
        end
    end
    inputs[id] = o
    order[#order + 1] = o
    return o
end
function self:AddOutput(label, id, attrs) return { Set = function(s, req, img) OUTPUT = img end } end
function self:AddControlPage(name) pages = pages + 1 end
function self:BeginControlNest(label, id, open) depth = depth + 1 end
function self:EndControlNest() depth = depth - 1 end

function Number(v) return { Value = v } end
function Point(x, y) return { X = x, Y = y } end
local function mkimg(w, h)
    return { Width = w, Height = h, XScale = 1, YScale = 1,
             DataWindow = { Width = function() return w end, Height = function() return h end },
             Resize = function(s, dst, opts) RESIZED = opts end }
end
function Image(attrs) return mkimg(1920, 1080) end

NODE = nil
function DVIPComputeNode(req, kname, src, pname, decl)
    local fields, n = {}, 0
    for typ, name in decl:gmatch("(%a+)%s+([%w_]+);") do fields[name] = typ; n = n + 1 end
    check(src:find("__KERNEL__ void " .. kname, 1, true) ~= nil, "kernel " .. kname .. " not in source")
    local node = { fields = fields, count = n, set = {}, inputs = {} }
    local block = setmetatable({}, { __newindex = function(t, k, v)
        check(fields[k] ~= nil, "unknown parameter " .. tostring(k))
        check(type(v) == "number" and v == v, "bad value for " .. tostring(k))
        if fields[k] == "int" then check(v == math.floor(v), "int parameter gets a fraction " .. k) end
        node.set[k] = v
    end })
    function node:GetParamBlock(d) return block end
    function node:SetParamBlock(b)
        for k in pairs(fields) do check(node.set[k] ~= nil, "parameter never set: " .. k) end
    end
    function node:AddInput(name, img) node.inputs[name] = img end
    function node:AddOutput(name, img) node.out = img end
    function node:RunSession(req) return true end
    NODE = node
    return node
end

-- the Fuse gets an environment of its own that falls back to this stand-in API
local S = setmetatable({}, { __index = getfenv(1) })
local chunk = assert(loadfile(FUSE_PATH))
setfenv(chunk, S)
chunk()
EXPECTED = dofile(EXPECTED_PATH)

S.Create()
check(depth == 0, "control nests are not closed")
check(REG and REG.attrs.REGS_Category ~= nil, "FuRegisterClass missing")
print(string.format("controls %d, pages %d", #order, pages))

local req = { Time = 7, IsQuick = function() return false end }
S.InImage.img = mkimg(1920, 1080)
S.Process(req)
check(OUTPUT == NODE.out, "output is not the kernel result")
check(NODE.set.ui_quality == 3, "Auto quality should render Final when not in quick mode")
check(NODE.set.frame == 7 and NODE.set.imgW == 1920 and NODE.set.imgH == 1080, "frame or size not passed")
check(NODE.set.useEnv == 0, "environment used although nothing is connected")

-- every preset through the Load button must give the DCTL preset's numbers
local worst = 0
for i, exp in ipairs(EXPECTED) do
    S.I.Preset.v = i - 1
    S.NotifyChanged(S.I.Load, Number(1), 0)
    S.Process(req)
    for k, v in pairs(exp.values) do
        local got = NODE.set[k]
        local err = math.abs((got or 1e9) - v)
        if err > 1e-4 * math.max(1, math.abs(v)) then
            check(false, string.format("%s: %s = %s, DCTL has %s", exp.name, k, tostring(got), tostring(v)))
        else
            checks = checks + 1
            if err > worst then worst = err end
        end
    end
end
print(string.format("presets %d, largest difference %.2g", #EXPECTED, worst))

-- a second input of another size is fitted and switched on
S.InEnv.img = mkimg(1280, 720)
S.Process(req)
check(RESIZED ~= nil and RESIZED.RSZ_Width == 1920, "environment input not fitted to the frame")
check(NODE.set.useEnv == 1, "environment input not switched on")
-- motion file: the kernel must get the rest pose plus the file's motion at this time
if S.I.MotionFile and MOTION_EXPECT then
    S.InEnv.img = nil
    for _, case in ipairs(MOTION_EXPECT) do
        S.I.MotionFile.v = nil
        S.I.MotionAmount.v, S.I.MotionOffset.v, S.I.MotionLoop.v, S.I.MotionKind.v = case.amount, case.offset, 1, case.kind
        req.Time = case.frame
        S.Process(req)
        local rest = { tiltX = NODE.set.ui_tiltX, tiltY = NODE.set.ui_tiltY, roll = NODE.set.ui_roll, posX = NODE.set.ui_posX, posY = NODE.set.ui_posY }
        S.I.MotionFile.v = case.path
        S.Process(req)
        local got = { NODE.set.ui_tiltX - rest.tiltX, NODE.set.ui_tiltY - rest.tiltY, NODE.set.ui_roll - rest.roll,
                      NODE.set.ui_posX - rest.posX, NODE.set.ui_posY - rest.posY }
        local want = { case.rx, case.ry, case.rz, 2 * case.x, 2 * case.y }
        for j = 1, 5 do
            check(math.abs(got[j] - want[j]) < 1e-3 * math.max(1, math.abs(want[j])),
                  string.format("motion %s frame %d value %d: got %.5f want %.5f", case.name, case.frame, j, got[j], want[j]))
        end
    end
    print(string.format("motion cases %d", #MOTION_EXPECT))
end
-- every visibility rule names controls that exist, and flipping its source flips it
local function shown(name)
    local t = S.I[name] or S.I[name .. "_r"]
    return t.attrs.IC_Visible ~= false
end
for _, name in ipairs(S.VIS_SOURCE_NAMES) do check(S.I[name] ~= nil, "visibility source missing " .. name) end
for _, r in ipairs(S.VISIBILITY) do
    check(S.I[r[1]] ~= nil or S.I[r[1] .. "_r"] ~= nil, "visibility target missing " .. r[1])
    check(type(r[2]) == "function", "visibility rule is not a function " .. r[1])
end
local function set(name, v) S.I[name].v = v; S.NotifyChanged(S.I[name], Number(v), 0) end
if S.I.shape then
    set("mode", 0); check(shown("fshape") and not shown("shape") and not shown("Size") and not shown("thick"), "lens filter hides the glass object")
    set("fshape", 6); check(not shown("fcount") and shown("hole"), "cone halo: no density, has a clear centre")
    set("fshape", 10); check(not shown("hole"), "stretch bar has no clear centre")
    set("fshape", 13); check(shown("patMove") and shown("fcount"), "water beads can move")
    set("fshape", 0); check(not shown("patMove"), "fluted glass does not move")
    set("mode", 1); check(not shown("fshape") and shown("shape") and shown("Size"), "glass object shows its shape")
    set("shape", 8); check(not shown("thick") and not shown("facets"), "a ball hides thickness and facets")
    set("shape", 4); check(shown("facets") and shown("curve"), "kaleido shows facets and curvature")
    set("count", 1); check(not shown("spacing"), "one glass hides the array controls")
    set("count", 3); check(shown("spacing") and shown("layout"), "three glasses show the array controls")
    set("mat", 2); check(not shown("ior"), "a real material hides the IOR slider")
    set("mat", 0); check(shown("ior"), "custom IOR shows the IOR slider")
    set("light", 0); check(not shown("lightC"), "no light hides its colour")
    S.I.MotionFile.v = "x.csv"; S.NotifyChanged(S.I.MotionFile, { Value = "x.csv" }, 0); check(shown("MotionAmount"), "a motion file shows its controls")
    S.I.MotionFile.v = ""; S.NotifyChanged(S.I.MotionFile, { Value = "" }, 0); check(not shown("MotionAmount"), "no motion file hides its controls")
elseif S.I.Progress then
    set("mode", 0); check(shown("pLen") and not shown("gW") and not shown("sDelay") and shown("Before"), "pull shows its own controls")
    set("mode", 1); check(shown("gW") and not shown("band") and not shown("After"), "glass shows its own controls")
    set("mode", 2); check(shown("sDelay") and not shown("gW") and shown("After"), "spectrum shows its own controls")
    set("neg", 0); check(not shown("negP"), "no negative hides its position")
    set("neg", 2); check(shown("negP"), "a negative shows its position")
    -- Progress driven by the Edit page: 0 on the first frame, 1 on the last one
    for _, n in ipairs({ 4, 8, 13, 24 }) do
        local keep = S.I.Progress.GetSource
        local at = function(t) return math.max(0, math.min(1, t / (n - 1))) end
        S.I.Progress.GetValue = function(s, r) return { Value = at(r.Time) } end
        S.I.Progress.GetSource = function(s, t) return { Value = at(t) } end
        for f = 0, n - 1 do
            req.Time = f
            S.Process(req)
            check(NODE.set.ui_len == n, "length found " .. tostring(NODE.set.ui_len) .. " instead of " .. n)
            check(math.abs(NODE.set.prog - (f + 0.5) / n) < 1e-6, "progress at the middle of frame " .. f)
        end
        S.I.Progress.GetValue, S.I.Progress.GetSource = nil, nil
    end
    req.Time = 7
elseif S.I.GrainPos then
    set("grain", 0); check(not shown("GrainPos") and not shown("gSize"), "no grain hides the patch")
    set("grain", 1); check(shown("GrainPos") and shown("gSize"), "grain shows the patch")
    set("shd", 0); check(not shown("shX"), "no shadow hides its place")
    set("shd", 0.5); check(shown("shX") and shown("shS"), "a shadow shows its place")
    set("wrap", 0); set("back", 0); check(not shown("reach"), "no light hides the reach")
    set("back", 1); check(shown("reach"), "light on the background shows the reach")
elseif S.I.LightPos then
    set("type", 0); check(not shown("cone") and not shown("ldist"), "a sun hides beam controls")
    set("type", 2); check(shown("cone") and shown("AimPos") and shown("ldist"), "a beam shows its controls")
    set("gobo", 0); check(not shown("gScale"), "no opening hides its size")
    set("gobo", 3); check(shown("gScale") and shown("gMove"), "leaves show size and motion")
    set("optic", 0); check(not shown("optA"), "no rings hides their strength")
    set("optic", 2); check(shown("drop"), "a corona shows droplet size")
    set("depth", 1); check(not shown("DepthFrom"), "flat backdrop hides the depth map")
    set("depth", 3); check(shown("DepthFrom") and shown("dInv"), "depth map shows its controls")
    set("dust", 0); check(not shown("dSize"), "no dust hides its size")
    set("air", 0); check(shown("dens") and not shown("vis"), "original air shows density")
    set("air", 1); check(shown("vis") and shown("dsz") and not shown("dens"), "real droplets show visibility")
else
    set("lamp", 0); check(not shown("LampPos"), "no extra lamp hides its position")
    set("lamp", 1); check(shown("LampPos") and shown("lampC"), "extra lamp shows its position and colour")
    set("mode", 0); check(not shown("FocusCenter") and not shown("dFocus"), "whole frame hides focus and depth controls")
    set("mode", 1); check(shown("FocusCenter") and not shown("dFocus"), "focus oval shows its controls")
    set("mode", 2); check(shown("dFocus") and not shown("FocusCenter"), "depth map shows its controls")
    set("coat", 3); check(shown("coatC") and not shown("coatNm"), "custom coating shows the colour")
    set("coat", 4); check(shown("coatNm") and not shown("coatC"), "a coating layer shows its wavelength")
    set("char", 0); check(shown("sLines") and not shown("sens"), "the original lens shows streak lines")
    set("char", 1); check(shown("sens") and not shown("sLines"), "the traced lens shows the sensor reflection")
end

-- Surprise Me: forty looks, every value inside its control, every look renders
for n = 1, 40 do
    S.NotifyChanged(S.I.Surprise, Number(1), 0)
    for _, o in ipairs(order) do
        local a = o.attrs
        if a.LINKID_DataType == "Number" and o.v ~= nil then
            if a.INP_MinAllowed then check(o.v >= a.INP_MinAllowed - 1e-9 and o.v <= a.INP_MaxAllowed + 1e-9, "surprise out of range " .. o.id .. " = " .. o.v) end
            local items = 0
            for _, e in ipairs(a) do if e.CCS_AddString or e.MBTNC_AddButton then items = items + 1 end end
            if items > 0 then check(o.v == math.floor(o.v) and o.v >= 0 and o.v < items, "surprise picks a missing item " .. o.id) end
            if a.INP_Integer then check(o.v == math.floor(o.v), "surprise gives a fraction to " .. o.id) end
        end
    end
    S.Process(req)
end
print("surprise looks 40")
S.NotifyChanged(S.I.ResetPos, Number(1), 0)
local c = S.I.Center or S.I.FocusCenter or S.I.LightPos or S.I.Before or S.I.GrainPos
local rx, ry = 0.5, 0.5
if S.I.GrainPos then rx, ry = 0.1, 0.875 end
check(c.x == rx and c.y == ry, "Reset Placement centres the glass")

req.IsQuick = function() return true end
S.Process(req)
check(NODE.set.ui_quality == 1, "Auto quality should be Standard in quick mode")

print(string.format("%s: %d checks, %d failed", REG.name, checks, fails))
print(fails == 0 and "ALL PASSED" or "FAILED")
