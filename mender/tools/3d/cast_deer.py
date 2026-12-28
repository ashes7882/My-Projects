# The shadow deer of chapter 2, stage 3, in three versions: deera an old stag as clear as glass, deerb a fawn with holes for spots, deerc a doe coming apart in the wind.
# The Old Stag was chosen: deera stands, deerd bows.
# FAR=1 adds the two far legs as a shape of their own (zfar), so that they can be drawn through the body.
import json
SKB, EYE, NOSE = flat('skb', (0.006, 0.005, 0.009), 0.7), emit((0.4, 0.8, 1.0), 2.0), flat('nose', (0.012, 0.008, 0.01), 0.2); HRN = flat('horn', (0.3, 0.3, 0.35), 0.6); BRK = flat('bark', (0.05, 0.035, 0.03), 0.9)
V = who[-1]; BOW = V == 'd'; V = 'a' if BOW else V; rt = np.random.default_rng({'a': 4, 'b': 5, 'c': 12}[V]); META = {'v': V, 'tips': []}
def curve(P, n=8):
    P = [Vector(v) for v in P]; Q, o = [P[0]] + P + [P[-1]], []
    for i in range(1, len(Q) - 2):
        for k in range(n): t = k / n; o.append(0.5 * ((2 * Q[i]) + (Q[i + 1] - Q[i - 1]) * t + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * t * t + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * t ** 3))
    return o + [P[-1]]
# ---- the head: long soft nose, very large eyes, ears like leaves
HP, (yaw, pitch, roll), hs = {'a': ((37.5, 0, 103.0), (-15, -4, -5), 1.36), 'b': ((20.5, 0, 53.0), (-13, 5, 10), 1.0), 'c': ((49.0, 0, 77.0), (-30, 11, 7), 1.18)}[V] if not BOW else ((58.0, 0, 50.0), (-20, 25, 4), 1.36); nz = 0.72 if V == 'b' else 1.0
Rm = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(pitch), 3, 'Y') @ Matrix.Rotation(math.radians(roll), 3, 'X'); Rn = np.array(Rm); wo = lambda v: Rm @ (Vector(v) * hs) + Vector(HP); lo_ = lambda p: (p - np.array(HP)) @ Rn / hs; H = lambda P: [list(wo(v)) for v in P]
def head(p):
    p = lo_(p); q = sy(p); d = ellip(p, (0, 0, 0.4), (7.6, 6.7, 6.7)); d = su(d, caps(p, (4, 0, -1.0), (4 + 14.6 * nz, 0, -4.9), 4.5, 2.5), 2.4); d = su(d, ellip(q, (2.0, 3.6, -2.4), (4.6, 2.8, 3.2)), 2.0); d = su(d, ellip(p, (4 + 14.8 * nz, 0, -4.8), (2.7, 2.7, 2.4)), 1.0); d = su(d, ellip(q, (5.4, 3.7, 4.6), (2.6, 2.7, 1.1)), 1.8); return ss(d, ellip(q, (6.6, 4.5, 0.9), (3.4, 2.9, 3.5)), 0.7) * hs
c_ = wo((4, 0, -1)); sc('hed', head, (c_.x - 17, c_.y - 14, c_.z - 14), (c_.x + 22, c_.y + 14, c_.z + 14), 0.34, SKB)
droop = {'a': 0, 'b': 1.5, 'c': 3.0}[V]; er = {'a': 0.95, 'b': 1.18, 'c': 1.12}[V]
for s in (-1, 1):
    A_, B_, D_ = np.array((-2.6, s * 4.4, 4.0)), np.array((-4.2, s * 10.5 * er, 7.4 - droop * 0.5)), np.array((-6.4, s * 19.5 * er, 9.6 - droop)); T3 = np.array((2.1, 1, 1))
    def ef(p, s=s): h = lo_(p) * T3; d = su(caps(h, A_ * T3, B_ * T3, 1.9, 3.7 * er), caps(h, B_ * T3, D_ * T3, 3.7 * er, 0.35), 1.2); f = np.array((3.4, 0, 0)); return ss(d, su(caps(h, (A_ * 0.6 + B_ * 0.4) * T3 + f, B_ * T3 + f, 1.4, 3.0 * er), caps(h, B_ * T3 + f, (B_ * 0.25 + D_ * 0.75) * T3 + f, 3.0 * er, 0.7), 1.0), 0.5) * hs / 2.1
    e = wo((-4.4, s * 12, 7)); sc('ear', ef, (e.x - 11, e.y - 15, e.z - 12), (e.x + 11, e.y + 15, e.z + 12), 0.32, SKB); bal(wo((4.5, s * 4.45, 0.9)), 3.15 * hs * (1.12 if V == 'b' else 1), EYE, (0.8, 1, 1.12), Rm.to_4x4())
