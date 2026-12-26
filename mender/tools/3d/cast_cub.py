# Soot, the shadow fox cub, in three versions. soota: ember tail and a night-light jar. sootb: scarf and a flopped ear. sootc: a smoke spirit.
import json
SKB, EYE, NOSE, CLOTH = flat('skb', (0.006, 0.005, 0.009), 0.7), emit((1.0, 0.3, 0.014), 2.3), flat('nose', (0.012, 0.008, 0.01), 0.2), flat('cloth', (0.7, 0.4, 0.05), 0.8)
V = who[-1]; PIV = Vector({'b': (9, 0, 17), 'd': (12, 0, 18)}.get(V, (2, 0, 17))); SH = Vector({'b': (8.5, 0, 0.5), 'c': (0, 0, 2), 'd': (11, 0, 2.5), 'e': (0.5, 0, 1.6)}.get(V, (0, 0, 0))) # SH: where the head sits
yaw, pitch, roll = {'a': (-10, -13, 7), 'b': (-12, -4, -9), 'c': (-8, -6, 5), 'd': (-14, -2, -7), 'e': (-6, -17, 3), 'f': (-14, -6, 5)}[V]; Rm = (Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(pitch), 3, 'Y') @ Matrix.Rotation(math.radians(roll), 3, 'X')); Rn = np.array(Rm)
wo = lambda v: Rm @ (Vector(v) + SH - PIV) + PIV; lo_ = lambda p: (p - np.array(PIV)) @ Rn + np.array(PIV) - np.array(SH) # head space to the world, and back
def curve(P, n=8):
    P = [Vector(v) for v in P]; Q, o = [P[0]] + P + [P[-1]], []
    for i in range(1, len(Q) - 2):
        for k in range(n): t = k / n; o.append(0.5 * ((2 * Q[i]) + (Q[i + 1] - Q[i - 1]) * t + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * t * t + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * t ** 3))
    return o + [P[-1]]
def tail(P, R, name): # a fat tail along a curve; R(u) = its radius
    L = curve(P); f = lambda p: np.minimum.reduce([caps(p, L[i], L[i + 1], R(i / len(L)), R((i + 1) / len(L))) for i in range(len(L) - 1)]); a = np.array([list(v) for v in L]); r = max(R(u) for u in np.linspace(0, 1, 20)) + 1.5
    sc(name, f, tuple(a.min(0) - r), tuple(a.max(0) + r), 0.42, SKB); return [list(v) for v in L]
META = {'v': V, 'tails': {}}
def head(p):
    p = lo_(p); q = sy(p); d = ellip(p, (5, 0, 25.5), (9.0, 9.8, 8.3)); d = su(d, ellip(q, (7.0, 5.9, 22.6), (5.0, 4.7, 4.3)), 2.5); d = su(d, caps(p, (11, 0, 23.2), (20.6, 0, 21.9), 4.0, 1.35), 2.6); d = su(d, ellip(p, (3.2, 0, 29.6), (7.6, 7.6, 7.0)), 3.5); d = su(d, ellip(q, (10.2, 4.8, 30.8), (2.8, 3.2, 1.3)), 2.5); return ss(d, ellip(q, (13.6, 4.95, 26.3), (3.5, 3.35, 3.6)), 0.7)
c_ = wo((5, 0, 25)); sc('hed', head, (c_.x - 14, c_.y - 14, c_.z - 13), (c_.x + 16, c_.y + 14, c_.z + 13), 0.34, SKB)
for s in (-1, 1):
    W3 = np.array((1.0, 0.72, 1)); flop = V == 'b' and s == -1
    if flop: ef = lambda p, s=s: (lambda h: ss(np.minimum(caps(h, (2.5, s * 5.6 * 0.72, 31.5), (1.2, s * 9.6 * 0.72, 40.5), 5.5, 4.0), caps(h, (1.2, s * 9.6 * 0.72, 40.5), (7.5, s * 15.5 * 0.72, 37.0), 4.0, 0.6)), caps(h, (6.2, s * 6.2 * 0.72, 34), (4.6, s * 9.2 * 0.72, 38.5), 3.4, 2.0), 0.7))(lo_(p) * W3)
    else: ef = lambda p, s=s: (lambda h: ss(caps(h, (2.5, s * 5.6 * 0.72, 31.5), (-2.0, s * 12.2 * 0.72, 49), 5.7, 0.6), caps(h, (6.6, s * 6.2 * 0.72, 34.5), (0.9, s * 12.0 * 0.72, 46.5), 4.0, 0.3), 0.7))(lo_(p) * W3)
    e = wo((1, s * 9, 40)); sc('ear', ef, (e.x - 13, e.y - 13, e.z - 14), (e.x + 13, e.y + 13, e.z + 13), 0.34, SKB); bal(wo((10.5, s * 4.85, 26.1)), 3.7, EYE, (0.8, 1, 1.1), Rm.to_4x4())
