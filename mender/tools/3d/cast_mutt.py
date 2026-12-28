# The Mutterling: a knot of old roots that has listened for too long. Body, near arm (wa) and far arm (wb).
import json
BRK = flat('bark', (0.05, 0.035, 0.03), 0.9); rt = np.random.default_rng(8); META = {'tubes': [], 'tips': []}
def cv(P, n=9):
    P = [Vector(v) for v in P]; Q, o = [P[0]] + P + [P[-1]], []
    for i in range(1, len(Q) - 2):
        for k in range(n): t = k / n; o.append(0.5 * ((2 * Q[i]) + (Q[i + 1] - Q[i - 1]) * t + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * t * t + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * t ** 3))
    return o + [P[-1]]
def root(name, P, r0, r1, wob=0.35, tip=False, pw=0.8): # a root: fat, knotty, never quite straight
    L = cv(P); n = len(L) - 1; L = [v + Vector(rt.normal(size=3)) * wob * math.sin(i / n * math.pi) for i, v in enumerate(L)]; r = [(r0 + (r1 - r0) * (i / n) ** pw) * (1 + 0.055 * math.sin(i * 0.8 + r0 * 5) + 0.03 * math.sin(i * 2.1)) for i in range(n + 1)]
    tube(name, [v * C for v in L], [x * C for x in r], BRK, 16); META['tubes'].append([[*v, x] for v, x in zip(L, r)]); (META['tips'].append([list(L[-1]), list((L[-1] - L[-4]).normalized())]) if tip else None); return L
CC = np.array((0, 0, 25.0)); on = lambda az, el, k=1.0: Vector((CC[0] + 15.5 * k * math.cos(math.radians(el)) * math.cos(math.radians(az)), CC[1] + 17.0 * k * math.cos(math.radians(el)) * math.sin(math.radians(az)), CC[2] + 16.5 * k * math.sin(math.radians(el))))
FACE = [(-14, -20, 9.6, 5.4), (-74, 2, 5.2, 4.2), (36, -10, 4.6, 3.8), (-34, 50, 4.4, 3.1)]; EYE_ = [(-44, 19, 4.4), (9, 21, 3.5)] # mouths: where, how wide, how high. Two uneven eyes
def core(p):
    d = su(ellip(p, tuple(CC), (15.0, 16.5, 16.0)), ellip(p, (1, 0, 15), (12.5, 14, 9.5)), 4); d = d + 0.45 * np.sin(p[..., 2] * 0.55 + 2 * np.sin(p[..., 1] * 0.35)) * np.sin(p[..., 1] * 0.5)
    for az, el, r in EYE_: d = su(d, ellip(p, tuple(on(az, el + 13, 1.0)), (3.4, r * 1.35, 1.9)), 1.4) # heavy brows
    for az, el, w, h_ in FACE: d = ss(d, ellip(p, tuple(on(az, el, 1.06)), (3.2, w * 0.62, h_ * 0.72)), 1.0)
    for az, el, r in EYE_: d = ss(d, ellip(p, tuple(on(az, el, 1.08)), (3.4, r * 0.85, r * 0.95)), 1.0)
    return d
sc('bod', core, (-21, -22, 1), (22, 22, 48), 0.42, BRK)
w = lambda L: [on(a, e, k) for a, e, k in L]
for L, r0, r1 in (([(-100, -48, 1.05), (-92, -10, 1.10), (-98, 30, 1.08), (-70, 66, 1.05), (10, 78, 1.04), (80, 52, 1.05)], 3.4, 1.6), ([(-60, -52, 1.08), (-50, -34, 1.12), (-22, -44, 1.12), (14, -40, 1.12), (44, -34, 1.10), (66, -4, 1.08), (62, 34, 1.06), (30, 60, 1.05)], 3.0, 1.3), ([(130, -30, 1.05), (96, 6, 1.08), (60, 14, 1.10), (34, 14, 1.09), (24, 34, 1.08), (-6, 47, 1.08), (-54, 32, 1.08), (-86, 40, 1.05)], 2.5, 1.0), ([(-120, 10, 1.05), (-104, -20, 1.10), (-60, -24, 1.10), (-44, -8, 1.09), (-48, 2, 1.08)], 2.3, 0.8), ([(170, 20, 1.05), (150, 50, 1.08), (100, 72, 1.08), (-20, 66, 1.09), (-48, 78, 1.1)], 2.7, 1.2)): root('rt', w(L), r0, r1, 0.25)
for a, ln, r0 in ((-68, 15, 3.9), (-18, 13, 3.6), (30, 14, 3.5), (95, 13, 3.4), (-118, 13, 3.5), (165, 12, 3.2)): # feet
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); root('ft', [(c * 7, s * 8, 13), (c * 13, s * 14, 9.5), (c * (13 + ln * 0.35), s * (14 + ln * 0.35), 3.6), (c * (13 + ln * 0.8), s * (14 + ln * 0.8), 1.3), (c * (13 + ln * 1.15), s * (14 + ln * 1.15), 0.7)], r0, 0.5, 0.25); b = a + 24; c2, s2 = math.cos(math.radians(b)), math.sin(math.radians(b)); root('ft', [(c * (13 + ln * 0.3), s * (14 + ln * 0.3), 3.4), (c * 14 + c2 * ln * 0.62, s * 15 + s2 * ln * 0.62, 1.4), (c * 13 + c2 * ln * 1.0, s * 14 + s2 * ln * 1.0, 0.6)], r0 * 0.5, 0.35, 0.2)
for i in range(20): # a head of twigs
    a, e = rt.uniform(0, 360), rt.uniform(44, 86); b = on(a, e, 0.95); d_ = (b - Vector((0, 0, 21))).normalized(); d_.z += 0.12; ln = rt.uniform(8, 15); root('tw', [b, b + d_ * ln * 0.45 + Vector(rt.normal(size=3)) * 0.9, b + d_ * ln + Vector(rt.normal(size=3)) * 1.8], 1.05, 0.25, 0.3, True)
META['arms'] = {}
for s, nm in ((-1, 'wa'), (1, 'wb')): # long arms that end in too many fingers
    S0, E0, H0 = Vector((3, s * 14.5, 31)), Vector((6, s * 27, 33)), Vector((15, s * 31.5, 21 if s < 0 else 26)); root(nm, [S0, (S0 + E0) / 2 + Vector((0, 0, 3.4)), E0, (E0 + H0) / 2 + Vector((1.5, s * 1.6, 1)), H0], 2.9, 1.9, 0.25); META['arms'][nm] = [list(S0), list(H0)]
    for k in range(4): g = Vector((0.55 + 0.1 * k, s * (0.55 - 0.42 * k), -0.62 + 0.30 * k)).normalized(); root(nm, [H0 - g * 0.6, H0 + g * 4.0 + Vector((0, 0, 0.9)), H0 + g * 8.2 + Vector((0.4, 0, -0.6)), H0 + g * 11.0 + Vector((0.2, 0, -2.6))], 1.15, 0.18, 0.18)
nr = lambda az, el: list((on(az, el, 1.1) - on(az, el, 1.0)).normalized()); META['mouths'] = [[list(on(az, el, 1.045)), nr(az, el), w_, h_] for az, el, w_, h_ in FACE]; META['eyes'] = [[list(on(az, el, 1.03)), nr(az, el), r] for az, el, r in EYE_]
CAM.update(az=-30, el=7); json.dump(META, open(out + '.cub.json', 'w'))