bal(wo((4 + 16.8 * nz, 0, -4.0)), 1.7 * hs, NOSE, (0.8, 1.25, 0.8), Rm.to_4x4()); tx = 4 + 14.6 * nz
META.update(head=H([(0, 0, 0)])[0], face=list(Rm @ Vector((1, 0, 0))), up=list(Rm @ Vector((0, 0, 1))), nose=H([(4 + 16.8 * nz, 0, -4.0)])[0], hs=hs, mouth=[H([(tx + 2.4, 0, -5.4), (tx + 1.6, -0.7, -6.4), (tx - 1.4, -2.0, -6.7), (tx - 4.6, -3.0, -6.0 + (0.5 if V != 'c' else -0.3))])], brow=[H([(6.6, s * 2.0, 5.6 + (0.9 if V != 'a' else 0)), (6.0, s * 4.6, 6.9), (4.2, s * 7.0, 6.3 - (1.2 if V != 'a' else 0))]) for s in (-1, 1)], ears=[H([(-6.4, s * 19.5 * er, 9.6 - droop)])[0] for s in (-1, 1)], crown=H([(-1.0, 0, 6.4)])[0])
# ---- body and legs
def limb(d, p, J, r, k0=2.4):
    for i in range(len(J) - 1): d = su(d, caps(p, J[i], J[i + 1], r[i], r[i + 1]), k0 if i == 0 else 0.8)
    a, b = Vector(J[-2]), Vector(J[-1]); return su(d, caps(p, tuple(b), tuple(b + Vector((1.5, 0, -1.2))), r[-1] * 1.0, r[-1] * 1.2), 0.5) # and a small neat hoof
if V == 'a':
    LN, LF = [((17, -6, 60), (15.5, -7, 45), (18.0, -6.8, 25), (15.8, -6.8, 7.5), (18.2, -6.8, 2.6)), ((-22, -6, 62), (-16, -7.6, 46), (-28.0, -7.2, 29), (-23.5, -7.2, 7.5), (-21.2, -7.2, 2.6))], [((18, 6, 60), (24, 6.8, 48), (36.5, 6.8, 41), (33.4, 6.8, 24), (35.2, 6.8, 19.5)), ((-21, 6, 62), (-20, 7.4, 46), (-34.0, 7.0, 30), (-32.0, 7.0, 8.0), (-29.8, 7.0, 2.8))]
    TR = lambda p: su(su(su(ellip(p, (-20, 0, 66), (13.5, 9.6, 12.0)), ellip(p, (17, 0, 65), (13.0, 9.8, 14.0)), 9), caps(p, (-14, 0, 67), (14, 0, 68), 9.6, 10.6), 5), su(caps(p, (22, 0, 71), (31, 0, 86), 9.0, 6.8), caps(p, (31, 0, 86), (36.5, 0, 100), 6.8, 5.8), 3), 5); bb = ((-46, -18, -2), (50, 18, 112)); TP = [(-31, 0, 72), (-38, -0.6, 70), (-41.5, -1, 63)]
    if BOW: LN[0], LF[0] = ((17, -6, 58), (17.5, -7, 43), (22.0, -6.8, 24), (20.0, -6.8, 7.5), (22.4, -6.8, 2.6)), ((18, 6, 58), (25, 6.8, 44), (32.0, 6.8, 25), (31.0, 6.8, 7.5), (33.4, 6.8, 2.6)); bb = ((-46, -18, -2), (66, 18, 92)); TR = lambda p: su(su(su(ellip(p, (-20, 0, 65.5), (13.5, 9.6, 12.0)), ellip(p, (17, 0, 62.5), (13.0, 9.8, 13.4)), 9), caps(p, (-14, 0, 66.5), (14, 0, 65), 9.6, 10.6), 5), su(caps(p, (20, 0, 67), (39, 0, 68.5), 9.0, 6.6), caps(p, (39, 0, 68.5), (55.5, 0, 52.5), 6.6, 5.6), 4), 5)
    RF, RB = (5.2, 3.2, 2.1, 1.45, 1.8), (7.8, 4.4, 2.15, 1.5, 1.8)
