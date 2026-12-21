"""Motion files for the Fuse: the Lua reader, a Python reference of the same
maths for the tests, and the sample files shipped in motion/."""
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Lua that goes into the Fuse. Kept here so the reference below sits next to it.
LUA = r'''
-- Motion files: time, rx, ry, rz [, x, y] per line; commas, semicolons, tabs or spaces.
-- rx tilts about the horizontal axis, ry about the vertical one, rz rolls (degrees,
-- or radians per second for a gyroscope). x and y move the glass in frame heights.
MOTION_CACHE = {}

local function median(t)
    local c = {}
    for i, v in ipairs(t) do c[i] = v end
    table.sort(c)
    return c[math.floor((#c + 1) / 2)] or 0
end

function LoadMotion(path, kind)
    local key = path .. "|" .. kind
    if MOTION_CACHE[key] ~= nil then return MOTION_CACHE[key] end
    local f = io.open(path, "r")
    if not f then MOTION_CACHE[key] = false; return false end
    local rows = {}
    for line in f:lines() do
        local n = {}
        for tok in line:gmatch("[^,;%s]+") do
            local v = tonumber(tok)
            if v then n[#n + 1] = v end
        end
        if #n >= 4 then rows[#rows + 1] = n end
    end
    f:close()
    if #rows < 2 then MOTION_CACHE[key] = false; return false end
    -- time column: seconds, milliseconds or nanoseconds, told apart by the usual step
    local dts = {}
    for i = 2, #rows do dts[#dts + 1] = rows[i][1] - rows[i - 1][1] end
    local step, scale = median(dts), 1
    if step > 1e5 then scale = 1e-9 elseif step > 5 then scale = 1e-3 end
    local m = { t = {}, rx = {}, ry = {}, rz = {}, x = {}, y = {} }
    local t0 = rows[1][1]
    for i, r in ipairs(rows) do
        m.t[i] = (r[1] - t0) * scale
        m.rx[i], m.ry[i], m.rz[i] = r[2], r[3], r[4]
        m.x[i], m.y[i] = r[5] or 0, r[6] or 0
    end
    if kind == 1 then
        -- gyroscope: integrate rad/s into degrees, then take out the slow drift
        for _, k in ipairs({ "rx", "ry", "rz" }) do
            local a, prev, acc = m[k], m[k][1], 0
            a[1] = 0
            for i = 2, #m.t do
                local w = a[i]
                acc = acc + 0.5 * (prev + w) * (m.t[i] - m.t[i - 1]) * 57.29577951
                prev = w
                a[i] = acc
            end
        end
    end
    -- motion relative to the start, with the line from first to last sample removed
    local n, T = #m.t, m.t[#m.t]
    for _, k in ipairs({ "rx", "ry", "rz", "x", "y" }) do
        local a = m[k]
        local first, last = a[1], a[n]
        for i = 1, n do
            local u = T > 0 and m.t[i] / T or 0
            a[i] = a[i] - first - (kind == 1 and u * (last - first) or 0)
        end
    end
    m.dur = T
    MOTION_CACHE[key] = m
    return m
end

local function sampleAt(m, t)
    local n = #m.t
    if t <= 0 then return 1, 1, 0 end
    if t >= m.dur then return n, n, 0 end
    local lo, hi = 1, n
    while hi - lo > 1 do
        local mid = math.floor((lo + hi) / 2)
        if m.t[mid] <= t then lo = mid else hi = mid end
    end
    local span = m.t[hi] - m.t[lo]
    return lo, hi, span > 0 and (t - m.t[lo]) / span or 0
end

function MotionAt(req)
    local zero = { rx = 0, ry = 0, rz = 0, x = 0, y = 0 }
    if not I.MotionFile then return zero end
    local path = I.MotionFile:GetValue(req).Value
    if path == nil or path == "" then return zero end
    local ok, mapped = pcall(function() return self.Comp:MapPath(path) end)
    if ok and mapped and mapped ~= "" then path = mapped end
    local m = LoadMotion(path, math.floor(I.MotionKind:GetValue(req).Value + 0.5))
    if not m then return zero end
    local fps = 24
    local okf, rate = pcall(function() return self.Comp:GetPrefs("Comp.FrameFormat.Rate") end)
    if okf and type(rate) == "number" and rate > 0 then fps = rate end
    local t = req.Time / fps + I.MotionOffset:GetValue(req).Value
    if I.MotionLoop:GetValue(req).Value > 0.5 and m.dur > 0 then t = t % m.dur end
    local lo, hi, f = sampleAt(m, t)
    local amt = I.MotionAmount:GetValue(req).Value
    local out = {}
    for _, k in ipairs({ "rx", "ry", "rz", "x", "y" }) do
        out[k] = amt * (m[k][lo] + (m[k][hi] - m[k][lo]) * f)
    end
    return out
end
'''