bal(wo((21.4, 0, 22.6)), 1.3, NOSE, (0.95, 1.25, 0.85), Rm.to_4x4())
H = lambda P: [list(wo(v)) for v in P]
smile = [(20.9, 0, 21.4), (20.2, 0, 20.5), (18.0, -1.5, 19.9), (15.4, -3.0, 19.8), (13.4, -4.5, 21.2)]; META.update(mouth=[H(curve(smile, 5)), H(curve([(x, -y, z) for x, y, z in smile[1:]], 5))], spots=[H([(10.6, s * 5.0 + s * a, 32.0 + b) for a, b in {'a': ((-1.5, 0.9), (1.3, -0.5)), 'b': ((-1.4, -0.7), (1.4, 0.9)), 'c': ((-1.3, 0.1), (1.3, 0.1)), 'd': ((-1.5, -1.1), (1.4, 0.8)), 'e': ((-1.4, -0.3), (1.4, 0.4)), 'f': ((-1.5, -1.0), (1.4, 0.7))}[V]]) for s in (-1, 1)], whisk=[H([(14.5, s * 2.4, 21.8 + 0.4 * k), (15.5, s * (7 + k), 21.4 + 1.3 * k), (13.5, s * (12 + k), 20.4 + 2.6 * k)]) for s in (-1, 1) for k in (0, 1, 2)], mark=H([(12.6, 0, 31.0), (11.2, 0, 33.0)]), nose=H([(21.4, 0, 22.6)])[0], head=H([(5, 0, 25.5)])[0], fang=H([(18.4, -1.3, 20.1), (17.5, -1.9, 20.0), (18.1, -1.6, 18.2)]))
if V in 'aef': # sitting, tail curled round behind (e: held up over the head like a lamp)
    def body(p): q = sy(p); d = su(ellip(p, (-3, 0, 9.5), (7.4, 6.6, 9.2)), caps(p, (0, 0, 11), (3, 0, 18), 6.0, 5.2), 4); d = su(d, ellip(q, (-3.4, 5.4, 5), (6.6, 3.7, 5.2)), 2); d = su(d, ellip(q, (4.2, 6.4, 1.7), (4.4, 2.3, 1.8)), 1.2); d = su(d, caps(q, (4.4, 2.9, 11.5), (6.6, 3.1, 2.4), 2.5, 2.0), 1.4); return su(d, ellip(q, (7.8, 3.1, 1.6), (3.0, 2.2, 1.7)), 1.0)
    sc('bod', body, (-13, -13, -1), (13, 13, 25), 0.34, SKB); META['tails']['tl'] = tail([(-8, 0, 4), (-17, -3, 6), (-24, -5, 17), (-25, -6, 31), (-20, -6, 44), (-13, -5, 54)] if V == 'e' else [(-8, 0, 4), (-15, -3, 3.6), (-21, -6, 8), (-22.5, -8, 17), (-18.5, -9, 26), (-19.5, -9, 34)], lambda u: 1.8 + 5.2 * math.sin(min(1, u * 1.02) * math.pi) ** 0.75 * (0.6 + 0.55 * u) * (1 if u < 0.8 else 1 - (u - 0.8) * 2.6), 'tl')
    META.update(cord=[[0.8, -6.2, 18.6], [4.2, -6.0, 16.4], [7.4, -3.6, 14.4], [9.0, -0.6, 13.7], [8.6, 2.6, 14.6], [6.8, 5.0, 16.4]], jar=[9.2, -0.7, 13.9], jarh=10.0, feet=[[7.8, -3.1, 1.6], [4.2, -6.4, 1.7], [7.8, 3.1, 1.6]])
