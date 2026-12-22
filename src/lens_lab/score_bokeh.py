"""Width and height of the discs, traced lens B against ZOLAQ now and after. score_bokeh.py <folder>"""
import sys, ctypes as C
import numpy as np
import proto; import build_zolaq as build; import harness as H
from test_zolaq import OFF
F = [(0, 0), (.5, 0), (1, 0), (0, 1), (.7, .7), (1, 1)]
REAL = {0: [(.0540, .0847), (.0456, .0840), (.0473, .0802), (.0619, .0558), (.0497, .0671), (.0551, .0428)], 1: [(.0369, .0761), (.0337, .0754), (.0084, .0739), (.0315, .0461), (.0228, .0608), (.0257, .0427)]}
h = 1440; w = int(h * 2.26) // 2 * 2
def meas(text, near, **ov):
    r = []
    for u, v in F:
        a = np.zeros((h, w, 4), np.float32); a[..., 3] = float(near); x, y = int(w / 2 + u * .93 * w / 2), int(h / 2 - v * .9 * h / 2); a[y - 1:y + 2, x - 1:x + 2, :3] = 40
        o, _ = H.render(text, H.Buf(a.nbytes).put(a.ctypes.data_as(C.c_void_p)), w, h, **{**OFF, "ui_space": 2, "ui_quality": 3, "ui_mode": 2, "ui_dFocus": .5, "ui_dRange": .5, "ui_squeeze": 1.92, "ui_thresh": 4, "ui_fill": 0, **ov})
        b = np.empty((h, w, 4), np.float32); H._ck(H.cu.cuMemcpyDtoH_v2(b.ctypes.data_as(C.c_void_p), o.p, C.c_size_t(b.nbytes)), "dl"); g = b[..., 1]
        m = g > .12 * np.percentile(g[g > 0], 97) if (g > 0).any() else g > 1
        X, Y = np.where(m.any(0))[0], np.where(m.any(1))[0]; r.append(((X[-1] - X[0] + 1) * 2 / h, (Y[-1] - Y[0] + 1) * 2 / h))
    return np.array(r)
name = "Zolaq 10 Depth From Alpha"; T = {"now": build.render(name), "after": proto.after(name)}
for tag, sets in (("now", [dict(ui_curv=c, ui_cat=k, ui_edge=.35) for c in (0, .3, .6) for k in (.4, .8)]), ("after", [dict(ui_curv=c, ui_cat=k, ui_edge=.35) for c in (0, .3, .6) for k in (.4, .8)])):
    best = None
    for s in sets:
        e = []; keep = []
        for near in (0, 1):
            q = meas(T[tag], near, ui_defocus=.35 if not near else .31, **s); R = np.array(REAL[near]); keep.append(q[:, 1] / q[:, 0]); e.append(np.abs(np.log(q / R)))
        e = float(np.exp(np.mean(e)) - 1)
        if best is None or e < best[0]: best = (e, s, keep)
    print(f"{tag}: best settings {best[1]}  mean size error {best[0] * 100:.0f}%")
    for near in (0, 1): print("   height/width", "foreground" if near else "background", " real", np.round([b / a for a, b in REAL[near]], 2), " zolaq", np.round(best[2][near], 2))