"""Tess, Neve, Bram and Iva from behind, from the drawings the author ordered (31 December): python backs_drawn.py <folder with back_tess.png ...> [names]   ->   $WORK/nim/anime/rig/back-*.png with -map and -bone, for pack.py back
Cleans the drawing (specks, a violet double edge, belt buckles that do not belong on a back), and says which part of it moves: hair, cloth, head, the arm that acts. All places are in pixels of the drawing (1760 x 2352).
"""
import sys, os, numpy as np, cv2
SRC = sys.argv[1].rstrip('/') + '/'; W = os.environ.get('WORK', '').rstrip('/') + '/'; OUT = W + 'nim/anime/rig/'; TALL = 1000 # how high the figure is in the game's picture
def lone(a): # the figure, and nothing that floats somewhere else
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 24).astype(np.uint8)); keep = [i for i in range(1, n) if st[i, 4] > 1500]; return a * np.isin(lab, keep)
def belt(im, x0, x1, y0, y1, slope): # where a buckle was, the belt simply goes on
    for y in range(y0, y1):
        w = x1 - x0; l, r = [im[int(round(y + slope * d)), x].astype(np.float32) for d, x in ((0, x0), (w, x1))]
        for i in range(w + 1): t = i / w; yy = int(round(y + slope * i)); im[yy, x0 + i, :3] = (l * (1 - t) + r * t)[:3]
def violet(im): # a flat violet second edge on the right: from the outside in, as long as it is that colour
    h = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2HSV).astype(int); like = (abs(h[..., 0] - 129) < 13) & (h[..., 1] > 70) & (h[..., 1] < 150) & (h[..., 2] > 150); out = im[..., 3] < 40; k = np.ones((3, 3), np.uint8); edge = (im[..., 3] < 250) & (h[..., 0] > 112) & (h[..., 0] < 150)
    for _ in range(60):
        more = cv2.dilate(out.astype(np.uint8), k).astype(bool) & (like | edge) & ~out
        if not more.any(): break
        out |= more
    a = np.where(out, 0, im[..., 3]).astype(np.uint8); s = cv2.GaussianBlur(a, (3, 3), 0); im[..., 3] = np.where(out, 0, np.minimum(a, np.maximum(s, 0)))
def clean(n):
    im = cv2.imread(SRC + 'back_%s.png' % n, -1); im[..., 3] = lone(im[..., 3])
    if n == 'iva': # the ribbon ends where the violet ran through it; and the ink line that went with the violet is drawn again
        violet(im); im[960:1090, 1205:, 3] = 0; im[..., 3] = lone(im[..., 3]); m = (cv2.GaussianBlur(im[..., 3], (0, 0), 2.2) > 128).astype(np.uint8) * 255; m = cv2.bitwise_and(m, cv2.dilate(im[..., 3], np.ones((3, 3), np.uint8))); m[1270:] = cv2.morphologyEx(m[1270:], cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))); m = lone(m).astype(np.uint8); ring = cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))), (0, 0), 1.3).astype(np.float32) / 255; a = np.minimum(im[..., 3], cv2.GaussianBlur(m, (0, 0), 1.0)).astype(np.float32) / 255; c = im[..., :3] * a[..., None] + np.float32((34, 16, 20)) * (np.maximum(ring, a) - a)[..., None]; al = np.maximum(ring, a); im = np.dstack([np.where(al[..., None] > 0.004, c / np.maximum(al[..., None], 0.004), 0), al * 255]).clip(0, 255).astype(np.uint8)
    if n == 'tess': belt(im, 790, 870, 962, 1066, 0.105)
    if n == 'neve': belt(im, 893, 984, 816, 892, 0.03)
    return im