elif V == 'd': # the pounce, all four paws off the ground
    def body(p):
        q = sy(p); d = su(caps(p, (-13, 0, 12.5), (6, 0, 16), 6.0, 6.3), caps(p, (6, 0, 16), (13, 0, 20), 5.8, 5.0), 3); d = su(d, ellip(q, (-13, 4.0, 12), (6.4, 3.6, 5.6)), 2)
        for a, b, c, e in (((8, -4.4, 13.5), (14, -7.4, 9.6), (20.5, -9.0, 7.6), 1), ((8, 4.4, 14), (15, 6.0, 12.6), (22.0, 6.6, 14.6), 1), ((-15, -4.6, 10), (-21, -5.6, 7), (-26.5, -5.8, 9.5), 1), ((-15, 4.6, 9.5), (-20.5, 5.4, 4.6), (-26, 5.6, 4.0), 1)): d = su(d, np.minimum(caps(p, a, b, 2.9, 2.2), caps(p, b, c, 2.2, 1.8)), 1.5); d = su(d, ball(p, c, 2.5), 1.0)
        return d
    sc('bod', body, (-31, -13, -1), (27, 13, 28), 0.36, SKB); META['tails']['tl'] = tail([(-17, 0, 15), (-25, -3, 21), (-34, -8, 23), (-43, -13, 23), (-51, -17, 29)], lambda u: 1.8 + 5.2 * math.sin(min(1, u * 1.02) * math.pi) ** 0.75 * (0.6 + 0.55 * u) * (1 if u < 0.8 else 1 - (u - 0.8) * 2.6), 'tl')
    META.update(cord=[[9.0, -6.2, 21.2], [12.0, -5.8, 18.4], [14.4, -3.4, 16.2], [15.2, -0.6, 15.6], [14.6, 2.6, 16.6]], jar=[14.9, -1.4, 16.0], jarh=9.0, jarr=0.75, feet=[[20.5, -9.0, 7.6], [22.0, 6.6, 14.6], [-26.5, -5.8, 9.5], [-26, 5.6, 4.0]], open=1, claws=[[[20.5 + 2.0, -9.0 + k * 1.3, 7.4 - abs(k) * 0.3], [20.5 + 4.6, -9.0 + k * 1.7, 6.2 - abs(k) * 0.4]] for k in (-1, 0, 1)] + [[[22.0 + 2.0, 6.6 + k * 1.3, 14.4 - abs(k) * 0.3], [22.0 + 4.6, 6.6 + k * 1.7, 13.4 - abs(k) * 0.4]] for k in (-1, 0, 1)])
