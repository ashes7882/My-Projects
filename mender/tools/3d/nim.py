# Nim Tarrow: sculpted, rigged and posed. Usage: nim.py move outdir width samples [first last [step]]
import sys, os, time, pickle; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
move, outdir, res, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(outdir, exist_ok=True); ARGS = [int(a) for a in sys.argv[5:]]; sys.argv = ['x', 'nim', 'x', '1', '1']
_s = open(os.path.join(HERE, 'cast3d.py')).read(); _keep = (res, spp); exec(_s[:_s.index("if who == 'rat':")]); res, spp = _keep
_f = open(os.path.join(HERE, 'cast_folk.py')).read(); exec(_f[:_f.index("def knight(P):")]); _h = open(os.path.join(HERE, 'cast_hero.py')).read(); exec(_h[:_h.index("def torso(mat")])
UA, FA = 0.275, 0.25; SH = [Vector((-0.006, 0.139, 1.39)), Vector((-0.006, -0.139, 1.39))]; NECK = Vector((0.012, 0, 1.475)); HS = 1.15; QUICK = bool(os.environ.get('QUICK')); CACHE = os.path.join(HERE, 'nim_quick' if QUICK else 'nim_rig')
EC, ER = np.array((3.3, 5.8, 0.0)), 2.5 # eyes: large and set wide
LIDU = lambda u: 0.18 * u + 1.55 - 0.17 * u * u - 0.02 * u ** 3 # upper lid, across the eye
LIDL = lambda u: 0.18 * u - 1.2 + 0.165 * u * u
def head_f(o): # heart-shaped: full cheeks, small soft chin, little nose
    sm, op_ = o.get('smile', 0.4), o.get('open', 0.0)
    def f(p):
        q = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1)
        d = ellip(p, (0, -1.4, 3.4), (7.2, 9.0, 8.8)); d = su(d, ellip(p, (0, 2.7, -3.2), (5.0, 5.9, 5.7)), 3.4); d = su(d, ball(q, (3.45, 5.4, -2.25 + 0.55 * sm), 2.8), 2.6); d = su(d, ellip(p, (0, 6.55, -8.0 - op_), (1.45, 1.75, 1.35)), 2.6); d = su(d, ellip(q, (2.1, 3.2, -6.4 - op_ * 0.5), (1.7, 3.0, 1.8)), 2.6)
        d = ss(d, ellip(q, (3.4, 9.5, 0.2), (3.0, 1.95, 2.3)), 1.8)
        d = su(d, caps(p, (0, 7.65, 1.2), (0, 8.85, -1.75), 0.3, 0.36), 1.2); d = su(d, ball(p, (0, 9.25, -2.1), 0.56), 0.7); d = su(d, ball(q, (0.6, 8.6, -2.35), 0.36), 0.5); d = ss(d, ellip(q, (0.33, 8.95, -2.72), (0.16, 0.38, 0.15)), 0.14)
        e = q - EC; lid = np.abs(np.linalg.norm(e, axis=-1) - (ER + 0.16)) - 0.15; u = np.clip(e[..., 0], -2.4, 2.6); sq = o.get('squint', 0.0); lid = np.maximum(np.maximum(lid, np.minimum(e[..., 2] - (LIDL(u) + sq * 0.6), (LIDU(u) - sq) - e[..., 2]) * 1.0), -(e[..., 1] + 0.2)); d = su(d, lid, 0.3)
        lift = (0.72 * sm + o.get('lop', 0.0) * np.sign(p[..., 0])) * np.clip(q[..., 0] / 2.2, 0, 1.2) ** 1.6; z = p[..., 2] - lift; w = np.stack([q[..., 0], q[..., 1], z], -1)
        d = su(d, caps(w, (0.5, 8.0, -4.75), (2.15, 7.05, -5.1), 0.36, 0.14), 0.45); d = su(d, caps(w, (0, 7.95, -5.75 - op_ * 0.85), (1.6, 7.35, -5.6 - op_ * 0.7), 0.52, 0.22), 0.5); d = ss(d, caps(w, (0, 8.55, -5.2), (2.75, 6.75, -5.2), 0.075) if op_ < 0.1 else ellip(w, (0, 8.4, -5.25 - op_ * 0.42), (1.6, 2.8, 0.16 + 0.48 * op_)), 0.12 if op_ < 0.1 else 0.28)
        d = su(d, ellip(q - np.array((7.05, -0.8, -0.4)), (0, 0, 0), (0.8, 1.7, 2.5)), 0.5); d = ss(d, ellip(q, (7.8, -0.4, -0.3), (0.45, 1.0, 1.6)), 0.4); return d
    return f