def load(path, kind):
    """Python reference of LoadMotion."""
    rows = []
    for line in Path(path).read_text().splitlines():
        n = []
        for tok in re.split(r"[,;\s]+", line.strip()):
            try:
                n.append(float(tok))
            except ValueError:
                pass
        if len(n) >= 4:
            rows.append(n)
    dts = sorted(rows[i][0] - rows[i - 1][0] for i in range(1, len(rows)))
    step = dts[(len(dts) + 1) // 2 - 1]
    scale = 1e-9 if step > 1e5 else (1e-3 if step > 5 else 1.0)
    t = [(r[0] - rows[0][0]) * scale for r in rows]
    m = {"t": t}
    for j, k in enumerate(("rx", "ry", "rz", "x", "y")):
        m[k] = [r[j + 1] if len(r) > j + 1 else 0.0 for r in rows]
    if kind == 1:
        for k in ("rx", "ry", "rz"):
            a, acc = m[k], 0.0
            out = [0.0]
            for i in range(1, len(t)):
                acc += 0.5 * (a[i - 1] + a[i]) * (t[i] - t[i - 1]) * 57.29577951
                out.append(acc)
            m[k] = out
    T = t[-1]
    for k in ("rx", "ry", "rz", "x", "y"):
        a = m[k]
        first, last = a[0], a[-1]
        m[k] = [a[i] - first - ((t[i] / T) * (last - first) if kind == 1 else 0.0) for i in range(len(t))]
    m["dur"] = T
    return m


def at(m, t, amount=1.0, loop=True):
    if loop and m["dur"] > 0:
        t = t % m["dur"]
    ts = m["t"]
    if t <= 0:
        lo = hi = 0; f = 0.0
    elif t >= m["dur"]:
        lo = hi = len(ts) - 1; f = 0.0
    else:
        lo, hi = 0, len(ts) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if ts[mid] <= t:
                lo = mid
            else:
                hi = mid
        f = (t - ts[lo]) / (ts[hi] - ts[lo])
    return {k: amount * (m[k][lo] + (m[k][hi] - m[k][lo]) * f) for k in ("rx", "ry", "rz", "x", "y")}


def make_samples():
    """Synthetic, original motion: a walk with the glass in hand, and a gyroscope log."""
    out = ROOT / "motion"
    out.mkdir(exist_ok=True)

    def wobble(t, seed, rates):
        return sum(a * math.sin(t * w + seed * (i + 1) * 1.7) for i, (a, w) in enumerate(rates))

    lines = ["time_s,tilt_x_deg,tilt_y_deg,roll_deg,x,y"]
    for i in range(12 * 60 + 1):
        t = i / 60.0
        step = math.sin(t * 2 * math.pi * 1.8)                     # footsteps
        rx = wobble(t, 1, [(2.2, 0.9), (0.9, 2.3), (0.35, 6.1)]) + 0.8 * step
        ry = wobble(t, 2, [(2.8, 0.7), (1.1, 1.9), (0.3, 5.3)])
        rz = wobble(t, 3, [(1.6, 0.5), (0.7, 1.6), (0.25, 4.7)]) + 0.4 * step
        x = 0.012 * wobble(t, 4, [(1.0, 0.6), (0.4, 1.7)])
        y = 0.010 * wobble(t, 5, [(1.0, 0.8), (0.4, 2.1)]) + 0.006 * abs(step)
        lines.append(f"{t:.4f},{rx:.4f},{ry:.4f},{rz:.4f},{x:.5f},{y:.5f}")
    (out / "handheld_walk.csv").write_text("\n".join(lines) + "\n", encoding="ascii")

    lines = ["timestamp_ns;gyro_x_rad_s;gyro_y_rad_s;gyro_z_rad_s"]
    for i in range(8 * 200 + 1):
        t = i / 200.0
        wx = 0.06 * math.cos(t * 1.3) + 0.02 * math.cos(t * 7.1 + 1.0)
        wy = 0.05 * math.cos(t * 0.9 + 0.5) + 0.015 * math.cos(t * 6.3)
        wz = 0.03 * math.cos(t * 1.1 + 2.0) + 0.01 * math.cos(t * 5.9)
        lines.append(f"{int(1_700_000_000_000_000_000 + t * 1e9)};{wx:.6f};{wy:.6f};{wz:.6f}")
    (out / "gyro_example.csv").write_text("\n".join(lines) + "\n", encoding="ascii")
    return out


if __name__ == "__main__":
    print(make_samples())
