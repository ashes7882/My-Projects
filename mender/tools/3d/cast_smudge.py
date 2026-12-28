# Smudge, Soot's brother or sister (neither is sure), in three versions. smuda: a scrapper with a torn ear. smudb: king of an empty den. smudc: half faded away.
# The Little King was chosen: smudb sits, smudd leaps, smude has lost the crown and curls up.
import json
SKB, EYE, NOSE = flat('skb', (0.006, 0.005, 0.009), 0.7), emit((1.0, 0.3, 0.014), 2.3), flat('nose', (0.012, 0.008, 0.01), 0.2); BRK = flat('bark', (0.05, 0.035, 0.03), 0.9)
V = who[-1]; POSE = {'d': 'leap', 'e': 'sad'}.get(V, 'sit'); V = 'b' if V in 'de' else V; rt = np.random.default_rng(3); META = {'v': V, 'tails': {}}
def curve(P, n=8):
    P = [Vector(v) for v in P]; Q, o = [P[0]] + P + [P[-1]], []
    for i in range(1, len(Q) - 2):
        for k in range(n): t = k / n; o.append(0.5 * ((2 * Q[i]) + (Q[i + 1] - Q[i - 1]) * t + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * t * t + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * t ** 3))
    return o + [P[-1]]
def tail(P, R, name):
    L = curve(P); f = lambda p: np.minimum.reduce([caps(p, L[i], L[i + 1], R(i / len(L)), R((i + 1) / len(L))) for i in range(len(L) - 1)]); a = np.array([list(v) for v in L]); r = max(R(u) for u in np.linspace(0, 1, 20)) + 1.5
    sc(name, f, tuple(a.min(0) - r), tuple(a.max(0) + r), 0.42, SKB); return [list(v) for v in L]
# ---- the head: longer in the nose than Soot's, eyes a little smaller, ears a little too big
HP = {'a': (15.5, 0, 36.5), 'b': (5.5, 0, 34.0), 'c': (15.0, 0, 30.5)}[V]; yaw, pitch, roll = {'a': (-11, -9, -7), 'b': (-13, -15, 5), 'c': (-15, 4, 8)}[V]
if POSE == 'leap': HP, (yaw, pitch, roll) = (19.5, 0, 33.5), (-13, -4, -4)
if POSE == 'sad': HP, (yaw, pitch, roll) = (10.5, 0, 11.6), (-22, 9, 7)
Rm = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(pitch), 3, 'Y') @ Matrix.Rotation(math.radians(roll), 3, 'X'); Rn = np.array(Rm); wo = lambda v: Rm @ Vector(v) + Vector(HP); lo_ = lambda p: (p - np.array(HP)) @ Rn; H = lambda P: [list(wo(v)) for v in P]
def head(p):
    p = lo_(p); q = sy(p); d = ellip(p, (0, 0, 0), (8.4, 8.6, 7.7)); d = su(d, ellip(q, (1.8, 5.3, -2.9), (4.8, 4.2, 4.0)), 2.3); d = su(d, caps(p, (6, 0, -2.2), (17.4, 0, -3.6), 3.8, 1.35), 2.5); d = su(d, ellip(p, (-1.5, 0, 3.6), (7.0, 6.8, 6.2)), 3.2); d = su(d, ellip(q, (5.4, 4.3, 5.0), (2.8, 3.0, 1.3)), 2.2); return ss(d, ellip(q, (8.6, 4.5, 0.9), (3.3, 3.0, 3.2)), 0.7)
