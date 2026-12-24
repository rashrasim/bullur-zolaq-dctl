"""ZOLAQ 3: every control of the panel in one table, the looks, and the rules that hide what does not matter.

Row: (id, label, kind, default, extra, help), as in duman3/panel.py."""

VERSION = "3.0"

SPACES = ["Linear", "Rec.709 (Gamma 2.4)", "sRGB", "DaVinci Intermediate", "ACEScct", "ARRI LogC3", "ARRI LogC4", "Sony S-Log3", "Panasonic V-Log", "RED Log3G10"]

PAGES = [
    ("Lens", "The glass. Focal length, T-stop and focus decide the blur, as on a real camera.", [
        ("Glass", [
            ("tele", "Focal Length (mm)", "num", 50, (12, 200), "Lens the shot was taken with, full frame. Longer lenses blur more."),
            ("tstop", "T-Stop", "num", 2.0, (0.7, 16), "Opening of the lens. T1.4 throws the background far out of focus, T8 keeps it sharp."),
            ("squeeze", "Squeeze", "num", 2.0, (1, 2), "2 is the classic scope lens, 1.8, 1.5 and 1.33 are modern ones. Sets the shape of the ovals."),
            ("group", "Cylinders", "row", 0, ["Front", "Rear"], "Front cylinders give oval bokeh. Rear ones, as in many zooms, leave it round."),
        ]),
        ("Shape of the Picture", [
            ("barX", "Barrel Sideways", "num", 0.20, (-0.5, 1), "Bends vertical lines outwards. The traced classic lens has 0.27, the modern one 0.36."),
            ("barY", "Barrel Upright", "num", 0.12, (-0.5, 1), "Bends horizontal lines. The traced classic lens has 0.17, the modern one 0.30."),
            ("breath", "Breathing", "num", 0.60, (0, 2), "The picture changes its size with the focus distance. 1 is the traced lens."),
            ("mumps", "Mumps", "num", 0.0, (0, 2), "Faces get wider when the focus is close. 1 is the traced classic lens."),
            ("rot", "Cylinder Tilt", "num", 0.0, (-5, 5), "Cylinders turned against the sensor, in degrees. The frame leans."),
            ("fill", "Fill Frame", "check", 1, None, "Enlarges the picture so that no black edge shows."),
        ]),
        ("Edges of the Glass", [
            ("edge", "Edge Softness", "num", 0.30, (0, 2), "Blur of the lens itself towards the corners. It is wider than tall."),
            ("curv", "Field Curvature", "num", 0.0, (-1, 1), "The plane of focus is bent: the corners focus nearer or farther than the middle."),
            ("caL", "Colour Fringes", "num", 0.15, (0, 1), "Red and blue have slightly different sizes, mostly sideways."),
            ("vig", "Vignette", "num", 0.12, (0, 1), "The corners get less light."),
        ]),
    ]),
    ("Focus", "Put the cross on what should be sharp. The distance is read from the depth of the shot.", [
        ("Focus", [
            ("focusFrom", "Focus", "row", 0, ["On a Point", "Distance"], "On a Point reads the distance under the cross, Distance uses metres."),
            ("FocusA", "Focus Point", "point", (0.5, 0.62), None, "What should be sharp. A tracker may move it."),
            ("FocusB", "Second Point", "point", (0.2, 0.5), None, "Where a focus pull goes to."),
            ("rack", "Focus Pull", "num", 0.0, (0, 1), "0 is the first point or distance, 1 the second. Animate it to pull focus."),
            ("focusM", "Focus Distance (m)", "num", 2.5, (0.3, 50), "Distance in metres. On a Point it only drives breathing and mumps."),
            ("focusMB", "Second Distance (m)", "num", 10.0, (0.3, 50), "Distance at the end of the focus pull."),
        ]),
        ("Amount", [
            ("blur", "Blur", "num", 1.0, (0, 4), "1 is what the lens above really does. 0 switches the blur off."),
            ("maxBlur", "Largest Blur", "num", 0.045, (0.005, 0.08), "Limit for the radius, as a part of the frame."),
        ]),
    ]),
    ("Bokeh", "Shape of lights that are out of focus.", [
        ("Lights in the Shot", [
            ("ovals", "Oval Existing Lights", "num", 0.0, (0, 1), "Round lights that are already blurred in the footage become ovals. For city lights at night."),
            ("recover", "Highlight Recovery", "num", 0.50, (0, 1), "Gives clipped lamps back some of the energy the camera lost, so their blur stays bright."),
        ]),
        ("Shape", [
            ("cat", "Cat Eye", "num", 0.45, (0, 1), "Towards the edge of the frame the ovals are cut by the barrel of the lens."),
            ("ring", "Bright Rim", "num", 0.35, (-1, 1), "Light gathers at the rim of the oval behind the focus, and in its middle in front of it."),
            ("onion", "Rings Inside", "num", 0.0, (0, 1), "Fine rings from polished glass."),
            ("fringe", "Rim Colour", "num", 0.10, (0, 1), "Green rim behind the focus, magenta in front."),
            ("blades", "Iris Blades", "int", 0, (0, 11), "0 is round, 5 to 11 show the corners of the iris."),
        ]),
    ]),
    ("Streak", "One thin line per lamp. View: Lamps shows which lights were found.", [
        ("Which Lamps", [
            ("threshold", "Threshold", "num", 0.60, (0, 2), "Brightness from which something counts as a lamp."),
            ("knee", "Softness", "num", 0.35, (0, 1), "Soft or hard selection around the threshold."),
            ("maxLight", "Largest Lamp", "num", 0.10, (0.01, 0.4), "Bright things taller and wider than this part of the frame (its short side) are no lamps: windows, sky, a white shirt."),
            ("ignoreNear", "Ignore Near Lights", "num", 0.0, (0, 1), "Bright things nearer than this do not flare."),
        ]),
        ("Line", [
            ("streak", "Streak", "num", 0.50, (0, 4), "Strength of the lines."),
            ("sLen", "Length", "num", 0.45, (0.02, 1), "How far they reach."),
            ("sThick", "Thickness", "num", 1.2, (0.4, 8), "In pixels of a 1080 frame."),
            ("traced", "Traced Lens", "num", 0.35, (0, 1), "0 is one line through the lamp. 1 is the lens calculated from its patent: pieces of light, some of them on the other side of the frame."),
            ("sens", "Sensor Reflection", "num", 0.0, (0, 1), "A second line at the opposite height of the frame: light that the sensor throws back."),
            ("sLines", "Lines", "int", 1, (1, 7), "Parallel lines per lamp."),
            ("sGap", "Line Spacing", "num", 5.0, (1, 20), "Distance of the parallel lines."),
            ("sCore", "White Core", "num", 0.35, (0, 1), "The line is white near the lamp."),
            ("sRain", "Rainbow", "num", 0.0, (0, 1), "The colours of the line end at different lengths."),
        ]),
        ("Colour", [
            ("coat", "Coating", "combo", 0, ["Classic Blue", "Warm Amber", "Colour of the Lamp", "Custom", "Real Layer"], "The coating of the cylinders gives the line its colour."),
            ("coatNm", "Layer (nm)", "num", 640, (400, 750), "What the coating was made for. 450 to 500 gives orange, 550 purple, 600 and more blue."),
            ("coatTint", "Custom Colour", "color", (0.2, 0.8, 1.0), None, "Colour of the line when Coating is Custom."),
            ("ownColour", "Lamp Colour", "num", 0.25, (0, 1), "How much of the lamp's own colour survives in the line."),
        ]),
    ]),
    ("Flare", "Ghosts, glow, stray light, and a lamp that was not on the set.", [
        ("From the Lamps of the Shot", [
            ("ghosts", "Oval Ghosts", "num", 0.22, (0, 4), "Reflections on the other side of the frame."),
            ("cylGhosts", "Cylinder Ghosts", "num", 0.0, (0, 4), "Narrow reflections in the row of the lamp."),
            ("glow", "Glow", "num", 0.35, (0, 3), "Soft light around the lamps, wider than tall."),
            ("glowSize", "Glow Size", "num", 0.45, (0, 1), "How far the glow reaches."),
            ("veil", "Stray Light", "num", 0.08, (0, 1), "Light from the whole scene that lifts the blacks, as in old glass."),
        ]),
        ("Extra Lamp", [
            ("lamp", "Lamp", "num", 0.0, (0, 5), "A lamp added by hand. It goes through the same glass: streak, ghosts, glow."),
            ("LampAt", "Position", "point", (0.8, 0.75), None, "It may lie outside the frame."),
            ("lampTemp", "Temperature (K)", "num", 4300, (1800, 14000), "Colour temperature of the lamp."),
        ]),
    ]),
    ("Depth", "Blur is only as good as the depth. Best: connect a Depth Map node, or use the effect with AI depth.", [
        ("Depth", [
            ("depthFrom", "Depth From", "combo", 0, ["Automatic: input if connected, else Subject", "Depth input", "Alpha of the picture", "Subject marked by hand", "Flat: everything far"], "Where the distances come from."),
            ("depthWhite", "White Is", "row", 0, ["Near", "Far"], "Meaning of white in the depth map. Resolve's Depth Map is white when near."),
            ("nearM", "Nearest Thing (m)", "num", 1.5, (0.2, 30), "Distance of the nearest thing in the depth map."),
            ("farM", "Farthest Thing (m)", "num", 40.0, (1, 300), "Distance of the farthest thing: a room 6, a street 60."),
            ("nearLimit", "Near Limit", "num", 1.0, (0, 1), "Value of the depth map that is nearest."),
            ("farLimit", "Far Limit", "num", 0.0, (0, 1), "Value of the depth map that is farthest."),
            ("depthCurve", "Curve", "num", 1.0, (0.2, 4), "Pushes the middle distances nearer or farther."),
        ]),
        ("Without a Depth Map", [
            ("Subject", "Subject", "point", (0.5, 0.62), None, "Put this on the head of the person who should stay sharp. A tracker may move it."),
            ("subjectSize", "Head Size", "num", 0.24, (0, 1), "Height of the head in the frame. Also tells how far the person stands. 0 when nobody is in front."),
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
            ("view", "View", "combo", 0, ["Result", "Depth", "Focus", "Lamps", "Only the Flare", "Grid"], "Shows single steps. Focus: green is sharp, warm lies behind, blue in front."),
            ("amount", "Mix", "num", 1.0, (0, 1), "Blends with the untouched picture."),
            ("keepGrain", "Keep Grain", "num", 0.70, (0, 1), "Puts the grain of the camera back on what was blurred."),
            ("bars", "Frame Mask", "combo", 0, ["Off", "2.39 Scope", "2.55 Classic Scope", "2.66 Full Width", "2.00", "1.85"], "Black bars in the shape of a cinema frame."),
            ("qualityCtl", "Quality", "row", 3, ["Draft", "Standard", "Final", "Auto"], "Auto: Standard in the viewer, Final on render."),
        ]),
    ]),
]

