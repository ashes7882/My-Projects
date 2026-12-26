# Beasts made of snapped thread. fibfox: a sly little fox. whopbeast: the hulk a lie grows into when nobody owns up.
def gmat(p=5.0): return emit((1.0, 0.27, 0.018), p)
def onskin(f, c, d, off): # from c outward along d to the surface
    c, d = np.array(c, float), np.array(d, float); d = d / np.linalg.norm(d); t = 0.5
    for _ in range(60): v = -float(f((c + d * t)[None])[0]); t += max(0.05, v * 0.8) if v > 0 else v * 0.6
    return Vector(c + d * (t + off))
def wrap(f, c, ax, r, off, mat, tilt=0.0, turns=1.0, start=0.0, tail=None, wob=0.12, n=64): # a thread wound round a limb; tail = where its broken end flies
    if os.environ.get('LINES'): return []
    ax = Vector(ax).normalized(); a = ax.orthogonal().normalized(); b = ax.cross(a); P = []
    for i in range(int(n * turns) + 1): t = start + 2 * math.pi * i / n; d = a * math.cos(t) + b * math.sin(t); cc = Vector(c) + ax * (tilt * math.sin(t) + (i / n) * tilt * 0.8); P.append(onskin(f, cc, d + ax * wob * math.sin(t * 3 + start), off))
    if tail: e, k = P[-1], P[-1] - P[-4]; q = Vector(tail); P += [e.lerp(q, u) + k * 2.2 * math.sin(u * math.pi) + Vector((math.sin(u * 9 + start), math.cos(u * 7), math.sin(u * 8 + 1))) * r * 2.6 * u for u in np.linspace(0.06, 1, 26)]
    m = len(P); tb(P, [r * (1 if i < m - 14 else 1 - 0.75 * (i - m + 14) / 14) for i in range(m)], mat, 8)
    if tail: orb(P[-1], r * 1.7, (1.0, 0.42, 0.07), 9, r * r * 0.9)
    return P