c_ = wo((2, 0, 0)); sc('hed', head, (c_.x - 14, c_.y - 14, c_.z - 13), (c_.x + 19, c_.y + 14, c_.z + 13), 0.34, SKB)
lay = {'a': 1.0, 'b': 0.0, 'c': 6.5}[V] + {'leap': 7.0, 'sad': 10.5}.get(POSE, 0)
for s in (-1, 1):
    W3 = np.array((1.0, 0.72, 1)); tip = (-5.0 - lay, s * (10.8 + lay * 0.35) * 0.72, 22.5 - lay * 0.75)
    def ef(p, s=s):
        h = lo_(p) * W3; d = ss(caps(h, (-2.2, s * 5.0 * 0.72, 5.6), tip, 5.1, 0.45), caps(h, (1.6, s * 5.6 * 0.72, 8.4), (tip[0] + 3.0, tip[1], tip[2] - 2.6), 3.6, 0.25), 0.6)
        if V == 'a' and s == -1: d = ss(d, caps(h, (-3.4, s * 13.0 * 0.72, 15.0), (-3.6, s * 8.8 * 0.72, 14.0), 2.0, 0.7), 0.3); d = ss(d, caps(h, (-4.5, s * 13.5 * 0.72, 19.6), (-4.6, s * 10.3 * 0.72, 18.8), 1.2, 0.5), 0.3) # torn in a fight he may or may not have won
        return d
    e = wo((-3, s * 8, 14)); sc('ear', ef, (e.x - 14, e.y - 13, e.z - 14), (e.x + 13, e.y + 13, e.z + 14), 0.32, SKB); bal(wo((5.6, s * 4.45, 0.8)), 3.35, EYE, (0.8, 1, 1.1), Rm.to_4x4())
bal(wo((18.3, 0, -3.0)), 1.35, NOSE, (0.95, 1.25, 0.85), Rm.to_4x4())
BW = {'leap': 'd', 'sad': 'e'}.get(POSE, V)
smirk = [(17.8, 0, -4.4), (17.0, 0, -5.4), (14.6, -1.6, -5.9), (11.6, -3.0, -5.5), (9.0, -4.5, -3.6), (8.0, -5.2, -2.4)] if V != 'c' else [(17.8, 0, -4.4), (17.0, 0, -5.4), (14.6, -1.7, -5.5), (12.0, -3.1, -4.9), (10.0, -4.3, -4.1), (9.2, -4.9, -3.2)]
if POSE == 'sad': smirk = [(17.8, 0, -4.4), (17.0, 0, -5.2), (14.6, -1.7, -5.3), (12.4, -2.9, -5.7), (10.6, -3.9, -6.5)]
META.update(mouth=[H(curve(smirk, 5)), H(curve([(x, -y * 0.9, z) for x, y, z in smirk[1:4]], 5))], brow=[H([(6.6, s * 2.1, 5.0 + {'a': -0.9, 'b': 0.6, 'c': 2.3 if s < 0 else 1.7, 'd': -0.8, 'e': 2.2}[BW]), (6.2, s * 4.6, 6.6 + (0.5 if BW in 'ce' else 0)), (4.4, s * 7.4, 6.9 + {'a': 0.7, 'b': -1.4, 'c': -2.0, 'd': 1.0, 'e': -2.3}[BW])]) for s in (-1, 1)], whisk=[H([(11.5, s * 2.4, -3.6 + 0.4 * k), (12.5, s * (7 + k), -4.0 + 1.3 * k), (10.5, s * (12 + k), -5.0 + 2.6 * k)]) for s in (-1, 1) for k in (0, 1, 2)], nose=H([(18.3, 0, -3.0)])[0], head=H([(0, 0, 0)])[0], face=list(Rm @ Vector((1, 0, 0))), up=list(Rm @ Vector((0, 0, 1))), fang=H([(14.6, -1.55, -5.7), (13.4, -2.2, -5.7), (14.1, -1.95, -8.1)]), scar=[H([(13.6, -1.2, 0.2), (12.4, -2.4, -1.5), (12.8, -3.0, -3.4)])])
def leg(d, p, J, r):
    for i in range(len(J) - 1): d = su(d, caps(p, J[i], J[i + 1], r[i], r[i + 1]), 1.8 if i == 0 else 0.7)
    c = J[-1]; return su(d, ellip(p, (c[0] + 1.6, c[1], c[2] - 0.6), (3.3, 2.2, 1.7)), 0.8)