POINTS = {"FocusA": ("focusAX", "focusAY"), "FocusB": ("focusBX", "focusBY"), "LampAt": ("lampX", "lampY"), "Subject": ("subjectX", "subjectY")}
# controls that Process turns into something else
LUA_ONLY = {"tele", "tstop", "breath", "mumps", "rot", "fill", "blur", "nearM", "depthFrom", "qualityCtl"}
HOST = [("int", n) for n in ("sw", "sh", "zw", "zh", "lw", "lh", "aw", "ah", "ch", "ls", "mw", "mh", "dw", "dh", "lv", "levels", "rows", "tile", "frame", "depthMode", "quality", "blurOn")] + \
       [("float", n) for n in ("aspect", "nearest", "cocK", "gbx", "gby", "gfill", "gm00", "gm01", "gm10", "gm11")]
# never changed by a look
KEEP = {"space", "view", "amount", "qualityCtl", "depthFrom", "depthWhite", "nearM", "farM", "nearLimit", "farLimit", "depthCurve", "edgeSnap", "grow", "steady",
        "tele", "FocusA", "FocusB", "rack", "focusFrom", "focusM", "focusMB", "Subject", "subjectSize", "rot", "bars"}

HIDE = [        # shown when the rule holds; n(id) = rounded value, x(id) = value
    *[(k, "n('focusFrom') == 0") for k in ("FocusA", "FocusB")],
    *[(k, "n('depthFrom') == 0 or n('depthFrom') == 3") for k in ("Subject", "subjectSize")],
    ("nearM", "n('depthFrom') < 3"),
    *[(k, "x('streak') > 0") for k in ("sLen", "sThick", "traced", "sens", "sLines", "sCore", "sRain")],
    ("sGap", "n('sLines') > 1"), ("coatNm", "n('coat') == 4"), ("coatTint", "n('coat') == 3"), ("ownColour", "n('coat') ~= 2"),
    ("glowSize", "x('glow') > 0"), *[(k, "x('lamp') > 0") for k in ("LampAt", "lampTemp")],
]