elif V == 'b':
    LN, LF = [((9, -4.4, 31), (11.0, -6.0, 21.5), (15.0, -9.0, 11.0), (16.6, -11.6, 3.6), (18.6, -12.0, 1.5)), ((-10.5, -4.4, 32), (-7.0, -6.2, 22.5), (-15.5, -8.6, 13.5), (-14.6, -11.0, 3.6), (-12.8, -11.2, 1.5))], [((9, 4.4, 31), (8.8, 6.2, 21.5), (8.0, 8.6, 11.5), (10.8, 11.0, 3.6), (12.8, 11.2, 1.5)), ((-11, 4.4, 32), (-11, 6.2, 22.5), (-20.0, 8.0, 14.5), (-21.6, 10.6, 3.6), (-19.8, 10.8, 1.5))]
    TR = lambda p: su(su(su(ellip(p, (-9.5, 0, 34.5), (8.4, 6.4, 7.6)), ellip(p, (8.0, 0, 34), (8.0, 6.4, 8.4)), 5), caps(p, (-6, 0, 35), (6, 0, 35), 6.3, 6.6), 3), caps(p, (11, 0, 37), (18.5, 0, 49.5), 5.0, 4.4), 3.4); bb = ((-30, -16, -1), (26, 16, 60)); TP = [(-16.5, 0, 38), (-21, -0.6, 39.5), (-24.5, -1, 36.5)]; RF, RB = (3.0, 1.9, 1.35, 0.92, 1.2), (4.5, 2.4, 1.35, 0.95, 1.2)
else:
    LN, LF = [((17, -6, 54), (12.5, -7, 41), (12.0, -6.8, 24), (5.0, -6.8, 8.0), (6.6, -6.8, 3.0)), ((-20, -6, 57), (-12, -7.4, 42), (-20.0, -7.0, 27), (-11.5, -7.0, 7.0), (-9.2, -7.0, 2.6))], [((18, 6, 54), (22, 6.8, 41), (30.0, 6.8, 24), (32.4, 6.8, 7.0), (34.6, 6.8, 2.6)), ((-20, 6, 57), (-20, 7.2, 42), (-34.0, 6.8, 29), (-36.5, 6.8, 9.0), (-34.6, 6.8, 4.0))]
    TR = lambda p: su(su(su(ellip(p, (-18, 0, 60.5), (13.0, 9.0, 11.4)), ellip(p, (17, 0, 58.5), (12.0, 9.0, 12.6)), 8), caps(p, (-13, 0, 61.5), (13, 0, 61), 9.0, 9.4), 5), su(caps(p, (22, 0, 64), (36, 0, 76), 7.4, 5.2), caps(p, (36, 0, 76), (46.5, 0, 77), 5.2, 4.7), 4), 5); bb = ((-46, -18, -2), (58, 18, 92)); TP = [(-29, 0, 66), (-36, -0.6, 64.5), (-40, -1, 58)]; RF, RB = (4.6, 2.8, 1.9, 1.3, 1.65), (7.2, 3.9, 1.95, 1.35, 1.65)
knob = lambda d, p, L: su(d, np.minimum.reduce([ellip(p, J[2], (r, r, r * 1.25)) for J, r in zip(L, (RF[2] * 1.3, RB[2] * 1.3))]), 0.8) # knees
def body(p):
    d = TR(p)
    for L in (LN, LF): d = limb(d, p, L[0], RF); d = limb(d, p, L[1], RB); d = knob(d, p, L)
    return d
