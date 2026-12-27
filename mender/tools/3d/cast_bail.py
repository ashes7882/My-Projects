# The Bailiff: a walking iron bell with a jail window for a face. He comes when you cannot pay.
import json
m_ = lambda n: flat(n, (0.5, 0.5, 0.5), 0.6); GLD, BLK, COAT, SKN, WHT, LIN = [m_(n) for n in ('gld', 'blk', 'coat', 'glove', 'wht', 'lin')]; EY = emit((0.6, 0.8, 1.0), 2.0); MT = {'v': 'l'}
def curve(P, n=8):
    P = [Vector(v) for v in P]; Q, o = [P[0]] + P + [P[-1]], []
    for i in range(1, len(Q) - 2):
        for k in range(n): t = k / n; o.append(0.5 * ((2 * Q[i]) + (Q[i + 1] - Q[i - 1]) * t + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * t * t + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * t ** 3))
    return o + [P[-1]]
BM = T(Vector((0, 0, 0))) @ Matrix.Rotation(math.radians(5), 4, 'Y') @ Sc(C, C, C); at = lambda v: list((BM @ Vector(v)) / C); PR = [(0, 126), (3.5, 125.6), (7.5, 121), (13, 108), (20, 88), (29.5, 62), (41, 38), (49, 27), (52, 21), (50, 18.5), (46.5, 21), (0, 24)]
R_ = lambda z: float(np.interp(-z, [-p[1] for p in PR[2:9]], [p[0] for p in PR[2:9]]))
lathe('bell', PR, BLK, 72, BM)
for z, w in ((23.5, 5.0), (52, 3.0), (92, 2.6)): lathe('band', [(R_(z - w / 2) + 0.2, z - w / 2), (R_(z - w / 2) + 1.8, z - w / 2 + 0.3), (R_(z + w / 2) + 1.8, z + w / 2 - 0.3), (R_(z + w / 2) + 0.2, z + w / 2)], GLD, 72, BM); [bal(at(((R_(z) + 1.9) * math.cos(a), (R_(z) + 1.9) * math.sin(a), z)), 1.25 if w > 2.8 else 0.95, BLK) for a in np.linspace(0, 6.283, (26 if z < 30 else 18 if z < 60 else 10) + 1)[:-1]]
lathe('knob', [(0, 124), (5.2, 124), (6.2, 126), (4.4, 128.5), (3.0, 130), (0, 130.4)], GLD, 40, BM); tb([at((0, 6.0 * math.cos(a), 135.6 + 6.0 * math.sin(a))) for a in np.linspace(0, 6.283, 40)[:-1]], 1.35, GLD, 12, close=True)
FM = BM @ Matrix.Translation((25.2, 0, 73)) @ Matrix.Rotation(math.radians(-20.5), 4, 'Y'); ft = lambda v: list((FM @ Vector(v)) / C) # the jail window
box('hole', (2.4, 25, 17), LIN, FM @ Matrix.Translation((0.6, 0, 0)), 0.05)
for y in (-13.4, 13.4): box('fr', (5.0, 3.0, 22), GLD, FM @ Matrix.Translation((1.2, y, 0)), 0.08)
for z in (-9.6, 9.6): box('fr', (5.0, 29.6, 3.0), GLD, FM @ Matrix.Translation((1.2, 0, z)), 0.08)
for y in (-7.6, 0, 7.6): tb([ft((3.4, y, -9)), ft((3.4, y, 9))], 0.95, BLK, 10)
for s in (-1, 1): bal(ft((1.7, s * 3.9, 0.6)), 2.5, EY, (0.5, 1.0, 0.72)); bal(ft((4.2, s * 13.4, 9.6)), 1.2, BLK); bal(ft((4.2, s * 13.4, -9.6)), 1.2, BLK); tb([ft((3.2, s * 1.8, 5.4)), ft((3.6, s * 6.6, 7.9))], 0.7, BLK, 8)
KM = BM @ Matrix.Translation((37.4, 0, 41.5)) @ Matrix.Rotation(math.radians(63), 4, 'Y'); lathe('plate', [(0, 0.4), (6.6, 0.4), (7.4, 1.4), (6.4, 2.6), (0, 2.6)], GLD, 48, KM); lathe('kh', [(0, 2.7), (2.5, 2.7), (2.4, 3.1), (0, 3.1)], LIN, 32, KM @ Matrix.Translation((-1.4, 0, 0))); mesh('kh', [tuple(v) for v in ((-1.0, -1.0, 2.9), (-1.0, 1.0, 2.9), (4.2, 1.9, 2.9), (4.2, -1.9, 2.9), (-1.0, -1.0, 3.2), (-1.0, 1.0, 3.2), (4.2, 1.9, 3.2), (4.2, -1.9, 3.2))], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], LIN, M=KM, smooth=False) # a keyhole for a mouth
for i, (a, z, w, h, r_) in enumerate(((-0.95, 38, 13, 17, 9), (0.72, 63, 9.5, 12.5, -11), (-0.62, 101, 6, 8, 14))): r0 = R_(z) + 1.4; sl = math.atan2(R_(z - 6) - R_(z + 6), 12); M = BM @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((r0, 0, z)) @ Matrix.Rotation(-sl, 4, 'Y') @ Matrix.Rotation(math.radians(r_), 4, 'X'); box('note', (0.5, w, h), WHT, M, 0.02); lathe('nail', [(0, 0), (0.9, 0), (0.7, 0.8), (0, 1.0)], GLD, 16, M @ Matrix.Translation((0.4, 0, h * 0.42)) @ Matrix.Rotation(math.radians(90), 4, 'Y')); MT.setdefault('notes', []).append([[list((M @ Vector((0.6, w * (u - 0.5) * 0.74, h * (0.26 - k * 0.15)))) / C) for u in (0, 1 if k < 3 else 0.55)] for k in range(4)])
for s, x in ((-1, 9), (1, -4)): sc('leg', lambda p, s=s, x=x: caps(p, (0, s * 17, 30), (x, s * 18, 8), 9.5, 8.0), (-18, s * 18 - 13, 2), (24, s * 18 + 13, 42), 0.8, COAT); sc('boot', lambda p, s=s, x=x: np.maximum(su(ellip(p, (x + 8, s * 18, 5), (15.5, 8.6, 6.4)), ellip(p, (x, s * 18, 10), (9.4, 8.8, 9)), 4), -p[..., 2]), (x - 12, s * 18 - 12, -1), (x + 28, s * 18 + 12, 22), 0.7, BLK); tb([(x + 9.4 * math.cos(a), s * 18 + 8.9 * math.sin(a), 15.5) for a in np.linspace(0, 6.283, 40)[:-1]], 1.5, GLD, 10, close=True)
NA, FA = [(2, -22, 90), (-2, -58, 72), (22, -66, 92)], [(2, 22, 90), (8, 56, 66), (34, 50, 54)]; wr = lambda p: 0.8 * np.sin(p[..., 2] * 0.55 + p[..., 0] * 0.45 + p[..., 1] * 0.4)
def named(n, f): # everything f makes is one part
    was = set(bpy.data.objects); f(); [setattr(o_, 'name', n) for o_ in bpy.data.objects if o_ not in was]
