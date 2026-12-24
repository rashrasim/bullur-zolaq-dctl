"""Builds ZOLAQ 3: Fuses/Zolaq3.fuse and its Edit page effects, with and without AI depth."""
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "engine")]
import gen
import panel as P

NEEDS = {       # helpers each pass is compiled with
    "Prep": "common space depth", "Guess": "common", "Spread": "common", "Join": "common depth", "Refine": "common", "Steady": "common",
    "Focus": "common", "Around": "common", "Lamps": "common lampmask", "Ovals": "common lampmask", "Soften": "common", "Coc": "common lampmask", "Down": "common", "Tile": "common pupil", "Spread2": "common",
    "Far": "common pupil", "Near": "common pupil", "Fill": "common pupil", "Seed": "common atlas geo", "Pyramid": "common atlas",
    "Line": "common geo", "LinePyr": "common rows", "Streak": "common rows tint", "Flare": "common cubic atlas tint",
    "Final": "common cubic space geo pupil tint",
}

MAIN = """
-- How the glass bends the frame: breathing, mumps, tilted cylinders, and the enlargement that hides the black edge.
local function geometry(b, S, metres, breath, mumps, rot, fill)
    local power = math.min(1 / metres, 2.5)
    local by = 0.061 * breath * power / (1 + 0.04 * power)
    b.gby = 1 + by
    b.gbx = (1 + by) * (1 + 0.1765 * mumps * (S - 1) * power / (1 + 0.21 * power))
    local a, q = math.rad(rot), 1 / S
    local c, s = math.cos(a), math.sin(a)
    local a00, a01, a11 = c * c * q + s * s, c * s * (q - 1), s * s * q + c * c
    local f00, f01, f10, f11 = S * a00, S * a01, a01, a11
    local det = f00 * f11 - f01 * f10
    b.gm00, b.gm01, b.gm10, b.gm11 = f11 / det, -f01 / det, -f10 / det, f00 / det
    local asp, k = b.aspect, 1
    local q2 = 1 / (asp * asp + 1)
    local function reach(X, Y)
        local x, y = X * asp * k / b.gbx, Y * k / b.gby
        local u, v = x * x * q2, y * y * q2
        x = x * (1 + 0.35 * b.barX * (0.93 * u + 0.374 * v + 0.26 * u * u + 0.106 * u * v + 0.986 * v * v))
        y = y * (1 + 0.35 * b.barY * (0.93 * u + 0.263 * v + 0.247 * u * u + 0.158 * u * v + 0.385 * v * v))
        return math.max(math.abs(b.gm00 * x + b.gm01 * y) / asp, math.abs(b.gm10 * x + b.gm11 * y))
    end
    if fill then
        for _ = 1, 12 do
            local e = 0
            for i = -8, 8 do e = math.max(e, reach(i / 8, 1), reach(1, i / 8), reach(i / 8, -1), reach(-1, i / 8)) end
            if math.abs(e - 1) < 1e-7 then break end
            k = math.min(math.max(k / e, 0.3), 2)
        end
    end
    b.gfill = k
end

local function render(req, img, out)
    local W, H = img.DataWindow:Width(), img.DataWindow:Height()
    local base = { sw = W, sh = H, zw = 1, zh = 1, lv = 0, levels = 1, rows = 1, tile = 16, blurOn = 0, frame = math.floor(req.Time + 0.5) }
    local pt
@@FILL@@
    local function x(n) return I[n]:GetValue(req).Value end
    base.aspect = (W * (img.XScale or 1)) / (H * (img.YScale or 1))
    local S = base.squeeze
    local metres = 1 / ((1 - base.rack) / base.focusM + base.rack / base.focusMB)
    geometry(base, S, metres, x("breath"), x("mumps"), x("rot"), x("fill") > 0.5)

    local quality = math.floor(x("qualityCtl") + 0.5)
    if quality > 2 then quality = req:IsQuick() and 1 or 2 end
    base.quality = quality

    local depth = InDepth:GetValue(req)
    local from = math.floor(x("depthFrom") + 0.5)
    if from == 0 then from = depth and 1 or 3 end
    if from == 1 and not depth then from = 3 end
    base.depthMode = ({ 1, 2, 0, 3 })[from]
    if from ~= 1 then depth = nil end

    local long = math.min(math.max(W, H), ({ 640, 960, 1440 })[quality + 1])
    base.lw = math.max(2, math.floor(W * long / math.max(W, H) / 2 + 0.5) * 2)
    base.lh = math.max(2, math.floor(H * long / math.max(W, H) / 2 + 0.5) * 2)
    base.ls = math.min(base.lw, base.lh)
    base.aw, base.ah = base.lw / 2, base.lh / 2
    base.mw, base.mh = math.ceil(base.lw / 8), math.ceil(base.lh / 8)
    base.ch = math.min(H, math.floor(base.lh * 1.5 + 0.5))
    local n, m = 1, math.max(base.aw, base.ah)
    while m > 1 do m = math.ceil(m / 2); n = n + 1 end
    base.levels = math.min(n, 12)
    n, m = 1, base.aw
    while m > 1 do m = math.ceil(m / 2); n = n + 1 end
    base.rows = math.min(n, 12)
    base.tile = math.max(1, math.ceil(math.max(base.lw, base.lh) * math.max(base.maxBlur, 0.02) / 2.6))

    -- distances: the head of a marked person tells how far away they are (a head is 24 cm tall)
    local f, near = x("tele"), x("nearM")
    if base.depthMode == 0 then
        -- the guess fades from the person to the background; a lens needs the whole person at one distance
        local a, b = base.farLimit, base.nearLimit
        base.farLimit, base.nearLimit = a + 0.16 * (b - a), a + 0.52 * (b - a)
        near = base.subjectSize > 0 and 0.24 / (base.subjectSize * 36 / f / math.max(base.aspect, 1)) or base.farM * 0.5
    end
    base.nearest = math.min(math.max(near / base.farM, 0.01), 0.8)
    -- thin lens: diameter of the blur = f^2 / N * (1 / focus - 1 / distance), on 36 mm of film along the long side
    base.cocK = 0.5 * (f / 1000) ^ 2 / x("tstop") / base.farM / 0.036 * math.max(base.lw, base.lh) * x("blur")

    local low = working(req, base, img, depth)
    if base.steady > 0 and base.depthMode < 3 then
        pcall(function()
            local near = {}
            for i, d in ipairs({ -1, 1 }) do
                local im = InImage:GetSource(req.Time + d, req:GetFlags())
                local dp = depth and InDepth:GetSource(req.Time + d, req:GetFlags()) or nil
                near[i] = (im and (dp or not depth)) and working(req, base, im, dp) or low
            end
            low = pass(req, base, "Steady", base.lw, base.lh, { low, near[1], near[2] })
        end)
    end

    local lw, lh = base.lw, base.lh
    local focus = pass(req, base, "Focus", 1, 1, { low })
    local around = pass(req, base, "Around", base.mw, base.mh, { low })
    local lamps = pass(req, base, "Lamps", lw, lh, { low, around })
    local ovals = lamps
    if base.ovals > 0 then ovals = pass(req, base, "Ovals", lw, lh, { low, pass(req, base, "Lamps", lw, lh, { low, around }, { lv = 1 }), focus }); ovals = pass(req, base, "Soften", lw, lh, { ovals }) end

    -- blur
    local pic = pass(req, base, "Coc", lw, lh, { low, focus, lamps, ovals, around })
    local far, near = pic, lamps                    -- View: Lamps shows them through the unused input
    local blurred = base.view ~= 3 and (base.cocK > 0 and (base.depthMode < 3 or base.focusFrom == 1) or base.edge > 0 or base.curv ~= 0)
    local tw, th = math.ceil(lw / base.tile), math.ceil(lh / base.tile)
    local tiles = pass(req, base, "Tile", tw, th, { pic })
    if blurred then
        base.blurOn = 1
        local half = pass(req, base, "Down", math.ceil(lw / 2), math.ceil(lh / 2), { pic }, { lv = 1 })
        local quarter = pass(req, base, "Down", math.ceil(lw / 4), math.ceil(lh / 4), { half }, { lv = 2 })
        for _ = 1, 2 do tiles = pass(req, base, "Spread2", tw, th, { tiles }) end
        far = pass(req, base, "Fill", lw, lh, { pass(req, base, "Far", lw, lh, { pic, half, quarter }), pic, tiles }, { lv = 0 })
        near = pass(req, base, "Fill", lw, lh, { pass(req, base, "Near", lw, lh, { pic, half, quarter, tiles }), pic, tiles }, { lv = 1 })
    end

    -- light inside the glass
    local atw, ath = 2 * (base.aw + math.floor((base.aw + 1) / 2) + 2), base.ah + 24
    local atlas = pass(req, base, "Seed", atw, ath, { low, lamps })
    for k = 1, base.levels - 1 do atlas = pass(req, base, "Pyramid", atw, ath, { atlas }, { lv = k }) end
    local flare = pass(req, base, "Flare", base.aw, base.ah, { atlas })
    local streak = flare
    if base.streak > 0 then
        local lnw = 2 * base.aw + 2 * base.rows
        local line = pass(req, base, "Line", lnw, base.ch, { low, lamps })
        for k = 1, base.rows - 1 do line = pass(req, base, "LinePyr", lnw, base.ch, { line }, { lv = k }) end
        streak = pass(req, base, "Streak", base.aw, base.ch, { line })
    end
    return pass(req, base, "Final", W, H, { img, low, far, near, ovals, streak, flare }, nil, out)
end

"""

PLUGIN = gen.use(SimpleNamespace(
    panel=P, here=HERE, cls="ZolaqOptics", name="ZOLAQ 3", tool="Zolaq3", group="ZOLAQ_3", prefix="Zolaq", icon="ZOL", tag="ZOLAQ", version=300,
    title=f'<font color="#c9d4de"><b>ZOLAQ {P.VERSION}</b></font> <font color="#8d969e">anamorphic lens with real focus</font>',
    head=f"ZOLAQ {P.VERSION}: anamorphic lens for DaVinci Resolve.", desc="Anamorphic lens with real focus", needs=NEEDS, main=MAIN))

if __name__ == "__main__":
    gen.write()
