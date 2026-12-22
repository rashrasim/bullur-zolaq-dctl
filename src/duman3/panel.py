"""DUMAN 3: every control of the panel in one table, the looks, and the rules that hide what does not matter.

Row: (id, label, kind, default, extra, help)
  kind  num (min, max) | int (min, max) | combo [items] | row [buttons] | check | point | color
Ids are also the names of the kernel parameters; a point P gives PX and PY through POINTS."""

VERSION = "3.0"

SPACES = ["Linear", "Rec.709 (Gamma 2.4)", "sRGB", "DaVinci Intermediate", "ACEScct", "ARRI LogC3", "ARRI LogC4", "Sony S-Log3", "Panasonic V-Log", "RED Log3G10"]

PAGES = [
    ("Haze", "The air itself. Start with Density, then decide how far from the lens it begins.", [
        ("Air", [
            ("density", "Density", "num", 0.42, (0, 1), "How much air there is between the lens and the farthest thing in the shot."),
            ("start", "Clear Distance", "num", 0.10, (0, 1), "Up to this distance the air stays clear. Raise it until the person in front is clean."),
            ("startSoft", "Fade In", "num", 0.30, (0, 1), "How slowly the haze begins behind the clear distance."),
            ("attenuation", "Attenuation", "num", 0.85, (0, 2), "How much the haze swallows what is behind it. 0 only adds light, 1 is real air."),
            ("airType", "Air Type", "row", 0, ["Mist", "Haze", "Smoke", "Dust"], "What floats in the air. Mist is neutral, haze and smoke scatter blue first, dust is warm."),
        ]),
        ("Colour of the Air", [
            ("ambient", "Ambient Light", "num", 0.75, (0, 2), "Light the air gets from the whole scene. This is what lifts the blacks in the distance."),
            ("airLocal", "Follow the Frame", "num", 0.55, (0, 1), "0 gives the air one colour, 1 takes it from the part of the frame it hangs in."),
            ("airColor", "Colour", "row", 0, ["From Scene", "Temperature", "Custom"], "Where the colour comes from. From Scene is what makes haze look shot, not added."),
            ("airTemp", "Temperature (K)", "num", 5600, (1800, 14000), "Colour temperature of the air."),
            ("airTint", "Custom Colour", "color", (0.62, 0.78, 1.0), None, "Colour of the air when Colour is Custom."),
            ("airSat", "Saturation", "num", 0.85, (0, 2), "Colour strength of everything the air adds."),
        ]),
        ("Fog on the Ground", [
            ("ground", "Amount", "num", 0.0, (0, 1), "Lets the haze sink to the floor."),
            ("layer", "Layer Height", "num", 0.30, (0, 1), "Thickness of the layer on the floor."),
            ("horizon", "Horizon", "num", 0.50, (0, 1), "Height of the horizon in the frame."),
        ]),
    ]),
    ("Lights", "The lights that are in the shot. View: Light Sources shows what was found.", [
        ("Glow", [
            ("glow", "Glow", "num", 1.0, (0, 4), "How strongly the lights of the shot light the air in front of them."),
            ("spread", "Spread", "num", 0.55, (0, 1), "Size of the glow. Large in thick or wet air."),
            ("halo", "Halo", "num", 0.50, (0, 3), "The tight ring of light right around each source."),
        ]),
        ("Which Lights", [
            ("threshold", "Threshold", "num", 0.55, (0, 2), "Brightness from which something counts as a light."),
            ("knee", "Softness", "num", 0.40, (0, 1), "Soft or hard selection around the threshold."),
            ("recover", "Highlight Recovery", "num", 0.40, (0, 1), "Gives clipped lamps back some of the energy the camera lost."),
            ("ignoreNear", "Ignore Near Lights", "num", 0.12, (0, 1), "Bright things nearer than this are not lights: a white shirt, a lit face."),
        ]),
    ]),
    ("Smoke", "Shape and movement of the air. All of it lives in 3D, so near and far smoke move differently.", [
        ("Shape", [
            ("texAmount", "Strength", "num", 0.45, (0, 1), "0 is perfectly even air, 1 is torn smoke."),
            ("texScale", "Scale", "num", 1.0, (0.1, 4), "Size of the shapes."),
            ("pockets", "Pockets", "num", 0.60, (0, 1), "Large thick and thin places."),
            ("wisps", "Wisps", "num", 0.55, (0, 1), "Folded sheets and threads, as from a cigarette or a smoke machine."),
            ("swirl", "Swirl", "num", 0.60, (0, 1), "How strongly the air curls around itself."),
            ("detail", "Detail", "num", 0.35, (0, 1), "Fine structure inside the smoke."),
            ("softNear", "Defocus Near", "num", 0.40, (0, 1), "Smoke close to the lens loses its fine structure, as it does with a real lens."),
        ]),
        ("Movement", [
            ("flowX", "Wind Sideways", "num", 0.10, (-2, 2), "Drift to the right or left."),
            ("flowY", "Wind Up", "num", 0.04, (-2, 2), "Rising or sinking."),
            ("flowZ", "Wind Depth", "num", 0.06, (-2, 2), "Towards the back or towards the lens."),
            ("evolve", "Change", "num", 0.18, (0, 2), "How fast the shapes turn into others while they drift."),
            ("seedCtl", "Seed", "int", 1, (1, 999), "Another piece of the same smoke."),
        ]),
        ("Follow the Camera", [
            ("Anchor", "Anchor", "point", (0.5, 0.5), None, "Connect a tracker here and the smoke stays with the scene when the camera pans or tilts."),
            ("dolly", "Dolly", "num", 0.0, (-1, 1), "Animate this when the camera moves forward or back."),
        ]),
    ]),
    ("Rays", "Shafts of light from the bright parts of the shot. People and trees in front cut them.", [
        ("Shafts", [
            ("rayPower", "Rays", "num", 0.0, (0, 3), "Strength of the shafts."),
            ("rayMode", "Direction", "row", 0, ["From a Point", "Parallel"], "Rays that open from a point, or parallel ones as from the sun through a window."),
            ("RayFrom", "Source", "point", (0.62, 1.20), None, "Where the light comes from. It may lie outside the frame."),
            ("rayAngle", "Angle", "num", 60, (-180, 180), "Direction the parallel light comes from."),
            ("rayLength", "Length", "num", 0.55, (0.05, 1), "How far the shafts reach."),
            ("rayDecay", "Decay", "num", 0.35, (0, 1), "How fast they get weaker on the way."),
            ("rayBreak", "Break Up", "num", 0.35, (0, 1), "Gaps in the light: leaves, clouds, blinds. Works on the beam of the lamp as well."),
        ]),
    ]),
    ("Lamp", "A lamp that was not on the set. It stands in the 3D scene: people in front of it throw real shadows into the haze.", [
        ("Lamp", [
            ("lampMode", "Lamp", "row", 0, ["Off", "Bulb", "Beam"], "Bulb shines to all sides, Beam is a spotlight with an aim."),
            ("Lamp", "Position", "point", (0.75, 0.80), None, "Where the lamp hangs in the frame."),
            ("lampZ", "Distance", "num", 0.45, (0.02, 1.2), "How far from the lens the lamp is. View: Depth shows the distances."),
            ("lampPower", "Power", "num", 1.0, (0, 5), "Brightness of the lamp."),
            ("lampReach", "Reach", "num", 0.60, (0, 1.5), "How far its light carries."),
            ("lampShadow", "Shadows", "num", 0.80, (0, 1), "Shadows of people and things in the haze."),
            ("relight", "Light on Scene", "num", 0.0, (0, 1), "Lets the lamp also light the people and walls."),
        ]),
        ("Beam", [
            ("Aim", "Aim", "point", (0.40, 0.15), None, "Where the beam points."),
            ("aimZ", "Aim Distance", "num", 0.35, (0.02, 1.2), "Distance of the point the beam is aimed at."),
            ("beamAngle", "Beam Angle", "num", 24, (3, 120), "Opening of the beam in degrees."),
            ("beamSoft", "Edge Softness", "num", 0.40, (0, 1), "Soft or hard edge of the beam."),
        ]),
        ("Colour of the Lamp", [
            ("lampColor", "Lamp Colour", "row", 1, ["From Scene", "Temperature", "Custom"], "Colour of the lamp."),
            ("lampTemp", "Lamp Temperature (K)", "num", 4300, (1800, 14000), "Colour temperature of the lamp."),
            ("lampTint", "Lamp Custom Colour", "color", (1.0, 0.72, 0.42), None, "Colour of the lamp when Lamp Colour is Custom."),
        ]),
    ]),
    ("Depth", "Haze is only as good as the depth. Best: connect a Depth Map node, or use the effect with AI depth.", [
        ("Depth", [
            ("depthFrom", "Depth From", "combo", 0, ["Automatic: input if connected, else Subject", "Depth input", "Alpha of the picture", "Subject marked by hand", "Flat: everything far"], "Where the distances come from."),
            ("depthWhite", "White Is", "row", 0, ["Near", "Far"], "Meaning of white in the depth map. Resolve's Depth Map is white when near."),
            ("nearLimit", "Near Limit", "num", 1.0, (0, 1), "Value of the depth map that is nearest."),
            ("farLimit", "Far Limit", "num", 0.0, (0, 1), "Value of the depth map that is farthest."),
            ("depthCurve", "Curve", "num", 1.0, (0.2, 4), "Pushes the middle distances nearer or farther."),
            ("nearest", "Nearest Thing", "num", 0.10, (0.01, 0.8), "Distance of the nearest thing if the farthest is 1. A close-up in front of a city: 0.03. A small room: 0.4."),
        ]),
        ("Without a Depth Map", [
            ("Subject", "Subject", "point", (0.5, 0.62), None, "Put this on the head of the person who should stay clear. A tracker may move it."),
            ("subjectSize", "Head Size", "num", 0.24, (0, 1), "Height of the head in the frame. 0 when nobody stands in front."),
        ]),
        ("Edges", [
            ("edgeSnap", "Snap to Edges", "num", 0.55, (0, 1), "Pulls the edge of the depth map onto the edge in the picture: hair, shoulders."),
            ("grow", "Grow Subject", "num", 0.0, (-1, 1), "Widens or narrows what is near."),
            ("steady", "Calm Flicker", "num", 0.0, (0, 1), "Uses the frames before and after to calm a flickering depth map. Costs time."),
        ]),
    ]),
    ("Output", "Colour space of the clip, quality, and views that explain what the engine sees.", [
        ("Picture", [
            ("space", "Colour Space", "combo", 1, SPACES, "How the clip is encoded where this tool sits. Wrong here means wrong everywhere."),
            ("view", "View", "combo", 0, ["Result", "Depth", "Light Sources", "Only the Light in the Air", "Amount of Air"], "Shows single steps of the engine."),
            ("amount", "Mix", "num", 1.0, (0, 1), "Blends with the untouched picture."),
            ("diffusion", "Soften Distance", "num", 0.35, (0, 1), "Haze blurs what is far, because light is scattered on the way."),
            ("keepGrain", "Keep Grain", "num", 0.60, (0, 1), "Puts the grain of the camera back on top of the haze."),
            ("dust", "Dust", "num", 0.0, (0, 1), "Floating specks that shine where the air is lit."),
            ("tele", "Lens", "num", 35, (12, 200), "Focal length of the shot (full frame). Sets the perspective of the smoke."),
            ("matte", "Air to Alpha", "check", 0, None, "Writes the amount of air to the alpha channel, for work after this tool."),
            ("qualityCtl", "Quality", "row", 3, ["Draft", "Standard", "Final", "Auto"], "Auto: Standard in the viewer, Final on render."),
        ]),
    ]),
]

