# Mother Dusk, the great shadow wolf, in three versions. wolfa: the sun burns inside her ribs. wolfb: it hangs in a crown of branches. wolfc: she is made of night sky, and it is her one bright eye.
import json
SKB, NOSE = flat('skb', (0.006, 0.005, 0.009), 0.7), flat('nose', (0.012, 0.008, 0.01), 0.2); MAWM = emit((1.0, 0.25, 0.02), 1.0); MAWM.name = 'maw'; BRK = flat('bark', (0.05, 0.035, 0.03), 0.9); TTH = flat('fang2', (0.8, 0.75, 0.65), 0.4)
V = who[-1]
def curve(P, n=8):
    P = [Vector(v) for v in P]; Q, o = [P[0]] + P + [P[-1]], []
    for i in range(1, len(Q) - 2):
        for k in range(n): t = k / n; o.append(0.5 * ((2 * Q[i]) + (Q[i + 1] - Q[i - 1]) * t + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * t * t + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * t ** 3))
    return o + [P[-1]]
def tail(P, R, name):
    L = curve(P); f = lambda p: np.minimum.reduce([caps(p, L[i], L[i + 1], R(i / len(L)), R((i + 1) / len(L))) for i in range(len(L) - 1)]); a = np.array([list(v) for v in L]); r = max(R(u) for u in np.linspace(0, 1, 20)) + 1.5
    sc(name, f, tuple(a.min(0) - r), tuple(a.max(0) + r), 0.6, SKB); return [list(v) for v in L]
META = {'v': V, 'tails': {}}
# ---- the head, in its own space: skull at the origin, nose along +x
HP = {'a': (34, -3, 45), 'b': (27, -2, 63), 'c': (41, -4, 33), 'd': (31, -4, 53)}[V]; yaw, pitch, roll = {'d': (-22, 11, -5), 'a': (-10, 8, 4), 'b': (-9, 3, -3), 'c': (-9, 3, 8)}[V]; OPEN = {'d': 0, 'a': 17, 'b': 0, 'c': 9}[V]
Rm = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(pitch), 3, 'Y') @ Matrix.Rotation(math.radians(roll), 3, 'X'); Rn = np.array(Rm); HS = 1.12
wo = lambda v: Rm @ (Vector(v) * HS) + Vector(HP); lo_ = lambda p: ((p - np.array(HP)) @ Rn) / HS
Jm = np.array(Matrix.Rotation(math.radians(OPEN), 3, 'Y')); JP = np.array((2.0, 0, -4.2)); jl = lambda h: (h - JP) @ Jm + JP; jw = lambda v: Vector(Jm @ (np.array(v, float) - JP) + JP) # the lower jaw swings on its hinge
def skull(p):
    h = lo_(p); q = sy(h); d = ellip(h, (0, 0, 0), (8.4, 7.4, 6.9)); d = su(d, ellip(h, (3.4, 0, 2.4), (5.8, 5.4, 4.3)), 2.5); d = su(d, ellip(q, (0.2, 5.0, -2.8), (5.6, 3.7, 4.8)), 2.2)
    m = h * np.array((1, 1.12, 1)); d = su(d, caps(m, (5, 0, -0.9), (19.4, 0, -2.9), 4.2, 2.45), 2.4); d = su(d, ellip(h, (17.6, 0, -2.9), (3.6, 2.8, 2.3)), 1.0); d = su(d, caps(q, (3.4, 6.2, 4.9), (9.2, 2.0, 3.2), 1.5, 1.3), 1.3); d = ss(d, ellip(q, (8.4, 4.5, 1.6), (3.2, 1.9, 1.5)), 0.7)
    return ss(d, ellip(h, (13.5, 0, -6.4), (9.5, 4.6, 2.2)), 0.8) if OPEN else d