# What moves. skull: turns with the head round head. limb: the arm that acts, round its shoulder. hair, cloth: (outline, where it hangs from, where it ends, how much)
WHO = {
 'tess': dict(head=(890, 430), limb=(700, 600), cx=890, foot=(890, 2190), skull=[(670, 130), (1110, 130), (1110, 400), (1070, 440), (1000, 430), (960, 470), (830, 470), (790, 440), (720, 450), (670, 420)], tuft=(890, 330, 110, 260, 0.35),
  arm=[(280, 620), (460, 620), (560, 730), (590, 680), (650, 550), (720, 540), (765, 640), (745, 770), (660, 890), (540, 925), (470, 895), (390, 850), (290, 770)],
  hair=[], cloth=[([(530, 1040), (650, 1040), (645, 1190), (590, 1280), (510, 1270)], 1050, 1270, 0.7), ([(1045, 1100), (1150, 1100), (1180, 1300), (1100, 1330), (1040, 1270)], 1110, 1310, 0.7), ([(700, 640), (1060, 640), (1050, 930), (700, 930)], 700, 930, 0.22)]),
 'neve': dict(head=(870, 350), limb=(985, 500), cx=860, foot=(890, 2265), skull=[(660, 10), (1020, 10), (1020, 330), (930, 350), (880, 335), (820, 350), (690, 330)], tuft=(860, 180, 130, 230, 0.25),
  arm=[(935, 410), (1030, 430), (1070, 560), (1095, 680), (1200, 600), (1290, 530), (1450, 530), (1450, 710), (1260, 730), (1210, 850), (1080, 840), (960, 840), (905, 770), (925, 560)],
  hair=[([(700, 280), (850, 290), (865, 560), (835, 690), (730, 690), (690, 540)], 310, 680, 0.85)], cloth=[([(1000, 930), (1090, 930), (1105, 1140), (985, 1140)], 940, 1130, 0.7)]),
 'bram': dict(head=(800, 390), limb=(1040, 560), cx=790, foot=(800, 2225), skull=[(630, 110), (970, 110), (970, 330), (900, 400), (680, 400), (640, 340)], tuft=(790, 260, 110, 220, 0.3), hold=0.5,
  arm=[(970, 480), (1100, 490), (1220, 720), (1340, 860), (1490, 1040), (1490, 1160), (1415, 1160), (1405, 1980), (1490, 2010), (1480, 2215), (1150, 2215), (1140, 1990), (1215, 1950), (1290, 1130), (1120, 970), (1000, 810), (975, 640)], still=[(970, 1780), (1165, 1780), (1160, 2050), (1262, 2125), (1262, 2260), (970, 2260)],
  hair=[], cloth=[([(600, 500), (722, 510), (722, 755), (605, 745)], 520, 740, 0.8), ([(370, 1100), (1190, 1100), (1190, 1670), (370, 1670)], 1130, 1640, 0.9)]),
 'iva': dict(head=(880, 380), limb=(1000, 480), cx=870, foot=(910, 2285), skull=[(690, 10), (1010, 10), (1010, 330), (950, 400), (880, 395), (800, 405), (740, 390), (690, 300)], tuft=(870, 200, 160, 260, 0.2),
  arm=[(930, 320), (1110, 320), (1110, 560), (1110, 680), (1250, 600), (1290, 520), (1450, 520), (1450, 690), (1255, 750), (1130, 850), (1025, 810), (955, 600), (912, 500)],
  hair=[([(755, 40), (905, 40), (935, 300), (935, 560), (905, 760), (830, 810), (755, 640), (745, 300)], 140, 800, 0.85), ([(695, 180), (775, 180), (770, 410), (695, 410)], 190, 400, 0.4), ([(870, 180), (960, 180), (965, 390), (870, 390)], 190, 380, 0.4)],
  cloth=[([(470, 900), (1240, 900), (1240, 1280), (520, 1280), (520, 1000)], 890, 1250, 0.8), ([(290, 850), (470, 850), (470, 985), (290, 985)], 300, 850, 0.35), ([(440, 690), (560, 690), (540, 790), (440, 790)], 300, 690, 0.35), ([(1130, 970), (1210, 970), (1210, 1070), (1130, 1070)], 300, 970, 0.6)]),
}
def make(n):
    im = clean(n); d = WHO[n]; h, w = im.shape[:2]; poly = lambda P: cv2.GaussianBlur(cv2.fillPoly(np.zeros((h, w), np.uint8), [np.int32(P)], 255).astype(np.float32) / 255, (0, 0), 9); Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    skull = poly(d['skull']); u, v, r0, r1, m = d['tuft']; hair = skull * np.clip((np.hypot(X - u, Y - v) - r0) / (r1 - r0), 0, 1) * m; cloth = np.zeros((h, w), np.float32)
    for P, y0, y1, m in d['hair']: hair = np.maximum(hair, poly(P) * np.clip((Y - y0) / (y1 - y0), 0, 1) ** 1.2 * m)
    for P, y0, y1, m in d['cloth']: cloth = np.maximum(cloth, poly(P) * np.clip((Y - y0) / (y1 - y0), 0, 1) ** 1.3 * m)
    limb = poly(d['arm']) * np.clip(np.hypot(X - d['limb'][0], Y - d['limb'][1]) / 90, 0, 1) * d.get('hold', 1)
    if 'still' in d: limb *= 1 - poly(d['still'])
    ys, xs = np.where(im[..., 3] > 40); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; k = TALL / (y1 - y0); pad = int(round(15 / k)); x0, y0, x1, y1 = max(0, x0 - pad), max(0, y0 - pad), min(w, x1 + pad), min(h, y1 + pad); W2, H2 = round((x1 - x0) * k), round((y1 - y0) * k)
    a = im[y0:y1, x0:x1].astype(np.float32); a[..., :3] *= a[..., 3:] / 255; a = cv2.resize(a, (W2, H2), interpolation=cv2.INTER_AREA); a[..., :3] = np.where(a[..., 3:] > 1, a[..., :3] / np.maximum(a[..., 3:] / 255, 1e-3), 0); cv2.imwrite(OUT + 'back-%s.png' % n, a.clip(0, 255).round().astype(np.uint8))
    sm = lambda t: cv2.resize(t[y0:y1, x0:x1], (W2 // 4, H2 // 4), interpolation=cv2.INTER_AREA); z = np.zeros((H2 // 4, W2 // 4), np.float32); [cv2.imwrite(OUT + 'back-' + n + q + '.png', (np.dstack(v) * 255).clip(0, 255).astype(np.uint8)[..., ::-1]) for q, v in (('-map', (sm(hair), sm(cloth), z)), ('-bone', (sm(skull), sm(limb), z)))]
    at = lambda p: [round((p[0] - x0) * k), round((p[1] - y0) * k)]; cx = at((d['cx'], 0))[0]; print("    back%s: { w: %d, h: %d, foot: %s, head: %s, torso: [%d, %d], limb: %s, ty: [430, 300], hy: [925, 450], cx: %d, unit: 0.66, eyes: [[-900, -900, 1, 1, 0], [-900, -900, 1, 1, 0]], lid: [0, 0, 0], parts: [{ t: 'back%s', maps: 1 }] }," % (n, W2, H2, at(d['foot']), at(d['head']), cx, round(at((0, 1000))[1]), at(d['limb']), cx, n))
if __name__ == '__main__' and '--look' not in sys.argv: [make(n) for n in (sys.argv[2:] or WHO)]
if __name__ == '__main__' and '--look' in sys.argv:
    T = np.full((1000, 3000, 3), (170, 160, 150), np.uint8)
    for i, n in enumerate(('tess', 'neve', 'bram', 'iva')):
        im = clean(n); a = cv2.resize(im, (750, 1002), interpolation=cv2.INTER_AREA)[:1000]; al = a[..., 3:] / 255.0; c = (a[..., :3] * al + T[:, i * 750:i * 750 + 750] * (1 - al)).astype(np.uint8)
        for v in range(100, 1760, 100): cv2.line(c, (int(v / 1760 * 750), 0), (int(v / 1760 * 750), 1000), (255, 255, 0) if v % 500 == 0 else (190, 190, 90), 1); cv2.putText(c, str(v), (int(v / 1760 * 750) + 1, 9), 0, 0.3, (0, 0, 255))
        for v in range(100, 2352, 100): cv2.line(c, (0, int(v / 1760 * 750)), (750, int(v / 1760 * 750)), (255, 255, 0) if v % 500 == 0 else (190, 190, 90), 1); cv2.putText(c, str(v), (1, int(v / 1760 * 750) - 1), 0, 0.3, (0, 0, 255))
        T[:, i * 750:i * 750 + 750] = c
    cv2.imwrite(W + 'hunt/look1.png', T[:, :1500]); cv2.imwrite(W + 'hunt/look2.png', T[:, 1500:])
