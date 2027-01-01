"""The last stages of chapter 4: python lampfolk.py <folder with mirror.png winder.png lamproom.png>   ->   art3d/nim3/mirror*.webp, winder*.webp, biglamp*.webp, art3d/who/..., and their measurements for js/living.js
The Mirror and the Winder are drawings ordered for the game (1 January 2027); the great lamp is cut out of the painting of its room. All places are in pixels of the drawings (1760 wide). The arms are pieces of their own and turn at a joint.
"""
import sys, os, numpy as np, cv2
from PIL import Image
SRC = sys.argv[1].rstrip('/') + '/'; ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../'); D = ROOT + 'art3d/nim3/'
WHO = {
 'mirror': dict(k=0.34, foot=(800, 2215), cx=870, head=(870, 640), torso=(800, 2000), eyes=[(827, 636), (896, 627)], glass=(880, 1000), cloth=[], arms={
   'wa': ((440, 1095), 0, [(0, 1150), (0, 1590), (330, 1590), (340, 1400), (340, 1290), (478, 1200), (478, 1070), (440, 1030), (380, 1050), (250, 1180), (60, 1290)], 52),
   'wb': ((1420, 792), 0, [(1372, 705), (1520, 650), (1590, 830), (1745, 1100), (1745, 1200), (1700, 1510), (1480, 1570), (1350, 1430), (1350, 1280), (1480, 1200), (1560, 1130), (1400, 880), (1350, 840)], 70)}),
 'winder': dict(k=0.36, foot=(900, 2170), cx=850, head=(560, 780), torso=(900, 1500), eyes=[(560, 815)], cloth=[([(1010, 200), (1400, 200), (1400, 530), (1010, 530)], (1030, 500), 40, 380, 0.5), ([(1120, 930), (1300, 930), (1300, 1300), (1120, 1300)], (1205, 880), 60, 420, 0.35)], arms={
   'wa': ((415, 950), 1, [(325, 885), (470, 1000), (528, 1060), (545, 1150), (505, 1265), (305, 1640), (250, 1760), (305, 1830), (295, 1995), (180, 2015), (35, 1965), (35, 1840), (130, 1780), (60, 1690), (65, 1600), (100, 1490), (250, 1150), (295, 1030)], 70),
   'wb': ((1195, 795), 0, [(1150, 690), (1240, 665), (1330, 700), (1500, 860), (1555, 840), (1535, 700), (1640, 675), (1760, 750), (1750, 850), (1640, 865), (1640, 905), (1725, 970), (1725, 1140), (1675, 1260), (1590, 1700), (1545, 1870), (1645, 2060), (1645, 2200), (1300, 2200), (1285, 1700), (1285, 1560), (1345, 1100), (1330, 1040), (1232, 945), (1160, 895)], 105)}),
}
def lone(a, small): n, l, st, _ = cv2.connectedComponentsWithStats((a > 24).astype(np.uint8)); return a * np.isin(l, [i for i in range(1, n) if st[i, 4] > small])
def small(im, k): a = im.astype(np.float32).copy(); a[..., :3] *= a[..., 3:] / 255; a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); a[..., :3] = np.where(a[..., 3:] > 1, a[..., :3] / np.maximum(a[..., 3:] / 255, 1e-3), 0); return a.clip(0, 255).round().astype(np.uint8)
def save(a, p, q=90): Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA)).save(p + '.webp', quality=q, method=6)
def soft(P, shape, b): return cv2.GaussianBlur(cv2.fillPoly(np.zeros(shape, np.uint8), [np.int32(P)], 255).astype(np.float32) / 255, (0, 0), b)
def maps(n, cloth, skull): z = np.zeros_like(cloth); [Image.fromarray((np.dstack(v) * 255).clip(0, 255).astype(np.uint8)).save(D + n + q + '.webp', lossless=True) for q, v in (('-map', (z, cloth, z)), ('-bone', (skull, z, z)))]
def make(n):
    d = WHO[n]; im = cv2.imread(SRC + n + '.png', -1); im[..., 3] = lone(im[..., 3], 2500); k = d['k']; h, w = im.shape[:2]; ys, xs = np.where(im[..., 3] > 30); x0, y0, x1, y1 = max(0, xs.min() - 20), max(0, ys.min() - 20), min(w, xs.max() + 21), min(h, ys.max() + 21); at = lambda p: [round(float((p[0] - x0) * k), 1), round(float((p[1] - y0) * k), 1)]; body = im.copy(); parts = []; Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    for a, (pin, behind, P, knob) in d['arms'].items():
        m = soft(P, (h, w), 1.2); r = cv2.GaussianBlur((np.hypot(X - pin[0], Y - pin[1]) < knob).astype(np.float32), (0, 0), 1.5); arm = im.copy(); arm[..., 3] = (arm[..., 3] * m).astype(np.uint8); body[..., 3] = (body[..., 3] * (1 - m * (1 - r))).astype(np.uint8); arm[..., 3] = lone(arm[..., 3], 9000); body[..., 3] = lone(body[..., 3], 9000); ys, xs = np.where(arm[..., 3] > 4); a0, b0, a1, b1 = xs.min() - 6, ys.min() - 6, xs.max() + 7, ys.max() + 7; a0, b0 = max(0, a0), max(0, b0); save(small(arm[b0:b1, a0:a1], k), D + n + a); parts.append("{ t: '%s%s', box: [%s, %s, %s, %s], pin: %s, like: '%s', own: '%s' }%s" % (n, a, *at((a0, b0)), round(float((min(a1, w) - a0) * k), 1), round(float((min(b1, h) - b0) * k), 1), at(pin), n, a, '|' if behind else ''))
    save(small(body[y0:y1, x0:x1], k), D + n); save(small(im[y0:y1, x0:x1], k), ROOT + 'art3d/who/' + n, 88); W, H = round((x1 - x0) * k), round((y1 - y0) * k); cloth = np.zeros((h, w), np.float32)
    for P, c, r0, r1, m in d['cloth']: cloth = np.maximum(cloth, soft(P, (h, w), 6) * np.clip((np.hypot(X - c[0], Y - c[1]) - r0) / (r1 - r0), 0, 1) ** 1.2 * m)
    maps(n, cv2.resize(cloth[y0:y1, x0:x1], (W // 4, H // 4), interpolation=cv2.INTER_AREA), np.zeros((H // 4, W // 4), np.float32)); mid = "{ t: '%s', maps: 1 }" % n; L = [p[:-1] for p in parts if p.endswith('|')] + [mid] + [p for p in parts if not p.endswith('|')]
    print("  PUP.%s = { w: %d, h: %d, foot: %s, head: %s, torso: %s, limb: [0, 0], ty: [%d, %d], hy: [9000, 8900], cx: %s, unit: 0.6, eyes: [], wa: %s, wb: %s, lens: %s,%s parts: [%s] };" % (n, W, H, at(d['foot']), at(d['head']), at(d['torso']), H * 0.8, H * 0.5, at((d['cx'], 0))[0], at(d['arms']['wa'][0]), at(d['arms']['wb'][0]), [at(e) for e in d['eyes']], ' glass: %s,' % at(d['glass']) if 'glass' in d else '', ', '.join(L)))
def lamp(): # out of the painting of its room: the cage, the light in it, and a bit of chain
    im = cv2.imread(SRC + 'lamproom.png'); x0, y0, x1, y1 = 730, 150, 1040, 800; a = im[y0:y1, x0:x1]; P = [(160, 0), (168, 110), (190, 150), (262, 185), (282, 230), (270, 262), (254, 420), (246, 490), (226, 525), (180, 560), (160, 628), (150, 628), (132, 560), (88, 525), (66, 490), (54, 420), (40, 262), (28, 230), (48, 185), (122, 150), (143, 110), (148, 0)]
    m = soft(P, a.shape[:2], 1.3); o = np.dstack([a, (m * 255).astype(np.uint8)]); save(o, D + 'biglamp', 92); save(o, ROOT + 'art3d/who/biglamp', 90); h, w = a.shape[:2]; maps('biglamp', np.zeros((h // 4, w // 4), np.float32), np.zeros((h // 4, w // 4), np.float32)); return o
def empty(): # the same room with the lamp gone from it: in the fight it hangs beside the team. Every row of the hole goes on from what is left and right of it, and then the town behind gets its roofs back
    im = cv2.imread(SRC + 'lamproom.png').astype(np.float32); h, w = im.shape[:2]; m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32([(845, 0), (915, 0), (925, 235), (975, 290), (1050, 345), (1052, 450), (1020, 640), (975, 720), (915, 812), (850, 812), (785, 720), (742, 640), (706, 450), (708, 345), (785, 290), (838, 235)])], 255); o = im.copy(); L = np.zeros((h, 3), np.float32); R = L.copy(); B = np.zeros(h, int); E = B.copy()
    for y in range(h):
        xs = np.where(m[y])[0]
        if len(xs): a, b = xs[0], xs[-1]; L[y] = np.median(im[y, a - 46:a - 2], 0); R[y] = np.median(im[y, b + 3:b + 47], 0); B[y], E[y] = a, b
    for y in range(h):
        if E[y] > B[y]:
            k = 2 if y < 190 or y > 680 else 14; sel = [v for v in range(max(0, y - k), min(h, y + k + 1)) if E[v] > B[v]]; l, r = np.median(L[sel], 0), np.median(R[sel], 0); t = np.linspace(0, 1, E[y] - B[y] + 1)[:, None]; o[y, B[y]:E[y] + 1] = l * (1 - t) + r * t
    ground = int(h * 0.298); town = np.zeros((h, w), np.float32); rng = np.random.default_rng(9); x = 690
    while x < 1070: # roofs and spires, no more than shapes
        u = int(rng.integers(26, 52)); top = ground - int(rng.integers(46, 110)); cv2.fillPoly(town, [np.int32([(x, ground + 20), (x, top + u), (x + u // 2, top - (60 if rng.random() < 0.3 else 0)), (x + u, top + u), (x + u, ground + 20)])], 1.0); x += u - 2
    n = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 30); o += (n / n.std() * 4)[..., None] * (m[..., None] > 0); fade = np.clip((ground + 6 - np.mgrid[0:h, 0:w][0]) / 90, 0, 1)[..., None]; town = cv2.GaussianBlur(town, (0, 0), 1.0)[..., None] * (m[..., None] > 0); o = o * (1 - town * 0.62 * (0.35 + 0.65 * fade)) + np.float32((58, 36, 22)) * town * 0.62 * (0.35 + 0.65 * fade)
    for _ in range(9): cx, cy = int(rng.integers(760, 1000)), int(rng.integers(230, 480)); cv2.circle(o, (cx, cy), 2, (235, 220, 205), -1)
    g = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 7)[..., None]; cv2.imwrite(SRC + 'lamproom_empty.png', (im * (1 - g) + o * g).clip(0, 255).astype(np.uint8))
if __name__ == '__main__':
    for n in WHO: make(n)
    lamp(); empty()
