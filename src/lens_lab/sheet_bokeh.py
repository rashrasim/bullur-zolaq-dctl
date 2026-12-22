"""Real discs against ZOLAQ now and after. sheet_bokeh.py <folder with bokeh_*.npz>"""
import sys, ctypes as C
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import proto; import build_zolaq as build; import harness as H
from test_zolaq import OFF
out = sys.argv[1]
F = [(0, 0), (.5, 0), (1, 0), (0, 1), (.7, .7), (1, 1)]
real = {k: np.load(f"{out}\\bokeh_{k}.npz") for k in "AB"}
h = 1440; w = int(h * 2.26) // 2 * 2; T = 150; R = .062
def tile(img):
    m = np.percentile(img[img > 0], 90) if (img > 0).any() else 1
    return Image.fromarray((np.clip(img / m * .75, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).resize((T, T), Image.LANCZOS)
def real_tile(k, c, f):
    a = real[k][f"{c}_{f[0]}_{f[1]}"]; r = float(real[k][f"{c}_{f[0]}_{f[1]}_r"]); n = a.shape[0]; N = 2 * int(round(R / r * n / 2)); o = np.zeros((max(N, n),) * 2 + (3,)); s = (o.shape[0] - n) // 2; o[s:s + n, s:s + n] = a
    if N < n: q = (n - N) // 2; o = a[q:q + N, q:q + N]
    return tile(o)
def zolaq(text, near):
    a = np.zeros((h, w, 4), np.float32); a[..., 3] = 1.0 if near else 0.0
    pos = []
    for u, v in F:
        x, y = int(w / 2 + u * .93 * w / 2), int(h / 2 - v * .9 * h / 2); a[y - 2:y + 3, x - 2:x + 3, :3] = 40; pos.append((x, y))
    src = H.Buf(a.nbytes).put(a.ctypes.data_as(C.c_void_p))
    o, _ = H.render(text, src, w, h, **{**OFF, "ui_space": 2, "ui_quality": 3, "ui_mode": 2, "ui_defocus": .35, "ui_dFocus": .5, "ui_dRange": .5, "ui_cat": .55, "ui_ring": -.45, "ui_curv": .5, "ui_edge": .35, "ui_fringe": .3, "ui_boost": 0, "ui_squeeze": 1.92, "ui_thresh": 4})
    b = np.empty((h, w, 4), np.float32); H._ck(H.cu.cuMemcpyDtoH_v2(b.ctypes.data_as(C.c_void_p), o.p, C.c_size_t(b.nbytes)), "dl")
    res = []; k = int(R * h / 2)
    for (x, y) in pos:
        q = np.zeros((2 * k, 2 * k, 3)); 
        yy, xx = np.clip(np.arange(y - k, y + k), 0, h - 1), np.clip(np.arange(x - k, x + k), 0, w - 1); res.append(tile(b[np.ix_(yy, xx)][..., :3]))
    return res
name = "Zolaq 10 Depth From Alpha"
now, new = build.render(name), proto.after(name)
rows = [("Real müasir, arxa", [real_tile("A", 0, f) for f in F]), ("Real klassik, arxa", [real_tile("B", 0, f) for f in F]), ("ZOLAQ indi, arxa", zolaq(now, False)), ("ZOLAQ sonra, arxa", zolaq(new, False)),
        ("Real klassik, ön", [real_tile("B", 1, f) for f in F]), ("ZOLAQ indi, ön", zolaq(now, True)), ("ZOLAQ sonra, ön", zolaq(new, True))]
f = ImageFont.truetype(r"C:\Windows\Fonts\seguisb.ttf", 20); G = 230
sh = Image.new("RGB", (G + len(F) * (T + 6), 34 + len(rows) * (T + 6)), (12, 12, 12)); d = ImageDraw.Draw(sh)
for i, n in enumerate(("mərkəz", "yarı yol", "sağ kənar", "yuxarı", "diaqonal", "künc")): d.text((G + i * (T + 6) + 30, 4), n, fill=(200, 200, 200), font=f)
for j, (n, t) in enumerate(rows):
    d.text((10, 34 + j * (T + 6) + 60), n, fill=(240, 232, 214), font=f)
    for i, im in enumerate(t): sh.paste(im, (G + i * (T + 6), 34 + j * (T + 6)))
sh.save(f"{out}\\sheet_bokeh.png"); print(sh.size)