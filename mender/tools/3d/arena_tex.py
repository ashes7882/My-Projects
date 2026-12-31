"""Painted surfaces for the 3D arenas, inked like the characters: every one repeats without a seam.
    python arena_tex.py <out folder> [name ...]
"""
import sys, os, numpy as np, cv2
OUT = sys.argv[1].rstrip('/') + '/'; WANT = sys.argv[2:]; N = 1024; os.makedirs(OUT, exist_ok=True)
Y, X = np.mgrid[:N, :N].astype(np.float32)
def rnd(s): return np.random.default_rng(s)
def blur(a, s): # round the edges, so that it repeats
    p = int(s * 3) + 2; b = np.pad(a, ((p, p), (p, p)) + ((0, 0),) * (a.ndim - 2), mode='wrap'); return cv2.GaussianBlur(b, (0, 0), s)[p:-p, p:-p]
def noise(seed, sx, sy=None, oct=4, rough=0.55): # smooth noise that repeats, about 0 to 1
    r = rnd(seed); sy = sy or sx; a = np.zeros((N, N), np.float32); w = 1.0; tot = 0
    for o in range(oct):
        nx, ny = max(2, int(N / sx * 2 ** o)), max(2, int(N / sy * 2 ** o))
        if nx > N or ny > N: break
        g = r.random((ny, nx)).astype(np.float32); g = np.pad(g, 4, mode='wrap'); k = cv2.resize(g, (int((nx + 8) * N / nx), int((ny + 8) * N / ny)), interpolation=cv2.INTER_CUBIC); x0, y0 = int(4 * N / nx), int(4 * N / ny); a += w * k[y0:y0 + N, x0:x0 + N]; tot += w; w *= rough
    a /= tot; return np.clip((a - 0.5) * 1.5 + 0.5, 0, 1)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def mix(a, b, m): return a * (1 - m[..., None]) + np.float32(b) * m[..., None]
def strokes(seed, n, length, width, angle, spread=0.2, taper=True): # pen strokes, wrapped round; returns ink 0..1
    r = rnd(seed); a = np.zeros((N, N), np.uint8)
    for _ in range(n):
        x, y = r.random(2) * N; t = angle + r.normal(0, spread); L = length * r.uniform(0.4, 1.3); w = width * r.uniform(0.5, 1.2); k = 7; bend = r.normal(0, 0.12)
        for i in range(k):
            u, v = i / k, (i + 1) / k; p = (x + math_cos(t + bend * u) * L * u, y + math_sin(t + bend * u) * L * u); q = (x + math_cos(t + bend * v) * L * v, y + math_sin(t + bend * v) * L * v); th = max(1, int(round(w * (np.sin(np.pi * (u + v) / 2) if taper else 1) * 2)))
            for ox in (-N, 0, N):
                for oy in (-N, 0, N):
                    if -L < p[0] + ox < N + L and -L < p[1] + oy < N + L: cv2.line(a, (int((p[0] + ox) * 8), int((p[1] + oy) * 8)), (int((q[0] + ox) * 8), int((q[1] + oy) * 8)), 255, th, cv2.LINE_AA, 3)
    return a.astype(np.float32) / 255
from math import cos as math_cos, sin as math_sin
def cells(P): # nearest and second nearest of the points P (wrapped), and which one
    Q = np.concatenate([P + (i * N, j * N) for i in (-1, 0, 1) for j in (-1, 0, 1)]).astype(np.float32); ids = np.tile(np.arange(len(P)), 9); from scipy.spatial import cKDTree; d, i = cKDTree(Q).query(np.stack([X.ravel(), Y.ravel()], -1), k=2, workers=-1); return d[:, 0].reshape(N, N), d[:, 1].reshape(N, N), ids[i[:, 0]].reshape(N, N), Q[i[:, 0]].reshape(N, N, 2)