elif V == 'b': # up on all fours, chest low, ready to pounce
    def body(p): q = sy(p); d = su(ellip(p, (-7, 0, 13.5), (8.5, 6.4, 6.9)), ellip(p, (4, 0, 12), (8, 6.6, 7.2)), 4); d = su(d, caps(p, (6, 0, 14), (11, 0, 19), 5.6, 5.0), 3); d = su(d, ellip(q, (-10, 4.6, 11), (5.6, 3.6, 6.2)), 2); d = su(d, caps(q, (-10.5, 5.6, 8.6), (-12.5, 5.8, 4.2), 2.9, 1.8), 1.2); d = su(d, ellip(q, (-10.6, 5.9, 1.6), (3.4, 2.1, 1.7)), 1.2); d = su(d, caps(q, (7, 4.6, 10), (10.5, 5.4, 2.6), 2.9, 2.0), 1.4); return su(d, ellip(q, (12, 5.5, 1.6), (3.2, 2.3, 1.7)), 1.0)
    sc('bod', body, (-19, -13, -1), (18, 13, 27), 0.36, SKB); META['tails']['tl'] = tail([(-14, 0, 15), (-21, -2, 17), (-26, -4, 25), (-23.5, -5, 35), (-28, -6, 43)], lambda u: 1.8 + 5.0 * math.sin(min(1, u * 1.04) * math.pi) ** 0.75 * (0.6 + 0.6 * u) * (1 if u < 0.8 else 1 - (u - 0.8) * 2.6), 'tl')
    n, a = Vector((9.2, 0, 16.6)), Vector((0.55, 0, 0.83)); b_ = Vector((0, 1, 0)); g_ = a.cross(b_); ring = lambda off, r1, r2, t: n + a * (off + 0.45 * math.sin(t * 2 + off)) + (b_ * math.cos(t) * r1 + g_ * math.sin(t) * r2)
    for off, rr, r1, r2 in ((-1.3, 2.3, 7.9, 7.3), (1.3, 2.0, 7.3, 6.7)): tb([ring(off, r1, r2, t) for t in np.linspace(0, 2 * math.pi, 72)], [rr * (1 + 0.05 * math.sin(k * 0.6)) for k in range(72)], CLOTH, 20)
    META['folds'] = [[list(ring(o, r1, r2, t) + (n - ring(o, r1, r2, t)).normalized() * -rr * 0.99) for t in np.linspace(a0, a1, 14)] for o, r1, r2, rr, a0, a1 in ((-1.0, 7.9, 7.3, 2.3, 3.3, 5.0), (-1.9, 7.9, 7.3, 2.2, 3.9, 5.6), (1.6, 7.3, 6.7, 2.0, 3.6, 5.3), (0.9, 7.3, 6.7, 2.0, 4.6, 5.9))]; META['ends'] = []
    for P, w0, w1, ph in (([(10.6, -8.0, 14.5), (6.5, -11.0, 13.4), (1.0, -12.6, 15.4), (-5.5, -13.4, 13.6), (-12.5, -14.2, 16.0)], 3.0, 6.4, 0.0), ([(10.8, -8.2, 13.8), (8.0, -11.0, 9.6), (3.5, -12.4, 7.6), (-1.5, -13.4, 7.8)], 2.6, 5.2, 1.6)): # two ends of cloth in the wind
        L = curve(P, 12); K = len(L) - 1
        def fn(u, t, L=L, K=K, w0=w0, w1=w1, ph=ph): i = min(K - 1, int(u * K)); c = L[i].lerp(L[i + 1], u * K - i); g = (L[i + 1] - L[i]).normalized(); up = Vector((0, -0.25, 1)); up = (up - g * up.dot(g)).normalized(); w = w0 + (w1 - w0) * u ** 0.8; return tuple(c + up * (t - 0.5) * w + Vector((0, 1, 0)) * (0.9 * math.sin(u * 7 + t * 2.2 + ph) * u))
        sheet('end', fn, 60, 14, CLOTH, 0.5, close=False); META['ends'].append([list(fn(1.0, t)) for t in np.linspace(0.04, 0.96, 9)] + [list((L[-1] - L[-3]).normalized())]); META['folds'] += [[list(Vector(fn(u, t)) + Vector((0, -0.6, 0))) for u in np.linspace(a0, a1, 14)] for t, a0, a1 in ((0.34, 0.05, 0.62), (0.68, 0.22, 0.93))]
    bal((11.2, -7.6, 14.2), 2.7, CLOTH, (1, 0.8, 1.05)); META.update(feet=[[12, -5.5, 1.6], [-10.6, -5.9, 1.6], [12, 5.5, 1.6]])
else: # floating, the body trails off into smoke
    def body(p): q = sy(p); d = su(ellip(p, (0, 0, 15), (6.4, 6.0, 7.2)), caps(p, (0, 0, 15), (3, 0, 20.5), 5.8, 5.2), 3); d = su(d, caps(q, (4.6, 3.6, 15.5), (9.6, 4.4, 11.0), 2.5, 1.9), 1.4); return su(d, ellip(q, (10.8, 4.5, 10.2), (2.6, 2.1, 1.8)), 1.0)
    sc('bod', body, (-10, -11, 5), (15, 11, 28), 0.34, SKB); w = lambda k, e: (lambda u: 0.4 + k * (1 - u) ** 0.8 * (1 - e * math.exp(-u * 9)))
    META['tails']['tl'] = tail([(-1, 0, 12), (-4, -1, 6), (-10, -4, 1.5), (-18, -6, 1), (-25, -7, 5), (-24, -7, 11), (-19.5, -7, 9.5)], w(6.2, 0.1), 'tl'); META['tails']['t2'] = tail([(-2, 0, 13), (-10, 1, 9), (-22, 2, 11), (-33, 3, 18), (-36, 3, 28), (-43, 3, 34), (-43, 3, 40)], w(5.0, 0.2), 't2'); META['tails']['t3'] = tail([(0, 0, 11), (-1, -1, 5), (-4, -2, 0), (0.5, -3, -4), (5, -3, -2.5)], w(4.4, 0.1), 't3')
CAM.update(az=-36, el=7); LIGHT.update(rim=560, key=250); json.dump(META, open(out + '.cub.json', 'w'))