FURB, FURS = hair('fb', 1.0, 0.25, 0.22, 0.2), hair('fs', 0.86, 0.75, 0.2, 0.5)
FURP = hair('fp', 0.93, 0.1, 0.18, 0.4); SKB = flat('skb', (0.006, 0.005, 0.009), 0.7); MAW = emit((1.0, 0.1, 0.006), 0.32 if who == 'whopbeast' else 0.8)
if who == 'fibfox':
    tailP = [Vector(v) for v in ((-17, 0, 14), (-27, -2, 14), (-36, -4, 22), (-39, -5, 35), (-33, -4, 47), (-25, -3, 53))]; TL = [Vector(tailP[0]).lerp(tailP[1], 0)] ; from mathutils.geometry import interpolate_bezier
    def cr(P, n): # a smooth line through points
        out = []; Q = [P[0]] + P + [P[-1]]
        for i in range(1, len(Q) - 2):
            for k in range(n): t = k / n; out.append(0.5 * ((2 * Q[i]) + (Q[i + 1] - Q[i - 1]) * t + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * t * t + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * t ** 3))
        return out + [P[-1]]
    TL = cr(tailP, 7); TR = lambda u: 2.0 + 4.6 * math.sin(min(1, u * 1.08) * math.pi) ** 0.8 * (0.55 + 0.6 * u)
    def tail_f(p): return np.minimum.reduce([caps(p, TL[i], TL[i + 1], TR(i / len(TL)), TR((i + 1) / len(TL))) for i in range(len(TL) - 1)])
    def f(p):
        q = sy(p); d = su(ellip(p, (-6, 0, 15), (13, 7.6, 8.6)), ellip(p, (7, 0, 16.5), (9, 8, 9.5)), 5); d = su(d, ellip(q, (-13, 5.6, 12), (7.4, 4.8, 8.6)), 3); d = su(d, caps(p, (9, 0, 20), (15, 0, 28), 7.2, 6.2), 4)
        d = su(d, ellip(p, (17.5, 0, 32.5), (9.6, 9.8, 8.4)), 3.5); d = su(d, ellip(q, (19.5, 5.6, 29.8), (6.4, 4.6, 4.8)), 2.5); d = su(d, caps(p, (24, 0, 30.4), (34, 0, 27.6), 4.7, 1.7), 2.6); d = su(d, ellip(q, (23.6, 5.0, 36.9), (4.0, 2.8, 1.2)), 2.4)
        d = su(d, caps(q, (9, 5.4, 14), (13.5, 6.6, 6.5), 3.5, 2.3), 2); d = su(d, caps(q, (13.5, 6.6, 6.5), (14.5, 6.8, 1.9), 2.2, 2.0), 1); d = su(d, ellip(q, (17, 6.8, 1.9), (4.2, 2.6, 1.9)), 1); d = su(d, caps(q, (-14, 7, 10), (-6, 9, 5.4), 4.4, 2.6), 2); d = su(d, ellip(q, (-4.5, 9.4, 1.9), (4.6, 2.5, 1.9)), 1.4)
        d = ss(d, ellip(q, (25.6, 5.0, 33.4), (3.3, 3.0, 2.2)), 0.7); g_ = np.minimum.reduce([caps(q, a, b, 0.62) for a, b in zip(((35, 0, 26.4), (31, 2.4, 25.5), (26.5, 4.6, 26.0), (23, 7.6, 28.0)), ((31, 2.4, 25.5), (26.5, 4.6, 26.0), (23, 7.6, 28.0), (20.8, 9.4, 31.2)))]); return ss(d, g_, 0.5)
    sc('fox', f, (-24, -17, -1), (38, 17, 44), 0.36, SKB); B = ((-22, -15, 0), (36, 15, 42)); flow = lambda p, g_: np.stack([-1.0 + 0.25 * np.sin(p[:, 2] * 0.5), 0.35 * np.sin(p[:, 0] * 0.4 + p[:, 2] * 0.3) + 0.05 * p[:, 1], -0.35 + 0.3 * np.cos(p[:, 0] * 0.35)], -1); face = lambda p: np.clip((p[:, 0] - 17) / 7, 0, 1) * (p[:, 2] > 23)
    noeye = lambda p: ~((np.hypot(np.hypot((p[:, 0] - 26) / 4.0, (np.abs(p[:, 1]) - 5) / 3.4), (p[:, 2] - 33.4) / 2.2) < 1) | (p[:, 0] > 34.2) | (p[:, 2] < 1.0) | ((np.abs(p[:, 1]) < 10) & (p[:, 0] > 20) & (np.abs(p[:, 2] - (25.7 + 0.05 * np.maximum(0, 27 - p[:, 0]) ** 1.75)) < 0.75)))
    LEN = lambda p: 3.9 * (1 - face(p)) + 1.5 * face(p) + 2.6 * np.exp(-((p[:, 0] - 10) / 6) ** 2 - ((p[:, 2] - 22) / 8) ** 2) - 2.2 * (p[:, 2] < 7) * (1 - face(p)); fur(f, B, 90000, LEN, flow, 0.055, FURB, noeye, k=8, curl=0.4); fur(f, B, 16000, lambda p: LEN(p) * 1.35, flow, 0.05, FURP, noeye, k=9, curl=0.9, lift=0.7); fur(f, B, 5000, lambda p: LEN(p) * 1.2, flow, 0.05, FURS, noeye, k=8, curl=0.7)
    TB = ((-50, -16, 8), (-14, 10, 62)); tf = lambda p, g_: (lambda i: np.array([list((TL[min(j + 1, len(TL) - 1)] - TL[max(j - 1, 0)]).normalized()) for j in range(len(TL))])[i])(np.argmin(np.linalg.norm(p[:, None] - np.array([list(v) for v in TL])[None], axis=-1), 1)); sc('tl', tail_f, (-52, -18, 6), (-12, 12, 64), 0.5, SKB); fur(tail_f, TB, 60000, 7.5, tf, 0.055, FURB, k=9, curl=0.9, lift=0.55); fur(tail_f, TB, 12000, 11, tf, 0.05, FURP, k=10, curl=1.8, lift=0.75); fur(tail_f, TB, 5000, 9, tf, 0.05, FURS, k=9, curl=1.2)
    for s in (-1, 1): # tall ears, lit eyes, the grin
        ef = lambda p, s=s: ss(caps(p * np.array((1.0, 0.72, 1)), (13.5, s * 5.4 * 0.72, 37), (9.6, s * 11.4 * 0.72, 51.5), 5.2, 0.5), caps(p * np.array((1.0, 0.72, 1)), (16.6, s * 6.4 * 0.72, 40), (12.4, s * 11.3 * 0.72, 49.5), 3.5, 0.3), 0.7); sc('ear', ef, (4, s * 9 - 11, 32), (22, s * 9 + 11, 58), 0.3, SKB); fur(ef, ((5, s * 9 - 10, 34), (21, s * 9 + 10, 57)), 14000, 2.0, lambda p, g_, s=s: np.stack([-0.25 + 0 * p[:, 0], 0.32 * s + 0 * p[:, 0], 1 + 0 * p[:, 0]], -1), 0.045, FURB, k=6)
        fur(ef, ((5, s * 9 - 10, 44), (21, s * 9 + 10, 57)), 700, 4.2, lambda p, g_, s=s: np.stack([-0.3 + 0 * p[:, 0], 0.4 * s + 0 * p[:, 0], 1 + 0 * p[:, 0]], -1), 0.05, FURS, k=8, curl=0.8)
        L_ = Vector((0.82, s * 0.55, 0.02)); o = bal((25.4, s * 4.9, 33.3), 2.75, emit((1.0, 0.3, 0.014), 2.3), (1, 1.15, 0.66), Matrix.Rotation(s * 0.55, 4, 'Z') @ Matrix.Rotation(s * -0.5, 4, 'X')); bal(Vector((25.4, s * 4.9, 33.3)) + L_ * 2.15, 1.05, VOID, (0.6, 0.36, 1.6), Matrix.Rotation(s * 0.55, 4, 'Z')); E = bpy.data.lights.new('e', 'POINT'); E.energy = 0.5; E.color = (1, 0.5, 0.12); E.shadow_soft_size = 0.02; e = link(bpy.data.objects.new('e', E)); e.location = (Vector((25.4, s * 4.9, 33.3)) + L_ * 4.5) * C
        g_ = [Vector(v) for v in ((34.6, 0.3 * s, 26.6), (31.2, s * 2.9, 25.7), (26.8, s * 5.2, 26.2), (23.4, s * 8.0, 28.1), (21.2, s * 9.6, 30.8))]; L2 = cr(g_, 5); tb([v - Vector((0, s * 0.7, 0)) for v in L2], [0.5] * len(L2), MAW, 8)
        for i, v in enumerate(L2[1:-2]): up_ = i % 2 == 0; tooth(v + Vector((0.1, s * 0.1, 0.75 if up_ else -0.75)), v + Vector((0.45, s * 0.35, -0.95 if up_ else 0.8)), 0.42, FANG)
        for k in range(3): tooth((20, s * 6.8 + (k - 1) * 1.6, 1.7), (23, s * 6.8 + (k - 1) * 1.9, 0.5), 0.5, FANG); tooth((-1.2, s * 9.4 + (k - 1) * 1.5, 1.6), (1.4, s * 9.4 + (k - 1) * 1.8, 0.5), 0.45, FANG)
        for k in range(4): tb([(33, s * 1.6, 27.6), (35, s * (5 + k), 28 + k), (33.5, s * (10 + k * 1.4), 27 + k * 2.3)], [0.07, 0.05, 0.02], FANG, 5)
    bal((35.4, 0, 28.3), 1.25, flat('nose', (0.012, 0.008, 0.01), 0.18, Coat_Weight=1.0), (1, 1.2, 0.85)); G5 = gmat(2.1)
    wrap(f, (-3, 0, 15), (1, 0, 0.1), 0.2, 2.2, G5, 2.4, 2.3, 0.4, (-16, -25, 30)); wrap(f, (10, 0, 20), (0.8, 0, 0.6), 0.2, 2.6, G5, 1.0, 2.2, 3.0, (31, -20, 14)); wrap(tail_f, TL[16], TL[17] - TL[15], 0.2, 3.4, G5, 1.6, 2.3, 1.0, (-49, -14, 58)); wrap(f, (13.9, -6.6, 4.6), (0.1, 0, 1), 0.15, 0.9, G5, 0.8, 2.4, 0.0, (27, -15, 2.0))
    CAM.update(az=-38, el=9); LIGHT.update(rim=560, key=250)