def surf_y(f, x, z, y=11.0): # the skin in front of the face at (x, z)
    q = np.array((x, y, z), float)
    for _ in range(26): q[1] -= float(f(q[None])[0]) * 0.8
    return q
def make_face(o, SKN): # head, eyes, lips, lashes and brows; everything in the head's own space
    f = head_f(o); H = SWAP.copy(); sm, op_, sq = o.get('smile', 0.4), o.get('open', 0.0), o.get('squint', 0.0); sculpt('face', f, (-9.4, -11.5, -12), (9.4, 11, 13), 0.12, SKN, H, C, 2)
    LIP = flat('lips', (0.36, 0.085, 0.08), 0.42, Subsurface_Weight=0.25, Subsurface_Scale=0.004, Coat_Weight=0.12, Coat_Roughness=0.35)
    def lipf(p):
        ax = np.abs(p[..., 0]); z = p[..., 2] - (0.72 * sm + o.get('lop', 0.0) * np.sign(p[..., 0])) * np.clip(ax / 2.2, 0, 1.2) ** 1.6; up = -4.34 - 0.13 * np.exp(-(ax / 0.3) ** 2) - 0.21 * np.clip(ax - 0.45, 0, 9) ** 1.45; lo = -6.25 - op_ * 0.95 + 0.2 * ax ** 1.9; return np.maximum(np.maximum(np.abs(f(p) - 0.0) - 0.055, np.maximum(z - up, lo - z) * 0.8), 5.5 - p[..., 1])
    sculpt('lip', lipf, (-3.0, 5.4, -8.6), (3.0, 9.2, -3.2), 0.055, LIP, H, C, 3)
    BR, LN = flat('brw', (0.018, 0.011, 0.01), 0.6), flat('lnr', (0.008, 0.005, 0.006), 0.4); m = iris((0.36, 0.145, 0.028), (0.085, 0.028, 0.008)); next(n for n in m.node_tree.nodes if n.type == 'MATH').inputs[1].default_value = 45; cr_ = next(n for n in m.node_tree.nodes if n.type == 'VALTORGB').color_ramp.elements; cr_[1].position = 0.17; cr_[2].position = 0.21; WH = emit((1, 1, 1), 3.2); ls = []
    for s in (-1, 1):
        look = Vector((-s * 0.02 + o.get('gaze', 0), 1, -0.02)).normalized(); e = bal((0, 0, 0), 1.27, m); e.matrix_world = H @ T(Vector((s * EC[0], EC[1], EC[2])) * C) @ Vector((0, 0, 1)).rotation_difference(look).to_matrix().to_4x4() @ Sc(ER / 1.27, ER / 1.27, ER / 1.27)
        g = lambda u, w, k=0.12: (s * (EC[0] + u), EC[1] + math.sqrt(max(0.05, (ER + 0.22 + k) ** 2 - u * u - w * w)), EC[2] + w); bal((0, 0, 0), 0.24, WH).matrix_world = H @ T(Vector((s * EC[0] - 0.45, EC[1] + ER - 0.02, EC[2] + 0.62)) * C) @ Sc(1, 0.25, 1)
        U_ = np.linspace(-2.0, 2.2, 26); P = [g(u, LIDU(u) - sq - 0.02) for u in U_]; tail = P[-1]; tb(P + [(tail[0] + s * 0.42, tail[1] - 0.3, tail[2] + 0.34), (tail[0] + s * 0.72, tail[1] - 0.6, tail[2] + 0.62)], [0.04 + 0.12 * (i / 25) ** 0.9 for i in range(26)] + [0.09, 0.012], LN, 10, M=H) # winged line
        tb([g(u, LIDL(u) + sq * 0.6 + 0.0, 0.0) for u in np.linspace(-0.6, 1.95, 14)], [0.012 + 0.035 * i / 13 for i in range(14)], LN, 6, M=H); tb([g(u, LIDU(u) - sq + 0.5 - 0.05 * u * u, -0.02) for u in np.linspace(-1.5, 1.95, 16)], [0.045 * math.sin(3.14 * (i + 0.5) / 16) + 0.006 for i in range(16)], flat('crease', (0.13, 0.05, 0.035), 0.8), 6, M=H)
        for i in range(150): u = U(-1.2, 2.15); w = LIDU(u) - sq; p0 = Vector(g(u, w)); L_ = (0.42 + 0.32 * (u + 1.2) / 3.2) * U(0.75, 1.1); ls.append([p0 + Vector((s * (0.3 * u + 0.18) * t * L_, 0.62 * t * L_, (-0.02 * t + 0.95 * t * t) * L_)) for t in (0, 0.33, 0.66, 1)])
        for i in range(34): u = U(0.4, 1.95); p0 = Vector(g(u, LIDL(u) + sq * 0.6, 0.0)); L_ = 0.24 * U(0.7, 1.1); ls.append([p0 + Vector((s * 0.35 * u * t * L_, 0.7 * t * L_, -0.7 * t * t * L_)) for t in (0, 0.33, 0.66, 1)])
        B = []; bz = o.get('browz', 0) * (1.25 if s > 0 else 0.5) # slender arched brows
        for t in np.linspace(0, 1, 18): x = 1.5 + 3.95 * t; q = surf_y(f, s * x, 3.05 + bz + 0.85 * math.sin(t * 2.2) - 0.35 * t); B.append((q[0], q[1] + 0.015, q[2]))
        tb(B, [0.06 + 0.31 * math.sin(min(1, t * 3.2) * 1.57) * (1 - t ** 1.7) for t in np.linspace(0, 1, 18)], BR, 10, M=H, flat=0.6)
    strands('lash', np.array([[list(v) for v in r_] for r_ in ls]) * C, 0.03 * C, 0.006 * C, LN, H); return H, f
