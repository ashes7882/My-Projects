"""The places behind the talks, from the paintings of the arenas (1 January 2027): python places.py <folder with the paintings> [names]   ->   art3d/room/<name>.webp, 1200 x 1600
Every painting is a portrait (3:4) that was ordered for a fight (tools/3d/arena_paint.py). Most of them go in as they are. Some places come in a second light, and that is painted here: the same village at sunrise, the hollow in autumn sun, the forge with its fire out. All places are in hundredths of the width and the height.
"""
import sys, os, numpy as np, cv2
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../'); W, H = 1200, 1600
Y, X = np.mgrid[0:H, 0:W].astype(np.float32); U, V = X / W * 100, Y / H * 100
rgb = lambda h: np.float32([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
lum = lambda a: a @ np.float32([.30, .59, .11])
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
step = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
def poly(P, soft=6): return blur(cv2.fillPoly(np.zeros((H, W), np.uint8), [np.int32([(x / 100 * W, y / 100 * H) for x, y in P])], 255).astype(np.float32) / 255, soft)
def spot(x, y, r, e=1.): return np.exp(-(((U - x) / r) ** 2 + ((V - y) * 4 / 3 / (r * e)) ** 2))
def ramp(l, *stops): # a light becomes a colour: from the darkest to the brightest
    p = [s[0] for s in stops]; c = np.stack([rgb(s[1]) for s in stops]); return np.stack([np.interp(l, p, c[:, k]) for k in range(3)], -1).astype(np.float32)
def mix(a, b, k): k = k[..., None] if np.ndim(k) == 2 else k; return a * (1 - k) + b * k
def screen(a, c, k): return 1 - (1 - a) * (1 - rgb(c) * k[..., None])
def heal(a, m, r=9): return cv2.inpaint((a * 255).astype(np.uint8), (m > .1).astype(np.uint8), r, cv2.INPAINT_TELEA).astype(np.float32) / 255
def sky(a, P, top, low, h0, cloud, seed, warm='#ffffff', big=1., also=None): # a new sky above a ridge that is found by itself, near the line P
    line = [(-2, -2)] + P + [(102, -2)]; sure = poly([(x, y - 2.2 if y > 0 else y) for x, y in line], .1) > .5; may = poly([(x, y + 2.6 if y > 0 else y) for x, y in line], .1) > .5
    m = np.full((H, W), cv2.GC_BGD, np.uint8); m[may] = cv2.GC_PR_BGD; m[poly(line, .1) > .5] = cv2.GC_PR_FGD; m[sure] = cv2.GC_FGD; u = (a[:int(.45 * H)] * 255).astype(np.uint8); mm = m[:len(u)].copy(); cv2.grabCut(u[..., ::-1].copy(), mm, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK); k = np.zeros((H, W), np.float32); k[:len(u)] = np.isin(mm, (1, 3)); k = k if also is None else np.maximum(k, also) * (also > -1); k = blur(cv2.morphologyEx(k, cv2.MORPH_OPEN, np.ones((5, 5))), 1.3)
    t = np.clip(V / h0, 0, 1)[..., None]; new = rgb(top) * (1 - t) + rgb(low) * t; r = np.random.default_rng(seed); n = sum(cv2.resize(r.random((max(2, int(9 * q * big)), max(2, int(3.0 * q * big)))).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * w for q, w in ((1, .50), (2.2, .28), (5, .15), (11, .07)))
    c = step(.50, .535, n) * step(0, 3, V + 2); edge = np.clip(step(.50, .535, n) - step(.515, .58, np.roll(n, -14, 0)), 0, 1); new = mix(new, rgb(cloud), c * .62); new = mix(new, rgb(warm), edge * .75 * c); return mix(a, new, k), k

def village_day(a):
    l = np.clip(lum(a) ** .80 * 1.12, 0, 1); b = ramp(l, (0, '#261a36'), (.20, '#4f3f72'), (.42, '#8a74ac'), (.62, '#d9a3a8'), (.80, '#ffd3a8'), (1, '#fff4de')); s = a ** .8; b = mix(b, s, .24); wood = step(.0, .10, a[..., 0] - a[..., 2] + .02); b = mix(b, np.clip(a ** .78 * np.float32([2.1, 1.45, 1.05]), 0, 1), wood * .85)
    b, k = sky(b, [(-2, 12.5), (4, 12), (8, 11.2), (14, 13.2), (20, 16.8), (30, 18), (40, 21), (49, 24.5), (52, 24), (60, 20.6), (68, 17.8), (74, 16.8), (82, 12.6), (88, 10.2), (93, 11.4), (102, 10.2)], '#7fa6e0', '#ffcf86', 22, '#ff9f86', 5, '#ffe2b0'); b = screen(b, '#ffbe6a', spot(51, 24, 34, .8) * .42); return screen(b, '#fff0c8', spot(51, 23.5, 8, .9) * .80)
def village_lit(a): # every chimney, every window
    for x, y, w, h in LIT: m = poly([(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)], 1.2); a = mix(a, ramp(np.clip(lum(a) * 1.5 + .25, 0, 1), (0, '#7a3a10'), (.5, '#ffb64a'), (1, '#fff0b4')), m * .95); a = screen(a, '#ff9a3c', spot(x, y, w * 4.5) * .45); a = screen(a, '#ffa450', spot(x, y + 7, w * 6, .5) * .16)
    return a
LIT = [(84.6, 38.3, 1.3, 1.7), (7.6, 41, 1.4, 2.0), (19.5, 31.5, .6, .8), (31.5, 30, .5, .7), (69.5, 31, .6, .8), (59.5, 29.6, .4, .5)]
def hollow_day(a):
    a = heal(a, (poly([(41, 23.5), (63, 23.5), (63, 31), (41, 31)], .1) > .5) & (a[..., 0] > .35)); red = step(.10, .30, a[..., 0] - a[..., 2]); l = np.clip(lum(a) ** .60 * 1.24, 0, 1); b = ramp(l, (0, '#150b18'), (.18, '#3a2238'), (.36, '#7a4836'), (.54, '#c98a3c'), (.74, '#ffd064'), (1, '#fff6cc')); b = mix(b, a ** .6, .16); leaf = ramp(np.clip(l * 1.25, 0, 1), (0, '#4a160a'), (.40, '#d0571a'), (.72, '#ffb030'), (1, '#ffe67a')); b = mix(b, leaf, red * .92)
    dark = poly([(40, 21), (46, 18.5), (56, 18.5), (62, 22), (63, 30), (38, 30)], 26); b = mix(b, b * .55, dark); rays = np.zeros((H, W), np.float32)
    for x0, x1, w in ((30, 8, 5), (44, 30, 4), (57, 62, 5), (70, 92, 6), (80, 110, 4)): cx = x0 + (x1 - x0) * V / 75; rays += np.exp(-((U - cx) / (w * (.5 + V / 70))) ** 2) * step(0, 14, V) * (1 - step(38, 80, V))
    return np.clip(screen(screen(b, '#ffdf8c', np.clip(rays, 0, 1) * .34), '#fff2c0', spot(50, 2, 42, .5) * .55), 0, 1)
def grass_day(a): # by then the tower is gone. Where it was, there is sky
    left = np.roll(a, int(.108 * W), 1); far = np.roll(a[:, ::-1], int(.02 * W), 1); a = mix(a, far, poly([(55, 9), (84, 9), (84, 24.5), (62, 24.5), (55, 17.6)], 9)); a = mix(a, left, poly([(43, 4), (56, 4), (56, 17.4), (54, 17.9), (46, 17.9), (43, 17.4)], 4)); m = poly([(45.2, 17.3), (54.6, 17.3), (54.6, 21), (45.2, 21)], .1); legs = m * (blur(lum(a), .6) < .13); a = heal(a, cv2.dilate(legs, np.ones((5, 5))), 5) if legs.any() else a; straw = blur(step(-.060, -.022, a[..., 0] - a[..., 1]) * step(.13, .22, lum(a)) * step(13, 20, V), 1.5); l = np.clip(lum(a) ** .58 * 1.22, 0, 1)
    g = ramp(l, (0, '#12240f'), (.3, '#33591f'), (.55, '#6f9c34'), (.8, '#bcd268'), (1, '#f4f6d8')); s = ramp(l, (0, '#3a2a12'), (.35, '#8a6a30'), (.65, '#dcb968'), (1, '#fff3cc')); b = mix(g, s, straw); far = step(28, 12, V); b = mix(b, rgb('#b9d3d8'), far * .38)
    b, k = sky(b, [(-2, 12), (8, 12.2), (14, 11), (20, 12.8), (30, 14), (44, 15), (56, 15), (70, 15.4), (86, 13), (102, 10.5)], '#4f93dc', '#ffeec4', 17, '#ffffff', 11, '#ffffff', 1.5); return screen(b, '#ffe7a6', spot(66, 9, 40, .6) * .36)
def throne_lit(a):
    l = lum(a); b = np.clip(a ** .92 * np.float32([1.16, .90, .80]), 0, 1); b = mix(b, ramp(l, (0, '#2a1638'), (.3, '#6a3a62'), (.55, '#c87a6e'), (.78, '#ffc389'), (1, '#fff3d4')), .58); win = poly([(39, 32), (37.5, 16), (40, 8), (50, 1), (60, 8), (62.5, 16), (61, 32)], 12); b = mix(b, screen(b, '#ff9a4a', np.ones((H, W), np.float32) * .55), win); b = screen(b, '#ffb060', spot(50, 20, 30, 1.) * .40); return screen(b, '#ffd08a', spot(50, 52, 15, 3.) * .28)
def smile(a): # every window in Underlamp has been painted shut, and then somebody has painted something nicer. This house has two windows for eyes
    r = np.random.default_rng(4); m = np.zeros((H, W), np.uint8); pt = lambda x, y: (int(x / 100 * W), int(y / 100 * H)); C = [(15.9, 35.9), (16.9, 37.3), (18.6, 38.0), (20.3, 37.4), (21.9, 35.6)]; D = [(15.9, 35.9), (17.2, 36.3), (18.8, 36.5), (20.4, 36.2), (21.9, 35.6)]
    def line(P, w): t = np.linspace(0, 1, 60); x = np.interp(t, np.linspace(0, 1, len(P)), [q[0] for q in P]); y = np.interp(t, np.linspace(0, 1, len(P)), [q[1] for q in P]); x, y = (np.convolve(np.pad(v, 9, 'edge'), np.ones(19) / 19, 'valid') for v in (x, y)); [cv2.line(m, pt(x[k], y[k]), pt(x[k + 1], y[k + 1]), 255, max(1, int(w * (1 + .35 * np.sin(k * .5 + len(P)) + r.uniform(-.2, .2)))), cv2.LINE_AA) for k in range(59)]; return x, y
    lo, hi = line(C, 7), line(D, 4); [cv2.line(m, pt(hi[0][k], hi[1][k]), pt(lo[0][k] + r.uniform(-.15, .15), lo[1][k]), 255, 3, cv2.LINE_AA) for k in (10, 17, 24, 31, 38, 45, 51)]; [cv2.line(m, pt(x, y), pt(x + .05, y + d), 255, 2, cv2.LINE_AA) for x, y, d in ((16.9, 37.2, 1.5), (18.7, 37.9, 2.2), (20.6, 37.2, 1.1))]
    k = blur(m.astype(np.float32) / 255, .7) * (.72 + .28 * cv2.resize(r.random((200, 150)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)); return mix(a, np.clip(rgb('#e9e2d2') * (.62 + .9 * blur(lum(a), 9)[..., None]), 0, 1), np.clip(k, 0, 1) * .92)
def forge_cold(a):
    fire = poly([(43.3, 17), (58.6, 17), (59, 25.2), (43, 25.2)], 3); l = lum(a) ** .92; l = l * (1 - .52 * step(.35, .9, blur(l, 60))); b = ramp(np.clip(l * .98, 0, 1), (0, '#04050c'), (.25, '#1d2438'), (.55, '#47587c'), (1, '#a9bfe2')); ash = ramp(np.clip(l * .32, 0, 1), (0, '#05060b'), (.3, '#1a1c26'), (1, '#4c5264')); b = mix(b, ash, fire)
    for x, y in ((19.5, 19), (81, 19.2), (76.7, 27.4)): b = mix(b, b * .42, np.clip(spot(x, y, 3.4) * 1.3, 0, 1))
    return b
def camp_out(a):
    k = np.zeros((H, W), np.float32)
    for x, y, r in ((24.8, 39, 7), (73.8, 39, 7), (33.5, 35, 4.5)): k = np.maximum(k, np.clip(spot(x, y, r) * 1.3, 0, 1))
    b = mix(a, a * np.float32([.50, .55, .66]), .88); return mix(b, b * .42, k)
MAKE = { # name: (painting, what happens to it)
 'loft': ('loft2', None), 'gallery': ('hall2', None), 'gallery2': ('lamp1', None), 'vault': ('cellar1', None),
 'wood': ('wood', None), 'den': ('den', None), 'pond': ('pondside', None), 'storm': ('storm', None), 'frostpond': ('thinice', None), 'camp': ('camp', None), 'campout': ('camp', camp_out), 'hollow': ('hollow', None), 'hollowday': ('hollow', hollow_day),
 'village': ('village', None), 'villagelit': ('village', village_lit), 'villageday': ('village', village_day), 'villagedark': ('street', None), 'forge': ('forge', None), 'forgecold': ('forge', forge_cold), 'blizzard': ('pass', None), 'iceroad': ('queenroad', None), 'rink': ('lake', None), 'stairs': ('stairs', None), 'throne': ('throne', None), 'thronelit': ('throne', throne_lit),
 'grass': ('grass', None), 'grassday': ('grass', grass_day), 'tilling': ('square', None), 'bridge': ('bridge', None), 'under': ('under', smile), 'roofs': ('rooftop', None), 'laundry': ('laundry', None), 'cells': ('cells', None), 'mirrors': ('mirrors', None), 'lamproom': ('lamproom', None), 'towertop': ('towertop_light', None),
 'tideroad': ('tideroad', None), 'harbour': ('harbour', None), 'wreck': ('wreck', None), 'listening': ('listening', None), 'church': ('church2', None), 'breakwater': ('breakwater', None), 'bellbridge': ('bellbridge', None), 'choir': ('choir', None), 'seagate': ('seagate', None), 'deep': ('deep', None), 'lowtide': ('lowtide', None) }
def make(n):
    pic, f = MAKE[n]; a = np.asarray(Image.open(SRC + pic + '.png').convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32) / 255; a = f(a) if f else a; p = OUT + n + '.webp'; Image.fromarray((a.clip(0, 1) * 255).round().astype(np.uint8)).save(p, quality=80, method=6); return n, os.path.getsize(p) // 1024
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    SRC = sys.argv[1].rstrip('/') + '/'; OUT = os.environ.get('OUT', ROOT + 'art3d/room/'); N = sys.argv[2].split(',') if len(sys.argv) > 2 else list(MAKE)
    with ProcessPoolExecutor(4) as p: R = list(p.map(make, N))
    print(R, sum(k for _, k in R), 'KB')