if POSE == 'leap': # straight at you, all four feet off the ground
    LG, BG = [((10, -4.4, 24), (18, -5.4, 20), (26.5, -6.0, 22.5)), ((10, 4.4, 24), (17, 5.2, 16.5), (24.5, 6.2, 14.0))], [((-11, -4.4, 19), (-15.5, -5.6, 12.5), (-23.0, -5.8, 13.2), (-29.5, -5.8, 9.6)), ((-11, 4.4, 19), (-18, 5.4, 15), (-25.0, 5.6, 17.0), (-32, 5.8, 14.4))]
    def body(p):
        d = su(ellip(p, (-8, 0, 20.5), (10.4, 5.8, 6.2)), ellip(p, (6.0, 0, 23.0), (8.6, 6.4, 7.4)), 5); d = su(d, caps(p, (8, 0, 25), (15.5, 0, 30), 5.6, 4.8), 3); d = su(d, ellip(sy(p), (-11.5, 3.9, 18.5), (5.6, 3.2, 5.8)), 2)
        for J in LG: d = leg(d, p, J, (2.9, 2.0, 1.7))
        for J in BG: d = leg(d, p, J, (3.5, 2.4, 1.6, 1.5))
        return d
    sc('bod', body, (-38, -12, 2), (33, 12, 38), 0.36, SKB); FT = [[J[-1][0] + 1.6, J[-1][1], J[-1][2] - 0.6] for J in LG + BG]; TP = [(-17, 0, 21), (-26, -2, 25), (-34, -4, 27), (-42, -6, 25), (-49, -7, 29)]
elif POSE == 'sad': # flat as a rug, chin on the paws, the tail wrapped round like a blanket
    def body(p): q = sy(p); d = su(ellip(p, (-7, 0, 6.6), (11.0, 7.4, 6.6)), ellip(p, (2.5, 0, 6.2), (7.4, 6.4, 6.0)), 4); d = su(d, ellip(q, (-9.5, 5.4, 4.4), (6.6, 3.8, 4.5)), 2); d = su(d, caps(q, (3.0, 4.2, 4.4), (14.5, 4.8, 1.8), 2.7, 1.8), 1.4); d = su(d, ellip(q, (16.4, 4.9, 1.5), (3.3, 2.2, 1.6)), 0.9); return su(d, ellip(q, (-3.0, 7.6, 1.6), (4.0, 2.1, 1.6)), 1.0)
    sc('bod', body, (-20, -14, -1), (21, 14, 17), 0.34, SKB); FT = [[16.4, -4.9, 1.5], [-3.0, -7.6, 1.6], [16.4, 4.9, 1.5]]; TP = [(-15, 0, 5), (-22, -7, 4.6), (-18, -15, 4.8), (-7, -18.5, 5.0), (4, -18, 5.2), (11, -15.5, 6.0)]
elif V == 'b': # sitting very straight, chest out, nose in the air
    def body(p): q = sy(p); d = su(ellip(p, (-4, 0, 10), (7.4, 6.4, 9.6)), caps(p, (-1, 0, 13), (3.2, 0, 26), 6.2, 4.6), 4); d = su(d, ellip(q, (-4, 5.2, 5.2), (6.8, 3.5, 5.4)), 2); d = su(d, ellip(q, (4.0, 6.2, 1.7), (4.4, 2.2, 1.7)), 1.2); d = su(d, caps(q, (3.4, 3.1, 15), (6.4, 3.2, 2.4), 2.5, 1.8), 1.4); return su(d, ellip(q, (7.6, 3.2, 1.6), (3.1, 2.1, 1.6)), 1.0)
    sc('bod', body, (-13, -12, -1), (13, 12, 33), 0.34, SKB); FT = [[7.6, -3.2, 1.6], [4.0, -6.2, 1.7], [7.6, 3.2, 1.6]]; TP = [(-9, 0, 4), (-17, -3, 3.6), (-24, -6, 8), (-26, -8, 17), (-22, -9, 27), (-24, -9, 36)]
