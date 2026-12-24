"""Builds DUMAN 3: Fuses/Duman3.fuse and its Edit page effects, with and without AI depth."""
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "engine")]
import gen
import panel as P

NEEDS = {       # helpers each pass is compiled with
    "Prep": "common space depth", "Guess": "common", "Spread": "common", "Join": "common depth", "Refine": "common", "Steady": "common", "Seed": "common atlas", "Pyramid": "common atlas",
    "Rays": "common atlas noise", "March": "common cubic atlas noise air volume", "Clean": "common", "Final": "common cubic atlas space noise air",
}

MAIN = """local function render(req, img, out)
    local W, H = img.DataWindow:Width(), img.DataWindow:Height()
    local base = { sw = W, sh = H, zw = 1, zh = 1, lv = 0, levels = 1, frame = math.floor(req.Time + 0.5) }
    local pt
@@FILL@@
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
    base.depthMode = ({ 1, 2, 0, 3 })[from]
    if from ~= 1 then depth = nil end

    -- the air is soft: it is worked out on a smaller picture and brought back along the edges
    local long = math.min(math.max(W, H), ({ 640, 960, 1440 })[quality + 1])
    base.lw = math.max(2, math.floor(W * long / math.max(W, H) / 2 + 0.5) * 2)
    base.lh = math.max(2, math.floor(H * long / math.max(W, H) / 2 + 0.5) * 2)
    base.aw, base.ah = base.lw / 2, base.lh / 2
    local n, m = 1, math.max(base.aw, base.ah)
    while m > 1 do m = math.ceil(m / 2); n = n + 1 end
    base.levels = math.min(n, 12)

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

    local atw, ath = 2 * (base.aw + math.floor((base.aw + 1) / 2) + 2), base.ah + 24
    local atlas = pass(req, base, "Seed", atw, ath, { low })
    for k = 1, base.levels - 1 do atlas = pass(req, base, "Pyramid", atw, ath, { atlas }, { lv = k }) end

    local rays = atlas
    if base.rayPower > 0 then
        for k = 0, 2 do rays = pass(req, base, "Rays", base.aw, base.ah, { rays }, { lv = k }) end
    end

    local vol = pass(req, base, "March", base.lw, base.lh, { low, atlas })
    for _, s in ipairs({ 1, 2 }) do vol = pass(req, base, "Clean", base.lw, base.lh, { vol, low }, { lv = s }) end
    return pass(req, base, "Final", W, H, { img, low, vol, rays, atlas }, nil, out)
end

"""

PLUGIN = gen.use(SimpleNamespace(
    panel=P, here=HERE, cls="DumanVolume", name="DUMAN 3", tool="Duman3", group="DUMAN_3", prefix="Duman", icon="DUM", tag="DUMAN", version=300,
    title=f'<font color="#c9d4de"><b>DUMAN {P.VERSION}</b></font> <font color="#8d969e">volumetric air, light and smoke</font>',
    head=f"DUMAN {P.VERSION}: volumetric air, light and smoke for DaVinci Resolve.", desc="Volumetric air, light and smoke", needs=NEEDS, main=MAIN))

if __name__ == "__main__":
    gen.write()
