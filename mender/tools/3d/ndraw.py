# Turns the model's layers into a drawing: flat painted tones, ink lines, and hand-drawn eyes, nose and lips. Usage: ndraw.py layers.exr out.png [background.png]
import sys, json, math, numpy as np, OpenEXR
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as G, zoom, binary_closing, binary_fill_holes, label, maximum_filter, minimum_filter, map_coordinates
from scipy.interpolate import splprep, splev
src, out = sys.argv[1:3]; P = {k: v.pixels for p in OpenEXR.File(src).parts for k, v in p.channels.items()}; A0 = json.load(open(src + '.json')); K = 2
H, W = P['ViewLayer.Depth.Z'].shape; up = lambda a, o=1: zoom(a, K, order=o); A = {k: np.array(v) * K for k, v in A0.items()}; H2, W2 = H * K, W * K; YY, XX = np.mgrid[0:H2, 0:W2].astype(np.float32)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); rgb = lambda *c: np.array(c, np.float32) / 255; ID = P['ViewLayer.Material Index.X']; ID = np.where(ID == 3, 1, ID); D0 = np.minimum(P['ViewLayer.Depth.Z'], 9.0); al = np.clip(P['ViewLayer.Combined'][..., 3].astype(np.float32), 0, 1); LUM = P['ViewLayer.Combined'][..., :3].astype(np.float32) @ np.array((0.25, 0.5, 0.25), np.float32)
mask = lambda i, s=0.75: sm(0.32, 0.68, up(G((ID == i).astype(np.float32), s))); M = {i: mask(i, 1.0 if i == 1 else 0.75) for i in (1, 2, 4, 5, 6)}; 
def clean(m): # one solid shape, no specks or pinholes
    b = binary_closing(np.pad(m, 12), iterations=7)[12:-12, 12:-12]; l_, k_ = label(b); b = l_ == 1 + np.argmax(np.bincount(l_.ravel())[1:]); h_ = binary_fill_holes(b) & ~b; l_, k_ = label(h_); sz = np.bincount(l_.ravel()); return b | (h_ & (sz[l_] < 60))
HC = clean(ID == 2) & ~((ID != 2) & (ID != 0)); nf = np.clip(G(maximum_filter((ID == 1).astype(np.float32), 13), 5) * 1.5, 0, 1); M[2] = sm(0.44, 0.56, G(up(G(HC.astype(np.float32), 1.7) * nf + G(HC.astype(np.float32), 5.0) * (1 - nf)), 1.2)) * (1 - M[6]); N = np.stack([P['ViewLayer.Normal.' + a] for a in 'XYZ'], -1).astype(np.float32)
def nsmooth(i, s): m = (ID == i).astype(np.float32); w = G(m, s) + 1e-4; n = np.stack([G(N[..., a] * m, s) / w for a in range(3)], -1); return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-6)
L = np.array((0.80, -0.26, 0.54)); L /= np.linalg.norm(L); R_ = np.random.default_rng(3)
def cast(i, by, reach, gap): # shadow thrown down and to the right by whatever is nearer
    s = np.zeros((H, W), np.float32)
    for t in range(3, reach, 2): dx, dy = int(0.38 * t), int(0.92 * t); d = np.roll(D0, (dy, dx), (0, 1)); k = np.roll(ID, (dy, dx), (0, 1)); s = np.maximum(s, ((d < D0 - gap) & np.isin(k, by)).astype(np.float32))
    return up(G(s * (ID == i), 1.0))
