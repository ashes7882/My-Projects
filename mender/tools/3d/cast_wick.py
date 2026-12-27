# The Coldwick: one of the Lamplighter's servants, a walking lamp with nobody inside.
import json
m_ = lambda n: flat(n, (0.5, 0.5, 0.5), 0.6); GLD, GLS, BLK, WHT = m_('gld'), m_('glass'), m_('blk'), m_('wht'); MT = {'v': 'w'}
LM = T(Vector((0, 0, 20)) * C) @ Matrix.Rotation(math.radians(6), 4, 'X') @ Matrix.Rotation(math.radians(5), 4, 'Y') @ Sc(C, C, C); at = lambda v: list((LM @ Vector(v)) / C); hexa = lambda r, z, k: (r * math.cos(k * math.pi / 3), r * math.sin(k * math.pi / 3), z)
def curve(P, n=8):
    P = [Vector(v) for v in P]; Q, o = [P[0]] + P + [P[-1]], []
    for i in range(1, len(Q) - 2):
        for k in range(n): t = k / n; o.append(0.5 * ((2 * Q[i]) + (Q[i + 1] - Q[i - 1]) * t + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * t * t + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * t ** 3))
    return o + [P[-1]]
for a, dz in ((-0.95, 0), (0.75, 0), (3.0, 0)): u = Vector((math.cos(a), math.sin(a), 0)); P = curve([u * 6 + Vector((0, 0, 21)), u * 15 + Vector((0, 0, 21)), u * 17.5 + Vector((0, 0, 11)), u * 14 + Vector((0, 0, 3.0)), u * 18.5 + Vector((0, 0, 1.4))]); tb(P, list(np.linspace(1.9, 1.2, len(P))), GLD, 14); bal(u * 16.6 + Vector((0, 0, 17)), 2.2, GLD); bal(u * 18.8 + Vector((0, 0, 1.6)), 1.9, BLK)
lathe('base', [(0, -2.5), (4, -2.2), (7.4, 0.2), (10.6, 1.0), (11.4, 3.2), (9.6, 4.4), (0, 4.4)], GLD, 48, LM); lathe('wglass', [(0, 4.2), (9.6, 4.3), (12.6, 25), (0, 25.2)], GLS, 6, LM)
for k in range(6): tb([at(hexa(10.2, 3.8, k)), at(hexa(13.2, 25.6, k))], 1.0, GLD, 10); tb([at(hexa(13.2, 25.6, k)), at(hexa(13.2, 25.6, k + 1))], 1.0, GLD, 10); tb([at(hexa(10.2, 4.2, k)), at(hexa(10.2, 4.2, k + 1))], 0.9, GLD, 10)
lathe('roof', [(0, 25.4), (16.4, 24.6), (17.6, 25.8), (16.2, 27.2), (11.0, 31.0), (7.4, 37.0), (4.4, 38.6), (5.4, 40.4), (3.4, 42.4), (0, 42.8)], BLK, 56, LM); lathe('trim', [(16.6, 24.4), (18.0, 25.8), (16.6, 27.1), (15.8, 25.6)], GLD, 56, LM); tb([at((0, 4.6 * math.cos(a), 46.4 + 4.6 * math.sin(a))) for a in np.linspace(0, 6.283, 36)[:-1]], 0.95, GLD, 10, close=True)
bow = [at((13.2, s * y, 1.8 + z)) for s, y, z in ((-1, 5.4, 2.8), (-1, 5.6, -2.6), (-1, 0.6, 0), (1, 0.6, 0))]; sc('bow', lambda p: np.minimum(np.minimum(ellip(p, tuple(at((12.6, -3.6, 2.0))), (1.5, 3.6, 2.6)), ellip(p, tuple(at((12.6, 3.6, 2.0))), (1.5, 3.6, 2.6))), ellip(p, tuple(at((13.0, 0, 2.0))), (1.7, 1.6, 1.7))), (6, -10, 14), (20, 10, 30), 0.35, WHT)
E = [(-1, [at((3, -11, 6)), (9, -23, 25), (21, -27, 34)]), (1, [at((3, 11, 6)), (4, 24, 22), (15, 28, 27)])] # thin arms
for s, P in E: L = curve(P, 9); tb(L, [1.5] * len(L), GLD, 12); bal(P[1], 2.2, GLD); bal(P[2], 3.3, WHT); [tb([Vector(P[2]) + Vector((0.5, 0, 0)), Vector(P[2]) + Vector((3.6, (k - 1) * 2.4 * 1.0, 2.6 - abs(k - 1))), Vector(P[2]) + Vector((5.4, (k - 1) * 1.8, 0.4))], [1.35, 1.25, 0.9], WHT, 10) for k in range(3)] if s > 0 else None
h_ = Vector(E[0][1][2]); ax = Vector((0.20, -0.10, 1)).normalized(); tb([h_ - ax * 26, h_ + ax * 30], 0.95, GLD, 12); MS = T((h_ + ax * 28) * C) @ ax.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Sc(C, C, C); lathe('snuf', [(6.4, 0), (7.0, 0.8), (4.6, 7), (1.9, 12), (0, 13)], BLK, 40, MS); lathe('sntr', [(6.2, -0.6), (7.4, 0.4), (6.2, 1.4)], GLD, 40, MS)
for k in range(4): tb([h_ + ax * (k - 1.5) * 2.1 + Vector((1.9 * math.cos(t), 1.9 * math.sin(t), 0)) for t in np.linspace(-2.4, 1.8, 10)], 1.05, WHT, 10)
MT['pane'] = [at(hexa(10.2, 4.2, k)) for k in range(6)] + [at(hexa(13.2, 25.4, k)) for k in range(6)]; MT['face'] = dict(o=at((0, 0, 0)), z=at((0, 0, 1))); MT['wand'] = [list(h_ - ax * 26), list(h_ + ax * 42)]; MT['arm'] = at((3, -11, 6)); MT['neck'] = [0, 0, 20]
CAM.update(az=-32, el=6); LIGHT.update(rim=560, key=250); json.dump(MT, open(out + '.cub.json', 'w'))