def jaw(p): h = jl(lo_(p)); m = h * np.array((1, 1.15, 1)); d = su(caps(m, (2.5, 0, -5.0), (17.2, 0, -6.5), 3.0, 1.6), ellip(sy(h), (2.4, 3.6, -4.4), (3.8, 2.4, 3.2)), 1.5); return ss(d, ellip(h, (12.2, 0, -4.0), (7.4, 2.4, 1.5)), 0.5) if OPEN else d
c_ = wo((5, 0, 0)); sc('hed', skull, (c_.x - 20, c_.y - 16, c_.z - 17), (c_.x + 18, c_.y + 16, c_.z + 17), 0.4, SKB); sc('jaw', jaw, (c_.x - 14, c_.y - 14, c_.z - 20), (c_.x + 18, c_.y + 13, c_.z + 9), 0.4, SKB)
back = {'d': 0.6, 'a': 4.5, 'b': 0.0, 'c': 3.0}[V] # ears laid back when she threatens
for s in (-1, 1):
    W3 = np.array((1.0, 0.72, 1)); ef = lambda p, s=s: (lambda h: ss(caps(h, (-1.6, s * 4.9 * 0.72, 4.8), (-3.6 - back, s * 7.6 * 0.72, 13.6 - back * 0.45), 4.1, 0.5), caps(h, (1.6, s * 5.3 * 0.72, 6.9), (-1.4 - back, s * 7.6 * 0.72, 12.2 - back * 0.45), 2.7, 0.25), 0.6))(lo_(p) * W3)
    e = wo((-3, s * 7, 10)); sc('ear', ef, (e.x - 14, e.y - 12, e.z - 13), (e.x + 13, e.y + 12, e.z + 14), 0.36, SKB)
bal(wo((21.1, 0, -1.6)), 1.75 * HS, NOSE, (0.95, 1.25, 0.9), Rm.to_4x4()); H = lambda P: [list(wo(v)) for v in P]
if OPEN:
    bal(wo((9.5, 0, -5.4)), 3.0 * HS, MAWM, (2.4, 1.05, 0.72), Rm.to_4x4())
    for s in (-1, 1):
        for x, l_ in ((18.7, 1.5), (17.0, 4.6), (14.8, 1.9), (12.7, 2.3), (10.6, 2.1)): y = s * (1.1 if x > 18 else 2.0 + (17.0 - x) * 0.10); tooth(wo((x, y, -4.3)), wo((x + 0.4, y * 1.04, -4.5 - l_)), 0.78 * HS if l_ > 3 else 0.6 * HS, TTH)
        for x, l_ in ((16.8, 1.2), (15.3, 3.6), (13.1, 1.6), (11.0, 1.8)): y = s * (0.9 if x > 16 else 1.7 + (15.3 - x) * 0.12); tooth(wo(jw((x, y, -4.9))), wo(jw((x + 0.35, y * 1.05, -4.7 + l_))), 0.7 * HS if l_ > 3 else 0.55 * HS, TTH)
# what the pen draws later, given in head space: almond eyes, lips, scars
META['eyes'] = [{'s': s, 'in': H([(10.6, s * 2.5, 0.7)])[0], 'out': H([(5.6, s * 6.5, 3.5)])[0], 'top': H([(8.6, s * 4.7, 3.1)])[0], 'low': H([(8.4, s * 5.2, 0.2)])[0], 'n': list(Rm @ Vector((0.62, s * 0.78, 0.1)))} for s in (-1, 1)]
META['mouth'] = [H(curve([(20.6, 0, -4.0), (19.8, s * 1.3, -5.0), (15.6, s * 2.7, -5.1), (9.8, s * 3.7, -4.6), (6.2, s * 5.2, -3.4)], 6)) for s in (-1, 1)]; META['whisk'] = [H([(14.5, s * 2.6, -3.0 - 0.4 * k), (15.0, s * (6 + k), -3.6 - 0.8 * k), (12.5, s * (10.5 + k), -3.2 - 1.8 * k)]) for s in (-1, 1) for k in (0, 1, 2)]
META.update(nose=H([(21.3, 0, -1.6)])[0], head=H([(0, 0, 0)])[0], scar=[H([(9.2, -3.6, 5.6), (8.8, -4.6, 2.0), (9.6, -4.4, -2.2)]), H([(13.8, -2.6, 0.6), (12.4, -3.4, -1.8), (12.8, -3.4, -3.4)])], face=list(Rm @ Vector((1, 0, 0))), up=list(Rm @ Vector((0, 0, 1))))
# ---- the body: (shoulder, elbow, wrist, paw) and (hip, knee, hock, paw) for each leg
def leg(d, p, J, r, k=2.0):
    for i in range(len(J) - 1): d = su(d, caps(p, J[i], J[i + 1], r[i], r[i + 1]), k if i == 0 else 0.9)
    c = J[-1]; d = su(d, ellip(p, (c[0] + 2.6, c[1], 2.3), (5.6, 3.7, 2.5)), 1.0)
    return su(d, np.minimum.reduce([ellip(p, (c[0] + 6.0 - abs(j) * 0.5, c[1] + j * 2.0, 1.9), (2.5, 1.25, 1.9)) for j in (-1.5, -0.5, 0.5, 1.5)]), 0.5)