C = np.zeros((H2, W2, 3), np.float32); lay = lambda col, m: C * (1 - m[..., None]) + col * m[..., None]; mix = lambda a, b, t: a * (1 - t[..., None]) + b * t[..., None]
near = lambda k, r, sq=1.0: np.exp(-(((XX - A[k][0]) ** 2 + ((YY - A[k][1]) * sq) ** 2) / (r * K) ** 2))
# ---------- skin ----------
LIT, MID, SHD, DEEP = rgb(232, 170, 128), rgb(232, 146, 112), rgb(186, 104, 84), rgb(140, 66, 62); n1, n2 = nsmooth(1, 11.0), nsmooth(1, 26); fw = np.clip(sum(np.exp(-(((XX[::K, ::K] / K - A0[k][0]) ** 2 + (YY[::K, ::K] / K - A0[k][1]) ** 2) / r ** 2)) for k, r in (('el', 50), ('er', 62), ('mc', 74), ('nt', 50), ('nb', 45), ('mr', 78))) * 1.6, 0, 1)[..., None]; n = n1 * (1 - fw) + n2 * fw; ndl = up(n @ L)
ndl = ndl + 0.10 * up(fw[..., 0]); FW = up(fw[..., 0]); sh = np.maximum((1 - sm(0.15 - 0.12 * FW, 0.25 + 0.14 * FW, ndl)) * (1 - 0.72 * FW), 0.92 * sm(0.3, 0.7, np.maximum(cast(1, (2,), 20, 0.004), cast(1, (1, 4), 52, 0.03)))); edge = sh * (1 - sh) * 4; skin = np.broadcast_to(LIT, C.shape).copy(); skin = mix(skin, rgb(252, 208, 170), 0.8 * sm(0.78, 0.97, ndl)); skin = mix(skin, rgb(240, 140, 112), 0.42 * np.clip(near('el', 1) + np.exp(-(((XX - (A['eol'][0] * 0.55 + A['ml'][0] * 0.45)) / (42 * K)) ** 2 + ((YY - (A['el'][1] * 0.6 + A['ml'][1] * 0.4)) / (24 * K)) ** 2)) + np.exp(-(((XX - (A['eor'][0] * 0.65 + A['mr'][0] * 0.35)) / (50 * K)) ** 2 + ((YY - (A['er'][1] * 0.62 + A['mr'][1] * 0.38)) / (26 * K)) ** 2)), 0, 1)); skin = mix(skin, SHD, sh); skin = mix(skin, DEEP, 0.55 * sh * sm(-0.1, -0.5, ndl)); skin = mix(skin, rgb(232, 112, 74), 0.42 * edge); C = lay(skin, maximum_filter(M[1], 13))
# ---------- clothes ----------
def cloth_(i, lit, shd, hi, s=7.0): v = up(nsmooth(i, s) @ L); q = np.maximum(1 - sm(0.36, 0.44, v), 0.95 * sm(0.3, 0.7, cast(i, (1, 2, 4), 30, 0.012))); c = mix(np.broadcast_to(lit, C.shape), shd, q); return mix(c, hi, 0.7 * sm(0.88, 0.93, v))
C = lay(cloth_(4, rgb(38, 128, 118), rgb(14, 62, 72), rgb(96, 190, 168)), M[4]); C = lay(cloth_(5, rgb(244, 230, 208), rgb(184, 152, 150), rgb(255, 248, 234), 9.0), M[5]); g = up(G(LUM, 0.8)); C = lay(mix(mix(np.broadcast_to(rgb(226, 166, 66), C.shape), rgb(124, 66, 34), 1 - sm(0.06, 0.12, g)), rgb(255, 240, 180), sm(0.42, 0.6, g)), M[6])
# ---------- drawing tools: shapes on a finer sheet, then settled into the picture ----------
Q = 3
def curve(p, n=90, closed=False):
    p = np.array(p, float); tck, _ = splprep(p.T, s=0, k=min(3, len(p) - 1), per=closed); return np.stack(splev(np.linspace(0, 1, n), tck), -1)