else:
    LG, BG, NK = ([((7.5, -4.4, 19), (8.2, -5.0, 10), (9.2, -5.0, 2.2)), ((8, 4.4, 19), (11.5, 5.0, 12), (17.0, 5.0, 11.4))], [((-10, -4.4, 19), (-8.0, -5.6, 13), (-14.2, -5.6, 7.4), (-12.8, -5.6, 2.2)), ((-10, 4.4, 19), (-11, 5.4, 13), (-18.6, 5.4, 7.6), (-17.6, 5.4, 2.2))], [(6, 0, 23), (11.5, 0, 31)]) if V == 'a' else ([((8, -4.4, 16), (11, -5.2, 9), (14.2, -5.2, 2.2)), ((7, 4.4, 16), (6, 5.0, 9), (6.6, 5.0, 2.2))], [((-11, -4.4, 18), (-8.6, -5.6, 12), (-15.4, -5.6, 7.0), (-14.0, -5.6, 2.2)), ((-11, 4.4, 18), (-13, 5.4, 12), (-20.8, 5.4, 7.2), (-20, 5.4, 2.2))], [(7, 0, 19), (11.5, 0, 26)])
    z0 = 21.5 if V == 'a' else 18.5
    def body(p):
        d = su(ellip(p, (-7, 0, z0), (9.6, 5.7, 6.2)), ellip(p, (4.5, 0, z0 - 0.2), (7.8, 6.3, 7.7)), 4); d = su(d, caps(p, NK[0], NK[1], 5.4, 4.6), 3); d = su(d, ellip(sy(p), (-10.5, 3.9, z0 - 2.0), (5.4, 3.1, 6.0)), 2)
        for J in LG: d = leg(d, p, J, (2.8, 1.9, 1.6))
        for J in BG: d = leg(d, p, J, (3.4, 2.4, 1.6, 1.5))
        return d
    sc('bod', body, (-27, -12, -1), (24, 12, 38), 0.36, SKB); FT = [[J[-1][0] + 1.6, J[-1][1], J[-1][2] - 0.6] for J in LG + BG]; TP = [(-15, 0, 23), (-23, -2, 25), (-29, -4, 33), (-28, -5, 43), (-33, -6, 52)] if V == 'a' else [(-16, 0, 20), (-25, -2, 20), (-33, -5, 16), (-41, -7, 15), (-48, -8, 20)]
META['tails']['tl'] = tail(TP, lambda u: 1.6 + 4.8 * math.sin(min(1, u * 1.02) * math.pi) ** 0.75 * (0.6 + 0.55 * u) * (1 if u < 0.8 else 1 - (u - 0.8) * 2.6), 'tl'); META['feet'] = FT
if V == 'a': META['bite'] = [H([(-4.6, -21.0, 21.0), (-4.4, -8.6, 14.3), (-4.4, -9.5, 13.2), (-4.0, -21.0, 9.4)]), H([(-5.4, -19.0, 26.0), (-5.0, -10.2, 19.0), (-4.8, -19.0, 18.0)])]
if V == 'a': META.update(cord=[[8.0, -5.6, 28.2], [11.2, -5.4, 25.4], [13.4, -3.0, 23.4], [14.0, 0.2, 22.8], [13.2, 3.2, 24.0], [11.4, 5.0, 26.4]], tooth=[13.7, -1.4, 23.2])
if V == 'b' and POSE != 'sad': # a crown of twigs, a size too large
    c0, M2 = Vector((-0.6, 0, 8.7)), Matrix.Rotation(math.radians(-9), 3, 'Y') @ Matrix.Rotation(math.radians(9), 3, 'X'); ring = lambda t, z, r: wo(c0 + M2 @ Vector((math.cos(t) * r, math.sin(t) * r * 0.98, z + 0.35 * math.sin(t * 3 + z))))
    for z, r, ph in ((0, 8.3, 0), (1.3, 8.0, 1.3)): tube('crw', [ring(t + ph, z + 0.35 * math.sin(t * 5 + ph), r) * C for t in np.linspace(0, 2 * math.pi, 60)[:-1]], [(0.80 + 0.12 * math.sin(k * 0.9)) * C for k in range(59)], BRK, 10, close=True)
    META['spikes'] = []
    for k in range(9): t = k / 9 * 2 * math.pi + 0.2; ln = 7.4 + 2.6 * (k % 2) + rt.normal() * 0.5; a, b = ring(t, 0.4, 8.2), ring(t + rt.normal() * 0.05, ln, 10.0 + rt.normal() * 0.4); m = (a + b) / 2 + Vector(rt.normal(size=3)) * 0.35; tube('crw', [v * C for v in curve([a, m, b], 5)], [(0.82 * (1 - 0.72 * i / 10)) * C for i in range(11)], BRK, 8); META['spikes'].append([list(b), list((b - a).normalized())])
CAM.update(az={'a': -37, 'b': -36, 'c': -40}[V], el={'a': 5, 'b': 6, 'c': 6}[V] + (7 if POSE == 'sad' else 0)); LIGHT.update(rim=560, key=250); json.dump(META, open(out + '.cub.json', 'w'))
