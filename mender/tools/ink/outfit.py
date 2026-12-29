"""Outfits: the same drawing in other clothes' colours. Only cloth, fur and sparks change; faces, hair and ink lines stay.
    python outfit.py sheet out.png        every hero, as they are and in three outfits, for choosing
"""
import sys, os, numpy as np, cv2
from PIL import Image, ImageDraw
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../art3d/nim3/')
def hsv(a): h = cv2.cvtColor(a[..., :3].astype(np.float32) / 255, cv2.COLOR_RGB2HSV); return h[..., 0], h[..., 1], h[..., 2]
def soft(m, k=5): return cv2.GaussianBlur(m.astype(np.float32), (k, k), 0)
def dye(a, m, hue=None, sat=1.0, val=1.0, lift=0.0, base=None): # m: how much of each pixel to dye. base: a colour strength to pull towards, for cloth that had none
    h, s, v = hsv(a); H = np.full_like(h, hue) if hue is not None else h; S = np.clip(s * sat if base is None else base * (0.6 + 0.4 * s), 0, 1); V = np.clip(v * val + lift * v * (1 - v) * 4, 0, 1)
    b = cv2.cvtColor(np.dstack([H, S, V]).astype(np.float32), cv2.COLOR_HSV2RGB) * 255; m = soft(m)[..., None]; a = a.copy(); a[..., :3] = a[..., :3] * (1 - m) + b * m; return a
def parts(who, a):
    h, s, v = hsv(a); y, x = np.mgrid[:a.shape[0], :a.shape[1]]; red = (h > 332) | (h < 7)
    if who == 'nim':
        hair = (y < 470) & ~((x > 425) & (x < 668) & (y > 292)); return {'coat': (h > 29) & (h < 56) & (s > 0.62) & (v > 0.22) & ((x < 430) | (x > 610)) & (y > 250), 'vest': red & (s > 0.45) & (v < 0.66) & ~hair}
    if who == 'soot': return {'fur': (h > 215) & (h < 345) & (s > 0.10)}
    if who == 'tess': return {'jacket': (h > 150) & (h < 212) & (s > 0.18), 'spark': (h > 41) & (h < 62) & (s > 0.30) & (v > 0.55), 'cloth': (v < 0.42) & (s < 0.62) & (((y > 672) & (y < 1262)) | ((y > 372) & (y < 566) & (x > 430) & (x < 668))) & ~((h > 14) & (h < 34) & (s > 0.44))}
    return {'jacket': (h > 188) & (h < 232) & (s > 0.16) & (v > 0.34) & (y > 235), 'navy': (h > 205) & (h < 250) & (s > 0.25) & (v <= 0.34) & (y > 235)}
OUTFITS = {
    'nim': [('Midnight Heist', {'coat': dict(hue=226, sat=0.72, val=0.62), 'vest': dict(hue=276, sat=0.75, val=1.25)}), ('Winter Thief', {'coat': dict(hue=205, base=0.13, val=1.12, lift=0.10), 'vest': dict(hue=192, sat=0.9, val=1.2)}), ('Emerald Market', {'coat': dict(hue=156, sat=0.86, val=0.72), 'vest': dict(hue=43, sat=0.80, val=2.15)})],
    'soot': [('Snow Fox', {'fur': dict(hue=212, sat=0.24, val=1.25, lift=0.35)}), ('Coal', {'fur': dict(hue=248, sat=0.45, val=0.52)}), ('Moss Spirit', {'fur': dict(hue=162, sat=0.95, val=0.92)})],
    'tess': [('Red Alert', {'jacket': dict(hue=352, base=0.88, val=1.55), 'spark': dict(hue=22, sat=1.15), 'cloth': dict(hue=350, base=0.62, val=1.7)}), ('Blue Bolt', {'jacket': dict(hue=214, base=0.10, val=2.5), 'spark': dict(hue=196, sat=0.95), 'cloth': dict(hue=222, base=0.74, val=2.1)}), ('Violet Storm', {'jacket': dict(hue=286, base=0.66, val=1.75), 'spark': dict(hue=300, sat=0.80), 'cloth': dict(hue=266, base=0.66, val=1.9)})],
    'neve': [('Black Swan', {'jacket': dict(hue=230, sat=0.35, val=0.42), 'navy': dict(hue=348, sat=1.1, val=1.45)}), ('Aurora', {'jacket': dict(hue=162, sat=1.0, val=0.95), 'navy': dict(hue=268, sat=1.0, val=1.4)}), ('Rose Frost', {'jacket': dict(hue=338, sat=0.85, val=1.05), 'navy': dict(hue=325, sat=0.85, val=1.2)})],
}
def wear(who, a, n): # n: which outfit
    P = parts(who, a)
    for k, d in OUTFITS[who][n][1].items(): a = dye(a, P[k], **d)
    return a
def whole(who):
    P = {'nim': ('whole', None), 'soot': ('soot', None), 'tess': ('tess', (92, 226)), 'neve': ('neve', (140, 196))}[who]; b = Image.open(R + P[0] + '.webp').convert('RGBA')
    if P[1]: b.alpha_composite(Image.open(R + P[0] + 'a.webp').convert('RGBA'), P[1])
    return np.array(b).astype(np.float32)
if __name__ == '__main__' and sys.argv[1] == 'sheet':
    W, H = 330, 500; t = Image.new('RGB', (4 * (W + 8) + 8, 4 * (H + 44) + 8), (20, 17, 28)); d = ImageDraw.Draw(t); BG = {'nim': (96, 66, 30), 'soot': (60, 48, 104), 'tess': (92, 76, 26), 'neve': (40, 74, 112)}
    from PIL import ImageFont
    for r, who in enumerate(OUTFITS):
        a = whole(who); al = a[..., 3] > 20; ys, xs = np.where(al); box = (max(0, xs.min() - 14), max(0, ys.min() - 14), min(a.shape[1], xs.max() + 14), min(a.shape[0], ys.max() + 14))
        for c in range(4):
            b = Image.fromarray((a if c == 0 else wear(who, a, c - 1)).clip(0, 255).astype(np.uint8), 'RGBA').crop(box); k = min((W - 16) / b.width, (H - 16) / b.height); b = b.resize((int(b.width * k), int(b.height * k)), Image.LANCZOS); x, y = 8 + c * (W + 8), 8 + r * (H + 44); d.rectangle((x, y, x + W, y + H), fill=BG[who]); t.paste(b, (x + (W - b.width) // 2, y + H - 8 - b.height), b)
            name = 'Now' if c == 0 else 'ABC'[c - 1] + '  ' + OUTFITS[who][c - 1][0]; d.text((x + W // 2, y + H + 20), name, fill=(255, 236, 200), anchor='mm', font=ImageFont.truetype(sys.argv[3], 22) if len(sys.argv) > 3 else None)
    t.save(sys.argv[2])