def ink(poly, col, a=1.0, blur=0.0, clip=None):
    global C
    x0, y0 = np.maximum(np.floor(poly.min(0)).astype(int) - 12 - int(blur * 3), 0); x1, y1 = np.minimum(np.ceil(poly.max(0)).astype(int) + 12 + int(blur * 3), (W2, H2)); im = Image.new('L', ((x1 - x0) * Q, (y1 - y0) * Q)); ImageDraw.Draw(im).polygon([tuple((v - (x0, y0)) * Q) for v in poly], fill=255); m = np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX), np.float32) / 255
    if blur: m = G(m, blur)
    if clip is not None: m = m * clip[y0:y1, x0:x1]
    m = (m * a)[..., None]; C[y0:y1, x0:x1] = C[y0:y1, x0:x1] * (1 - m) + np.asarray(col, np.float32) * m
def shape(poly): im = Image.new('L', (W2, H2)); ImageDraw.Draw(im).polygon([tuple(v) for v in poly], fill=255); return G(np.asarray(im, np.float32) / 255, 0.7)
def stroke(p, w, col, a=1.0, blur=0.0, clip=None): # w: widths along the line
    global C
    c = curve(p, 260); ww = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(w)), w) / 2; x0, y0 = np.maximum(np.floor(c.min(0) - ww.max()).astype(int) - 8, 0); x1, y1 = np.minimum(np.ceil(c.max(0) + ww.max()).astype(int) + 8, (W2, H2)); im = Image.new('L', ((x1 - x0) * Q, (y1 - y0) * Q)); dr = ImageDraw.Draw(im)
    for (x, y), v in zip((c - (x0, y0)) * Q, np.maximum(ww, 0.25) * Q): dr.ellipse((x - v, y - v, x + v, y + v), fill=255)
    m = np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX), np.float32) / 255; m = G(m, blur) if blur else m; m = m if clip is None else m * clip[y0:y1, x0:x1]; m = (m * a)[..., None]; C[y0:y1, x0:x1] = C[y0:y1, x0:x1] * (1 - m) + np.asarray(col, np.float32) * m
INK = rgb(44, 20, 30)
# ---------- eyes ----------
wide = max(np.linalg.norm(A['eo' + s] - A['ei' + s]) for s in 'lr') / 2; U = wide * 1.2
for s in 'lr':
    c = (A['ei' + s] + A['eo' + s]) / 2; hx = (A['eo' + s] - A['ei' + s]) / 2 * 1.2; ax = (A['mr'] - A['ml']); ax = ax / np.linalg.norm(ax); upv = np.array((ax[1], -ax[0])); E = lambda pts: np.array([c + hx * a + upv * U * b for a, b in pts])
    top = [(-1, -0.20), (-0.76, 0.08), (-0.35, 0.27), (0.12, 0.33), (0.6, 0.26), (1.04, 0.06)]; bot = [(1.04, 0.06), (0.70, -0.27), (0.2, -0.43), (-0.35, -0.43), (-0.78, -0.33), (-1, -0.20)]; T_, B_ = curve(E(top)), curve(E(bot)); eye = np.concatenate([T_, B_]); em = shape(eye)
    ink(np.concatenate([curve(E([(a * 1.12, b + 0.27) for a, b in top])), T_[::-1]]), rgb(188, 92, 78), 0.55, 3.0); ink(eye, rgb(240, 228, 222)); ink(np.concatenate([T_, curve(E([(a, b - 0.2) for a, b in top]))[::-1]]), rgb(196, 160, 160), 0.8, 1.6, em)
    ic = c + hx * -0.02 + upv * U * 0.0; r = U * 0.49; sq = np.linalg.norm(hx) / U; th = np.linspace(0, 6.283, 80); circ = lambda r_, off=(0, 0), e=1.0: ic + np.outer(np.cos(th) * r_, ax) * (0.5 + 0.5 * sq) * e + np.outer(np.sin(th) * r_, upv) + ax * off[0] * U + upv * off[1] * U
    ink(circ(r), rgb(58, 26, 18), 1, 0, em); ink(circ(r * 0.9), rgb(150, 82, 30), 1, 0, em); ink(circ(r * 0.62, (0.02, -0.17)), rgb(236, 168, 70), 0.95, 3.0, em); ink(circ(r * 0.95, (0, 0.27)), rgb(62, 28, 22), 0.85, 3.0, em); ink(circ(r * 0.42), rgb(26, 10, 14), 1, 0, em); ink(circ(r * 0.17, (-0.17, 0.17)), rgb(255, 255, 255), 1, 0, em); ink(circ(r * 0.09, (0.17, -0.2)), rgb(255, 236, 200), 0.9, 0, em)
    stroke(E(top + [(1.27, 0.10)]), [U * v for v in (0.05, 0.12, 0.18, 0.20, 0.21, 0.16, 0.02)], INK)
    for a, b, da, db in ((0.74, 0.23, 0.24, 0.17), (0.94, 0.13, 0.26, 0.10)): stroke(E([(a, b), (a + da * 0.6, b + db * 0.4), (a + da, b + db)]), [U * 0.09, U * 0.05, 0.4], INK)
    stroke(E([(0.98, -0.02), (0.68, -0.29), (0.2, -0.43), (-0.3, -0.42)]), [U * v for v in (0.07, 0.06, 0.035, 0.005)], INK, 0.85); stroke(E([(-0.62, 0.34), (-0.2, 0.50), (0.3, 0.54), (0.85, 0.38)]), [U * v for v in (0.01, 0.035, 0.04, 0.01)], rgb(120, 52, 50), 0.9)
    stroke([A['b%d%s' % (i, s)] for i in range(5)], [U * v for v in (0.17, 0.2, 0.17, 0.12, 0.02)], rgb(40, 28, 48), 0.92)
