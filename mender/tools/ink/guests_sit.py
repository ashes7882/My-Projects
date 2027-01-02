"""Lark, Rowan and Marisol on their stools, for the tavern (js/guests.js, SIT): python guests_sit.py   ->   art3d/nim3/sit<who>.webp, -map, -bone. Then guests_book.py.
The drawings (src/sit-<who>.webp, 2 January 2027) came already cut out. Every place below is in their pixels (1760 x 2352); the game counts in 1000 / 2352 of that.
map: what hangs (hair), what sways (cloth), how round the face is. bone: what turns with the head, what rides on the busy hand, and a foot that bobs."""
import os, numpy as np, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter as G, label
R = os.path.dirname(os.path.abspath(__file__)) + '/'; D = R + '../../art3d/nim3/'; W, H = 1760, 2352; w2, h2 = 748, 1000; y, x = np.mgrid[:H, :W].astype(np.float32)
sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); Z = np.zeros((H, W), np.float32)
def poly(P, blur=14): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(np.array(P, float) * 16).astype(np.int32)], 1, cv2.LINE_8, 4); return G(m.astype(np.float32), blur)
r = lambda p0, p1: np.clip(((x - p0[0]) * (p1[0] - p0[0]) + (y - p0[1]) * (p1[1] - p0[1])) / ((p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2), 0, 1) # from nothing at the first place to all of it at the second
J = {
  'lark': lambda: dict(face=(1120, 370, 130, 165), skull=poly([(955, 230), (1060, 130), (1130, 10), (1430, 20), (1500, 320), (1440, 520), (1300, 500), (1210, 520), (1090, 530), (1030, 500), (1012, 420), (958, 360)]) * sm(560, 440, y) * (1 - 0.75 * r((1340, 250), (1420, 560))),
    hair=poly([(1300, 90), (1420, 120), (1540, 470), (1660, 700), (1670, 860), (1560, 1010), (1630, 1190), (1400, 1130), (1400, 1000), (1426, 860), (1424, 600), (1330, 560)], 22) * r((1330, 220), (1540, 980)) * 0.75 + poly([(640, 850), (800, 870), (935, 920), (900, 1030), (700, 1060), (640, 960)], 16) * r((930, 980), (680, 900)) * 0.55 + poly([(1205, 480), (1255, 480), (1250, 660), (1170, 650)], 9) * sm(480, 640, y) * 0.25,
    cloth=poly([(1410, 1160), (1500, 1250), (1700, 1580), (1630, 1860), (1500, 2090), (1490, 1750), (1420, 1420)], 22) * sm(1160, 1900, y) * 0.55 + poly([(790, 1420), (870, 1420), (800, 1830), (760, 2000), (700, 1800)], 16) * sm(1420, 1950, y) * 0.5 + poly([(1270, 1480), (1325, 1480), (1325, 1640), (1270, 1640)], 8) * sm(1470, 1620, y) * 0.3 + poly([(1040, 430), (1098, 430), (1098, 535), (1040, 535)], 6) * sm(430, 520, y) * 0.3,
    limb=poly([(700, 470), (790, 300), (900, 285), (972, 320), (985, 410), (1030, 480), (1015, 540), (900, 540), (860, 620), (760, 660), (670, 640)], 14) * r((725, 650), (815, 470)),
    jaw=poly([(0, 1180), (420, 1220), (570, 1260), (545, 1440), (480, 1560), (360, 1720), (350, 1960), (0, 1960)], 20) * r((520, 1250), (230, 1750))),
  'rowan': lambda: dict(face=(640, 380, 120, 170), skull=poly([(440, 120), (840, 120), (838, 330), (796, 400), (775, 470), (740, 545), (690, 540), (590, 480), (530, 490), (440, 470)], 15),
    hair=poly([(440, 150), (600, 120), (590, 360), (590, 480), (440, 480)], 16) * r((620, 220), (470, 430)) * 0.3,
    cloth=poly([(1310, 1080), (1400, 1380), (1470, 1620), (1350, 1940), (1320, 1700), (1290, 1400)], 18) * sm(1100, 1850, y) * 0.5 + poly([(1260, 1040), (1400, 1040), (1520, 1260), (1440, 1410), (1260, 1400), (1225, 1180)], 14) * sm(1060, 1380, y) * 0.26,
    limb=poly([(380, 500), (650, 500), (705, 620), (700, 720), (790, 820), (900, 870), (880, 1000), (720, 915), (640, 935), (560, 850), (420, 790)], 18) * r((900, 950), (660, 800)),
    jaw=poly([(560, 1070), (700, 1070), (755, 1260), (700, 1370), (590, 1330), (575, 1180)], 12) * sm(1070, 1260, y)),
  'marisol': lambda: dict(face=(975, 320, 130, 165), skull=poly([(790, 180), (880, 40), (1080, 40), (1190, 180), (1200, 330), (1130, 440), (1050, 450), (1000, 475), (900, 400), (800, 400)], 20) * sm(510, 420, y),
    hair=poly([(790, 200), (860, 260), (860, 440), (760, 640), (680, 620), (680, 480), (750, 300)], 18) * r((850, 260), (710, 600)) * 0.5 + poly([(1150, 110), (1360, 280), (1440, 440), (1560, 640), (1530, 900), (1390, 1050), (1200, 1030), (1300, 900), (1350, 760), (1290, 600), (1240, 470), (1160, 400)], 24) * r((1150, 260), (1480, 860)) * 0.7 + poly([(1070, 470), (1140, 470), (1140, 610), (1075, 600)], 8) * sm(470, 600, y) * 0.2,
    cloth=poly([(390, 950), (180, 1320), (240, 1560), (280, 1690), (405, 1770), (395, 1300)], 20) * sm(1000, 1620, y) * 0.45 + poly([(590, 1640), (800, 1700), (815, 1830), (740, 1900), (610, 1870)], 16) * sm(1600, 1880, y) * 0.35,
    limb=poly([(380, 260), (570, 260), (590, 480), (700, 640), (760, 770), (690, 810), (600, 930), (490, 880), (490, 700), (380, 500)], 16) * r((690, 745), (565, 590)),
    jaw=poly([(520, 1180), (800, 1230), (860, 1480), (1000, 1600), (960, 1760), (900, 1990), (780, 1960), (740, 1650), (600, 1480)], 20) * r((660, 1290), (870, 1850))),
}
for n in J:
    A = np.asarray(Image.open(R + 'src/sit-%s.webp' % n).convert('RGBA'), np.float32) / 255; F, a = A[..., :3].copy(), A[..., 3].copy()
    a = np.where(a < 0.22, a * sm(0.10, 0.22, a), a); l, k = label(a > 0.06); sz = np.bincount(l.ravel()); sz[0] = 0; a = a * np.isin(l, np.flatnonzero(sz > 300)) # the glow on the paper is drawn live
    P = np.dstack([F * a[..., None], a]); P = cv2.resize(cv2.GaussianBlur(P, (0, 0), 0.7), (w2, h2), interpolation=cv2.INTER_AREA); P[..., :3] /= np.maximum(P[..., 3:], 1e-3); soft = cv2.GaussianBlur(P, (0, 0), 1.0); P[..., :3] += (P[..., :3] - soft[..., :3]) * 0.25
    Image.fromarray((P.clip(0, 1) * 255).round().astype(np.uint8)).save(D + 'sit%s.webp' % n, quality=88, method=6); Q = J[n](); q = lambda c: np.clip(Q.get(c, Z), 0, 1); fx, fy, rx, ry = Q['face']; ball = np.sqrt(np.clip(1 - ((x - fx) / rx) ** 2 - ((y - fy) / ry) ** 2, 0, 1)); f8 = lambda m: Image.fromarray((G(np.clip(m, 0, 1), 3) * 255).astype(np.uint8)).resize((w2 // 2, h2 // 2), Image.BILINEAR)
    Image.merge('RGB', [f8(q('hair')), f8(q('cloth')), f8(ball)]).save(D + 'sit%s-map.webp' % n, lossless=True); Image.merge('RGB', [f8(q('skull')), f8(q('limb')), f8(q('jaw'))]).save(D + 'sit%s-bone.webp' % n, lossless=True); print(n, os.path.getsize(D + 'sit%s.webp' % n) // 1024, 'KB')
