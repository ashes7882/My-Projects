# A stick fox: one of the pretend pack that Smudge built out of twigs and string. Body with legs, head (hed), tail (tl).
import json
BRK, WOD, STR, EYE = flat('bark', (0.05, 0.035, 0.03), 0.9), flat('whit', (0.4, 0.3, 0.2), 0.8), flat('string', (0.5, 0.45, 0.3), 0.8), emit((1.0, 0.6, 0.2), 1.0); rt = np.random.default_rng(11); META = {'tubes': [], 'tips': []}
def cv(P, n=7):
    P = [Vector(v) for v in P]; Q, o = [P[0]] + P + [P[-1]], []
    for i in range(1, len(Q) - 2):
        for k in range(n): t = k / n; o.append(0.5 * ((2 * Q[i]) + (Q[i + 1] - Q[i - 1]) * t + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * t * t + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * t ** 3))
    return o + [P[-1]]
def stick(name, P, r0, r1, wob=0.25, mat=BRK, tip=False):
    L = cv(P); n = len(L) - 1; L = [v + Vector(rt.normal(size=3)) * wob * math.sin(i / n * math.pi) for i, v in enumerate(L)]; r = [(r0 + (r1 - r0) * i / n) * (1 + 0.07 * math.sin(i * 0.9 + r0 * 7)) for i in range(n + 1)]; tube(name, [v * C for v in L], [x * C for x in r], mat, 12); META['tubes'].append([[*v, x] for v, x in zip(L, r)])
    if tip: META['tips'].append([name, list(L[-1]), list((L[-1] - L[-4]).normalized())])
    return L
def wrap(name, c, ax, r, turns=4, w=0.42): # string, wound round and round
    ax = Vector(ax).normalized(); u = ax.orthogonal().normalized(); v = ax.cross(u); L = [Vector(c) + ax * (t / turns - 0.5) * turns * w * 1.7 + (u * math.cos(t * 2 * math.pi) + v * math.sin(t * 2 * math.pi)) * (r + 0.12 * rt.normal()) for t in np.linspace(0, turns, turns * 18)]; tube(name, [q * C for q in L], [w * C] * len(L), STR, 8)
# the body: an armful of sticks, tied twice
for k in range(19):
    a = k * 2.399; q = 4.7 * math.sqrt((k + 0.5) / 19); y, z = q * math.cos(a), q * math.sin(a) * 1.05; e = rt.uniform(-2.4, 2.4); stick('bod', [(-13.0 + e, y * 1.15, 19.0 + z * 1.15), (-5, y * 0.86, 19.8 + z * 0.86), (4, y * 0.86, 20.8 + z * 0.86), (11.0 + rt.uniform(-1.8, 2.0), y * 1.18, 22.0 + z * 1.18)], rt.uniform(1.05, 1.5), rt.uniform(0.8, 1.2), 0.2)
