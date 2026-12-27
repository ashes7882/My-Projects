# The Lamplighter, in three versions. lampa: a gentleman with a lantern for a head. lampb: the smiling sun mask. lampc: the candle king.
import json
from scipy.interpolate import PchipInterpolator as PCH
V = who[-1]; MT = {'v': V}; m_ = lambda n: flat(n, (0.5, 0.5, 0.5), 0.6); COAT, LIN, VEST, TRS, BLK, WHT, GLD, SKN, GLS, PAL, WAX = [m_(n) for n in ('coat', 'lin', 'vest', 'trs', 'blk', 'wht', 'gld', 'glove', 'glass', 'pale', 'wax')]; LAMPM = emit((1, 0.6, 0.2), 2)
def pw(z, v): f = PCH(z, v); return lambda q: f(np.clip(q, z[0], z[-1]))
def curve(P, n=8):
    P = [Vector(v) for v in P]; Q, o = [P[0]] + P + [P[-1]], []
    for i in range(1, len(Q) - 2):
        for k in range(n): t = k / n; o.append(0.5 * ((2 * Q[i]) + (Q[i + 1] - Q[i - 1]) * t + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * t * t + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * t ** 3))
    return o + [P[-1]]
def shell(rx, ry, cx, th, z0, z1, open_, rip=(9, 0.085, 2.0, 108, 30), off=0.0): # a coat: an oval tube, open down the front, with folds towards the hem
    def f(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; a = np.arctan2(y, x - cx(z)); k = 1 + rip[1] * np.sin(rip[0] * a + rip[2] + 0.02 * z) * np.clip((rip[3] - z) / (rip[3] - rip[4]), 0, 1); RX, RY = rx(z) * k + off, ry(z) * k + off; rho = np.sqrt(((x - cx(z)) / RX) ** 2 + (y / RY) ** 2); d = np.abs((rho - 1) * np.minimum(RX, RY) * 0.92) - th; d = np.maximum(d, np.maximum(z - z1, z0 - z)); return np.maximum(d, (open_(z) - np.abs(a)) * RX * 0.8)
    return f
def edge(rx, ry, cx, open_, z0, z1, s, off=0.3, rip=(9, 0.085, 2.0, 108, 30), n=60): # the front edge of that coat
    P = []
    for z in np.linspace(z0, z1, n): a = s * float(open_(z)); k = 1 + rip[1] * math.sin(rip[0] * a + rip[2] + 0.02 * z) * min(1, max(0, (rip[3] - z) / (rip[3] - rip[4]))); P.append((float(cx(z)) + (float(rx(z)) * k + off) * math.cos(a), (float(ry(z)) * k + off) * math.sin(a), float(z)))
    return P
def hem(rx, ry, cx, open_, z, off=0.3, rip=(9, 0.085, 2.0, 108, 30), n=120):
    a0 = float(open_(z)); P = []
    for a in np.linspace(a0, 2 * math.pi - a0, n): aa = a if a < math.pi else a - 2 * math.pi; k = 1 + rip[1] * math.sin(rip[0] * aa + rip[2] + 0.02 * z) * min(1, max(0, (rip[3] - z) / (rip[3] - rip[4]))); P.append((float(cx(z)) + (float(rx(z)) * k + off) * math.cos(aa), (float(ry(z)) * k + off) * math.sin(aa), float(z)))
    return P
def grip(c, ax, r, mat, s=1, k=1.0): # a gloved fist round a pole at c
    c, ax = Vector(c), Vector(ax).normalized(); side = Vector((0, s, 0)); b = ax.cross(side).normalized(); side = b.cross(ax).normalized(); f = lambda p: ellip(p, tuple(c - b * 3.6 * k + side * 0.6), (3.6 * k, 4.4 * k, 4.8 * k)); sc('hand', f, tuple(np.array(c) - 13), tuple(np.array(c) + 13), 0.45, mat)
    for i in range(4): h = (i - 1.5) * 2.35 * k; tb([c + ax * h + (b * math.cos(t) + side * math.sin(t)) * (r + 1.25 * k) for t in np.linspace(-2.6, 1.9, 12)], [1.35 * k] * 11 + [1.0 * k], mat, 14)
    tb([c + ax * 4.2 * k + (b * math.cos(t) + side * math.sin(t)) * (r + 1.3 * k) for t in np.linspace(2.8, 0.6, 9)], [1.6 * k] * 8 + [1.1 * k], mat, 14)
def palm(c, mat, k=1.0, s=1): # an open hand, palm up, fingers curling round something
    c = Vector(c); sc('hand', lambda p: ellip(p, tuple(c), (5.0 * k, 4.2 * k, 2.0 * k)), tuple(np.array(c) - 9), tuple(np.array(c) + 9), 0.4, mat)
    for i in range(4): y = (i - 1.5) * 2.1 * k; tb([c + Vector((3.6 * k, y, 0)), c + Vector((7.4 * k, y * 1.1, 0.4 * k)), c + Vector((9.6 * k, y * 1.05, 2.6 * k)), c + Vector((9.9 * k, y, 4.8 * k))], [1.4 * k, 1.35 * k, 1.2 * k, 0.8 * k], mat, 14)
    tb([c + Vector((-1.5 * k, s * -3.6 * k, 0.4)), c + Vector((1.8 * k, s * -6.2 * k, 2.2 * k)), c + Vector((4.0 * k, s * -5.6 * k, 4.8 * k))], [1.6 * k, 1.5 * k, 0.9 * k], mat, 14)
if V in 'ab':
    H0 = 0 if V == 'a' else 0
    for y, x in ((-10.5, 15), (11.5, -9)): # legs and shoes, weight on the back foot
        sc('leg', lambda p, y=y, x=x: su(caps(p, (0, y * 0.9, 92), (x * 0.75 + 2, y, 50), 8.8, 6.3), caps(p, (x * 0.75 + 2, y, 50), (x, y, 9), 6.3, 4.9), 3), (-16, y - 12, 3), (22, y + 12, 102), 0.7, TRS); sc('shoe', lambda p, y=y, x=x: np.maximum(su(ellip(p, (x + 6.5, y, 3.2), (12.5, 4.6, 3.9)), ellip(p, (x + 0.5, y, 6.5), (5.6, 4.7, 5)), 3), -p[..., 2]), (x - 9, y - 7, -1), (x + 22, y + 7, 14), 0.5, BLK); sc('spat', lambda p, y=y, x=x: np.maximum(ellip(p, (x + 1.2, y, 8.0), (6.6, 5.4, 6.2)), 4.6 - p[..., 2]), (x - 8, y - 7, 3), (x + 9, y + 7, 16), 0.45, WHT)
    sc('vest', lambda p: su(ellip(p * np.array((1, 1, 1)), (0.5, 0, 128), (10.6, 15.6, 21)), ellip(p, (0, 0, 104), (9.8, 13.0, 17)), 7), (-14, -19, 84), (15, 19, 152), 0.8, VEST)
    zs = (24, 60, 92, 110, 134, 150); rx, ry, cx = pw(zs, (27, 20.5, 15.0, 12.4, 14.4, 10.5)), pw(zs, (35, 26.5, 19.0, 15.4, 20.0, 15.5)), pw(zs, (-13, -7.0, -1.5, 0, 0, -0.5)); op = pw((24, 60, 96, 113, 122, 150), (1.75, 1.32, 0.62, 0.13, 0.20, 0.78)); f = shell(rx, ry, cx, 0.9, 24, 150, op); C = 0.01
    if V == 'a': NA, FA = [(0, -19.5, 142), (-7, -40, 122), (10, -49, 137)], [(1, 19.5, 142), (8, 34, 118), (28, 29, 124)]
    else: NA, FA = [(0, -19.5, 142), (-4, -45, 134), (9, -58, 152)], [(1, 19.5, 142), (10, 38, 128), (30, 41, 141)]
    wr = lambda p: 0.55 * np.sin(p[..., 2] * 0.9 + p[..., 0] * 0.5 + p[..., 1] * 0.3)
    def coat(p):
        d = su(f(p), np.maximum(ellip(p, (-0.6, 0, 142.5), (12.6, 21.5, 7.6)), (0.62 - np.abs(np.arctan2(p[..., 1], p[..., 0] + 2))) * 12), 2.5)
        for A in (NA, FA): d = su(d, np.minimum(caps(p, A[0], A[1], 7.4, 5.6), caps(p, A[1], A[2], 5.6, 4.9)) - 0.35 * wr(p), 3.0)
        return d
    sc('coat', coat, (-46, -47, 22), (38, 42, 153), 0.95, COAT); fl = shell(rx, ry, cx, 0.5, 25, 148, lambda z: op(z) + 0.02, off=-1.6); sc('lin', fl, (-44, -40, 23), (30, 40, 150), 0.95, LIN)
    for s in (-1, 1): tb(edge(rx, ry, cx, op, 24.5, 118, s), 0.85, GLD, 10)
    tb(hem(rx, ry, cx, op, 24.8), 0.9, GLD, 10); MT['coat'] = [[float(rx(z)), float(ry(z)), float(cx(z)), z] for z in np.linspace(24, 150, 64)]
    for A in (NA, FA): d = (Vector(A[2]) - Vector(A[1])).normalized(); e = Vector(A[2]); tb([e - d * 5.5, e - d * 0.5], [6.0, 6.9], COAT, 28); tb([e - d * 0.7, e], [7.0, 7.0], GLD, 28); tb([e - d * 1, e + d * 2.6], [4.4, 4.6], WHT, 24)
    def lap(s): # broad lapels
        A_, B_, C_, D_ = [Vector((x, s * y, z)) for x, y, z in ((7.5, 6.0, 152.5), (13.2, 15.5, 139), (15.6, 10.5, 131), (15.4, 2.0, 115))]; return lambda u, t: tuple((A_.lerp(D_, u)).lerp(B_.lerp(C_, min(1, u * 1.6)).lerp(D_, max(0, u * 1.6 - 0.6) / 1.0 if u > 0.375 else 0), t) + Vector((1.0 + 0.6 * math.sin(t * 3), 0, 0)))
    for s in (-1, 1): sheet('lap', lap(s), 30, 12, GLD if V == 'b' else VEST, 0.8, close=False)
    [bal((13.0 - 0.03 * (z - 112) ** 2 * 0.1, 0, z), 1.15, GLD) for z in (99, 105, 111)]; tb([(12.6, -2, 108), (13.4, -7.5, 103), (11.0, -11.5, 107)], 0.42, GLD, 8)
    sc('crav', lambda p: su(ellip(p, (10.6, 0, 144), (4.2, 6.5, 4.0)), ellip(p, (12.6, 0, 135), (2.6, 5.0, 8.0)), 2.0) - 0.4 * np.sin(p[..., 1] * 1.7 + p[..., 2] * 0.25), (4, -9, 124), (19, 9, 152), 0.45, WHT); bal((14.8, 0, 143.5), 1.9, GLD)
    sc('neck', lambda p: caps(p, (0, 0, 146), (1.5, 0, 158), 6.0, 5.4), (-8, -8, 144), (10, 8, 162), 0.6, WHT); sc('colr', lambda p: np.maximum(np.maximum(np.abs(np.hypot(p[..., 0] - 0.5, p[..., 1] * 0.92) - (8.4 + 0.22 * (p[..., 2] - 148))) - 0.6, np.maximum(p[..., 2] - 158, 147 - p[..., 2])), (0.75 - np.abs(np.arctan2(p[..., 1], p[..., 0]))) * 8), (-14, -15, 146), (13, 15, 159), 0.5, COAT)
    hz = NA[2][2] + 1; PX, PY = NA[2][0] + 6.2, NA[2][1] - 1.0; ld = Vector((-0.045, -0.075, 1)).normalized(); pp = lambda z: Vector((PX, PY, hz)) + ld * ((z - hz) / ld.z); PM = lambda z: T(pp(z) * C) @ ld.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Sc(C, C, C); PT = 214 if V == 'a' else 232
    tb([pp(0), pp(PT)], 1.4, GLD, 18); [lathe('ring', [(0, -1.5), (2.6, -1.0), (3.1, 0), (2.6, 1.0), (0, 1.5)], GLD, 28, PM(z)) for z in (3, 70, PT - 42, PT - 5)]; grip(pp(hz), ld, 1.4, SKN, -1)
    tp = pp(PT - 12); tb(curve([tp, tp + Vector((-2, -6, 7)), tp + Vector((-4, -13, 6)), tp + Vector((-4.5, -15, -2)), tp + Vector((-3, -10.5, -6))], 8), [1.35] * 20 + list(np.linspace(1.35, 0.4, 13)), GLD, 14); lathe('cup', [(0, 0), (2.4, 0.4), (5.6, 5.0), (6.6, 9.0), (5.6, 9.2), (0, 6.0)], GLD, 32, PM(PT)); [tb([pp(PT + 7) + Vector((6.2 * math.cos(a), 6.2 * math.sin(a), 0)), pp(PT + 14) + Vector((7.6 * math.cos(a), 7.6 * math.sin(a), 0)), pp(PT + 22) + Vector((4.4 * math.cos(a), 4.4 * math.sin(a), 0))], [0.8, 0.8, 0.3], GLD, 8) for a in np.linspace(0, 6.283, 6)[:-1]]; MT['flames'] = [[list(pp(PT + 6.5)), 21.0, 7.6]]
    palm(Vector(FA[2]) + Vector((7.5, 0, 1.6)), SKN, 1.0, 1); vb = Vector(FA[2]) + Vector((11.5, 0, 3.6))
    lathe('vial', [(0, 0), (3.4, 0.2), (4.0, 1.5), (4.0, 8.5), (1.8, 11.2), (1.7, 13.0), (2.2, 13.4), (0, 13.6)], GLS, 32, T(vb * C) @ Sc(C, C, C)); lathe('cork', [(0, 13.2), (1.9, 13.2), (2.1, 16.0), (0, 16.2)], GLD, 24, T(vb * C) @ Sc(C, C, C)); MT['vial'] = [list(vb + Vector((0, 0, 1))), list(vb + Vector((0, 0, 11)))]
n0_ = set(bpy.data.objects)
if V == 'a': # the head: a six-sided street lantern whose roof is a top hat
    B = Vector((2.5, 0, 157)); tl_ = Matrix.Rotation(math.radians(7), 4, 'X') @ Matrix.Rotation(math.radians(6), 4, 'Y'); LM = T(B * C) @ tl_ @ Sc(C * 1.32, C * 1.32, C * 1.24); at = lambda v: list((LM @ Vector(v)) / C); hexa = lambda r, z, k: (r * math.cos(k * math.pi / 3), r * math.sin(k * math.pi / 3), z) # one clear pane towards us
    lathe('lbase', [(0, -1.5), (6.5, -1.5), (8.0, 0.5), (10.6, 1.4), (10.8, 3.4), (9.4, 4.2), (0, 4.2)], GLD, 48, LM); g = lathe('lglass', [(0, 4.0), (9.4, 4.1), (12.8, 27), (0, 27.2)], GLS, 6, LM)
    for k in range(6): tb([at(hexa(10.0, 3.6, k)), at(hexa(13.6, 27.6, k))], 1.05, GLD, 10); tb([at(hexa(13.6, 27.6, k)), at(hexa(13.6, 27.6, k + 1))], 0.95, GLD, 10); tb([at(hexa(10.0, 4.0, k)), at(hexa(10.0, 4.0, k + 1))], 0.9, GLD, 10); bal(at(hexa(14.2, 27.6, k)), 1.7, GLD)
    lathe('brim', [(0, 27.4), (20.5, 26.6), (21.6, 27.6), (20.6, 28.8), (12.6, 30.2), (0, 30.2)], BLK, 72, LM); lathe('hat', [(11.8, 29.6), (11.2, 40), (12.9, 55), (12.6, 56.3), (0, 56.8)], BLK, 64, LM); lathe('band', [(12.0, 30.4), (12.1, 35.2), (11.4, 35.3), (11.4, 30.3)], GLD, 64, LM); tb([at((21.6 * math.cos(a), 21.6 * math.sin(a), 27.7)) for a in np.linspace(0, 6.283, 60)[:-1]], 0.6, GLD, 8, close=True)
    MT['pane'] = [at(hexa(10.0, 4.0, k)) for k in range(6)] + [at(hexa(13.6, 27.4, k)) for k in range(6)]; [setattr(o_, 'name', 'hdglass' if o_.name.startswith('lglass') else 'hd') for o_ in list(bpy.data.objects) if o_ not in n0_]; MT['neck'] = [1.5, 0, 157]; MT['arm'] = [1, 19.5, 142]; MT['pole'] = [list(pp(0)), list(pp(PT))]
    MT['face'] = dict(o=at((0, 0, 0)), x=at((1, 0, 0)), y=at((0, 1, 0)), z=at((0, 0, 1))); MT['smoke'] = at((0, 0, 57))
elif V == 'b': # a golden sun that never stops smiling, under a hat full of candles; and the cloak
    B = Vector((3.0, 0, 173)); LM = T(B * C) @ Matrix.Rotation(math.radians(-14), 4, 'Z') @ Matrix.Rotation(math.radians(-8), 4, 'X') @ Matrix.Rotation(math.radians(5), 4, 'Y') @ Sc(C * 1.34, C * 1.34, C * 1.30); at = lambda v: list((LM @ Vector(v)) / C); LI = np.array(LM.inverted()); loc = lambda p: (np.concatenate([p * C, np.ones(p.shape[:-1] + (1,))], -1) @ LI.T)[..., :3]
    def mask(p): h = loc(p); q = sy(h); d = np.maximum(ellip(h, (0, 0, 0), (10.8, 11.6, 13.2)), 2.0 - h[..., 0]); d = su(d, ellip(q, (8.0, 5.6, -3.2), (3.4, 3.6, 3.2)), 2.0); d = su(d, caps(h, (10.0, 0, 3.6), (13.0, 0, -1.6), 1.3, 1.9), 1.6); d = su(d, ellip(q, (9.4, 4.8, 5.4), (2.0, 4.2, 1.1)), 1.2); d = ss(d, ellip(q, (11.4, 4.7, 2.2), (3.0, 3.1, 1.35)), 0.5); return su(d, ellip(h, (9.4, 0, -10.0), (2.4, 3.0, 2.2)), 1.6)
    c_ = np.array(B); sc('mask', mask, tuple(c_ - 23), tuple(c_ + 23), 0.45, m_('mask')); sc('skull', lambda p: ellip(loc(p), (-2.5, 0, 0), (10.5, 10.6, 12.5)), tuple(c_ - 22), tuple(c_ + 20), 0.7, BLK)
    for k in range(16): a = 2 * math.pi * (k + 0.5) / 16; L = 8.5 if k % 2 else 5.2; r0 = np.array((11.2 * math.sin(a), 12.8 * math.cos(a))); w = 0.17; P = [at((3.0, r0[0] * 1.0 + 12 * w * math.cos(a) * s, r0[1] - 12 * w * math.sin(a) * s)) for s in (-1, 1)] + [at((2.4, r0[0] + L * math.sin(a), r0[1] + L * math.cos(a)))]; P2 = [list(Vector(q) - Vector((1.2, 0, 0))) for q in P]; mesh('ray', [tuple(x * C for x in q) for q in P + P2], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], bpy.data.materials['mask'], smooth=False)
    HM = LM @ Matrix.Translation((-3.0, 0, 10.8)) @ Matrix.Rotation(math.radians(-9), 4, 'Y'); ht = lambda v: list((HM @ Vector(v)) / C); lathe('brim', [(0, 0), (22, -0.8), (23.2, 0.4), (22, 1.6), (12, 2.6), (0, 2.6)], COAT, 72, HM); lathe('hat', [(12.0, 2.2), (11.2, 16), (13.6, 33), (13.2, 34.4), (0, 35)], COAT, 64, HM); lathe('band', [(12.2, 2.8), (12.2, 8.2), (11.4, 8.2), (11.4, 2.7)], BLK, 64, HM)
    for k in range(9): a = 2 * math.pi * k / 9 + 0.2; h_ = (6.0, 8.5, 5.0)[k % 3]; q = Vector((18.2 * math.cos(a), 18.2 * math.sin(a), 1.0)); lathe('cndl', [(0, 0), (2.1, 0), (1.8, 0.8), (1.6, h_), (0, h_ + 0.2)], WAX, 20, HM @ T(q)); MT['flames'].append([ht(q + Vector((0, 0, h_ + 0.4))), 6.6, 2.5])
    MT['eyes'] = [at((11.2, s * 4.7, 2.2)) for s in (-1, 1)]; MT['smile'] = [at((11.0 - 0.10 * y * y, y, -5.0 + 0.085 * y * y)) for y in np.linspace(-6.6, 6.6, 17)]; MT['eyew'] = 3.0
    zc = (6, 50, 100, 134, 149); crx, cry, ccx = pw(zc, (40, 31, 22, 16.5, 11)), pw(zc, (56, 44, 31, 24, 14)), pw(zc, (-17, -10, -5, -2.5, -1.5)); cop = pw((6, 60, 110, 149), (1.50, 1.42, 1.34, 1.05)); rip = (11, 0.085, 0.6, 138, 25); sc('clk', shell(crx, cry, ccx, 0.9, 6, 149, cop, rip), (-64, -66, 4), (36, 66, 151), 1.25, COAT); sc('clin', shell(crx, cry, ccx, 0.5, 7, 147, lambda z: cop(z) + 0.02, rip, -1.8), (-62, -64, 5), (34, 64, 149), 1.25, LIN)
    for s in (-1, 1): tb(edge(crx, cry, ccx, cop, 6.5, 146, s, 0.3, rip), 1.05, GLD, 10)
    tb(hem(crx, cry, ccx, cop, 6.8, 0.3, rip), 1.05, GLD, 10); MT['lamps'] = []
    for s in (-1, 1): # lamps sewn into the lining, in rows
        for i, z in enumerate((28, 46, 64, 82, 100, 118)):
            for j in range(3): a = s * (float(cop(z)) + 0.16 + j * 0.25 + (i % 2) * 0.10); k = 1 + rip[1] * math.sin(rip[0] * a + rip[2] + 0.02 * z) * min(1, max(0, (rip[3] - z) / (rip[3] - rip[4]))); p = [float(ccx(z)) + (float(crx(z)) * k - 5.2) * math.cos(a), (float(cry(z)) * k - 5.2) * math.sin(a), z]; bal(p, 2.6, LAMPM, (1, 1, 1.25)); lathe('cap', [(0, 2.6), (2.4, 2.6), (1.4, 4.6), (0, 4.8)], GLD, 16, T(Vector(p) * C) @ Sc(C, C, C)); MT['lamps'].append(p)
    tb([(10.5, -9.5, 147), (13.5, -4, 142.5), (14.5, 0, 141.4), (13.5, 4, 142.5), (10.5, 9.5, 147)], 1.0, GLD, 10); [bal((10.0, s * 10.2, 147), 2.6, GLD) for s in (-1, 1)]