# A look lists only what differs from the defaults above.
LOOKS = [
    ("Classic 2x", dict()),
    ("Clean Modern 1.8x", dict(squeeze=1.8, tstop=2.0, barX=0.12, barY=0.10, breath=0.3, edge=0.12, caL=0.05, vig=0.06, cat=0.3, ring=0.15, fringe=0.0, streak=0.22, sLen=0.35, traced=0.6, ghosts=0.1, glow=0.12, veil=0.0, coat=4, coatNm=600)),
    ("Night Street", dict(tstop=1.6, streak=0.9, sLen=0.6, traced=0.35, sCore=0.5, glow=0.5, ghosts=0.5, threshold=0.5, recover=0.7)),
    ("Portrait T1.3", dict(tstop=1.3, blur=1.3, streak=0.25, cat=0.6, ring=0.5, glow=0.25, edge=0.4)),
    ("Oval City Lights", dict(tstop=1.4, blur=1.0, ovals=1.0, recover=0.8, cat=0.5, ring=0.6, streak=0.15, threshold=0.45, glow=0.3)),
    ("Vintage Blue", dict(tstop=1.8, barX=0.35, barY=0.22, edge=0.9, caL=0.45, vig=0.3, streak=0.9, sLen=0.6, traced=0.2, glow=0.8, glowSize=0.6, veil=0.3, ghosts=0.8, onion=0.25, fringe=0.35, mumps=0.4)),
    ("Vintage Amber", dict(tstop=1.8, barX=0.35, barY=0.22, edge=0.9, caL=0.45, vig=0.3, streak=0.8, sLen=0.5, traced=0.2, coat=1, ownColour=0.4, glow=0.9, glowSize=0.65, veil=0.35, ghosts=0.8, fringe=0.3, mumps=0.4)),
    ("Traced Lens", dict(barX=0.27, barY=0.17, breath=1.0, mumps=1.0, traced=1.0, sens=0.25, streak=0.5, sLen=0.5, ghosts=0.5)),
    ("Uncoated Glass", dict(tstop=1.8, traced=0.6, sens=0.25, streak=0.45, sLen=0.5, coat=2, ghosts=1.4, cylGhosts=0.8, glow=0.7, veil=0.4, edge=0.6)),
    ("Against the Light", dict(tstop=2.0, lamp=1.2, LampAt=(0.86, 0.82), lampTemp=4600, streak=0.55, sLen=0.6, traced=0.5, sens=0.25, ghosts=1.6, cylGhosts=0.8, glow=0.7, veil=0.4)),
    ("Wide and Bent", dict(tstop=2.8, barX=0.75, barY=0.5, edge=0.8, curv=0.25, caL=0.4, vig=0.35, streak=0.45, cat=0.7)),
    ("Rainbow Lines", dict(tstop=1.8, streak=1.0, sLines=3, sGap=6, sRain=0.9, sCore=0.6, coat=2, traced=0.0, sLen=0.55, glow=0.4)),
    ("Rear Zoom", dict(group=1, tstop=2.8, squeeze=2.0, barX=0.3, barY=0.25, cat=0.2, streak=0.35, ring=0.1, edge=0.35)),
    ("Barely There", dict(tstop=2.8, blur=0.7, barX=0.08, barY=0.05, edge=0.12, caL=0.06, vig=0.05, streak=0.18, sLen=0.35, ghosts=0.0, glow=0.15, veil=0.0, breath=0.4)),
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
