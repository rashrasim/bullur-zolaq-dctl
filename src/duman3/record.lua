-- Runs the real Fuse in Resolve's own LuaJIT against a stand-in Fusion API and writes down every GPU pass it asks
-- for: kernel, sizes, pictures and parameters. run.py then plays that list on the GPU, so a test covers the Lua host
-- and the kernels together. Expects FUSE_PATH and JOBS (list of { w, h, zw, zh, time, quick, load, set = { ... } }).

local fails = 0
local function check(ok, what) if not ok then fails = fails + 1; print("FAIL " .. what) end end

CT_Tool = 1
function FuRegisterClass(name, kind, attrs) REG = { name = name, attrs = attrs } end
function Number(v) return { Value = v } end
function Point(x, y) return { X = x, Y = y } end

local inputs, order, page, depth = {}, {}, 1, 0
local Input = {}
Input.__index = Input
function Input:GetValue(req)
    if self.attrs.LINKID_DataType == "Point" then return { X = self.x, Y = self.y } end
    if self.attrs.LINKID_DataType == "Image" then return self.img end
    return { Value = self.v }
end
function Input:GetSource(time, flags)
    if self.attrs.LINKID_DataType == "Image" and self.img then
        local i = {}
        for k, v in pairs(self.img) do i[k] = v end
        i.id = self.img.id .. (time < NOW and "-" or "+")
        return i
    end
    return self:GetValue()
end
function Input:SetSource(val)
    if val.X then self.x, self.y = val.X, val.Y else self.v = val.Value end
    self:inside()
end
function Input:SetAttrs(a) for k, v in pairs(a) do self.attrs[k] = v end end
function Input:inside()
    local a = self.attrs
    if a.INP_MinAllowed and self.v then check(self.v >= a.INP_MinAllowed and self.v <= a.INP_MaxAllowed, "value outside range: " .. self.id .. " = " .. tostring(self.v)) end
    local n = 0
    for _, e in ipairs(a) do if e.MBTNC_AddButton or e.CCS_AddString then n = n + 1 end end
    if n > 0 then check(self.v >= 0 and self.v < n, "choice outside the list: " .. self.id) end
end

self = { Comp = { GetPrefs = function() return 24 end } }
function self:AddInput(label, id, attrs)
    check(inputs[id] == nil and inputs[id:lower()] == nil, "duplicate control id " .. id)
    check(id:match("^[A-Za-z_][A-Za-z0-9_]*$") ~= nil, "bad control id " .. id)
    local ctl = attrs.INPID_InputControl
    check(ctl == nil or ctl == "LabelControl" or attrs.INPS_StatusText ~= nil, "no help for " .. id)
    local o = setmetatable({ label = label, id = id, attrs = attrs, page = page, v = attrs.INP_Default, x = attrs.INP_DefaultX, y = attrs.INP_DefaultY }, Input)
    if attrs.LINKID_DataType == "Point" then check(o.x and o.y, "point without default " .. id) end
    o:inside()
    inputs[id], inputs[id:lower()] = o, o
    order[#order + 1] = o
    return o
end
function self:AddOutput() return { Set = function(_, _, img) OUTPUT = img end } end
function self:AddControlPage() page = page + 1 end
function self:BeginControlNest() depth = depth + 1 end
function self:EndControlNest() depth = depth - 1 end

local count = 0
local function picture(w, h, id)
    count = count + 1
    return { id = id or ("i" .. count), Width = w, Height = h, XScale = 1, YScale = 1,
             DataWindow = { Width = function() return w end, Height = function() return h end } }
end
function Image(a)
    if a.IMG_Like then return picture(a.IMG_Like.Width, a.IMG_Like.Height) end
    check(a.IMG_Width >= 1 and a.IMG_Width == math.floor(a.IMG_Width) and a.IMG_Height == math.floor(a.IMG_Height), "bad image size " .. tostring(a.IMG_Width) .. " x " .. tostring(a.IMG_Height))
    check(a.IMG_Depth == 8, "working pictures must be 32 bit float")
    return picture(a.IMG_Width, a.IMG_Height)
end

function DVIPComputeNode(req, kname, src, pname, decl)
    local fields, order_ = {}, {}
    for typ, name in decl:gmatch("(%a+)%s+([%w_]+);") do fields[name] = typ; order_[#order_ + 1] = name end
    check(src:find("__KERNEL__ void " .. kname .. "(", 1, true) ~= nil, "kernel " .. kname .. " not in its source")
    local node, values, tex = {}, {}, {}
    local block = setmetatable({}, { __newindex = function(_, k, v)
        check(fields[k] ~= nil, "unknown parameter " .. tostring(k))
        check(type(v) == "number" and v == v, "bad value for " .. tostring(k))
        if fields[k] == "int" then check(v == math.floor(v), "whole number parameter gets a fraction: " .. k) end
        values[k] = v
    end })
    function node:GetParamBlock() return block end
    function node:SetParamBlock() for k in pairs(fields) do check(values[k] ~= nil, "parameter never set: " .. k) end end
    function node:AddInput(name, img) check(img ~= nil, "no picture for " .. name); tex[#tex + 1] = name .. "=" .. img.id .. ":" .. img.Width .. "x" .. img.Height end
    function node:AddOutput(name, img) node.out = img end
    function node:RunSession()
        if BREAK == kname then return false end
        check(node.out.Width == values.dw and node.out.Height == values.dh, "output size differs from dw, dh in " .. kname)
        local p = {}
        for _, k in ipairs(order_) do p[#p + 1] = string.format("%.9g", values[k]) end
        print("PASS|" .. kname .. "|" .. node.out.id .. ":" .. node.out.Width .. "x" .. node.out.Height .. "|" .. table.concat(tex, ",") .. "|" .. table.concat(p, ","))
        return true
    end
    return node
end

local S = setmetatable({}, { __index = getfenv(1) })
local chunk = assert(loadfile(FUSE_PATH))
setfenv(chunk, S)
chunk()
S.Create()
check(depth == 0, "control nests are not closed")
S.OnAddToFlow()
print(string.format("INFO|controls %d|pages %d", #order, page))

local start = {}
for id, o in pairs(inputs) do start[id] = { o.v, o.x, o.y } end
for n, job in ipairs(JOBS) do
    for id, o in pairs(inputs) do o.v, o.x, o.y = unpack(start[id], 1, 3) end
    NOW = job.time
    print("JOB|" .. n)
    if job.load then
        S.I.Look.v = job.load
        S.NotifyChanged(S.I.LoadLook, Number(1), 0)
    end
    for k, v in pairs(job.set) do
        local o = inputs[k]
        if o == nil then check(false, "no control " .. k) else o:SetSource(type(v) == "table" and Point(v[1], v[2]) or Number(v)); S.NotifyChanged(o, Number(type(v) == "number" and v or 0), 0) end
    end
    local shown = {}
    for _, o in ipairs(order) do if o.attrs.IC_Visible == false then shown[#shown + 1] = o.id end end
    print("HIDDEN|" .. table.concat(shown, ","))
    S.InImage.img = picture(job.w, job.h, "src")
    S.InDepth.img = job.zw > 0 and picture(job.zw, job.zh, "depth") or nil
    OUTPUT, BREAK = nil, job.fail
    S.Process({ Time = job.time, IsQuick = function() return job.quick end, GetFlags = function() return 0 end })
    print("OUT|" .. tostring(OUTPUT and OUTPUT.id))
end
print("END|" .. fails)