else: # the candle king: a mountain of wax in a stolen robe
    def body(p): q = sy(p); d = su(ellip(p, (0, 0, 52), (40, 46, 50)), ellip(p, (2, 0, 92), (31, 36, 32)), 16); d = su(d, ellip(p, (4, 0, 122), (20, 24, 16)), 10); d = np.maximum(su(d, ellip(p, (-2, 0, 12), (47, 54, 24)), 16), 0.4 - p[..., 2]); return d - 2.0 * np.sin(np.arctan2(p[..., 1], p[..., 0]) * 13 + 0.02 * p[..., 2]) * np.clip((100 - p[..., 2]) / 75, 0, 1)
    def robe(p): a = np.arctan2(p[..., 1], p[..., 0]); w = np.clip(0.16 + 0.0052 * np.maximum(0, 112 - p[..., 2]), 0, 0.9); return np.maximum(np.maximum(body(p) - 2.4, -(body(p) - 0.6)), np.maximum(np.maximum(p[..., 2] - 121, 2 - p[..., 2]), (w - np.abs(a)) * 32))
    sc('bwax', body, (-54, -60, -1), (52, 60, 142), 1.25, WAX); sc('robe', robe, (-56, -62, 0), (54, 62, 124), 1.15, COAT); sc('pudl', lambda p: ellip(p * np.array((1, 1, 1)), (4, 0, 0), (62 + 5 * np.sin(np.arctan2(p[..., 1], p[..., 0]) * 5 + 1), 66 + 5 * np.sin(np.arctan2(p[..., 1], p[..., 0]) * 7), 3.4)) if 0 else np.maximum((np.hypot((p[..., 0] - 4) / 60, p[..., 1] / 66) - 1 - 0.07 * np.sin(np.arctan2(p[..., 1], p[..., 0]) * 5 + 1) - 0.05 * np.sin(np.arctan2(p[..., 1], p[..., 0]) * 9)) * 40, p[..., 2] - 2.4), (-70, -78, -1), (78, 78, 5), 0.9, WAX)
    for s in (-1, 1):
        P = []
        for z in np.linspace(3, 119, 46):
            a = s * min(0.9, max(0.16, 0.16 + 0.0052 * max(0, 112 - z))); u = Vector((math.cos(a), math.sin(a), 0)); r = 5.0
            for _ in range(60): v = -float(body(np.array([[u.x * r, u.y * r, z]]))[0]); r += max(0.05, v * 0.7) if v > 0 else v * 0.6
            P.append((u.x * (r + 2.0), u.y * (r + 2.0), z))
        tb(P, 3.4, PAL, 18)
    P = [] 
    for a in np.linspace(-2.95, 2.95, 80):
        u = Vector((math.cos(a), math.sin(a), 0)); r = 5.0
        for _ in range(60): v = -float(body(np.array([[u.x * r, u.y * r, 117]]))[0]); r += max(0.05, v * 0.7) if v > 0 else v * 0.6
        P.append((u.x * (r + 2.4), u.y * (r + 2.4), 117 + 3.0 * math.cos(a) * -1))
    tb(P, 6.0, PAL, 20)
    def head(p):
        q = sy(p); d = su(ellip(p, (5, 0, 147), (18.5, 20.5, 19)), ellip(p, (10, 0, 135), (15, 19, 11)), 6); d = su(d, ellip(q, (17, 10, 141), (8, 8, 7)), 3.5); d = su(d, ellip(p, (23.5, 0, 145), (6.0, 4.6, 6.0)), 2.6); d = su(d, ellip(q, (17.5, 8.4, 155.5), (6.5, 6.8, 2.6)), 2.5); d = ss(d, ellip(q, (23.5, 8.2, 150.6), (6.5, 5.0, 3.6)), 1.4); return d
    def drips(p, S): return np.minimum.reduce([caps(p, a, b, r, r * 0.8) for a, b, r in S] + [ball(p, b, r * 1.25) for a, b, r in S])
    HD = [((14, -17, 156), (15.5, -20.0, 134), 2.0), ((6, -20, 158), (6, -22.5, 128), 2.4), ((-4, -20, 156), (-5, -22, 136), 2.1), ((13, 17, 156), (14.5, 20, 138), 2.1), ((21, -12, 158), (22.6, -14.5, 141), 1.5), ((20, 13, 158), (21.5, 15, 146), 1.4), ((-12, -14, 158), (-14, -17, 124), 2.6)]; sc('kead', lambda p: su(head(p), drips(p, HD), 2.4), (-18, -28, 116), (34, 28, 172), 0.6, WAX)
    for s in (-1, 1): tb(curve([(26.5, s * 2.0, 139.5), (28.0, s * 8.5, 135.5), (25.0, s * 16.0, 134.5), (21.0, s * 21.5, 140), (22.5, s * 23.0, 146)], 8), list(np.linspace(3.4, 2.8, 16)) + list(np.linspace(2.8, 0.5, 17)), WAX, 18); bal((21.8, s * 8.3, 150.6), 4.4, LAMPM, (0.7, 1, 0.85))
    lathe('crwn', [(17.5, 158), (18.6, 158.5), (19.4, 168), (18.4, 168.2), (17.0, 158.4)], GLD, 72, T(Vector((4.5, 0, 0)) * C) @ Sc(C, C * 1.08, C)); MT['flames'] = []
    for k in range(9): a = 2 * math.pi * k / 9; h_ = (16, 10, 13)[k % 3]; q = Vector((4.5 + 17.6 * math.cos(a), 19.0 * math.sin(a), 165)); lathe('cndl', [(0, 0), (3.4, 0), (3.1, 1.4), (2.6, h_), (0, h_ + 0.3)], WAX, 24, T(q * C) @ Sc(C, C, C)); MT['flames'].append([list(q + Vector((0, 0, h_ + 0.5))), 12.0, 4.6]); [tb([q + Vector((2.8 * math.cos(b), 2.8 * math.sin(b), h_ - 0.5)), q + Vector((3.2 * math.cos(b), 3.2 * math.sin(b), h_ - 5 - 3 * (j % 2)))], [0.9, 1.1], WAX, 10) for j, b in enumerate((a, a + 1.6, a - 1.5))]
    for k in range(9): a = 2 * math.pi * (k + 0.5) / 9; bal((4.5 + 19.2 * math.cos(a), 20.8 * math.sin(a), 163.2), 1.9, m_('ruby') if k % 2 and 'ruby' not in bpy.data.materials else bpy.data.materials['ruby'] if k % 2 else GLD)
    def arms(p): return su(np.minimum(caps(p, (2, -30, 107), (-2, -60, 96), 13, 10), caps(p, (-2, -60, 96), (15, -74, 112), 10, 8.0)), np.minimum(caps(p, (4, 30, 106), (24, 47, 82), 13, 10), caps(p, (24, 47, 82), (42, 30, 74), 10, 8.0)), 1) - 0.4 * np.sin(p[..., 0] * 0.8 + p[..., 2] * 0.5)
    sc('arms', arms, (-16, -92, 60), (56, 64, 126), 1.0, COAT); [tb([Vector(e) - Vector(d) * 4, Vector(e) + Vector(d) * 1.5], [9.6, 10.2], PAL, 28) for e, d in (((15, -74, 112), (0.62, -0.5, 0.6)), ((42, 30, 74), (0.75, -0.6, -0.25)))]
    PX, PY = 24, -80; tb([(PX, PY, 0), (PX, PY, 176)], 1.9, GLD, 20); grip((PX, PY, 117), (0, 0, 1), 1.9, WAX, -1, 1.35); lathe('snuf', [(11.5, 0), (12.4, 1.2), (8.4, 12), (3.6, 21), (2.2, 25), (0, 27)], GLD, 48, T(Vector((PX, PY, 170)) * C) @ Sc(C, C, C)); lathe('snui', [(0, 9), (11.0, 0.6), (11.6, 0.2)], BLK, 48, T(Vector((PX, PY, 169.6)) * C) @ Sc(C, C, C)); [lathe('ring', [(0, z - 1.8), (3.2, z - 1.2), (3.8, z), (3.2, z + 1.2), (0, z + 1.8)], GLD, 28, T(Vector((PX, PY, 0)) * C) @ Sc(C, C, C)) for z in (4, 80, 166)]; MT['smoke'] = [PX, PY, 197]
    palm((50, 22, 72), WAX, 1.35, 1); MT['spark'] = [56, 22, 84]; MT['eyes'] = [[25.0, s * 8.3, 150.6] for s in (-1, 1)]; MT['smile'] = [[25.6 - 0.02 * y * y, y, 131.8 + 0.022 * y * y] for y in np.linspace(-9, 9, 15)]; MT['eyew'] = 4.6
    bal((36, 0, 98), 1, GLD); [bal((40.6 - 0.0 * z, 0, z), 2.4, GLD) for z in ()]
CAM.update(az=-32, el=6); LIGHT.update(rim=560, key=250); json.dump(MT, open(out + '.cub.json', 'w'))