if V in 'ad': # d: the same stance, when she has stopped threatening anybody. a: braced, chest low, head thrust forward
    LG = [((12, -7, 30), (15, -8.4, 17), (22, -8.8, 6), (23, -8.8, 3)), ((10, 7, 30), (7, 8, 17), (8.5, 8, 6), (9, 8, 3))]; BG = [((-20, -6.5, 30), (-15, -8.5, 20), (-27, -8.6, 11.5), (-25, -8.6, 3)), ((-20, 6.5, 30), (-24, 8, 20), (-37, 8, 12), (-36, 8, 3))]; NK = [(12, 0, 37), (24, -1.5, 43), (32, -2.8, 44)]; TR = lambda p: su(su(ellip(p, (8, 0, 34), (13.5, 10.2, 13.0)), ellip(p, (-7, 0, 34.5), (16, 8.4, 9.6)), 5), ellip(p, (-20, 0, 33.5), (10.5, 8.6, 10.2)), 5)
    TL = [(-27, 0, 36), (-37, -3, 36), (-48, -7, 30), (-60, -10, 28), (-70, -12, 35), (-74, -12, 45)]; hump = ((6, 0, 45), (11, 6.2, 5.6))
if V == 'd': NK = [(12, 0, 38), (21, -1.5, 47), (28, -3, 51)]
if V == 'b': # standing tall and still
    LG = [((12, -6.6, 32), (13, -7.6, 18), (15.5, -7.6, 6), (16, -7.6, 3)), ((12, 6.6, 32), (14.5, 7.4, 18), (20, 7.4, 6), (20.5, 7.4, 3))]; BG = [((-18, -6.2, 32), (-14, -8, 21), (-23, -8, 12), (-21, -8, 3)), ((-18, 6.2, 32), (-19, 7.6, 21), (-31, 7.6, 12), (-29.5, 7.6, 3))]; NK = [(11, 0, 40), (19, -0.8, 52), (25, -1.8, 61)]; TR = lambda p: su(su(ellip(p, (8, 0, 36), (12.5, 9.8, 13.5)), ellip(p, (-6, 0, 36), (15, 8.0, 9.6)), 5), ellip(p, (-18, 0, 35), (10, 8.2, 10)), 5)
    TL = [(-25, 0, 37), (-33, -2, 35), (-40, -5, 26), (-45, -7, 17), (-53, -9, 12), (-62, -10, 14)]; hump = ((6, 0, 47), (10, 5.8, 4.6))
elif V == 'c': # prowling, long and low, one paw stretched out in front
    LG = [((14, -7, 28), (23, -8.4, 18), (36, -9, 7), (37, -9, 3)), ((10, 7, 28), (4, 8, 17), (0, 8, 6.5), (0.5, 8, 3))]; BG = [((-24, -6.5, 29), (-21, -8.4, 19), (-33, -8.6, 11), (-31, -8.6, 3)), ((-24, 6.5, 29), (-31, 7.8, 19), (-44, 7.8, 11.5), (-43, 7.8, 3))]; NK = [(13, 0, 34), (27, -1.6, 36.5), (38, -3.4, 33.5)]; TR = lambda p: su(su(ellip(p, (9, 0, 31), (14, 9.2, 11.0)), ellip(p, (-9, 0, 32), (18, 7.4, 8.0)), 5), ellip(p, (-24, 0, 31.5), (10.5, 8.0, 9.2)), 5)
    TL = [(-31, 0, 34), (-42, -3, 38), (-53, -7, 37), (-64, -10, 30), (-76, -12, 30), (-86, -13, 39)]; hump = ((7, 0, 40.5), (11, 5.4, 5.6))
rn = {'d': (9.4, 8.4, 7.2), 'a': (9.4, 8.6, 7.4), 'b': (9.0, 7.8, 6.8), 'c': (8.4, 7.2, 6.4)}[V]; fr, br = ((4.9, 3.3, 2.4, 2.3), (6.8, 4.3, 2.4, 2.2)) if V != 'c' else ((4.4, 2.8, 2.0, 2.0), (6.2, 3.8, 2.1, 1.9))
def body(p):
    d = su(TR(p), ellip(p, *hump), 3.5); d = su(d, np.minimum(caps(p, NK[0], NK[1], rn[0], rn[1]), caps(p, NK[1], NK[2], rn[1], rn[2])), 4)
    for J in LG: d = leg(d, p, J, fr, 2.6)
    for J in BG: d = leg(d, p, J, br, 2.6)
    return d
