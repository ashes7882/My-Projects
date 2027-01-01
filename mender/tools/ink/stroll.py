"""The places that pass by while somebody walks on their own page: python stroll.py <folder with the arena paintings>   ->   art3d/room/walk-<hero>.webp
One picture each, 1400 wide: above, what is far away; below it, the ground with what stands at its edge (a wall, a bank of snow), cut out. js/scene.js (PASS) puts both next to their own mirror picture, over and over, and lets the ground go by faster.
The paintings were made for the fights (tools/3d/arena_paint.py), and there the floor runs away from you. floor() lays it out flat, as if seen from straight above, and then squeezes it: so its lines stay parallel, and it can slide past sideways without bending.
"""
import sys, os, json, numpy as np, cv2
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../art3d/room/'); W, FULL = 1400, 860 # FULL: how many pixels of these are as high as the picture on the page
WHO = {
 # far: the part of the painting that is far away. ground: where its floor lines meet (hor, vx), which rows of it (from, to) and how wide. edge: what stands at the back of the ground. high: how high the ground is
 'nim': dict(pic='rooftop', far=(40, 50, 1720, 760), ground=(.15, .505, .60, .86, .24), high=206, edge='wall', wall=(812, 828, 1052, 926), pieces=4, dark=.62, lit=.80, mend=[(292, 408, 366, 512)]),
 'tess': dict(pic='storm', far=(0, 4, 1760, 840), ground=(.035, .50, .44, .86, .25), high=206, edge='board'),
 'bram': dict(pic='village', far=(0, 8, 1760, 836), ground=(.20, .505, .52, .95, .30), high=196, edge='snow', snow=((222, 190, 150), (186, 138, 92))),
 'iva': dict(pic='queenroad', far=(150, 62, 1610, 740), seed=9, ground=(.21, .50, .46, .92, .26), high=196, edge='snow', snow=((246, 190, 186), (226, 138, 134))),
 'vera': dict(pic='towertop_light', far=(215, 0, 1545, 572), fog=(508, 560, 1160), ground=(.13, .505, .36, .72, .30), high=200, edge='wall', wall=(642, 516, 1120, 634), top=[(642, 524), (715, 522), (720, 562), (801, 562), (803, 522), (873, 521), (876, 562), (934, 563), (938, 583), (951, 582), (960, 598), (975, 594), (991, 587), (996, 570), (1013, 567), (1017, 536), (1060, 534), (1061, 523), (1120, 523)], pieces=2, dark=.6),
 'neve': dict(pic='thinice', far=(0, 0, 1760, 822), seed=4, ground=(.16, .50, .40, .80, .24), high=196, edge='snow', snow=((250, 236, 226), (222, 186, 160)), dark=.3),
}
def floor(I, hor, vx, y0, y1, half, h):
    H, w = I.shape[:2]; z0, z1 = 1 / (y0 - hor), 1 / (y1 - hor); v = (np.arange(h * 3) + .5) / (h * 3); z = z0 + (z1 - z0) * v; y = hor + 1 / z; X = np.linspace(-half, half, W * 2); mx = (vx * w + X[None] * (y[:, None] - hor) * H / 1.0).astype(np.float32); my = np.repeat((y * H)[:, None], W * 2, 1).astype(np.float32)
    return cv2.resize(cv2.remap(I, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), (W, h), interpolation=cv2.INTER_AREA)
