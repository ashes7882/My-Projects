"""Skins: a hero in a whole new drawing (the author's, 31 December): python skins.py <folder with iva4.png neve4.png tess4.png tess-a.png> [names] [--look]   ->   art3d/skins/*.webp, js/kept/skins.js, and the measurements for SKIN in js/living.js
The pictures come four times enlarged (enlarge.py). Each is cut off its ground, and laid out the way the hero's own drawing is: standing, from the hips up (b, twice as sharp), the face (f, four times), with the forearm (a) as a piece of its own.
All places below are in pixels of the picture as the author gave it. at: (size, x, y) of a layout: place in the layout = size * place + (x, y).
"""
import sys, os, json, base64, numpy as np, cv2
SRC = sys.argv[1].rstrip('/') + '/'; ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../'); OUT = ROOT + 'art3d/skins/'; WORK = os.environ.get('WORK', '').rstrip('/') + '/'
P4 = lambda P, off: (np.float32(P) - off) * 4
WHO = {
 'iva': dict(off=(130, 0), bg=(54, 52, 52), at={'': (0.745, -62, 8), 'b': (0.85, -100, 79), 'f': (0.85, -143, 89)}, h=1500, cuts={'b': (165, 1620, 1500), 'f': (400, 1680, 1440)}, wide=(20, 1090),
  gone=[[(100, 0), (560, 0), (560, 230), (420, 270), (372, 312), (338, 312), (312, 296), (293, 290), (276, 280), (262, 270), (225, 262), (180, 262), (130, 272)]],
  arm=[(130, 240), (360, 262), (372, 370), (470, 440), (524, 506), (540, 545), (530, 600), (516, 625), (420, 575), (320, 440), (140, 420)], elbow=(520, 556), palm=(318, 205), virtual=0,
  head=(775, 262), torso=(860, 600), foot=(690, 1925), cx=850, eyes=[(797, 157, 16, 10, 0.42), (853, 183, 15, 10, 0.42)], lid=(214, 190, 196), waist=(900, 560), hips=(1900, 700),
  skull=[(700, 0), (912, 0), (915, 215), (855, 262), (790, 262), (745, 240), (712, 215), (690, 140)], tuft=(800, 150, 110, 210, 0.15),
  hair=[('d', [(850, 200), (930, 290), (1010, 370), (1200, 440), (1420, 700), (1420, 900), (1200, 1080), (1130, 1060), (1150, 900), (1110, 800), (980, 520), (880, 360)], (880, 280), 90, 760, 0.85), ('y', [(690, 10), (770, 10), (735, 80), (690, 260), (640, 420), (700, 600), (560, 480), (560, 300), (640, 100)], 80, 480, 0.4), ('d', [(890, 215), (1360, 230), (1360, 545), (1290, 545), (1180, 370), (930, 300)], (900, 240), 60, 480, 0.9)],
  cloth=[('y', [(470, 640), (1045, 640), (1045, 1135), (470, 1000)], 640, 1050, 0.65), ('y', [(1040, 770), (1180, 790), (1300, 1370), (1200, 1300), (1080, 1010)], 790, 1360, 0.9)]),
 'neve': dict(off=(610, 40), bg=(203, 203, 203), at={'': (1.2, -542, -54), 'b': (0.96, -339, -51), 'f': (0.96, -339, -51)}, h=1536, cuts={'b': (60, 1680, 1600), 'f': (340, 1600, 1320)}, gone=[], arm=None, elbow=(600, 430), palm=(598, 380), virtual=1,
  head=(880, 246), torso=(875, 540), foot=(884, 1283), cx=875, eyes=[(856, 173, 17, 10, 0.05), (905, 171, 17, 10, -0.10)], lid=(238, 204, 190), waist=(600, 340), hips=(1240, 560),
  skull=[(775, 45), (1000, 45), (1000, 270), (940, 262), (915, 245), (850, 245), (800, 200), (775, 170)], tuft=(880, 170, 85, 150, 0.3),
  hair=[('y', [(860, 190), (850, 250), (790, 290), (762, 350), (738, 420), (722, 480), (715, 585), (630, 585), (635, 470), (680, 430), (700, 320), (750, 240), (800, 195)], 230, 575, 0.85)],
  cloth=[('y', [(745, 560), (1010, 560), (1130, 1060), (1040, 1170), (740, 1170), (645, 1070)], 600, 1140, 0.75), ('y', [(695, 350), (800, 350), (800, 545), (695, 545)], 360, 545, 0.35), ('y', [(965, 350), (1090, 350), (1090, 560), (970, 560)], 360, 560, 0.35)], still=[[(778, 640), (832, 650), (846, 1000), (852, 1300), (780, 1300), (768, 800)], [(925, 610), (985, 660), (988, 900), (975, 1300), (905, 1300), (915, 800)]]),
 'tess': dict(off=(540, 20), bg=None, mir=1760, at={'': (1.178, -525, -33), 'b': (0.98, -344, -33), 'f': (0.98, -344, -33)}, h=1536, cuts={'b': (60, 1680, 1600), 'f': (340, 1600, 1320)}, gone=[],
  arm=[(1022, 160), (1262, 160), (1262, 440), (1160, 440), (1130, 500), (1092, 520), (1058, 500), (1046, 452), (1098, 405), (1108, 385), (1022, 400)], elbow=(1076, 480), palm=(1136, 300), virtual=0,
  head=(868, 300), torso=(880, 580), foot=(890, 1296), cx=880, eyes=[(877, 203, 18, 11, 0.18), (927, 215, 14, 11, 0.12)], lid=(214, 140, 84), waist=(620, 380), hips=(1250, 580),
  skull=[(715, 25), (1022, 25), (1022, 255), (955, 302), (890, 304), (840, 290), (810, 296), (715, 225)], tuft=(880, 170, 95, 190, 0.35), hair=[],
  cloth=[('y', [(682, 595), (832, 595), (832, 728), (682, 728)], 600, 725, 0.6), ('y', [(945, 610), (1024, 610), (1024, 722), (945, 722)], 615, 720, 0.6), ('y', [(690, 690), (775, 690), (775, 815), (690, 815)], 690, 815, 0.3), ('y', [(715, 470), (780, 470), (775, 575), (720, 575)], 480, 570, 0.5), ('y', [(945, 470), (995, 470), (995, 560), (960, 560)], 480, 555, 0.5)]),
}
def off_ground(n, d): # the figure, off its flat ground: colours and cover, four times enlarged
    im = cv2.imread(SRC + n + '4.png').astype(np.float32); h, w = im.shape[:2]
    if d['bg'] is None: # Tess came without a ground; she was enlarged on white
        a = cv2.imread(SRC + n + '-a.png', 0); x, y = d['off']; a = cv2.resize(a[y:y + h // 4, x:x + w // 4], (w, h), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255; a = np.clip((a - 0.03) / 0.94, 0, 1); c = np.where(a[..., None] > 0.02, (im - 255 * (1 - a[..., None])) / np.maximum(a[..., None], 0.02), 0).clip(0, 255)
    else:
        bg = np.float32(d['bg']); dark = bg.mean() < 128; e = np.abs(cv2.GaussianBlur(im, (0, 0), 1.2) - bg).max(2); like = (e < (7 if dark else 8)).astype(np.uint8); num, lab, st, _ = cv2.connectedComponentsWithStats(like, connectivity=4); edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}; out = np.isin(lab, list(edge))
        for i in range(1, num): # holes: between an arm and the body, inside a skate
            if i in edge or st[i, 4] < (260 if dark else 700): continue
            m = lab[st[i, 1]:st[i, 1] + st[i, 3], st[i, 0]:st[i, 0] + st[i, 2]] == i; px = im[st[i, 1]:st[i, 1] + st[i, 3], st[i, 0]:st[i, 0] + st[i, 2]][m]
            if np.abs(px.mean(0) - bg).max() < (5.5 if dark else 3.2) and px.std(0).max() < (4.5 if dark else 3.4): out |= lab == i
        a = 1 - out.astype(np.float32); a = np.clip((cv2.GaussianBlur(a, (0, 0), 1.6) - 0.55) / 0.40, 0, 1); c = im.copy()
        if dark: # what shines round the ice is light on the ground: only the light is kept
            near = cv2.distanceTransform((~out).astype(np.uint8), cv2.DIST_L2, 5) < 56; shine = near & (im[..., 2] >= 47) & (im[..., 1] >= 53) & (im[..., 0] >= 62) & (im.max(2) < 175); up = np.clip((im.max(2) - bg.max() - 4) / 120, 0, 1); k, lab2 = cv2.connectedComponents((out | shine).astype(np.uint8)); ok = np.isin(lab2, np.unique(lab2[out])) & shine; ok = cv2.GaussianBlur(ok.astype(np.float32), (0, 0), 1.0) * (~out); q = a * (1 - ok) + np.minimum(a, up) * ok; c = np.where((ok > 0.05)[..., None], ((im - bg * (1 - q[..., None])) / np.maximum(q[..., None], 0.05)).clip(0, 255), im); a = q
    gone = np.zeros((h, w), np.uint8); [cv2.fillPoly(gone, [np.int32(P4(P, d['off']))], 255) for P in d['gone']]; a = a * (gone == 0); num, lab, st, _ = cv2.connectedComponentsWithStats((a > 0.25).astype(np.uint8)); keep = np.isin(lab, [i for i in range(1, num) if st[i, 4] > 60000]); a = a * (cv2.dilate(keep.astype(np.uint8), np.ones((61, 61), np.uint8)) if dark_(d) or d['bg'] is None else cv2.dilate(keep.astype(np.uint8), np.ones((5, 5), np.uint8)))
    return np.dstack([c, a * 255]).clip(0, 255).astype(np.float32)
dark_ = lambda d: d['bg'] is not None and np.mean(d['bg']) < 128
if __name__ == '__main__' and '--look' in sys.argv:
    os.makedirs(WORK + 'skins/cut', exist_ok=True)
    for n in [x for x in sys.argv[2:] if x in WHO] or WHO:
        o = off_ground(n, WHO[n]); np.save(WORK + 'skins/cut/' + n + '.npy', o.astype(np.uint8)); a = cv2.resize(o, None, fx=0.18, fy=0.18, interpolation=cv2.INTER_AREA); al = a[..., 3:] / 255; cv2.imwrite(WORK + 'hunt/cut-%s.png' % n, np.hstack([a[..., :3] * al + np.float32(g) * (1 - al) for g in ((60, 190, 90), (240, 240, 240))]).astype(np.uint8))
def warp(o, d, s, tx, ty, k, x0, w, h): # the cut-out laid into a picture of w x h, k dots a unit of the layout, whose left edge is x0
    z = k * s / 4; a = o.copy(); a[..., :3] *= a[..., 3:] / 255; f = 1.0
    if z < 0.75: f = max(z, 0.05); a = cv2.resize(a, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    fx, fy = a.shape[1] / o.shape[1], a.shape[0] / o.shape[0]; ox, oy = d['off']; g, m = z / f, -1 if d.get('mir') else 1; left = k * (s * (d['mir'] - ox if m < 0 else ox) + tx - x0); M = np.float32([[m * k * s / 4 / fx, 0, left], [0, k * s / 4 / fy, k * (s * oy + ty)]]); b = cv2.warpAffine(a, M, (w, h), flags=cv2.INTER_CUBIC if g > 0.99 else cv2.INTER_AREA); b = b.clip(0, 255); b[..., :3] = np.where(b[..., 3:] > 1, b[..., :3] / np.maximum(b[..., 3:] / 255, 1e-3), 0).clip(0, 255); return b
def make(n):
    d = WHO[n]; f = WORK + 'skins/cut/' + n + '.npy'; o = (np.load(f) if os.path.exists(f) else off_ground(n, d).astype(np.uint8)).astype(np.float32); os.makedirs(OUT, exist_ok=True); H4, W4 = o.shape[:2]; J = {}
    from PIL import Image
    sv = lambda a, name, q: Image.fromarray(cv2.cvtColor(a.round().astype(np.uint8), cv2.COLOR_BGRA2RGBA)).save(OUT + 'skin' + n + name + '.webp', quality=q, method=6)
    flip = lambda p: (d['mir'] - p[0] if d.get('mir') else p[0], p[1])
    # moving parts, a quarter of the size of the picture as it was given
    hh, ww = 2000, 1760; Y, X = np.mgrid[0:hh, 0:ww].astype(np.float32); poly = lambda P, b=5: cv2.GaussianBlur(cv2.fillPoly(np.zeros((hh, ww), np.uint8), [np.int32(P)], 255).astype(np.float32) / 255, (0, 0), b); skull = poly(d['skull']); u, v, r0, r1, m = d['tuft']; hair = skull * np.clip((np.hypot(X - u, Y - v) - r0) / (r1 - r0), 0, 1) * m; cloth = np.zeros((hh, ww), np.float32)
    ramp = lambda q: np.clip(((np.hypot(X - q[2][0], Y - q[2][1]) - q[3]) / (q[4] - q[3])) if q[0] == 'd' else (Y - q[2]) / (q[3] - q[2]), 0, 1)
    for q in d['hair']: hair = np.maximum(hair, poly(q[1]) * ramp(q) ** 1.2 * q[-1])
    for q in d['cloth']: cloth = np.maximum(cloth, poly(q[1]) * ramp(q) ** 1.3 * q[-1])
    for P in d.get('still', []): cloth *= 1 - poly(P, 4)
    whole = o; body = o; arm = None
    if d['arm']: # the forearm on its own; the body keeps a round end at the elbow for it to turn on
        m = cv2.GaussianBlur(cv2.fillPoly(np.zeros((H4, W4), np.uint8), [np.int32(P4(d['arm'], d['off']))], 255), (0, 0), 1.5).astype(np.float32) / 255; e = P4([d['elbow']], d['off'])[0]; knob = np.zeros((H4, W4), np.uint8); cv2.circle(knob, (int(e[0]), int(e[1])), int(4 * (30 if n == 'iva' else 24)), 255, -1); knob = cv2.GaussianBlur(knob, (0, 0), 2).astype(np.float32) / 255; arm = o.copy(); arm[..., 3] *= m; body = o.copy(); body[..., 3] *= 1 - m * (1 - knob)
    for suf in ('', 'b', 'f'):
        s, tx, ty = d['at'][suf]; k = {'': 1, 'b': 2, 'f': 4}[suf]; x0, w, h = d['cuts'].get(suf, (0, 1024, d['h'])); wide = d.get('wide') if suf == 'b' else None; bx0, bw = (wide[0], (wide[1] - wide[0]) * k) if wide else (x0, w); at = lambda p: [round((s * flip(p)[0] + tx - x0) * k, 1), round((s * p[1] + ty) * k, 1)]
        sv(warp(body if suf != 'f' else whole, d, s, tx, ty, k, bx0, bw, h), suf, 90 if suf != 'f' else 88); A = {'w': w, 'h': h, 'unit': k, 'head': at(d['head']), 'torso': at(d['torso']), 'foot': [at(d['foot'])[0], h if k > 1 else at(d['foot'])[1]], 'cx': at((d['cx'], 0))[0], 'ty': [at((0, d['waist'][0]))[1], at((0, d['waist'][1]))[1]], 'hy': [9000, 8900] if k > 1 else [at((0, d['hips'][0]))[1], at((0, d['hips'][1]))[1]], 'eyes': [[*at(e[:2]), round(e[2] * s * k, 1), round(e[3] * s * k, 1), -e[4] if d.get('mir') else e[4]] for e in d['eyes']], 'lid': list(d['lid'])}
        if d.get('mir'): A['eyes'].reverse()
        if wide: A['box'] = [(bx0 - x0) * k, 0, bw, h]
        if d['virtual']: p = d['palm']; A['palm'] = at(p); A['limb'] = at(p) # nothing in her hand: what she calls stands in the air beside her
        else: A['palm'] = at(d['palm']); A['limb'] = at(d['elbow'])
        lay = lambda t: cv2.warpAffine(t, np.float32([[(-1 if d.get('mir') else 1) * s * k / 4, 0, (s * (d['mir'] if d.get('mir') else 0) + tx - x0) * k / 4], [0, s * k / 4, ty * k / 4]]), (w // 4, h // 4), flags=cv2.INTER_LINEAR); z = np.zeros((h // 4, w // 4), np.float32)
        for q, v in (('-map', (lay(hair), lay(cloth), z)), ('-bone', (lay(skull), z, z))): Image.fromarray((np.dstack(v) * 255).clip(0, 255).astype(np.uint8)).save(OUT + 'skin' + n + suf + q + '.webp', lossless=True)
        if arm is not None and suf != 'f':
            a = warp(arm, d, s, tx, ty, k, bx0 - 200, bw + 400 * k, h); ys, xs = np.where(a[..., 3] > 2); X0, Y0, X1, Y1 = max(0, xs.min() - 3), max(0, ys.min() - 3), xs.max() + 4, ys.max() + 4; sv(a[Y0:Y1, X0:X1], suf + 'a', 90); A['arm'] = [int(X0 + (bx0 - 200 - x0) * k), int(Y0), int(X1 - X0), int(Y1 - Y0)]
        J[suf] = A
    s, tx, ty = d['at']['b']; sv(cv2.resize(warp(whole, d, s, tx, ty, 2, 0, 2048, d['h'] * 2), (683, round(683 * d['h'] / 1024)), interpolation=cv2.INTER_AREA), 'w', 90) # the whole of her, for cards
    return J
def book(): L = sorted(f for f in os.listdir(OUT) if f.endswith('.webp')); open(ROOT + 'js/kept/skins.js', 'w').write('// Written by tools/ink/skins.py: the drawings of the skins, carried inside the page. js/living.js fetches this file when somebody wears one.\nObject.assign((window.KEPT_ART = window.KEPT_ART || {}), {\n' + ''.join('  %s: "%s",\n' % (json.dumps(f[:-5]), base64.b64encode(open(OUT + f, 'rb').read()).decode()) for f in L) + '  "skin-at": "%s",\n' % base64.b64encode(open(ROOT + 'tools/ink/skins.json', 'rb').read()).decode() + '});\n'); print(len(L), 'pictures', sum(os.path.getsize(OUT + f) for f in L) // 1024, 'KB')
if __name__ == '__main__' and '--book' in sys.argv: book(); sys.exit()
if __name__ == '__main__' and '--look' not in sys.argv:
    F = ROOT + 'tools/ink/skins.json'; J = json.load(open(F)) if os.path.exists(F) else {}
    for n in [x for x in sys.argv[2:] if x in WHO] or WHO: J[n] = {**make(n), **({'back': J[n]['back']} if 'back' in J.get(n, {}) else {})}
    json.dump(J, open(F, 'w')); book()