def body_f(p): # lean and athletic; centimetres, facing +x
    q = sy(p); d = ellip(p, (-0.4, 0, 124.5), (8.0, 11.3, 15.5)); d = su(d, ellip(q, (5.4, 5.3, 125.4), (4.9, 5.2, 5.3)), 2.6); d = su(d, ellip(p, (0, 0, 108.5), (6.3, 8.5, 12)), 6); d = su(d, ellip(p, (-0.8, 0, 93.5), (9.4, 14.3, 10.5)), 6.5); d = su(d, ellip(q, (-5.0, 6.3, 90), (6.0, 6.9, 7.6)), 4); d = su(d, ball(q, (-0.6, 12.9, 138.6), 3.7), 4.4); d = su(d, caps(p, (-0.8, 0, 139), (1.0, 0, 154), 3.6, 3.05), 3.2); d = su(d, caps(q, (-1.6, 2.0, 146.5), (-1.2, 12.2, 140.2), 1.7, 2.7), 3.2); d = su(d, ellip(p, (-0.4, 0, 136.0), (5.7, 12.2, 6.2)), 3.2); d = su(d, caps(q, (4.7, 1.9, 139.2), (2.3, 11.6, 141.0), 0.42, 0.5), 1.8); return d
LEGS = lambda p: np.minimum(su(su(caps(p, (-0.8, 8.0, 89), (1.6, 8.6, 50), 8.1, 5.0), caps(p, (1.6, 8.6, 50), (-1.4, 9.6, 10), 4.7, 3.1), 2.4), ellip(p, (-2.3, 9.0, 37), (4.6, 4.3, 9)), 2.5), su(su(caps(p, (-0.8, -8.0, 89), (5.6, -9.6, 51), 8.1, 5.0), caps(p, (5.6, -9.6, 51), (3.2, -11.5, 10), 4.7, 3.1), 2.4), ellip(p, (2.0, -10.4, 38), (4.6, 4.3, 9)), 2.5))
def build():
    G_, cur, seen = {}, ['none'], set()
    def tag(name):
        for o in bpy.context.scene.objects:
            if o.name not in seen: seen.add(o.name); G_.setdefault(cur[0], []).append(o)
        cur[0] = name
    SKB = dict(skin=(0.4, 0.215, 0.128), flush=(0.42, 0.15, 0.1)); SKN = skin(SKB['skin'], SKB['flush'], spots=tuple(((s_ * 0.043, 0.06, -0.022), 0.03) for s_ in (-1, 1)), scale=0.008); [setattr(n.inputs['Strength'], 'default_value', n.inputs['Strength'].default_value * 0.22) for n in SKN.node_tree.nodes if n.type == 'BUMP']; bs_ = next(n for n in SKN.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); [SKN.node_tree.links.remove(l_) for l_ in list(bs_.inputs['Roughness'].links)]; bs_.inputs['Roughness'].default_value = 0.52; bs_.inputs['Specular IOR Level'].default_value = 0.35; HR = hair('nh', 0.88, 0.45, 0.2, 0.1); HSV = hair('ns', 0.02, 0.1, 0.2, 0.1)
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
    tb([fx(4.6 * t, 135.6 + 10.5 * abs(t) ** 0.8) for t in np.linspace(-1, 1, 41)] + [Vector((4.0 * math.cos(a) - 0.4, 4.1 * math.sin(a), 146.6 + 1.6 * math.sin((a - 1.2) / 3.9 * 3.14))) for a in np.linspace(1.25, 5.03, 30)], 0.15, GOLD, 6, close=True); lathe('coin', [(0, 0), (1.5 * C, 0), (1.55 * C, 0.25 * C), (0, 0.27 * C)], GOLD, 32, T(on(0, 135.4, 0.35) * C) @ RX(72, 'Y'))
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
    # heads: a warm sly smile, a shout, a sober look
    for v, o in [('A', dict(smile=0.95, lop=0.12, squint=0.32, browz=0.12)), ('B', dict(smile=0.35, open=1.35, browz=0.35)), ('C', dict(smile=0.05, squint=0.05, browz=0.05))][:1 if QUICK else 3]:
        tag('head' + v); H, f = make_face(o, SKN)
        if v == 'B': sculpt('tth', lambda p: np.maximum(ellip(p, (0, 5.0, -5.2), (2.2, 2.9, 0.7)), -5.5 - p[..., 2]), (-3, 1.5, -7), (3, 9, -4), 0.12, FANG, H, C, 1); sculpt('gul', lambda p: ellip(p, (0, 4.3, -6.3), (2.0, 2.4, 1.4)), (-3, 1.5, -9), (3, 7.5, -4.5), 0.14, flat('gul', (0.1, 0.01, 0.012), 0.5), H, C, 1)
    tag('head'); f = head_f(dict(smile=0.4)); H = SWAP.copy(); PART = 1.7; K1 = 100.0 / (HS * 100)
    tobody = lambda p: np.stack([p[..., 1] * HS + 2.8 + NECK.x * 100, -p[..., 0] * HS, p[..., 2] * HS + 11.5 + NECK.z * 100], -1); fall = lambda p: np.minimum(f(p), (body_f(tobody(p)) - 1.9) / HS)
    def mane(n, L, mat, root, clumps, off, cl, k=30, wave=0.5, r0=0.042, away=0.0, back=0.0, front=False, drop=5.2, sweep=0): # long hair: combed from the parting, over the crown, then down past the shoulders
        p, _ = surf(n, ((-9, -12, -8), (9, 9, 13)), root, f); idx = rng.choice(len(p), min(clumps, len(p)), replace=False); near = np.concatenate([idx[np.argmin(((p[a:a + 2000, None] - p[idx][None]) ** 2).sum(-1), 1)] for a in range(0, len(p), 2000)]); cu = rng.uniform(0, 1, len(p)); c = cu[near]; lay = off[0] + (off[1] - off[0]) * (0.8 * c + 0.2 * rng.uniform(0, 1, len(p))); ln = L * (0.86 + 0.2 * c) * rng.uniform(0.95, 1.04, len(p)); q = p.copy(); path = np.zeros((len(p), k, 3)); path[:, 0] = q; dr = None; side = np.where(p[:, 0] > PART, 1.0, -1.0)
        for i in range(1, k):
            t = i / (k - 1); gone = np.clip((np.abs(q[:, 0] - (PART if drop < 5 else 0)) - drop) / 2.2, 0, 1) + np.clip((-q[:, 1] - 6.5) / 2.5, 0, 1) * 1.0; gone = np.clip(gone, 0, 1); w = np.stack([side * (1.0 - 0.95 * gone) + away * side * np.sin(min(1, t * 2.2) * 3.14) * 0.3, (-0.42 - 0.35 * back) * (1 - gone) - 0.12 * back * gone + 0.0 * c, 0.12 - 1.4 * gone], -1); gs = np.clip((np.abs(q[:, 0]) - 4.9) / 1.6, 0, 1); w = np.stack([side * (1.2 * (1 - gs) + 0.04), (0.34 - 0.9 * t) * (1 - gs) - 0.12 * gs, (-0.1 - 0.42 * t) * (1 - gs) - 1.3 * gs], -1) if sweep else w; w[:, 2] -= 0.35 * t; low = np.clip((-3.5 - q[:, 2]) / 3.5, 0, 1); w[:, 1] += np.where(front, 0.75 * low * (q[:, 1] < 6.2), -0.85 * low * (q[:, 1] > -8.5)); w[:, 0] -= side * np.where(front, 0.5, 0.35) * low * (np.abs(q[:, 0]) > np.where(front, 6.6, 6.0)); w /= np.linalg.norm(w, axis=1, keepdims=True); dr = w if dr is None else dr * 0.55 + w * 0.45; q = q + dr * (ln / (k - 1))[:, None]
            for _ in range(2): d = fall(q); g_ = np.stack([(fall(q + e) - d) / 0.1 for e in np.eye(3) * 0.1], -1); g_ /= np.linalg.norm(g_, axis=1, keepdims=True) + 1e-9; want = lay * min(1, t * 6); q = q + g_ * (np.clip(want - d, 0, 1.5) + np.where((d > want) & (gone < 0.6), np.maximum(want - d, -0.8) * 0.7, 0))[:, None]
            path[:, i] = q
        t = np.linspace(0, 1, k); w = (np.clip(t * 1.6, 0, 1) ** 1.2 * cl)[None, :, None]; path = path * (1 - w) + (path[near] + (p - p[near])[:, None] * 0.25) * w; ph = c * 6.28; s_ = np.clip((t - 0.3) / 0.7, 0, 1); path[..., 0] += wave * np.sin(t * 11 + ph[:, None]) * s_; path[..., 1] += wave * 0.8 * np.cos(t * 10 + ph[:, None] * 1.7) * s_; strands('hair', path * C, r0 * C, r0 * 0.35 * C, mat, H)
    INK = flat('cap', (0.006, 0.0045, 0.005), 0.4); LINE = lambda p: np.where(p[..., 1] > 1.0, 6.35 - 0.04 * p[..., 0] ** 2, -4.5 + 3.4 * np.clip(p[..., 1] + 2.4, 0, 3.3)) - p[..., 2]; sculpt('cap', lambda p: np.maximum(shell(f(p) - 0.14, 0.5), np.maximum(LINE(p), p[..., 1] - 7.4)), (-9.4, -12, -6), (9.4, 9, 13.5), 0.2, INK, H, C, 1); SCALP = lambda p: (LINE(p) < -0.1) & (p[:, 1] < 7.2)
    mane(32000, 50, HR, lambda p: SCALP(p) & ((p[:, 1] < 2.6) | (np.abs(p[:, 0] - PART) > 3.0)), 230, (0.7, 3.0), 0.7, back=0.6); mane(9000, 40, HR, lambda p: SCALP(p) & (p[:, 1] > 0.5) & (np.abs(p[:, 0] - PART) < 3.4), 80, (1.3, 3.2), 0.76, wave=0.7, front=True)
    mane(11000, 15.5, HR, lambda p: SCALP(p) & (p[:, 1] > 1.5) & (np.abs(p[:, 0] - PART) < 3.2), 120, (0.4, 1.3), 0.72, wave=0.2, front=True, sweep=1); mane(3200, 26, HR, lambda p: SCALP(p) & (p[:, 1] > 1.6) & (np.abs(p[:, 0] - PART) < 2.6), 22, (0.9, 1.9), 0.82, wave=0.5, front=True, sweep=1) # a soft fringe swept off the parting
    mane(1100, 34, HSV, lambda p: SCALP(p) & (p[:, 1] > 5.0) & (p[:, 0] < PART - 0.4) & (p[:, 0] > PART - 1.4), 2, (2.2, 2.4), 0.93, wave=0.6, front=True, sweep=1)
    for s in (-1, 1): tb([(s * 7.7 + 0.2 * math.sin(a), -0.3 + 1.5 * math.cos(a), -4.4 + 1.5 * math.sin(a)) for a in np.linspace(0, 6.28, 36)[:-1]], 0.2, GOLD, 8, M=H, close=True)
    # arms, each modelled down +z from its own joint: bare to the elbow, then the coat sleeve and a glove
    for i in (0, 1):
        tag('ua%d' % i); sculpt('uarm', lambda p: su(su(caps(p, (0, 0, -0.5), (0, 0, UA * 100), 3.05, 2.5), ellip(p, (0, 0, 3.0), (3.6, 3.6, 5.6)), 2), ellip(p, (0.5, 0, 13), (2.9, 2.75, 6)), 2), (-7, -7, -7), (7, 7, UA * 100 + 6), 0.36, SKN, None, C, 2)
        tag('fa%d' % i); L_ = FA * 100; sculpt('farm', lambda p: su(caps(p, (0, 0, 0), (0, 0, L_ + 1), 2.5, 1.85), ellip(p, (0.3, 0, 6), (2.75, 2.65, 6.5)), 2), (-6, -6, -5), (6, 6, L_ + 5), 0.34, SKN, None, C, 2); sl = lambda u, a: ((4.6 + 1.7 * u + 0.5 * fold(a, u * 3) * (0.4 + u)) * math.cos(a), (4.6 + 1.7 * u + 0.5 * fold(a, u * 3) * (0.4 + u)) * math.sin(a), -4 + 15 * u + 0.5 * math.sin(a * 3)); sheet('slv', sl, 18, 70, LIN, 0.6, COAT); [tb([(Vector(sl(u, a)) * 1.0) for a in np.linspace(0, 6.28, 70)[:-1]], w, m, 8, close=True) for u, w, m in ((0.0, 0.9, COAT), (0.86, 0.45, BT), (1.0, 0.6, COAT))]; lathe('glv', [(2.6 * C, (L_ - 7) * C), (3.0 * C, (L_ - 6.4) * C), (2.75 * C, (L_ - 1) * C), (2.7 * C, (L_ + 1) * C)], BLK, 40, sub=1); [tb([(2.85 * math.cos(a), 2.85 * math.sin(a), L_ - z) for a in np.linspace(0, 6.28, 34)[:-1]], 0.3, GOLD if z == 5.6 else BT, 8, close=True) for z in (5.6, 3.4)]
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