# control id of a point -> kernel parameters
POINTS = {"Anchor": ("anchorX", "anchorY"), "RayFrom": ("rayX", "rayY"), "Lamp": ("lampX", "lampY"), "Aim": ("aimX", "aimY"), "Subject": ("subjectX", "subjectY")}
# controls that Process turns into something else
LUA_ONLY = {"seedCtl", "depthFrom", "tele", "qualityCtl"}
# set by Process: (type, name)
HOST = [("int", n) for n in ("sw", "sh", "zw", "zh", "lw", "lh", "aw", "ah", "dw", "dh", "lv", "levels", "frame", "depthMode", "quality")] + \
       [("float", n) for n in ("aspect", "tanf", "time", "seed")]
# never changed by a look
KEEP = {"space", "view", "amount", "matte", "qualityCtl", "depthFrom", "depthWhite", "nearLimit", "farLimit", "depthCurve", "nearest", "edgeSnap", "grow",
        "steady", "tele", "Anchor", "Subject", "subjectSize", "dolly", "seedCtl", "horizon"}

HIDE = [        # shown when the rule holds; n(id) = rounded value, x(id) = value
    *[(k, "n('depthFrom') == 0 or n('depthFrom') == 3") for k in ("Subject", "subjectSize")],
    ("airTemp", "n('airColor') == 1"), ("airTint", "n('airColor') == 2"),
    ("layer", "x('ground') > 0"), ("horizon", "x('ground') > 0"),
    ("RayFrom", "n('rayMode') == 0"), ("rayAngle", "n('rayMode') == 1"),
    *[(k, "n('lampMode') > 0") for k in ("Lamp", "lampZ", "lampPower", "lampReach", "lampShadow", "relight", "lampColor")],
    *[(k, "n('lampMode') == 2") for k in ("Aim", "aimZ", "beamAngle", "beamSoft")],
    ("lampTemp", "n('lampMode') > 0 and n('lampColor') == 1"), ("lampTint", "n('lampMode') > 0 and n('lampColor') == 2"),
]