wrap('bod', (-6.2, 0, 19.7), (1, 0, 0.10), 5.3, 5); wrap('bod', (5.6, 0, 21.1), (1, 0, 0.12), 5.4, 5)
FT = []
for J in ([(7.5, -4.6, 21.5), (9.6, -5.8, 12.5), (7.6, -6.2, 6.5), (9.6, -6.6, 0.8)], [(7.5, 4.6, 21.5), (12.5, 5.4, 13.5), (11.4, 5.8, 7.0), (14.6, 6.0, 0.8)], [(-9.5, -4.6, 20), (-7.4, -6.0, 12.5), (-12.6, -6.2, 7.0), (-10.8, -6.6, 0.8)], [(-9.5, 4.6, 20), (-12.5, 5.4, 13), (-17.0, 5.6, 7.4), (-15.4, 6.0, 0.8)]):
    L = stick('bod', J, 1.75, 1.1, 0.22); FT.append(list(L[-1])); e = L[-1]
    for g in ((3.0, -1.3, -0.35), (3.3, 0.4, -0.3), (2.2, 1.6, -0.35)): stick('bod', [e + Vector((0, 0, 0.9)), e + Vector(g) * 0.55, e + Vector(g)], 0.75, 0.28, 0.05)
    k = L[len(L) // 3]; stick('bod', [k, k + Vector((-1.2, 0.6, 1.8)), k + Vector((-2.0, 1.4 * (1 if e.y > 0 else -1), 3.6))], 0.6, 0.18, 0.08) # a snag that never got snapped off
wrap('bod', (7.7, -4.9, 19.6), (0.2, -0.1, -1), 2.1, 3, 0.36); wrap('bod', (-9.3, -4.9, 18.4), (0.2, -0.1, -1), 2.1, 3, 0.36)
stick('bod', [(8.5, 0, 22), (12.0, 0.2, 26), (14.0, 0, 30.5)], 2.3, 1.9, 0.12); stick('bod', [(8.0, -1.8, 22), (11.4, -1.6, 26), (13.0, -1.2, 30.0)], 1.5, 1.2, 0.12); wrap('bod', (12.2, -0.4, 26.6), (0.45, 0, 1), 2.9, 4, 0.40); META['feet'] = FT; META['neck'] = [13.2, -0.4, 28.6]
# the head: whittled out of one lump of wood, rather well
HC = Vector((17.0, 0, 34.0)); Rm = Matrix.Rotation(math.radians(-13), 3, 'Z') @ Matrix.Rotation(math.radians(3), 3, 'Y') @ Matrix.Rotation(math.radians(8), 3, 'X'); Rn = np.array(Rm); wo = lambda v: Rm @ Vector(v) + HC; lo_ = lambda p: (p - np.array(HC)) @ Rn
def head(p):
    p = lo_(p); q = sy(p); d = ellip(p, (0, 0, 0.4), (8.0, 8.3, 7.0)); f = lambda n, c: (q * (np.array(n) / np.linalg.norm(n))).sum(-1) - c
    for n, c in (((0.55, 0.75, 0.38), 6.6), ((0.30, 0.55, -0.78), 5.6), ((0.35, 0.10, 0.93), 6.5), ((-0.7, 0.6, 0.3), 6.7), ((0.10, 0.97, 0.05), 7.2), ((0.10, 0.35, 0.93), 6.4), ((0.28, 0.94, 0.25), 5.9)): d = np.maximum(d, f(n, c))
    m = caps(p, (4, 0, -1.4), (17.6, 0, -3.5), 5.4, 2.0) # the snout, with its own flat cuts
    for n, c in (((0.30, 0, 0.95), 1.75), ((0.16, 0.90, 0.40), 3.05), ((0.10, 0.50, -0.86), 4.7)): m = np.maximum(m, f(n, c))
    return np.maximum(su(d, m, 0.8), -ellip(q, (7.6, 4.3, 1.3), (2.6, 2.7, 2.7)))
c_ = wo((3, 0, 0)); sc('hed', head, (c_.x - 15, c_.y - 13, c_.z - 12), (c_.x + 18, c_.y + 13, c_.z + 12), 0.34, WOD)
for s, r in ((-1, 2.75), (1, 2.45)): bal(wo((7.0, s * 4.2, 1.3)), r, EYE, (0.9, 1, 1), Rm.to_4x4())
bal(wo((18.6, 0, -3.1)), 1.65, flat('nose', (0.02, 0.01, 0.02), 0.3), (0.95, 1.2, 0.95), Rm.to_4x4())
H = lambda P: [list(wo(v)) for v in P]; META.update(head=H([(0, 0, 0)])[0], eyes=H([(8.6, -4.6, 1.3), (8.6, 4.4, 1.3)]), ears=[[H([(-2.6, s * 4.6, 5.0)])[0], H([(-6.4, s * 10.5, 21.0)])[0]] for s in (-1, 1)], mouth=[H([(17.4, -0.8, -5.0), (14.6, -2.6, -5.2), (11.2, -4.2, -4.5), (7.6, -5.4, -2.8), (6.0, -5.9, -1.2)])], teeth=[H([(x, y, z), (x - 0.5, y - 0.12, z - 1.7)]) for x, y, z in ((14.2, -2.75, -5.1), (12.4, -3.6, -4.8), (10.4, -4.45, -4.2))], face=list(Rm @ Vector((1, 0, 0))), nose=H([(18.6, 0, -3.1)])[0])
# the tail: a broom
TA = Vector((-12.5, 0, 20.5)); D0 = Vector((-0.80, -0.14, 0.62)).normalized(); stick('tl', [TA + Vector((3, 0, -1.5)), TA + D0 * 5, TA + D0 * 11], 1.7, 1.5, 0.1)
for k in range(46):
    a = k * 2.399; q = math.sqrt((k + 0.5) / 46); u = D0.orthogonal().normalized(); v = D0.cross(u); o_ = u * math.cos(a) * q + v * math.sin(a) * q; b = TA + D0 * 9 + o_ * 1.8; ln = rt.uniform(16, 23) * (1 - 0.22 * q); stick('tl', [b, b + D0 * ln * 0.45 + o_ * 3.4, b + D0 * ln + o_ * 6.4 + Vector((0, 0, 1.6 * (1 - q)))], 0.62, 0.22, 0.25, BRK, k % 2 == 0)
wrap('tl', TA + D0 * 11.2, D0, 2.5, 5, 0.42); META['root'] = list(TA); META['tail'] = [list(TA + D0 * x) for x in np.linspace(0, 32, 30)]
CAM.update(az=-36, el=6); json.dump(META, open(out + '.cub.json', 'w'))
