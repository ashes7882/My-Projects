# The people in the backstories who have no face: outlines of painted figures, filled with the dark, with the light behind them and one thing in colour.
# python tools/ink/memories.py -> art3d/who/mem-*.webp. What moves (a flame, steam, chalk) is drawn by js/memory.js. Places are in hundredths of the cut-out figure.
import os, cv2, numpy as np
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../art3d/'); TALL = 760
WHO = { # of: whose outline. flip. cut: what has to go. face: where no face may be seen (middle, size). one: [colour, outline of it]
 'jory': dict(of='who/tibb', flip=1, face=(51, 14, 11, 7), cut=[], one=[('#4fae62', [(44, 18), (54, 17.5), (64, 15), (68, 17.5), (66, 22), (70, 30), (71, 42), (63, 43), (61, 32), (58, 24), (50, 24.5), (43, 22)]), ('#ffc45a', [(1.5, 29), (14, 29), (14.5, 38), (1, 38)])]),
 'tansy': dict(of='stranger', face=(33, 15, 9, 13), cut=[], one=[]),
 'hal': dict(of='who/dad', face=(46, 10, 11, 8), cut=[[(-1, 51), (8, 52), (12.5, 56.5), (18, 53), (24, 62), (22, 82), (-1, 82)]], one=[]),
 'signe': dict(of='who/whistler', face=(49, 9.5, 8, 7), cut=[[(-1, 38), (19, 38), (21.5, 46), (24, 47), (24, 64), (-1, 64)], [(75.5, 46), (82, 47), (86, 44), (89, 46), (91, 41), (88, 36), (101, 34), (101, 86), (74, 86)]], one=[('#e0453c', [(42, 12), (48, 15.5), (56, 12), (68, 15), (70, 24), (60, 27), (48, 24.5), (36, 26), (34, 20)])]),
 'marit': dict(of='dot', face=(60, 11, 11, 8), cut=[[(0, 28), (18, 28), (30, 37), (37, 41), (36, 53), (0, 53)]], one=[('#9a86d8', [(44, 0), (62, -2), (80, 4), (82, 14), (74, 13), (70, 6), (56, 5), (50, 10), (44, 10)])]),
 'abel': dict(of='stranger', flip=1, face=(33, 15, 9, 13), cut=[], one=[]),
 'ivy': dict(of='who/pip', flip=1, face=(53, 18, 12, 10), cut=[], one=[('#5fae4a', [(35, 25), (57, 27), (66, 24), (101, 25), (101, 37), (66, 33), (56, 36), (53, 53), (43, 53), (46, 37), (33, 33)])]),
 'odile': dict(of='dot', flip=1, face=(60, 11, 11, 8), cut=[[(0, 28), (18, 28), (30, 37), (37, 41), (36, 53), (0, 53)]], one=[('#c23a56', [(44, 0), (62, -2), (80, 4), (82, 14), (74, 13), (70, 6), (56, 5), (50, 10), (44, 10)])]),
 'osk': dict(of='pruett', flip=1, face=(49, 12, 14, 9), cut=[[(-1, 0), (30, 0), (30, 14), (22, 19), (10, 24), (-1, 24)]], one=[('#f4ead6', [(44, 20), (62, 19), (70, 30), (78, 48), (80, 72), (36, 72), (40, 48), (42, 30)])]),
}
def make(n):
    d = WHO[n]; im = Image.open(R + (d['of'] if '/' in d['of'] else 'nim3/' + d['of']) + '.webp').convert('RGBA'); a0 = np.asarray(im)[..., 3] > 60; ys, xs = np.where(a0); im = np.asarray(im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))).astype(np.float32); k = TALL * (0.66 if n == 'tansy' else 1) / im.shape[0]; im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC).clip(0, 255); h, w = im.shape[:2]
    poly = lambda P, s=1.2: cv2.GaussianBlur(cv2.fillPoly(np.zeros((h, w), np.uint8), [np.int32([(x / 100 * w, y / 100 * h) for x, y in P])], 255).astype(np.float32) / 255, (0, 0), s)
    al = im[..., 3] / 255
    for P in d['cut']: al = al * (1 - poly(P, 0.8))
    L = im[..., :3].mean(2) / 255; L = cv2.GaussianBlur(L, (0, 0), 1.1); L = (L - 0.25) * 0.9; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); fx, fy, fw, fh = d['face']; face = np.clip(1.5 - np.hypot((X - fx / 100 * w) / (fw / 100 * w), (Y - fy / 100 * h) / (fh / 100 * h)), 0, 1); L = L * (1 - np.clip(face * 1.8, 0, 1)) # no face
    base = np.array([27, 21, 52], np.float32) * (1 - 0.35 * (Y / h)[..., None]); rgb = base + np.clip(L, -0.2, 0.6)[..., None] * np.array([62, 58, 104], np.float32)
    S2 = cv2.GaussianBlur(L, (0, 0), 5)
    for c, P in d['one']: m = poly(P)[..., None]; edge = cv2.GaussianBlur(poly(P), (0, 0), 9)[..., None]; col = np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32); rgb = rgb * (1 - m) + m * col * (0.45 + 0.9 * np.clip(S2 * 0.8 + L * 0.35 + 0.16, 0, 0.7))[..., None] * (0.55 + 0.55 * np.clip(edge * 1.25 - 0.2, 0, 1))
    near = lambda dx, dy, s: np.clip(al - cv2.warpAffine(cv2.GaussianBlur(al, (0, 0), s), np.float32([[1, 0, dx], [0, 1, dy]]), (w, h)), 0, 1)[..., None] # the light behind them
    rgb = rgb + near(5, 4, 2.2) * np.array([255, 200, 120], np.float32) * 1.15 + near(-5, 3, 2.2) * np.array([96, 130, 220], np.float32) * 0.95
    fade = np.clip((h - Y) / (h * 0.16), 0, 1) if n != 'tansy' else np.clip((h - Y) / (h * 0.10), 0, 1); al = al * fade ** 0.8 # nobody remembers their shoes
    out = np.dstack([rgb.clip(0, 255), al * 255]).astype(np.uint8); out = out[:, ::-1] if d.get('flip') else out; pad = 8; out = np.pad(out, ((pad, 0), (pad, pad), (0, 0))); Image.fromarray(out).save(R + 'who/mem-%s.webp' % n, quality=90, method=6); print(n, out.shape[1], out.shape[0])
if __name__ == '__main__': import sys; [make(n) for n in (sys.argv[1:] or WHO)]