elif who == 'whopbeast':
    def f(p):
        q = sy(p); d = su(ellip(p, (-12, 0, 84), (38, 38, 38)), ellip(p, (10, 0, 66), (30, 33, 34)), 12); d = su(d, ellip(p, (-22, 0, 48), (27, 29, 28)), 10); d = su(d, caps(p, (14, 0, 92), (40, 0, 88), 24, 18), 9); d = su(d, ellip(p, (46, 0, 88), (20, 19.5, 17)), 6); d = su(d, ellip(q, (52, 11, 82), (14, 9, 10)), 5); d = su(d, ellip(p, (64, 0, 82), (16, 12, 8.5)), 5); d = su(d, ellip(q, (58, 9, 97), (10, 8, 4.2)), 3.5)
        a = su(caps(q, (12, 30, 92), (22, 44, 52), 17, 12.5), caps(q, (22, 44, 52), (40, 40, 17), 12.5, 13.5), 5); a = su(a, ellip(q, (45, 40, 11), (17, 14, 10.5)), 4); d = su(d, a, 6); l = su(caps(q, (-22, 22, 44), (-8, 27, 24), 16, 11.5), caps(q, (-8, 27, 24), (-14, 27, 7), 11, 8), 4); d = su(d, su(l, ellip(q, (-6, 28, 6.5), (14, 9.5, 6.5)), 3), 5)
        m = ellip(p, (63, 0, 67), (22, 14.5, 9.5)); jaw = su(ellip(p, (56, 0, 60), (20, 15, 6.5)), caps(q, (40, 14, 72), (52, 13, 61), 6.5, 6), 4); d = ss(d, m, 1.6); d = su(d, jaw, 1.5); return ss(d, ellip(q, (63.5, 9.4, 91.5), (7, 6, 4)), 1.2)
    sc('beast', f, (-54, -62, -1), (86, 62, 126), 0.95, SKB); B = ((-52, -60, 0), (84, 60, 125)); face = lambda p: np.clip((p[:, 0] - 40) / 14, 0, 1) * (p[:, 2] > 52) * (np.abs(p[:, 1]) < 24); flow = lambda p, g_: np.stack([-0.8 + 0.4 * np.sin(p[:, 2] * 0.13 + p[:, 1] * 0.08), 0.5 * np.sin(p[:, 0] * 0.12 + p[:, 2] * 0.1) + 0.012 * p[:, 1], -0.85 + 0.35 * np.cos(p[:, 0] * 0.1)], -1)
    keep = lambda p: ~((np.hypot(np.hypot((p[:, 0] - 64) / 8.5, (np.abs(p[:, 1]) - 9.7) / 7.2), (p[:, 2] - 91.5) / 5) < 1) | (ellip(p, (64, 0, 67), (24, 16.5, 10.5)) < 0) | (p[:, 2] < 2) | ((p[:, 2] < 9) & (p[:, 0] > 50)))
    LEN = lambda p: 12.5 * (1 - face(p)) + 3.4 * face(p) + 6 * np.exp(-((p[:, 0] + 5) / 26) ** 2) * (p[:, 2] > 96) - 5 * (p[:, 2] < 22); fur(f, B, 120000, LEN, flow, 0.15, FURB, keep, k=9, curl=1.2, lift=0.6); fur(f, B, 24000, lambda p: LEN(p) * 1.35, flow, 0.14, FURP, keep, k=10, curl=2.6, lift=0.8); fur(f, B, 7000, lambda p: LEN(p) * 1.2, flow, 0.14, FURS, keep, k=9, curl=2.0)
    bal((60, 0, 68), 9.5, MAW, (1.7, 1.25, 0.75)); L = bpy.data.lights.new('m', 'POINT'); L.energy = 5; L.color = (1, 0.35, 0.06); L.shadow_soft_size = 0.06; e = link(bpy.data.objects.new('m', L)); e.location = Vector((80, 0, 68)) * C
    for i in range(9): # needle teeth round the maw
        a = (i / 8 - 0.5) * 2.5 + U(-0.05, 0.05); x, y = 60 + 21 * math.cos(a), 13.6 * math.sin(a); j = U(0.8, 1.25); tooth((x - 1, y, 75.5), (x + 1.5, y * 1.05, 75.5 - (13.5 if i in (2, 6) else 7.5) * j), 1.9 if i in (2, 6) else 1.45, FANG); tooth((x - 4, y * 1.02, 61.5), (x - 1.5, y * 1.06, 61.5 + (10.5 if i in (1, 7) else 6) * U(0.8, 1.2)), 1.75 if i in (1, 7) else 1.3, FANG)
    HORN = Mat('horn'); st = HORN.noise(18, 6, 0.6, (1, 1, 5)); HORN.col(HORN.ramp(st, (0.3, (0.02, 0.012, 0.01)), (0.7, (0.16, 0.1, 0.07)))); HORN.set(Roughness=0.35, Coat_Weight=0.3); HORN = HORN.bump((st, 0.5, 0.004)).m
    for s in (-1, 1):
        P = [Vector((40 - 12 * math.sin(t * 2.2) - 10 * t, s * (15 + 26 * math.sin(t * 1.75)), 103 + 30 * t - 6 * math.sin(t * 3.2) + 14 * t ** 2.4)) for t in np.linspace(0, 1, 60)]; tb(P, [6.2 * (1 - t) ** 0.75 * (1 + 0.075 * math.sin(t * 95)) + 0.3 for t in np.linspace(0, 1, 60)], HORN, 24)
        for (ex, ey, ez, er, pw) in ((62.8, 9.8, 91.5, 5.5, 1.9), (57, 16.8, 100, 2.7, 1.7)): bal((ex, s * ey, ez), er, emit((1.0, 0.24, 0.01), pw), (1, 1.15, 0.72), Matrix.Rotation(s * 0.5, 4, 'Z') @ Matrix.Rotation(s * -0.5, 4, 'X')); bal(Vector((ex, s * ey, ez)) + Vector((0.86, s * 0.48, 0.02)) * er * 0.82, er * 0.4, VOID, (0.6, 0.38, 1.7), Matrix.Rotation(s * 0.5, 4, 'Z'))
        E = bpy.data.lights.new('e', 'POINT'); E.energy = 2; E.color = (1, 0.45, 0.1); E.shadow_soft_size = 0.05; e = link(bpy.data.objects.new('e', E)); e.location = Vector((74, s * 14, 93)) * C
        for k in range(4): tb([(55 + 1.5 * math.cos(k), s * 40 + (k - 1.5) * 6.4, 11), (66, s * 40 + (k - 1.5) * 7.4, 9.5), (75, s * 40 + (k - 1.5) * 7.9, 1.8)], [3.0, 2.3, 0.35], HORN, 14)
        for k in range(3): tb([(4, s * 28 + (k - 1) * 5.6, 6.5), (10, s * 28 + (k - 1) * 6.2, 5), (14.5, s * 28 + (k - 1) * 6.4, 1)], [2.2, 1.6, 0.3], HORN, 12)
    bal((79, 0, 85), 4.2, flat('nose', (0.012, 0.008, 0.01), 0.2, Coat_Weight=1.0), (0.8, 1.35, 0.8)); G5 = gmat(2.0)
    wrap(f, (-6, 0, 80), (1, 0, 0.35), 0.55, 9.0, G5, 8, 2.2, 0.5, (-34, -84, 122)); wrap(f, (22, -44, 54), (0.35, 0.1, -1), 0.5, 7.0, G5, 4, 2.6, 0.3, (54, -86, 74)); wrap(f, (38, -40.5, 22), (0.5, 0.1, -1), 0.42, 4.5, G5, 3, 2.4, 2.0, (82, -64, 6)); wrap(f, (22, 44, 54), (0.35, -0.1, -1), 0.5, 7.0, G5, 4, 2.4, 1.0, (40, 86, 92)); wrap(f, (26, 0, 91), (1, 0, -0.1), 0.5, 7.5, G5, 4, 2.1, 1.7, (44, -44, 134))
    CAM.update(az=-30, el=7); LIGHT.update(rim=560, key=260)