# ---------- nose ----------
ax = A['mr'] - A['ml']; hw = np.linalg.norm(ax) / 2; ax = ax / (2 * hw); upv = np.array((ax[1], -ax[0])); O = A['nt']; F = lambda pts, o, u: np.array([o + ax * a * u + upv * b * u for a, b in pts])
ink(curve(F([(-0.18, -0.10), (0.12, -0.02), (0.42, -0.12), (0.30, -0.34), (0.02, -0.34)], O, hw), closed=True), rgb(214, 116, 92), 0.75, 2.2); stroke(F([(-0.22, -0.16), (-0.08, -0.33), (0.10, -0.36)], O, hw), [0.5, hw * 0.045, 0.6], INK, 0.8); stroke(F([(0.20, -0.36), (0.34, -0.33), (0.43, -0.26)], O, hw), [0.8, hw * 0.075, 0.5], INK, 0.9); ink(curve(F([(-0.12, 0.05), (0.02, 0.17), (0.1, 0.08), (0.0, -0.04)], O, hw), closed=True), rgb(255, 240, 222), 0.9, 1.0)
# ---------- lips, traced to the photo's shapes ----------
O = A['mc'] + ax * hw * 0.13; u = hw * 1.02; J = lambda pts: F([((x - 320) / 170, (222 - y) / 170) for x, y in pts], O, u)
upper = np.concatenate([curve(J([(146, 202), (170, 178), (215, 174), (262, 180), (315, 192), (365, 212), (420, 231)])), curve(J([(420, 233), (385, 229), (330, 222), (270, 221), (210, 217), (146, 204)]))]); gap = np.concatenate([curve(J([(192, 214), (240, 219), (300, 221), (350, 224), (396, 231)])), curve(J([(396, 232), (362, 250), (318, 261), (276, 260), (240, 250), (206, 228)]))])
lower = np.concatenate([curve(J([(184, 214), (208, 232), (240, 252), (278, 262), (320, 263), (364, 252), (400, 234)])), curve(J([(400, 236), (392, 272), (356, 312), (306, 332), (256, 326), (214, 306), (188, 270), (184, 216)]))])
ink(curve(J([(230, 340), (300, 352), (360, 334), (320, 372), (264, 368)]), closed=True), rgb(222, 128, 98), 0.6, 4.0); lm = shape(lower); fade = 1 - 0.80 * sm(300, 400, 320 + 170 * (((XX - O[0]) * ax[0] + (YY - O[1]) * ax[1]) / u)); ink(lower, rgb(236, 112, 112), 1, 0.8, fade); ink(np.concatenate([curve(J([(184, 214), (188, 270), (214, 306), (250, 324)])), curve(J([(262, 300), (240, 268), (208, 232), (184, 214)]))]), rgb(188, 58, 74), 0.9, 1.6, lm); ink(curve(J([(286, 278), (330, 272), (366, 268), (346, 292), (304, 300)]), closed=True), rgb(255, 188, 180), 0.75, 2.2, lm)
ink(upper, rgb(206, 70, 84), 1, 0.4); ink(curve(J([(180, 186), (222, 180), (268, 186), (240, 198), (190, 200)]), closed=True), rgb(232, 112, 116), 0.7, 1.4, shape(upper)); ink(gap, rgb(92, 24, 34)); ink(np.concatenate([curve(J([(212, 219), (240, 221), (300, 223), (350, 226), (386, 232)])), curve(J([(384, 233), (358, 246), (318, 255), (278, 254), (244, 243), (218, 226)]))]), rgb(255, 250, 244)); ink(gap, rgb(214, 170, 172), 0.35, 1.0, np.clip(1 - ((-(XX - O[0]) * upv[0] - (YY - O[1]) * upv[1]) / u * 170 + 4) / 9, 0, 1))
stroke(J([(146, 203), (205, 216), (270, 220), (330, 222), (392, 230), (440, 233), (482, 230)]), [u * v for v in (0.03, 0.04, 0.03, 0.03, 0.045, 0.035, 0.045)], rgb(74, 18, 28)); stroke(J([(474, 236), (484, 232), (492, 224)]), [u * 0.03, u * 0.085, u * 0.02], rgb(74, 18, 28)); stroke(J([(206, 228), (240, 250), (276, 260), (318, 261), (362, 250)]), [u * 0.03, u * 0.035, u * 0.02, u * 0.02, u * 0.01], rgb(110, 28, 40), 0.8); stroke(J([(186, 268), (206, 302), (244, 324)]), [u * 0.01, u * 0.035, u * 0.01], rgb(120, 36, 44), 0.7); ink(curve(J([(258, 288), (268, 280), (278, 288), (268, 297)]), closed=True), rgb(255, 255, 255))
FACE = C.copy(); C = FACE
# ---------- hair: painted in locks that fall from the crown ----------
hm = ID == 2; ys, xs = np.nonzero(hm); topy, cx = np.percentile(ys, 1) * K, np.median(xs) * K; ex = A['er'] - A['el']; ex /= np.linalg.norm(ex); uh = np.array((ex[1], -ex[0])); eyec = (A['el'] + A['er']) / 2; cr = eyec + uh * 262 * K + ex * 34 * K; dx_, dy_ = XX - cr[0], YY - cr[1]; rad = np.hypot(dx_, dy_) / K; ang = np.arctan2(dx_ * ex[0] + dy_ * ex[1], 40 * K - (dx_ * uh[0] + dy_ * uh[1])); ang = ang * (1 - 0.32 * sm(120, 420, rad))
def locks(freq, seed, k=5): g_ = np.random.default_rng(seed).uniform(0, 1, (int(freq * 8) + 4, k)); g_ = G(g_, (0.45, 0.6)); g_ = (g_ - g_.min()) / (g_.max() - g_.min()); return map_coordinates(g_, [(ang + 3.3) * freq, rad / 330 * (k - 1)], order=1, mode='nearest').astype(np.float32)
s1, s2, s3 = locks(9, 1), locks(26, 2), locks(75, 5); lum = up(G(np.where(hm, LUM, 0), 5) / (G(hm.astype(np.float32), 5) + 1e-3)); lo_, hi_ = np.percentile(lum[::4, ::4][up(hm.astype(np.float32), 0)[::4, ::4] > 0.5], (8, 97)); v = np.clip((lum - lo_) / (hi_ - lo_), 0, 1.2); ed_ = up(G(hm.astype(np.float32), 9)); band = np.exp(-(((rad / 330) - 0.34 - 0.10 * s2) / 0.10) ** 2) * sm(0.35, 0.75, s1 * 0.6 + s2 * 0.4); v = v * 0.62 + 0.16 + 0.55 * band + 0.42 * (s1 - 0.5) + 0.36 * (s2 - 0.5) + 0.2 * (s3 - 0.5)
hair = np.broadcast_to(rgb(24, 22, 48), C.shape).copy(); hair = mix(hair, rgb(33, 38, 82), sm(0.20, 0.27, v)); hair = mix(hair, rgb(32, 66, 130), sm(0.45, 0.52, v)); hair = mix(hair, rgb(58, 122, 186), sm(0.68, 0.75, v)); hair = mix(hair, rgb(150, 214, 238), sm(0.88, 0.95, v)); hair = mix(hair, rgb(12, 9, 24), 0.85 * sm(0.24, 0.12, s2 * 0.6 + s3 * 0.4)); C = lay(hair, M[2])
# ---------- ink lines ----------
d2 = up(D0, 1); jump = maximum_filter(d2, 5) - minimum_filter(d2, 5); solid = np.zeros((H2, W2), np.float32); body = np.clip(M[1] + M[4] + M[5] + M[6], 0, 1); far = sm(0.018, 0.05, jump) * maximum_filter(sm(0.4, 0.6, G(body, 1.0)), 5) * (1 - sm(0.05, 0.4, up(G((ID == 2).astype(np.float32), 2.0)))); far = np.maximum(far, 0.85 * sm(0.0055, 0.014, jump) * M[1] * sm(0.0, 1.0, ((XX - A['mc'][0]) * -upv[0] + (YY - A['mc'][1]) * -upv[1]) / (hw * 0.75))); ed = np.zeros_like(far)
for i in (1, 4, 5, 6): ed = np.maximum(ed, np.clip(np.hypot(*np.gradient(G(M[i], 1.3))) * 3.4, 0, 1))
ed = np.maximum(ed, 0.8 * np.clip(np.hypot(*np.gradient(G(M[2], 1.3))) * 3.4, 0, 1)); wob = up(G(R_.uniform(0, 1, (H, W)).astype(np.float32), 14)); wob = (wob - wob.min()) / (wob.max() - wob.min()); ln = np.clip(np.maximum(G(far, 0.8), ed * 0.75) * (0.55 + 0.7 * wob), 0, 1); C = mix(C, INK, sm(0.3, 0.75, G(ln, 1.3) * 1.15) * 0.95)
# ---------- onto the background ----------
a = np.clip(sum(M.values()), 0, 1); a = np.maximum(a, minimum_filter(maximum_filter(G(a, 1.0), 9), 9)); a = np.maximum(a, sm(0.4, 0.8, ln)); bg = np.broadcast_to(rgb(247, 243, 240), C.shape)
if len(sys.argv) > 3: b = Image.open(sys.argv[3]).convert('RGB'); s_ = max(W2 / b.width, H2 / b.height) * 1.25; b = b.resize((int(b.width * s_), int(b.height * s_))); x_ = (b.width - W2) // 2; bg = G(np.asarray(b.crop((x_, 0, x_ + W2, H2)), np.float32) / 255, (22, 22, 0)) * 0.9
F_ = mix(bg, C, a); Image.fromarray((np.clip(F_, 0, 1) * 255).astype(np.uint8)).resize((int(W * 1.2), int(H * 1.2)), Image.LANCZOS).save(out); print('drawn', out)