def bank(n, seed, a): r = np.random.default_rng(seed); x = np.arange(W) / W; y = sum(a / k ** .9 * r.uniform(.5, 1) * np.cos(np.pi * k * x * 2 + r.uniform(0, 1) * 0 + (0 if k % 2 else np.pi)) for k in range(1, n)); return y - y.min()
def make(src, n):
    d = WHO[n]; I = cv2.imread(src + d['pic'] + '.png')[..., :3].copy(); 
    for b in d.get('mend', []): m = np.zeros(I.shape[:2], np.uint8); m[b[1]:b[3], b[0]:b[2]] = 255; I[b[1] - 30:b[3] + 30, b[0] - 30:b[2] + 30] = cv2.inpaint(I, m, 9, cv2.INPAINT_TELEA)[b[1] - 30:b[3] + 30, b[0] - 30:b[2] + 30] # something that has no business there
    J = I.copy()
    if 'fog' in d: y, l, r = d['fog']; row = cv2.GaussianBlur(I[y - 16:y].mean(0)[None].astype(np.float32), (0, 0), 24); I[y:y + 70, l:r] = np.clip(row[:, l:r] * np.linspace(1, .8, 70)[:, None, None], 0, 255) # behind the gaps of the wall
    x0, y0, x1, y1 = d['far']; hf = round((y1 - y0) * W / (x1 - x0)); F = cv2.resize(I[y0:y1, x0:x1], (W, hf), interpolation=cv2.INTER_AREA if x1 - x0 > W else cv2.INTER_CUBIC)
    g = d['ground']; h = d['high']; G = floor(I, *g, h).astype(np.float32); G *= (1 - d.get('dark', .45) * np.clip(1 - np.arange(h) / (h * .55), 0, 1) ** 1.5)[:, None, None] * d.get('lit', 1); a = np.full((h, W), 255, np.uint8)
    if d['edge'] == 'wall': # a real wall out of the painting, next to its own mirror picture
        q0, r0, q1, r1 = d['wall']; P = J[r0:r1, q0:q1]; m = np.full(P.shape[:2], 255, np.uint8)
        if 'top' in d: m[:] = 0; cv2.fillPoly(m, [np.int32([(x - q0, y - r0) for x, y in d['top']] + [(q1 - q0, r1 - r0 + 4), (0, r1 - r0 + 4)])], 255, cv2.LINE_AA)
        k = W // d['pieces']; hw = round(P.shape[0] * k / P.shape[1]); P, m = cv2.resize(P, (k, hw), interpolation=cv2.INTER_CUBIC), cv2.resize(m, (k, hw), interpolation=cv2.INTER_CUBIC); P = np.hstack([P if i % 2 == 0 else P[:, ::-1] for i in range(d['pieces'])]); m = np.hstack([m if i % 2 == 0 else m[:, ::-1] for i in range(d['pieces'])]); G = np.vstack([P, G]); a = np.vstack([m, a])
    elif d['edge'] == 'board': # the last board of the pier, and a little shadow under it
        G[:3] = (26, 14, 22); G[3:9] = G[3:9] * .5 + np.float32([150, 110, 150]) * .5; G[9:12] = (30, 18, 26)
    else: # snow, blown against the edge of the road: a soft bank with an ink line
        up = 66; lo, hi = np.float32(d['snow'][1]), np.float32(d['snow'][0]); N = np.zeros((h + up, W, 3), np.float32); N[up:] = G; y = np.arange(h + up)[:, None]; e = d.get('seed', 3); t0 = 6 + bank(6, e, 15)[None]; t1 = up + 10 + bank(9, e + 5, 7)[None]; t1 = np.maximum(t1, t0 + 26); u = np.clip((y - t0) / (t1 - t0), 0, 1); c = hi * (1 - u[..., None] ** .8) + lo * u[..., None] ** .8; ins = np.clip(t1 - y + .5, 0, 1)[..., None]; N = N * (1 - ins) + c * ins
        ridge = 6 + t0 * .0 + t0 + 18 + bank(11, 21, 6)[None]; l2 = np.clip(1.6 - np.abs(y - ridge), 0, 1)[..., None] * ins * .35; N = N * (1 - l2) + lo * .6 * l2; l = np.clip(2.1 - np.abs(y - t0 - 1.5), 0, 1)[..., None]; N = N * (1 - l) + np.float32([62, 34, 24]) * l; l = np.clip(1.7 - np.abs(y - t1), 0, 1)[..., None] * .55; N = N * (1 - l) + np.float32([62, 34, 24]) * l; a = (np.clip(y - t0 + .5, 0, 1) * np.ones((1, W)) * 255).astype(np.uint8); G = N
    hn = G.shape[0]; O = np.zeros((hf + hn, W, 4), np.uint8); O[:hf, :, :3] = F; O[:hf, :, 3] = 255; O[hf:, :, :3] = G.clip(0, 255); O[hf:, :, 3] = a; p = OUT + 'walk-%s.webp' % n; Image.fromarray(cv2.cvtColor(O, cv2.COLOR_BGRA2RGBA)).save(p, quality=84, method=6); print(n, 'far', hf, 'near', hn, os.path.getsize(p) // 1024, 'KB'); return n, [hf, hn]
if __name__ == '__main__': src = sys.argv[1].rstrip('/') + '/'; print(json.dumps(dict(make(src, n) for n in (sys.argv[2].split(',') if len(sys.argv) > 2 else WHO))))