sc('bod', body, *bb, 0.46 if V != 'b' else 0.34, SKB)
if os.environ.get('FAR'): sc('zfar', lambda p: knob(np.minimum(limb(caps(p, LF[0][0], LF[0][1], RF[0], RF[1]), p, LF[0], RF), limb(caps(p, LF[1][0], LF[1][1], RB[0], RB[1]), p, LF[1], RB)), p, LF), *bb, 0.46 if V != 'b' else 0.34, SKB)
L = curve(TP); k = {'a': 1.0, 'b': 0.62, 'c': 0.95}[V]; f = lambda p: np.minimum.reduce([caps(p, L[i], L[i + 1], *(k * (1.5 + 3.4 * math.sin(min(1, u * 0.95) * math.pi) ** 0.8) for u in (i / len(L), (i + 1) / len(L)))) for i in range(len(L) - 1)]); a = np.array([list(v) for v in L]); sc('tl', f, tuple(a.min(0) - 6), tuple(a.max(0) + 6), 0.36, SKB)
META.update(feet=[list(J[-1]) for J in LN + LF], legs=[[list(q) for q in J] for J in LN + LF], tail=[list(v) for v in L], neck=[[22, 0, 71], [36.5, 0, 100]] if V == 'a' else [[11, 0, 37], [18.5, 0, 49.5]] if V == 'b' else [[22, 0, 64], [44, 0, 77]])
if BOW: META['neck'] = [[20, 0, 70], [53, 0, 54]]
# ---- what it carries on its head
def beam(P, r0, r1, mat, wob=0.0, tip=True): L = curve([wo(v) for v in P], 7); n = len(L) - 1; L = [v + Vector(rt.normal(size=3)) * wob * math.sin(i / n * math.pi) for i, v in enumerate(L)]; tube('hrn', [v * C for v in L], [(r0 + (r1 - r0) * (i / n) ** 0.8) * (1 + 0.05 * math.sin(i * 1.3 + r0 * 9)) * hs * C for i in range(n + 1)], mat, 14); (META['tips'].append([list(L[-1]), list((L[-1] - L[-3]).normalized())]) if tip else None); return P
if V == 'a': # a great crown of antlers, twelve points
    for s in (-1, 1):
        B = [(-1.6, s * 2.8, 5.6), (-8.0, s * 8.5, 13.0), (-13.5, s * 17.0, 24.0), (-10.0, s * 22.5, 37.0), (-2.5, s * 21.0, 49.0)]; beam(B, 1.75, 0.45, HRN); at = lambda u: Vector(curve(B, 12)[int(u * 48)])
        for u, (dx, dy, dz), r in ((0.13, (11.5, 2.2, 9.5), 1.05), (0.33, (12.0, 5.0, 12.5), 1.05), (0.52, (11.5, 3.5, 13.0), 1.0), (0.70, (-8.5, 6.0, 12.5), 0.9), (0.80, (7.0, -8.5, 10.5), 0.8)): b = at(u); m = b + Vector((dx * 0.62, s * dy * 0.75, dz * 0.30)); beam([b, m, b + Vector((dx, s * dy, dz))], r, 0.28, HRN)
elif V == 'c': # two bare winter branches
    def twig(b, g, ln, r, dep):
        g = Vector(g).normalized(); P = [Vector(b)]
        for i in range(4): g = (g + Vector(rt.normal(size=3)) * 0.24 + Vector((0, 0, 0.05))).normalized(); P.append(P[-1] + g * ln / 4)
        beam(P, r, r * 0.30, BRK, 0.12, dep < 2)
        if dep:
            for i in (1, 2, 3)[-(2 if dep == 1 else 3):]: q = (g * 0.65 + Vector(rt.normal(size=3)) * 0.75 + Vector((-0.1, 0, 0.42))).normalized(); twig(P[i], q, ln * rt.uniform(0.44, 0.64), r * (0.70 - 0.07 * i), dep - 1)
    for s in (-1, 1): twig((-1.6, s * 2.8, 5.4), (-0.62, s * 0.66, 0.62), 27, 1.65, 2)
else: [beam([(-0.6, s * 2.9, 5.6), (-1.4, s * 3.5, 7.6), (-1.7, s * 3.9, 9.2), (-1.7, s * 4.0, 9.9)], 1.15, 0.30, HRN) for s in (-1, 1)]
CAM.update(az={'a': -36, 'b': -38, 'c': -45}[V], el={'a': 4, 'b': 7, 'c': 5}[V]); json.dump(META, open(out + '.cub.json', 'w'))
