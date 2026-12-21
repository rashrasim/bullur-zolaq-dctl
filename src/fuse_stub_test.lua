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
req.IsQuick = function() return true end
S.Process(req)
check(NODE.set.ui_quality == 1, "Auto quality should be Standard in quick mode")

print(string.format("%s: %d checks, %d failed", REG.name, checks, fails))
print(fails == 0 and "ALL PASSED" or "FAILED")
