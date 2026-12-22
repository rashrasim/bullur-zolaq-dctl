"""ZOLAQ now and after on a real frame, and the streak against the traced one. sheet_frame.py <out> <frame.png> <frame2.png>"""
import sys, ctypes as C
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import proto; import build_zolaq as build; import harness as H
from test_zolaq import OFF
out, f1, f2 = sys.argv[1:4]
name = "Zolaq 00 Anamorphic 2x"; now, new = build.render(name), proto.after(name)
def up(a): 
    b = np.ones(a.shape[:2] + (4,), np.float32); b[..., :3] = a; return H.Buf(b.nbytes).put(b.ctypes.data_as(C.c_void_p))
def run(t, buf, w, h, **ov):
    o, ms = H.render(t, buf, w, h, **ov); b = np.empty((h, w, 4), np.float32); H._ck(H.cu.cuMemcpyDtoH_v2(b.ctypes.data_as(C.c_void_p), o.p, C.c_size_t(b.nbytes)), "dl"); return b[..., :3], ms
def pic(a, W): im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); return im.resize((W, int(im.height * W / im.width)), Image.LANCZOS)
font = ImageFont.truetype(r"C:\Windows\Fonts\seguisb.ttf", 26)
# 1. streak against the traced lens, wide picture, lamp at 0.4 / 0.3
g = np.load(f"{out}\\st_B_0.4.npz"); asp = float(g["asp"]); h = 540; w = int(h * asp) // 2 * 2
z = np.zeros((h, w, 3), np.float32); 
own, mir = g["own0.65"], g["mir0.65"]
x = np.linspace(0, own.shape[0] - 1, w)
for c in range(3):
    a = np.interp(x, np.arange(own.shape[0]), np.convolve(own[:, c], np.ones(3) / 3, "same")); m = np.interp(x, np.arange(own.shape[0]), np.convolve(mir[:, c], np.ones(3) / 3, "same"))
    for q, v in ((a, .3), (m, -.3)):
        y0 = int(h / 2 - v * h / 2); 
        for dy in range(-2, 3): z[y0 + dy, :, c] += q * np.exp(-dy * dy / 1.5)
z = z / z.max() * 1.6; yy, xx = np.mgrid[0:h, 0:w]; lx, ly = w / 2 + float(g["mx"]) * h / 2, h / 2 - .3 * h / 2; z += (np.hypot(xx - lx, yy - ly) < 4)[..., None]
black = up(np.zeros((h, w, 3), np.float32))
L = dict(ui_lamp=1.4, ui_lx=float(g["mx"]) / asp, ui_ly=.3, ui_streak=1.0, ui_sLen=.5, ui_sThick=1.0, ui_quality=3, ui_space=2, ui_fill=0)
a1, _ = run(now, black, w, h, **{**OFF, **L}); a2, _ = run(new, black, w, h, **{**OFF, **L, "ui_sens": .8})
W = 900; rows = [("Real klassik lens, şüa hesablaması", z ** (1 / 2.2)), ("ZOLAQ indi", np.clip(a1, 0, None) ** (1 / 2.2)), ("ZOLAQ sonra", np.clip(a2, 0, None) ** (1 / 2.2))]
ims = [(n, pic(a, W)) for n, a in rows]; hh = ims[0][1].height
sh = Image.new("RGB", (W, len(ims) * (hh + 42)), (30, 30, 30)); d = ImageDraw.Draw(sh)
for i, (n, im) in enumerate(ims): d.text((8, i * (hh + 42) + 5), n, fill=(240, 232, 214), font=font); sh.paste(im, (0, i * (hh + 42) + 40))
sh.save(f"{out}\\sheet_streak.png")
# 2. the user's frames, same settings for both
def frame(p): return np.asarray(Image.open(p).convert("RGB"), np.float32) / 255
A, B = frame(f1), frame(f2)
S1 = dict(ui_lamp=1.3, ui_lx=.62, ui_ly=.62, ui_streak=.9, ui_sLen=.5, ui_sThick=1.6, ui_ghost=.9, ui_cghost=0, ui_glow=.12, ui_thresh=4, ui_quality=3, ui_vig=.35, ui_coat=0)
S2 = dict(ui_defocus=.5, ui_mode=1, ui_fx=0, ui_fy=.25, ui_fs=.42, ui_edge=.7, ui_curv=.35, ui_cat=.6, ui_focusM=1.2, ui_mumps=1.0, ui_breath=1.0, ui_streak=0, ui_ghost=0, ui_thresh=4, ui_quality=3, ui_vig=.4)
cells = [("orijinal", A)]
for n, t in (("indi", now), ("sonra", new)): cells.append((n, run(t, up(A), A.shape[1], A.shape[0], **S1)[0]))
cells.append(("orijinal", B))
for n, t in (("indi", now), ("sonra", new)): cells.append((n, run(t, up(B), B.shape[1], B.shape[0], **S2)[0]))
W = 330; ims = [(n, pic(a, W)) for n, a in cells]; hh = max(i.height for _, i in ims)
sh = Image.new("RGB", (6 * (W + 6), hh + 42), (12, 12, 12)); d = ImageDraw.Draw(sh)
for i, (n, im) in enumerate(ims): d.text((i * (W + 6) + 6, 4), n, fill=(240, 232, 214), font=font); sh.paste(im, (i * (W + 6), 40))
sh.save(f"{out}\\sheet_frame.png"); print(A.shape, sh.size)
# 3. time at the user's size
big = H.make(b"scene", 2160, 3840)
for q, nm in ((1, "Standard"), (3, "Final")):
    print(nm, "ms now %.0f after %.0f" % tuple(min(H.render(t, big, 2160, 3840, ui_quality=q, ui_lamp=1.0, ui_defocus=.4)[1] for _ in range(2)) for t in (now, new)))