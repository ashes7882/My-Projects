# Nim Tarrow: sculpted, rigged and posed. Usage: nim.py move outdir width samples [first last [step]]
import sys, os, time, pickle; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
move, outdir, res, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(outdir, exist_ok=True); ARGS = [int(a) for a in sys.argv[5:]]; sys.argv = ['x', 'nim', 'x', '1', '1']
_s = open(os.path.join(HERE, 'cast3d.py')).read(); _keep = (res, spp); exec(_s[:_s.index("if who == 'rat':")]); res, spp = _keep
_f = open(os.path.join(HERE, 'cast_folk.py')).read(); exec(_f[:_f.index("def knight(P):")]); _h = open(os.path.join(HERE, 'cast_hero.py')).read(); exec(_h[:_h.index("def torso(mat")])
UA, FA = 0.275, 0.25; SH = [Vector((-0.004, 0.158, 1.392)), Vector((-0.004, -0.158, 1.392))]; NECK = Vector((0.012, 0, 1.475)); HS = 1.15; QUICK = bool(os.environ.get('QUICK')); CACHE = os.path.join(HERE, 'nim_quick' if QUICK else 'nim_rig')
def head_f(o): # a grown woman's face: longer jaw, high cheekbones, full mouth, almond eyes
    N, sm, op_ = o.get('nose', 1.0), o.get('smile', 0.3), o.get('open', 0.0)
    def f(p):
        q = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); lop = np.sign(p[..., 0]) * o.get('lop', 0.0)
        d = ellip(p, (0, -1.4, 3.4), (7.1, 9.0, 8.9)); d = su(d, ellip(p, (0, 2.6, -4.0), (5.1, 5.9, 6.1)), 3.2); d = su(d, ball(q, (4.05, 5.35, -1.5 + 0.3 * sm), 2.3), 2.4); d = su(d, caps(q, (1.0, 6.3, -9.4 - op_), (4.15, 0.8, -5.5 - op_ * 0.4), 1.1, 1.3), 2.4); d = su(d, ellip(p, (0, 7.05, -8.9 - op_), (1.6, 1.75, 1.35)), 2.0)
        d = su(d, caps(q, (1.0, 7.75, 2.9), (4.6, 6.35, 3.2), 0.45, 0.4), 1.4); d = ss(d, ellip(q, (3.3, 9.1, 0.25), (2.35, 1.8, 1.65)), 1.2); d = su(d, caps(p, (0, 7.7, 1.4), (0, 9.3, -2.0), 0.36, 0.44 * N), 1.1); d = su(d, ball(p, (0, 9.6, -2.3), 0.74 * N), 0.65); d = su(d, ball(q, (0.72, 8.85, -2.65), 0.46 * N), 0.45); d = ss(d, ellip(q, (0.38, 9.15, -3.1), (0.2, 0.45, 0.2)), 0.18)
        e = np.array((3.3, 6.45, 0.25)); r = q - e; lid = np.abs(np.linalg.norm(r, axis=-1) - 2.02) - 0.17; op = np.abs(r[..., 2] + 0.16 - 0.24 * r[..., 0]) - (1.08 - 0.19 * r[..., 0] ** 2 - o.get('squint', 0.0) * (1 - 0.5 * np.sign(r[..., 2]))); lid = np.maximum(np.maximum(lid, -op), -(r[..., 1] + 0.1)); d = su(d, lid, 0.28)
        cz = 0.45 * sm + lop * np.clip(q[..., 0] / 2, 0, 1); d = su(d, caps(q - np.stack([0 * cz, 0 * cz, cz * np.clip(q[..., 0] / 2, 0, 1)], -1), (0.5, 8.62, -5.05), (2.05, 7.85, -5.32), 0.38, 0.17), 0.4); d = su(d, caps(q - np.stack([0 * cz, 0 * cz, cz * np.clip(q[..., 0] / 2, 0, 1)], -1), (0, 8.5, -6.0 - op_ * 0.9), (1.45, 8.0, -5.85 - op_ * 0.8), 0.55, 0.27), 0.45)
        cut = caps(q - np.stack([0 * cz, 0 * cz, cz * np.clip(q[..., 0] / 2.1, 0, 1)], -1), (0, 9.1, -5.48), (2.5, 7.75, -5.5), 0.085) if op_ < 0.1 else ellip(p, (0, 9.0, -5.6 - op_ * 0.45), (1.75, 3.0, 0.2 + 0.5 * op_)); d = ss(d, cut, 0.14 if op_ < 0.1 else 0.3)
        d = su(d, ellip(q - np.array((7.05, -0.8, -0.6)), (0, 0, 0), (0.85, 1.9, 2.8)), 0.5); d = ss(d, ellip(q, (7.85, -0.4, -0.4), (0.5, 1.1, 1.8)), 0.4); return d
    return f