def save(n, a): cv2.imwrite(OUT + n + '.png', (np.clip(a, 0, 1)[..., ::-1] * 255).round().astype(np.uint8)); print(n, a.mean((0, 1)).round(3))
def rounded(d1, d2, i, c, seed, base, vary, gap=9, lit=0.16): # stones: a rounded top, ink in the joints, light from the top left
    r = rnd(seed); k = i.max() + 1; e = d2 - d1; col = np.float32(base) * (1 + r.normal(0, vary, (k, 1))) + r.normal(0, vary * 0.10, (k, 3)); a = col[i].astype(np.float32); wob = noise(seed + 5, 60, oct=3) * 8 - 4; top = sm(gap, gap + 34, e + wob); a *= (0.70 + 0.30 * top)[..., None]
    n = (-(X - c[..., 0]) - (Y - c[..., 1])) / 70; a *= (1 + lit * np.clip(n, -1, 1) * (1 - top * 0.4))[..., None]; rim = sm(gap + 2, gap + 9, e + wob) * (1 - sm(gap + 9, gap + 18, e + wob)) * sm(0.15, 0.7, n); a = mix(a, a * 1.0 + 0.16, rim * 0.8); ink = 1 - sm(gap - 4, gap + 1.5, e + wob); return a, ink, e
INK = (0.055, 0.045, 0.085)
def cobble():
    r = rnd(3); P = []; n = 13
    for j in range(n):
        for k in range(n): P.append(((k + 0.5 * (j % 2 if n % 2 == 0 else (j / n * 1)) + r.uniform(-0.23, 0.23) + 0.5) * N / n, (j + r.uniform(-0.20, 0.20) + 0.5) * N / n))
    d1, d2, i, c = cells(np.float32(P) % N); a, ink, e = rounded(d1, d2, i, c, 11, (0.46, 0.42, 0.45), 0.13, 10); a *= (0.88 + 0.24 * noise(4, 300, oct=5))[..., None]; a = mix(a, (0.36, 0.30, 0.30), sm(0.62, 0.8, noise(6, 220)) * 0.5)
    s = strokes(7, 420, 34, 1.0, 0.85, 0.25) * sm(18, 30, e); a = mix(a, INK, s * 0.5); a = mix(a, INK, strokes(8, 60, 70, 1.4, 2.3, 0.9) * sm(12, 20, e) * 0.7); return mix(a, INK, ink * 0.96)
def blocks(seed=20, base=(0.44, 0.40, 0.46), rows=8, cols=5, vary=0.10):
    r = rnd(seed); h = N / rows; a = np.zeros((N, N, 3), np.float32); e = np.full((N, N), 1e3, np.float32); nx = np.zeros((N, N), np.float32); ny = nx.copy()
    for j in range(rows):
        cut = np.sort((np.arange(cols) + r.uniform(-0.2, 0.2, cols) + 0.5 * (j % 2)) * N / cols) % N; cut = np.sort(cut); y0 = j * h; m = (Y >= y0) & (Y < y0 + h)
        for q in range(cols):
            x0 = cut[q]; w = (cut[(q + 1) % cols] - x0) % N; u = (X - x0) % N; k = m & (u < w); c = np.float32(base) * (1 + r.normal(0, vary)) + r.normal(0, 0.012, 3); a[k] = c; d = np.minimum(np.minimum(u, w - u), np.minimum(Y - y0, y0 + h - Y)); cx, cy = np.minimum(u, w - u), np.minimum(Y - y0, y0 + h - Y); rd = np.where((cx < 16) & (cy < 16), 16 - np.hypot(16 - cx, 16 - cy), d); e[k] = rd[k]; nx[k] = (1 - 2 * u / w)[k]; ny[k] = (1 - 2 * (Y - y0) / h)[k]
    wob = noise(seed + 1, 50, oct=3) * 7 - 3.5; e2 = e + wob; a *= (0.86 + 0.28 * noise(seed + 2, 260, oct=5))[..., None]; a = mix(a, a + 0.13, sm(5, 9, e2) * (1 - sm(10, 18, e2)) * sm(0.2, 0.9, np.maximum(nx, ny))); a *= (1 - 0.22 * (1 - sm(6, 26, e2)) * sm(0.2, 0.9, -np.minimum(nx, ny)))[..., None]
    a = mix(a, INK, strokes(seed + 3, 260, 40, 1.0, 0.8, 0.2) * sm(10, 20, e2) * 0.45); a = mix(a, INK, strokes(seed + 4, 40, 90, 1.5, 1.9, 1.2) * 0.6); return mix(a, INK, (1 - sm(1.5, 5.5, e2)) * 0.95)