sc('bod', body, (-46, -17, -1), (50, 17, 74), 0.52, SKB); META['tails']['tl'] = tail(TL, lambda u: 2.6 + 6.0 * math.sin(min(1, u * 1.02) * math.pi) ** 0.8 * (0.62 + 0.5 * u) * (1 if u < 0.8 else 1 - (u - 0.8) * 2.4), 'tl')
META.update(feet=[list(J[-1]) for J in LG + BG], neck=[list(v) for v in NK], claws=[[[J[-1][0] + 7.5 - abs(j) * 0.4, J[-1][1] + j * 2.05, 1.9], [J[-1][0] + 9.9 - abs(j) * 0.5, J[-1][1] + j * 2.2, 0.1]] for J in LG + BG for j in (-1.5, -0.5, 0.5, 1.5)])
META['ribs'] = {'c': [-3.0, -9.0, 34.5], 'rx': 16.0, 'rz': 10.8}
if V == 'b': # the crown: old branches with the piece of the sun caught between them
    META['twigs'] = []; META['sun'] = H([(-3.2, 0, 26.0)])[0]
    rt = np.random.default_rng(5); META['leaves'] = []
    def limb(P, r0, r1, wob=0.5): # a crooked branch: it changes its mind at every knot
        L = curve(P, 6); L = [v + Vector(rt.normal(size=3)) * wob * (0.2 + 0.8 * math.sin(i / (len(L) - 1) * math.pi)) for i, v in enumerate(L)]; n = len(L) - 1
        tb([wo(v) for v in L], [(r0 + (r1 - r0) * (i / n) ** 0.8) * (1 + 0.16 * math.sin(i * 2.3 + r0 * 9)) * HS for i in range(n + 1)], BRK, 12); META['twigs'].append(H(L)); return L
    for s in (-1, 1):
        m = limb([(-7.0, s * 2.6, 3.6), (-7.4, s * 6.6, 10.0), (-6.6, s * 12.4, 15.5), (-5.6, s * 15.6, 22.5), (-4.4, s * 13.2, 30.5), (-3.4, s * 7.4, 36.5), (-2.8, s * 1.6, 39.0)], 2.3, 0.55, 0.42) # the two sides bend over and nearly meet
        g_ = Vector((0, -s, 0)); limb([m[8], m[8] + g_ * 4.0 + Vector((1.6 * s, 0, 1.2)), m[8] + g_ * 8.5 + Vector((2.2 * s, 0, 1.6 + s * 0.7)), m[8] + g_ * 13.0 + Vector((1.6 * s, 0, 4.4 + s * 0.6)), m[8] + g_ * 15.0 + Vector((0, 0, 8.0))], 1.15, 0.2, 0.35) # two boughs cross under the light, like hands
        for i, dv in ((9, (-1.5, s * 8, 1.5)), (12, (-0.5, s * 7.5, 6.5)), (16, (1.0, s * 10.5, 5.5)), (20, (-1.5, s * 7.5, 10.0)), (24, (1.0, s * 5.5, 11.5)), (28, (-1.0, s * 2.5, 9.0)), (18, (3.2, -s * 5.4, 3.6)), (25, (2.4, -s * 4.0, -3.4))):
            a = m[min(i, len(m) - 1)]; g = Vector(dv); L = limb([a, a + g * 0.45 + Vector(rt.normal(size=3)) * 0.8, a + g], 1.0, 0.22, 0.3); q = L[len(L) // 2]; u = Vector((g.y * 0.3, -g.x * 0.3 + s * 1.2, abs(g.z) * 0.35 + 2.4)); limb([q, q + u * 0.6 + Vector(rt.normal(size=3)) * 0.4, q + u], 0.5, 0.16, 0.18)
            META['leaves'] += [H([L[-1 - e_], L[-1 - e_] + Vector(rt.normal(size=3)) * 1.2 + Vector((0, 0, -1.6))]) for e_ in (0, 5)]
CAM.update(az={'d': -40, 'a': -40, 'b': -36, 'c': -42}[V], el={'d': 5, 'a': 5, 'b': 5, 'c': 8}[V]); LIGHT.update(rim=560, key=250); json.dump(META, open(out + '.cub.json', 'w'))