def body_f(p): # lean and athletic; centimetres, facing +x
    q = sy(p); d = ellip(p, (-0.4, 0, 125), (8.6, 12.4, 15.5)); d = su(d, ellip(q, (5.6, 5.7, 125.6), (4.7, 5.3, 5.2)), 2.6); d = su(d, ellip(p, (0, 0, 108.5), (6.9, 9.6, 12)), 6); d = su(d, ellip(p, (-0.8, 0, 93.5), (9.6, 14.6, 10.5)), 6.5); d = su(d, ellip(q, (-5.0, 6.3, 90), (6.0, 6.9, 7.6)), 4); d = su(d, ball(q, (-0.4, 15.0, 138.6), 4.6), 4.6); d = su(d, caps(p, (-0.6, 0, 139), (1.2, 0, 153), 4.4, 3.95), 3.6); d = su(d, caps(q, (-1.8, 2.5, 148), (-1.4, 14.2, 140.6), 3.1, 3.4), 3.4); d = su(d, ellip(p, (-0.2, 0, 136.5), (6.4, 14.0, 6.6)), 3.5); d = su(d, caps(q, (5.6, 2.2, 139.4), (3.0, 13.2, 141.4), 0.5, 0.6), 1.8); return d
LEGS = lambda p: np.minimum(su(su(caps(p, (-0.8, 8.0, 89), (1.6, 8.6, 50), 8.1, 5.0), caps(p, (1.6, 8.6, 50), (-1.4, 9.6, 10), 4.7, 3.1), 2.4), ellip(p, (-2.3, 9.0, 37), (4.6, 4.3, 9)), 2.5), su(su(caps(p, (-0.8, -8.0, 89), (5.6, -9.6, 51), 8.1, 5.0), caps(p, (5.6, -9.6, 51), (3.2, -11.5, 10), 4.7, 3.1), 2.4), ellip(p, (2.0, -10.4, 38), (4.6, 4.3, 9)), 2.5))
def build():
    G_, cur, seen = {}, ['none'], set()
    def tag(name):
        for o in bpy.context.scene.objects:
            if o.name not in seen: seen.add(o.name); G_.setdefault(cur[0], []).append(o)
        cur[0] = name
    SKB = dict(skin=(0.36, 0.185, 0.105), flush=(0.42, 0.085, 0.06)); SKN = skin(SKB['skin'], SKB['flush'], scale=0.007); HR = hair('nh', 0.93, 0.3, 0.22, 0.12); HSV = hair('ns', 0.02, 0.1, 0.2, 0.1)
    TEAL, CRM, PLUM, COAT, LIN = cloth('teal', (0.006, 0.055, 0.058), (0.018, 0.12, 0.118)), cloth('cream', (0.36, 0.31, 0.24), (0.52, 0.46, 0.37)), leather('plum', (0.022, 0.01, 0.02), (0.06, 0.026, 0.05)), cloth('must', (0.15, 0.062, 0.006), (0.3, 0.135, 0.016)), cloth('lin', (0.008, 0.014, 0.045), (0.016, 0.03, 0.085)); BT, BLK = leather('bt', (0.045, 0.02, 0.012), (0.13, 0.058, 0.028)), leather('bk', (0.01, 0.008, 0.009), (0.035, 0.027, 0.028)); GLS = flat('gls', (0.92, 0.96, 1), 0.03, Transmission_Weight=1.0, IOR=1.1); CK = wood((0.2, 0.12, 0.06))
    def jar(M, s, c, p=6): # a glowing jar, in cm
        J = M @ Sc(s, s, s); a = lathe('jg', [(0, 0), (2.5 * C, 0), (3.0 * C, 0.7 * C), (3.05 * C, 5 * C), (2.1 * C, 6.6 * C), (1.8 * C, 7.1 * C), (2.0 * C, 7.6 * C)], GLS, 40, J, sub=1); lathe('jr', [(1.8 * C, 6.7 * C), (2.2 * C, 6.95 * C), (1.8 * C, 7.2 * C)], GOLD, 32, J); lathe('jc', [(0, 7.0 * C), (1.75 * C, 7.0 * C), (1.95 * C, 8.8 * C), (0, 8.9 * C)], CK, 24, J); o = lathe('jl', [(0, 1.6 * C), (0.7 * C, 2.1 * C), (1.05 * C, 3.3 * C), (0.7 * C, 4.5 * C), (0, 5.2 * C)], emit(c, p), 20, J, sub=1); a.visible_shadow = o.visible_shadow = False
    tag('body'); sc('skin', lambda p: np.maximum(body_f(p), 86 - p[..., 2]), (-14, -22, 85), (14, 22, 156), 0.42, SKN, 2)
    # a cream wrap, and over it a cropped teal waistcoat with an open neck
    sc('wrap', lambda p: np.maximum(shell(body_f(p) - 0.42, 0.6), np.maximum(p[..., 2] - 131.2 + 0.05 * p[..., 1] ** 2 * (p[..., 0] > 0) * 0.4 - 0.35 * np.sin(p[..., 1] * 0.9 + p[..., 2]), 115 - p[..., 2])) + 0.1 * np.sin(p[..., 2] * 2.4 + p[..., 1] * 0.25), (-14, -18, 112), (15, 18, 136), 0.32, CRM)
    vn = lambda p: np.where(p[..., 0] > -1, 1.1 + 0.42 * np.clip(p[..., 2] - 117, 0, 40) - np.abs(p[..., 1]), -9); armh = lambda p: 5.9 - np.sqrt((p[..., 0] * 0.9) ** 2 + ((p[..., 2] - 135.5) * 0.72) ** 2 + (np.clip(16.2 - np.abs(p[..., 1]), 0, 99) * 1.5) ** 2)
    sc('vest', lambda p: np.maximum(np.maximum(shell(body_f(p) - 1.0, 0.75), np.maximum(vn(p), armh(p))), np.maximum(p[..., 2] - np.where(p[..., 0] < -1.5, 138.5, 143), 113.2 + 1.8 * np.exp(-(p[..., 1] / 5) ** 2) * -1.6 * (p[..., 0] > 0) - p[..., 2])), (-15, -21, 108), (16, 21, 146), 0.3, TEAL, 2)
    def on(a, z, off): # a point just off the body, at angle a round it
        d = np.array((math.cos(a), math.sin(a), 0)); r_ = 30.0
        for _ in range(40): r_ -= float(body_f((np.array((0, 0, z)) + d * r_)[None])[0]) * 0.8
        return Vector(np.array((0, 0, z)) + d * (r_ + off))
    for s in (-1, 1): # gold braid down the open edge, and buttons
        P = []
        for z in np.linspace(113, 139, 30):
            y = 1.1 + 0.42 * max(0, z - 117); q = np.array((18.0, s * y, z))
            for _ in range(40): q[0] -= float(body_f(q[None])[0]) * 0.8
            P.append((q[0] + 1.25, q[1], q[2]))
        tb(P, 0.34, GOLD, 8)
    [bal(on(0.0, z, 1.7) + Vector((0, 0, 0)), 0.62, GOLD, (0.6, 1, 1)) for z in (111.5, 114, 116.5)]; tb([on(a, 113.6 - 2.6 * math.exp(-(a / 0.45) ** 2), 1.15) for a in np.linspace(-3.14, 3.14, 90)[:-1]], 0.3, GOLD, 8, close=True)
    def fx(y, z): # the front of the body at this height
        q = np.array((22.0, y, z))
        for _ in range(60): q[0] -= float(body_f(q[None])[0]) * 0.7
        return Vector((q[0] + 0.2, y, z))
    tb([fx(4.6 * t, 135.6 + 10.5 * abs(t) ** 0.8) for t in np.linspace(-1, 1, 41)] + [Vector((4.9 * math.cos(a) - 0.4, 5.0 * math.sin(a), 146.1 + 1.6 * math.sin((a - 1.2) / 3.9 * 3.14))) for a in np.linspace(1.25, 5.03, 30)], 0.15, GOLD, 6, close=True); lathe('coin', [(0, 0), (1.5 * C, 0), (1.55 * C, 0.25 * C), (0, 0.27 * C)], GOLD, 32, T(on(0, 135.4, 0.35) * C) @ RX(72, 'Y'))
    # high trousers, belts, and jars hung from them
    pant = lambda p: su(np.maximum(body_f(p) - 0.45, p[..., 2] - 103.2 - 0.0), LEGS(p) - 0.35, 3.5) + 0.12 * np.sin(p[..., 2] * 0.8 + 2.4 * np.sin(p[..., 1] * 0.4)) * np.exp(-((p[..., 2] - 52) / 9) ** 2); sc('trs', lambda p: np.maximum(pant(p), np.maximum(p[..., 2] - 103.2, 40 - p[..., 2])), (-16, -20, 38), (16, 20, 105), 0.45, PLUM, 2)
    [tb([on(a, z + t * math.sin(a + 0.6), 1.2) for a in np.linspace(0, 6.283, 90)[:-1]], w, BLK if w > 1 else BT, 8, close=True) for z, t, w in ((101.5, 0.3, 1.25), (97, 3.2, 1.05))]; box('bkl', (1.0 * C, 4.0 * C, 3.6 * C), GOLD, T(on(0, 101.5, 2.0) * C), 0.004); box('bk2', (1.2 * C, 2.2 * C, 1.9 * C), BLK, T(on(0, 101.5, 2.0) * C), 0)
    for a, c in ((-0.95, (1, 0.45, 0.08)), (-1.35, (0.1, 0.75, 0.62)), (1.15, (1, 0.2, 0.22))): p = on(a, 97 + 3.2 * math.sin(a + 0.6), 3.4); tb([p + Vector((0, 0, 0.5)), p + Vector((0, 0, -2))], 0.25, BLK); jar(T((p + Vector((0, 0, -11))) * C), 1.0, c, 4)
    # tall boots
    for s, kx, ax, ky, ay in ((1, 1.6, -1.4, 8.6, 9.6), (-1, 5.6, 3.2, 9.6, 11.5)):
        k = lambda z: Vector((kx + (ax - kx) * (50 - z) / 40, s * (ky + (ay - ky) * (50 - z) / 40), z)); sc('boot', lambda p: np.maximum(np.minimum(LEGS(p) - 0.8, su(su(ellip(p, (ax + 7.5, s * (ay + 0.9), 3.1), (9.4, 3.9, 3.0)), caps(p, (ax, s * ay, 11), (ax - 1.5, s * ay, 4), 3.9, 3.1), 2.5), ellip(p, (ax - 3.0, s * ay, 2.0), (2.9, 2.7, 2.9)), 1.2)), np.maximum(p[..., 2] - 46, -p[..., 2])) + (s * p[..., 1] < 0) * 9 + 0.1 * np.sin(p[..., 2] * 1.2 + np.sin(p[..., 1])), (ax - 11, s * ay - 9, -0.5), (ax + 20, s * ay + 9, 48), 0.4, BT, 2); c_ = k(45); lathe('cf', [(5.3 * C, -1 * C), (6.3 * C, -0.4 * C), (6.9 * C, 3.4 * C), (6.2 * C, 3.6 * C), (5.2 * C, 1 * C)], BT, 44, T((c_ + Vector((-0.3, 0, 0))) * C), sub=1); [tb([k(z) + Vector((r_ * math.cos(a) - 0.6, r_ * math.sin(a), 0.7 * math.sin(a))) for a in np.linspace(0, 6.28, 40)[:-1]], 0.55, BLK, 8, close=True) for z, r_ in ((14, 4.3), (30, 5.7))]
    # the coat: off the shoulders, caught at the elbows, lined with midnight and jars
    def coat(u, t): a = (t - 0.5) * (3.7 + 0.5 * u); w = 15.5 + 9.5 * u ** 0.8 + 3.5 * math.sin(min(1, u * 5) * 1.57); return (-(w * 0.86) * math.cos(a) - 1.5 + 1.8 * u * fold(a * 1.6, 1) - 3 * u, (w * 1.12) * math.sin(a) + 1.6 * u * fold(a * 1.6 + 1, 2), 124 - 5 * math.cos(a) * (1 - u) + 6 * abs(math.sin(a)) * (1 - u) * 0 - 104 * u + 2.5 * abs(t - 0.5) * 2 * (1 - u))
    sheet('coat', coat, 46, 80, COAT, 0.7, LIN, close=False); [tb([Vector(coat(u, t)) for u in np.linspace(0, 1, 46)], 0.6, BT, 8) for t in (0.002, 0.998)]; tb([Vector(coat(0.0, t)) for t in np.linspace(0, 1, 60)], 1.5, COAT, 12); tb([Vector(coat(1.0, t)) for t in np.linspace(0, 1, 90)], 0.55, BT, 8)
    for t in (0.07, 0.14, 0.86, 0.93):
        for u in (0.2, 0.38, 0.56): a, b = Vector(coat(u, t)), Vector(coat(u, t + (0.02 if t < 0.5 else -0.02))); n_ = Vector((0.75, -0.6 if t > 0.5 else 0.6, 0)).normalized(); jar(T((a + n_ * 3.4 + Vector((0, 0, -5))) * C), 0.8, [(1, 0.45, 0.08), (0.1, 0.75, 0.62), (0.5, 0.26, 1), (1, 0.2, 0.22), (1, 0.62, 0.16)][int(rng.integers(5))], 4)
    # heads: a sly half-smile, a shout, a sober look
    for v, o in list((('A', dict(smile=0.95, lop=0.2, squint=0.1, brow=0.03)), ('B', dict(smile=0.5, open=1.5, brow=0.03)), ('C', dict(smile=-0.1, squint=0.03, brow=-0.06))))[:1 if QUICK else 3]:
        tag('head' + v); H, f = build_head(dict(**SKB, eye=((0.4, 0.2, 0.035), (0.16, 0.06, 0.01)), browm=HR, nose=0.92, lips=[((x * C, 0.086 - abs(x) * 0.004, z), 0.0098) for x in (0, 0.9, -0.9, 1.6, -1.6) for z in (-0.051, -0.0605)] * 2, lash=1.05, lashn=300, bw=0.105, brr=0.03, **o), (0, 0, 0), (0, 0, 0), 1.0)
        if v == 'B': sculpt('tth', lambda p: np.maximum(ellip(p, (0, 5.4, -5.5), (2.3, 2.9, 0.75)), -5.75 - p[..., 2] * 1), (-3, 2, -7), (3, 9, -4), 0.12, FANG, H, C, 1); sculpt('gul', lambda p: ellip(p, (0, 4.6, -6.6), (2.1, 2.4, 1.5)), (-3, 2, -9), (3, 7.5, -4.5), 0.14, flat('gul', (0.1, 0.01, 0.012), 0.5), H, C, 1)
    tag('head'); f = head_f(dict(smile=0.3)); H = SWAP.copy()
    PART = 2.2 # a side parting, a sharp chin-length bob, one silver streak
    fl = lambda q, t, c: np.stack([np.where(q[:, 0] > PART, 1.0, -1.0) * (0.95 - 0.9 * t) + np.where(q[:, 1] < -4, 0.1 * q[:, 0], 0) * 0.3 + 0.22 * np.sin(c * 40) * t, np.where(q[:, 1] > 3, 0.32 - 0.62 * t, -0.18 + 0.36 * t) + 0.16 * np.cos(c * 51) * t, -0.3 - 1.25 * t + 0 * q[:, 0]], -1)
    ln = lambda p: np.clip(12.5 + 0.95 * (p[:, 2] - 1) + 1.6 * (p[:, 1] < 0) - 0.12 * np.abs(p[:, 0] - PART), 8.5, 24); HL = lambda p: HAIRLINE(p) & ~((p[:, 1] > 1.8) & (p[:, 2] > 5.0)); CAP = lambda p: np.where(p[..., 1] > 1.2, 7.0 + 0.0 * p[..., 0], -3.5 + 3.0 * np.clip(p[..., 1] + 2, 0, 3.2)) - p[..., 2]; sculpt('cap', lambda p: np.maximum(shell(f(p) - 0.16, 0.6), np.maximum(CAP(p), p[..., 1] - 6.9)), (-9.6, -12, -6), (9.6, 9, 13.5), 0.2, flat('cap', (0.008, 0.006, 0.007), 0.6), H, C, 1); comb(f, H, 34000, ln, fl, HR, HL, 230, (0.35, 1.7), 0.5, 0.72, 0.05, 20, 0.1)
    SW = lambda q, t, c: np.stack([np.where(q[:, 0] > PART, 1.0, -1.0) * np.where(np.abs(q[:, 0]) > 6.4, 0.12, 1.25), np.where(np.abs(q[:, 0]) > 6.0, -0.1, 0.42 - 0.9 * t), np.where(np.abs(q[:, 0]) > 5.6, -1.5, 0.28 - 1.1 * t)], -1); comb(f, H, 14000, lambda p: 15.5 + 0.7 * np.abs(p[:, 0] - PART) * -1 + 0 * p[:, 0], SW, HR, lambda p: (p[:, 2] > 5.8) & (p[:, 1] > 1.4) & (p[:, 1] < 5.7) & (np.abs(p[:, 0] - PART) > 0.03) & ~((p[:, 1] > 5.0) & (np.abs(p[:, 0]) < 1.4)), 130, (0.7, 1.7), 0.5, 0.72, 0.05, 22, 0.08)
    comb(f, H, 2300, lambda p: 19.0 + 0 * p[:, 0], SW, HSV, lambda p: (p[:, 2] > 7.2) & (p[:, 1] > 3.8) & (p[:, 1] < 6.8) & (p[:, 0] < PART - 0.6) & (p[:, 0] > PART - 2.6), 5, (1.9, 2.4), 1.0, 0.9, 0.05, 20, 0.08)
    for s in (-1, 1): tb([(s * 7.9 + 0.2 * math.sin(a), -0.5 + 1.75 * math.cos(a), -5.3 + 1.75 * math.sin(a)) for a in np.linspace(0, 6.28, 36)[:-1]], 0.2, GOLD, 8, M=H, close=True)
    # arms, each modelled down +z from its own joint: bare to the elbow, then the coat sleeve and a glove
    for i in (0, 1):
        tag('ua%d' % i); sculpt('uarm', lambda p: su(su(caps(p, (0, 0, -0.5), (0, 0, UA * 100), 3.7, 3.0), ellip(p, (0, 0, 3.5), (4.3, 4.3, 6)), 2), ellip(p, (0.7, 0, 13), (3.5, 3.3, 6)), 2), (-7, -7, -7), (7, 7, UA * 100 + 6), 0.36, SKN, None, C, 2)
        tag('fa%d' % i); L_ = FA * 100; sculpt('farm', lambda p: su(caps(p, (0, 0, 0), (0, 0, L_ + 1), 3.0, 2.15), ellip(p, (0.4, 0, 6), (3.3, 3.2, 6.5)), 2), (-6, -6, -5), (6, 6, L_ + 5), 0.34, SKN, None, C, 2); sl = lambda u, a: ((4.6 + 1.7 * u + 0.5 * fold(a, u * 3) * (0.4 + u)) * math.cos(a), (4.6 + 1.7 * u + 0.5 * fold(a, u * 3) * (0.4 + u)) * math.sin(a), -4 + 15 * u + 0.5 * math.sin(a * 3)); sheet('slv', sl, 18, 70, LIN, 0.6, COAT); [tb([(Vector(sl(u, a)) * 1.0) for a in np.linspace(0, 6.28, 70)[:-1]], w, m, 8, close=True) for u, w, m in ((0.0, 0.9, COAT), (0.86, 0.45, BT), (1.0, 0.6, COAT))]; lathe('glv', [(2.6 * C, (L_ - 7) * C), (3.0 * C, (L_ - 6.4) * C), (2.75 * C, (L_ - 1) * C), (2.7 * C, (L_ + 1) * C)], BLK, 40, sub=1); [tb([(2.85 * math.cos(a), 2.85 * math.sin(a), L_ - z) for a in np.linspace(0, 6.28, 34)[:-1]], 0.3, GOLD if z == 5.6 else BT, 8, close=True) for z in (5.6, 3.4)]
    _m = open(os.path.join(HERE, 'moth.py')).read(); oh = _m[_m.index("    def ohand(p):"):_m.index("    sculpt('open', ohand")]; ns = dict(globals()); exec('\n'.join(l[4:] for l in oh.split('\n')), ns); ohand = ns['ohand']; gl = lambda p: np.maximum(ohand(p) - 0.0012, p[..., 2] - 0.108 + 0.0)
    for n, m_ in (('hl', -1), ('hr', 1)): tag(n); K = Sc(0.9, 0.9 * m_, 0.9); sculpt('hand', ohand, (-0.04, -0.075, -0.06), (0.09, 0.1, 0.2), 0.0021, SKN, K, 1, 1); sculpt('glh', gl, (-0.04, -0.08, -0.06), (0.09, 0.1, 0.12), 0.0021, BLK, K, 1, 1)
    def grip(p): # fingers wrapped round a jar whose axis is +y, palm toward +x
        d = su(ellip(p, (0, 0, 0.045), (0.0165, 0.038, 0.045)), caps(p, (0, 0, -0.03), (0, 0, 0.03), 0.024, 0.026), 0.02)
        for k, y in enumerate((0.029, 0.0095, -0.0105, -0.029)):
            pr = None
            for a0, a1, r_ in ((0.0, 0.75, 0.0095), (0.75, 1.5, 0.0088), (1.5, 2.15, 0.0076)): R_ = 0.044; c0 = lambda a: (0.034 - R_ * math.cos(a), y, 0.086 + R_ * math.sin(a) - 0.0 * abs(k - 1.5)); c = caps(p, c0(a0), c0(a1), r_, r_ * 0.93); pr = c if pr is None else su(pr, c, 0.004)
            d = su(d, pr, 0.007)
        return su(d, su(caps(p, (0.004, 0.026, 0.02), (0.03, 0.05, 0.05), 0.014, 0.0105), caps(p, (0.03, 0.05, 0.05), (0.066, 0.047, 0.078), 0.0102, 0.0078), 0.005), 0.012)
    for n, m_ in (('gl', -1), ('gr', 1)): tag(n); K = Sc(0.9, 0.9 * m_, 0.9); sculpt('grp', grip, (-0.05, -0.06, -0.06), (0.1, 0.08, 0.15), 0.002, SKN, K, 1, 1); sculpt('grg', lambda p: np.maximum(grip(p) - 0.0012, p[..., 2] - 0.098), (-0.05, -0.06, -0.06), (0.1, 0.08, 0.12), 0.002, BLK, K, 1, 1)
    tag('jar'); jar(T((0, 0, -3.6 * C)), 1.05, (1, 0.5, 0.1), 9); tag('fly')
    bal((0, 0, 0), 0.62, emit((1, 0.72, 0.25), 22), (0.8, 0.8, 1.5)); [sheet('fw', lambda u, t, s=s: (s * (0.3 + 2.0 * u), (t - 0.5) * 1.1 * math.sin(math.pi * min(1, u + 0.12)), 0.5 + 1.1 * u), 6, 5, flat('fwg', (0.9, 0.8, 0.6), 0.2, Transmission_Weight=0.6), 0.05, close=False) for s in (-1, 1)]
    tag('end'); names = {}
    for g, obs in G_.items():
        if g in ('none', 'end'): continue
        e = bpy.data.objects.new('E_' + g, None); bpy.context.scene.collection.objects.link(e); e.rotation_mode = 'QUATERNION'; names[g] = (e.name, [o.name for o in obs])
        for o in obs: o.parent = e
    pickle.dump(names, open(CACHE + '.pkl', 'wb')); bpy.ops.wm.save_as_mainfile(filepath=CACHE + '.blend', compress=False); print('built', round(time.time() - T0), 's', flush=True)
if not os.path.exists(CACHE + '.blend'): build(); clear()
bpy.ops.wm.open_mainfile(filepath=CACHE + '.blend'); D_ = pickle.load(open(CACHE + '.pkl', 'rb')); E = {g: bpy.data.objects[n] for g, (n, _) in D_.items()}; PARTS = {g: [bpy.data.objects[n] for n in v] for g, (_, v) in D_.items()}
exec(open(os.path.join(HERE, 'nim_moves.py')).read())