# A look lists only what differs from the defaults above.
LOOKS = [
    ("Clean Depth", dict()),
    ("Room Haze", dict(density=0.50, start=0.14, ambient=0.95, glow=1.3, spread=0.75, halo=0.3, texAmount=0.50, wisps=0.65, pockets=0.7, texScale=1.2)),
    ("Night Street", dict(density=0.50, start=0.08, ambient=0.45, glow=1.6, spread=0.50, halo=1.0, threshold=0.45, recover=0.6, texAmount=0.35, wisps=0.35, airSat=1.05, diffusion=0.5)),
    ("Morning Forest", dict(density=0.58, start=0.16, ambient=1.0, glow=1.4, spread=0.80, texAmount=0.45, pockets=0.8, wisps=0.4, texScale=1.5, rayPower=0.9, rayLength=0.7, rayBreak=0.55, airType=1)),
    ("Window Shafts", dict(density=0.45, start=0.12, ambient=0.6, glow=1.0, spread=0.6, rayPower=1.5, rayLength=0.8, rayDecay=0.25, rayBreak=0.45, dust=0.35, texAmount=0.45, wisps=0.6)),
    ("Stage Beam", dict(density=0.50, start=0.06, ambient=0.35, glow=1.0, lampMode=2, Lamp=(0.80, 1.05), Aim=(0.38, 0.10), lampZ=0.55, aimZ=0.35, beamAngle=20, beamSoft=0.35,
                        lampPower=1.8, lampReach=0.9, lampTemp=6500, texAmount=0.6, wisps=0.75, relight=0.15)),
    ("Backlight", dict(density=0.46, start=0.06, ambient=0.45, glow=1.0, lampMode=1, Lamp=(0.5, 0.72), lampZ=0.62, lampPower=1.8, lampReach=0.8, lampShadow=1.0, texAmount=0.55, wisps=0.6)),
    ("Smoke Machine", dict(density=0.50, start=0.05, startSoft=0.2, ambient=0.8, glow=1.3, texAmount=0.85, wisps=0.9, swirl=0.85, pockets=0.8, detail=0.5, airType=2, flowX=0.22, evolve=0.3)),
    ("Cigarette", dict(density=0.38, start=0.03, startSoft=0.1, ambient=0.75, glow=1.0, texAmount=1.0, wisps=1.0, swirl=1.0, pockets=0.55, detail=0.25, texScale=0.75, airType=2, flowX=0.03, flowY=0.18, softNear=0.15)),
    ("Ground Fog", dict(density=0.70, start=0.05, ground=0.96, layer=0.34, ambient=1.0, glow=1.0, texAmount=0.55, pockets=0.85, wisps=0.5, texScale=1.3, flowX=0.16)),
    ("Thick Fog", dict(density=0.85, start=0.04, startSoft=0.5, ambient=1.05, glow=1.6, spread=0.95, halo=0.8, texAmount=0.25, wisps=0.2, diffusion=0.7, airLocal=0.35)),
    ("Golden Dust", dict(density=0.44, start=0.10, ambient=0.85, glow=1.5, spread=0.8, airType=3, airSat=1.15, dust=0.6, rayPower=0.6, rayBreak=0.4, texAmount=0.35)),
    ("Barely There", dict(density=0.24, start=0.14, ambient=0.8, glow=0.8, halo=0.35, texAmount=0.35, diffusion=0.2)),
]


def rows():
    for page, _, nests in PAGES:
        for nest, cs in nests:
            for c in cs:
                yield page, nest, c


DEFAULTS = {c[0]: c[3] for _, _, c in rows()}


def look(name):
    d = dict(DEFAULTS)
    extra = dict(LOOKS)[name]
    assert set(extra) <= set(d), set(extra) - set(d)
    d.update(extra)
    return d


def params():
    """fields of the kernel's parameter block, in order"""
    f = list(HOST)
    for _, _, (cid, _, kind, *_r) in rows():
        if cid in LUA_ONLY:
            continue
        if kind == "point":
            f += [("float", n) for n in POINTS[cid]]
        elif kind == "color":
            f += [("float", f"{cid}_{k}") for k in "rgb"]
        else:
            f.append(("int" if kind in ("int", "combo", "row", "check") else "float", cid))
    assert len({n for _, n in f}) == len(f)
    return f