def planks(seed=40, base=(0.34, 0.20, 0.125), n=6, vary=0.16): # boards that run from side to side
    r = rnd(seed); h = N / n; j = (Y // h).astype(int); v = (Y % h) / h; f = np.float32(base) * (1 + r.normal(0, vary, (n, 1))) + r.normal(0, 0.012, (n, 3)); a = f[j].astype(np.float32); g = noise(seed + 1, 700, 26, 4); a *= (0.80 + 0.40 * g)[..., None]; line = noise(seed + 2, 900, 16, 2); a = mix(a, np.float32(INK) * 1.4, sm(0.60, 0.66, line) * 0.62); a = mix(a, a + 0.09, sm(0.05, 0.10, v) * (1 - sm(0.12, 0.2, v)))
    ink = np.maximum(1 - sm(0.0, 0.035, v), sm(0.965, 0.995, v)); 
    for q in range(n): x = r.uniform(0, N); dx = np.abs((X - x + N / 2) % N - N / 2); ink = np.maximum(ink, (j == q) * (1 - sm(1.5, 4, dx + 2 * noise(seed + 9, 40, oct=2)))); [ink.__setitem__(slice(None), np.maximum(ink, (j == q) * (1 - sm(4, 6.5, np.hypot(np.abs((X - x + N / 2) % N - N / 2) - 16, (v - z) * h))))) for z in (0.28, 0.74)]
    return mix(a, INK, ink * 0.95)
def beam(): return planks(60, (0.215, 0.125, 0.095), 2, 0.10)
def plaster(seed=70, base=(0.66, 0.53, 0.42)):
    a = np.ones((N, N, 3), np.float32) * np.float32(base); a *= (0.80 + 0.36 * noise(seed, 420, oct=5))[..., None]; a = mix(a, (0.46, 0.35, 0.32), sm(0.60, 0.70, noise(seed + 1, 300, oct=5, rough=0.6)) * 0.55); a = mix(a, (0.80, 0.68, 0.54), sm(0.62, 0.72, noise(seed + 2, 200, oct=4)) * 0.45)
    a = mix(a, INK, strokes(seed + 3, 150, 60, 1.1, 0.8, 0.12) * sm(0.5, 0.62, noise(seed + 1, 300, oct=5, rough=0.6)) * 0.55); return mix(a, INK, strokes(seed + 4, 26, 110, 1.5, 1.7, 1.0) * 0.7)
def roof(seed=80, base=(0.36, 0.22, 0.25)): # rows of rounded tiles; up is up
    r = rnd(seed); rows, cols = 10, 9; h = N / rows; w = N / cols; a = np.zeros((N, N, 3), np.float32); ink = np.zeros((N, N), np.float32)
    col = np.float32(base) * (1 + r.normal(0, 0.16, (rows, cols, 1))) + r.normal(0, 0.014, (rows, cols, 3))
    row = np.floor(Y / h).astype(int); v = Y / h - row; off = (row % 2) * 0.5; u = X / w - off; k = np.floor(u).astype(int); fu = u - k; end = 0.62 + 0.36 * np.sqrt(np.clip(1 - (2 * fu - 1) ** 2, 0, 1)) # where a tile of this row ends
    under = v > end; r2 = (row + 1) % rows; off2 = (r2 % 2) * 0.5; u2 = X / w - off2; k2 = np.floor(u2).astype(int); R_ = np.where(under, r2, row % rows); K_ = np.where(under, k2, k) % cols; a = col[R_, K_].astype(np.float32); d = (end - v) * h; a *= np.where(under, 0.50 + 0.25 * sm(0, 30, -d), 0.86 + 0.22 * v)[..., None]
    a = mix(a, a + 0.12, ~under * sm(5, 9, d) * (1 - sm(9, 16, d)) * sm(0.9, 0.2, fu) * 1.0); a *= (0.84 + 0.30 * noise(seed + 1, 280, oct=5))[..., None]; e = np.minimum(np.abs(d) - 0, np.where(under, 99, np.minimum(fu, 1 - fu) * w + 60 * (v < 0.02))); fu2 = u2 - k2; e2 = np.where(under, np.minimum(fu2, 1 - fu2) * w, 99); ink = np.maximum(1 - sm(2, 5.5, np.abs(d)), 0.9 * (1 - sm(1.2, 3.4, np.where(under, e2, np.where(v < 0.64, np.minimum(fu, 1 - fu) * w, 99)))))
    a = mix(a, INK, strokes(seed + 3, 240, 32, 1.0, 1.35, 0.2) * 0.45); return mix(a, INK, ink * 0.95)
def cloth(seed=90): # white; the colour comes from the thing itself
    a = np.ones((N, N, 3), np.float32) * 0.80; f = noise(seed, 150, 1100, 3); a *= (0.72 + 0.46 * f)[..., None]; a = mix(a, a * 0.55, sm(0.36, 0.28, f) * 0.6); a = mix(a, INK, strokes(seed + 1, 70, 200, 1.4, 1.57, 0.05) * 0.5); return a
def plain(seed=95): a = np.ones((N, N, 3), np.float32) * 0.78; a *= (0.86 + 0.26 * noise(seed, 240, oct=5))[..., None]; return mix(a, INK, strokes(seed + 1, 220, 46, 1.0, 0.8, 0.15) * 0.35)
def flags(seed=110, base=(0.50, 0.43, 0.38)): # big flagstones of many sizes, worn smooth in the middle
    r = rnd(seed); rows = [0]; a = np.zeros((N, N, 3), np.float32); e = np.full((N, N), 1e3, np.float32); nx = np.zeros((N, N), np.float32); ny = nx.copy()
    while rows[-1] < N - 150: rows.append(rows[-1] + int(r.choice((150, 190, 230, 270))))
    rows = [round(q * N / rows[-1]) for q in rows]
    for y0, y1 in zip(rows, rows[1:]):
        cut = [r.uniform(0, 260)]
        while cut[-1] < cut[0] + N - 170: cut.append(cut[-1] + r.uniform(170, 400))
        cut = np.array(cut[:-1] if cut[0] + N - cut[-1] < 150 else cut); m = (Y >= y0) & (Y < y1); h = y1 - y0
        for q in range(len(cut)):
            x0 = cut[q]; w = (cut[(q + 1) % len(cut)] + (N if q == len(cut) - 1 else 0)) - x0; u = (X - x0) % N; k = m & (u < w); a[k] = np.float32(base) * (1 + r.normal(0, 0.10)) + r.normal(0, 0.014, 3); cx, cy = np.minimum(u, w - u), np.minimum(Y - y0, y1 - Y); d = np.where((cx < 22) & (cy < 22), 22 - np.hypot(22 - cx, 22 - cy), np.minimum(cx, cy)); e[k] = d[k]; nx[k] = (1 - 2 * u / w)[k]; ny[k] = (1 - 2 * (Y - y0) / h)[k]
    e2 = e + noise(seed + 1, 60, oct=3) * 9 - 4.5; a *= (0.84 + 0.32 * noise(seed + 2, 330, oct=5))[..., None]; a = mix(a, a + 0.05, sm(20, 60, e2) * noise(seed + 5, 200, oct=3)); a = mix(a, a + 0.13, sm(5, 9, e2) * (1 - sm(10, 20, e2)) * sm(0.2, 0.9, np.maximum(nx, ny))); a *= (1 - 0.26 * (1 - sm(6, 30, e2)) * sm(0.2, 0.9, -np.minimum(nx, ny)))[..., None]
    a = mix(a, INK, strokes(seed + 3, 200, 46, 1.0, 0.8, 0.2) * sm(12, 24, e2) * 0.4); a = mix(a, INK, strokes(seed + 4, 26, 150, 1.7, 1.9, 1.2) * 0.65); return mix(a, INK, (1 - sm(1.5, 6, e2)) * 0.95)
T = dict(cobble=cobble, blocks=blocks, planks=planks, beam=beam, plaster=plaster, roof=roof, cloth=cloth, plain=plain, flags=flags)
for n in WANT or T: save(n, T[n]())