sleeve = lambda n, L: sc(n, lambda p: np.minimum(caps(p, L[0], L[1], 11, 9), caps(p, L[1], L[2], 9, 7.6)) - 0.7 * wr(p), (-20, -82, 40) if L is NA else (-20, 0, 40), (48, 0, 108) if L is NA else (48, 74, 108), 1.0, COAT)
sleeve('karm', NA); sleeve('arms', FA)
def cuff(A): d = (Vector(A[2]) - Vector(A[1])).normalized(); e = Vector(A[2]); tb([e - d * 6, e + d * 1], [9.4, 10.6], BLK, 28); tb([e + d * 0.6, e + d * 2.4], [11.0, 11.0], GLD, 28)
named('kkey', lambda: cuff(NA)); cuff(FA); was_ = set(bpy.data.objects)
# the key, as long as a man
h_ = Vector((27, -69.5, 97)); ax = Vector((0.16, -0.20, 1)).normalized(); sd = Vector((1, 0, 0)); sd = (sd - ax * sd.dot(ax)).normalized(); k_ = lambda a, b=0, c=0: h_ + ax * a + sd * b + ax.cross(sd) * c; tb([k_(-46), k_(56)], 2.6, GLD, 20)
for z in (-44, -40, 40, 52): lathe('kr', [(0, -1.6), (4.2, -1.2), (4.7, 0), (4.2, 1.2), (0, 1.6)], GLD, 32, T(k_(z) * C) @ ax.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Sc(C, C, C))
QM = Matrix((sd, ax.cross(sd), ax)).transposed().to_4x4()
for z, l_, hh in ((50, 17, 5.0), (42, 12, 5.0), (46, 20, 3.0)): box('bit', (l_, 4.4, hh), GLD, T(k_(z, l_ / 2 + 1) * C) @ QM @ Sc(C, C, C), 0.3)
for dx, dz in ((0, -62), (-9, -53.5), (9, -53.5)): tb([k_(dz + 7.2 * math.sin(a), dx + 7.2 * math.cos(a)) for a in np.linspace(0, 6.283, 40)[:-1]], 2.3, GLD, 14, close=True)
sc('hand', lambda p: ellip(p, tuple(h_ + Vector((-3.6, 4.5, 0))), (7.0, 7.6, 8.6)), tuple(np.array(h_) - 18), tuple(np.array(h_) + 18), 0.7, SKN); [tb([h_ + ax * ((i - 1.5) * 4.2) + sd * (5.0 * math.cos(t)) + ax.cross(sd) * (5.0 * math.sin(t)) for t in np.linspace(-2.5, 2.2, 12)], [2.45] * 11 + [1.8], SKN, 14) for i in range(4)]
[setattr(o_, 'name', 'kkey') for o_ in bpy.data.objects if o_ not in was_]
g_ = Vector((40, 49, 50)); sc('hand', lambda p: ellip(p, tuple(g_), (7.4, 6.6, 7.2)), tuple(np.array(g_) - 14), tuple(np.array(g_) + 14), 0.7, SKN); [tb([g_ + Vector((5.5 * math.cos(t) + 1, (i - 1.5) * 3.8, 5.5 * math.sin(t) - 1)) for t in np.linspace(1.6, -2.4, 11)], [2.4] * 10 + [1.7], SKN, 14) for i in range(4)]
rc = g_ + Vector((3, 0, -16)); tb([rc + Vector((1.0 * math.sin(a), 10 * math.cos(a), 10 * math.sin(a))) for a in np.linspace(0, 6.283, 44)[:-1]], 1.1, GLD, 12, close=True) # a ring of smaller keys
for a in (-2.6, -2.0, -1.45, -0.85): q = rc + Vector((1.5, 10 * math.cos(a), 10 * math.sin(a))); v = Vector((0.12, math.cos(a) * 0.35, -1)).normalized(); tb([q + v * 2 + Vector((0, 2.6 * math.cos(b), 2.6 * math.sin(b))) for b in np.linspace(0, 6.283, 20)[:-1]], 0.75, GLD, 8, close=True); tb([q + v * 4.4, q + v * 15], 0.85, GLD, 8); box('kb', (1.2, 4.0, 3.2), GLD, T((q + v * 13 + Vector((0, 2.2, 0))) * C) @ Sc(C, C, C), 0.2)
MT.update(neck=at((0, 0, 60)), arm=list(NA[0]), pane=[], face=dict(o=ft((1.7, 0, 0.6)), z=ft((1.7, 0, 1.6))), eyes=[ft((1.7, s * 3.9, 0.6)) for s in (-1, 1)], wand=[list(k_(-60)), list(k_(56))]); CAM.update(az=-32, el=6); LIGHT.update(rim=560, key=250); json.dump(MT, open(out + '.cub.json', 'w'))
