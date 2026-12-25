import sys, time; sys.path.insert(0, '.'); from kit3d import *
T0 = time.time(); out, res, spp, pose = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; clear()
P0 = dict(lean=16, twist=-14, head=(-17, -20), HA=(0.16, 0.2, 0.93), HB=(0.82, -0.24, 1.36), grips=(0.12, 0.36), poles=((0, 1, -0.7), (-0.15, -1, -0.75)), yell=1.0, shield=None, cam=(2.05, -1.62, 1.22), look=(0.36, -0.06, 1.42), lens=58)
POSE = {**P0, **{
    'wind': dict(lean=-7, twist=-30, head=(-2, 4), HA=(0.27, -0.13, 1.42), HB=(-0.36, -0.44, 1.93), grips=(0.1, 0.33), poles=((0.6, 0.5, -1), (0.2, -1, -0.5)), yell=0.6, cam=(1.75, -1.3, 1.22), look=(-0.02, -0.12, 1.53), lens=50),
    'strike': dict(lean=24, twist=4, head=(-24, -22), HA=(0.17, -0.15, 1.24), HB=(0.74, 0.2, 1.84), grips=(0.1, 0.34), poles=((0.1, 1, -0.6), (-0.2, -1, -0.5)), yell=1.0, cam=(1.72, -0.98, 1.2), look=(0.52, 0.02, 1.4), lens=35),
    'guard': dict(lean=9, twist=-6, head=(-9, -22), HA=(0.02, -0.40, 1.0), HB=(-0.16, -0.52, 1.72), grips=(None, 0.3), poles=((0.1, 1, -0.4), (-0.5, -1, -0.2)), yell=0.3, shield=((0.46, 0.13, 1.17), (0.86, -0.42, 0.12)), cam=(1.8, -1.35, 1.2), look=(0.12, -0.1, 1.43), lens=48),
    'raise': dict(lean=-5, twist=-10, head=(-14, -22), HA=(0.2, -0.46, 1.775), HB=(0.17, 0.5, 1.8), grips=(0.68, 0.25), poles=((0.1, 1, -0.2), (0.1, -1, -0.2)), yell=1.0, cam=(1.62, -1.02, 0.98), look=(0.1, 0.0, 1.55), lens=40)}[pose]}
YL = POSE['yell']; CAM, LOOK = POSE['cam'], POSE['look']
ST, DK, GD = steel(), steel('darksteel', (0.2, 0.215, 0.25), r=0.38), gold(); LE, LE2 = leather('leather', (0.045, 0.019, 0.009), (0.12, 0.05, 0.02)), leather('glove', (0.05, 0.028, 0.018), (0.12, 0.06, 0.035)); BL = cloth('blue', (0.018, 0.07, 0.2), (0.04, 0.13, 0.32)); WD, BN = wood(), bone()
LEAN = Matrix.Translation((0, 0, 0.95)) @ Matrix.Rotation(math.radians(POSE['lean']), 4, 'Y') @ Matrix.Rotation(math.radians(POSE['twist']), 4, 'Z') @ Matrix.Translation((0, 0, -0.95))
W = lambda p: LEAN @ Vector(p)
# ---------- head: sculpted in centimetres, x = his left/right, y = forward, z = up ----------
def head(p):
    x = np.abs(p[..., 0]); q = np.stack([x, p[..., 1], p[..., 2]], -1); d = ellip(p, (0, -1.4, 3), (7.7, 9.6, 9)); JD = 2.6 * YL; d = su(d, ellip(p, (0, 2.6, -5 - JD * 0.35), (6.5, 6.4, 6 + JD * 0.35)), 3.2); d = su(d, ball(q, (4.6, 5.2, -1.4), 2.7), 2.2); d = su(d, caps(q, (0.7, 8.75, 1.95), (4.9, 7.0, 2.95), 1.2, 1.0), 1.2); d = su(d, ellip(p, (0, 7.6, -6.4), (3.5, 2.5, 2.2)), 1.6); d = su(d, ellip(p, (0, 6.6, -10 - JD), (2.8, 2.6, 2)), 1.8)
    d = ss(d, ellip(q, (3.25, 9.5, 0.55), (2.2, 1.75, 1.45)), 1.1); d = su(d, caps(p, (0, 8.6, 1.9), (0, 11.2, -2.2), 0.85, 1.25), 1.0); d = su(d, ball(p, (0, 11.7, -2.75), 1.42), 0.8); d = su(d, ball(q, (1.45, 10.4, -3.1), 0.98), 0.6); d = ss(d, ellip(q, (0.72, 11.1, -4.15), (0.5, 0.75, 0.55)), 0.3)
    e = np.array((3.25, 7.35, 0.5)); r = q - e; lid = np.abs(np.linalg.norm(r, axis=-1) - 1.36) - 0.16; op = np.abs(r[..., 2] + 0.06 - 0.16 * r[..., 0] + 0.10 * (r[..., 0] - 0.1) ** 2 * np.sign(r[..., 2] + 0.02)) - (0.43 - 0.15 * r[..., 0] ** 2); lid = np.maximum(lid, -op); lid = np.maximum(lid, -(r[..., 1] + 0.1)); d = su(d, lid, 0.35)
    d = ss(d, caps(q, (2.0, 10.0, -3.4), (3.7, 8.2, -6.4), 0.32), 0.7); d = ss(d, caps(q, (0.35, 9.9, 2.6), (0.6, 9.2, 4.4), 0.16), 0.5); 
    for k, (z, w) in enumerate(((5.6, 0.34), (6.9, 0.3), (8.0, 0.24))): d = d + 0.17 * np.exp(-((p[..., 2] - z + 0.05 * p[..., 0] ** 2 * (0.4 + 0.2 * k)) / w) ** 2) * np.clip(p[..., 1] / 6, 0, 1) # brow furrows
    if YL > 0.1: d = ss(d, ellip(p, (0, 9.4, -6.9 - JD * 0.42), (3.1, 4.4, 0.6 + 1.75 * YL)), 0.5)
    return d
HM = LEAN @ Matrix.Translation((0.105, 0, 1.6)) @ Matrix.Rotation(math.radians(POSE['head'][0]), 4, 'Y') @ Matrix.Rotation(math.radians(POSE['head'][1]), 4, 'Z') @ Matrix.Scale(1.16, 4) @ Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
SK = skin((0.5, 0.255, 0.165), (0.52, 0.12, 0.08), scale=0.0045, spots=(((0, 0.117, -0.028), 0.03), ((0.05, 0.075, -0.018), 0.034), ((-0.05, 0.075, -0.018), 0.034)))
sculpt('head', head, (-9.5, -12.5, -14), (9.5, 14.5, 13.5), 0.13, SK, HM, 0.01, 1)
EY = iris((0.2, 0.36, 0.5), (0.05, 0.15, 0.3))
for s in (-1, 1): # eyes look a little toward the camera and the blow
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.0127); o = bpy.context.object; o.data.materials.append(EY); bpy.ops.object.shade_smooth(); look = Vector((0.16, 1, -0.12)).normalized(); o.matrix_world = HM @ Matrix.Translation((s * 0.0325, 0.0735, 0.005)) @ Vector((0, 0, 1)).rotation_difference(look).to_matrix().to_4x4()
if YL > 0.1: # teeth and tongue
    TH = Mat('teeth').set(Base_Color=(0.72, 0.62, 0.46, 1), Roughness=0.18, Subsurface_Weight=0.3, Subsurface_Scale=0.004, Coat_Weight=0.6).m; TG = Mat('tongue').set(Base_Color=(0.42, 0.07, 0.07, 1), Roughness=0.22, Subsurface_Weight=0.4, Subsurface_Scale=0.006, Coat_Weight=0.7).m; MT = Mat('mouth').set(Base_Color=(0.05, 0.006, 0.008, 1), Roughness=0.4).m; zt, zb = -5.55, -7.0 - 2.6 * YL * 0.95
    for up in (1, -1):
        for i in range(-4, 5):
            a = i * 0.24 * (1 if up > 0 else 0.92); w = (0.42 if abs(i) < 2 else 0.38 if abs(i) != 2 else 0.4) * (1 if up > 0 else 0.86); c = V(math.sin(a) * 2.75, 5.15 + math.cos(a) * 3.0, zt if up > 0 else zb); sculpt('tooth', lambda p, c=c, w=w, a=a: ellip(np.stack([(p[..., 0] - c[0]) * math.cos(a) + (p[..., 1] - c[1]) * math.sin(a) * -1, (p[..., 0] - c[0]) * math.sin(a) + (p[..., 1] - c[1]) * math.cos(a), p[..., 2] - c[2]], -1), (0, 0, 0), (w, 0.3, 0.68 + (0.14 if abs(i) == 2 else 0))), c - 0.95, c + 0.95, 0.075, TH, HM, 0.01)
    sculpt('tongue', lambda p: su(ellip(p, (0, 5.6, zb + 0.45), (1.75, 2.7, 0.62)), ellip(p, (0, 3.6, zb + 0.6), (1.9, 2.2, 0.9)), 0.5) + 0.12 * np.exp(-(p[..., 0] / 0.18) ** 2), (-2.4, 0, zb - 1), (2.4, 9, zb + 2), 0.12, TG, HM, 0.01, 1); sculpt('gullet', lambda p: ellip(p, (0, 4.4, -6.5 - 1.1 * YL), (3.3, 2.2, 3.2)), (-3.6, 1.8, -12), (3.6, 7, -2.5), 0.2, MT, HM, 0.01)
def surf(n, box_, keep, f=head, it=40): # random points on a sculpted surface, with outward normals
    P = []; 
    while sum(map(len, P)) < n:
        p = rng.uniform(box_[0], box_[1], (n * 6, 3)); 
        for _ in range(5): d = f(p); g = np.stack([(f(p + e) - d) / 0.05 for e in np.eye(3) * 0.05], -1); g /= np.linalg.norm(g, axis=-1, keepdims=True) + 1e-9; p = p - g * d[:, None]
        P.append(p[keep(p) & (np.abs(f(p)) < 0.05)])
    p = np.concatenate(P)[:n]; d = f(p); g = np.stack([(f(p + e) - d) / 0.05 for e in np.eye(3) * 0.05], -1); return p, g / (np.linalg.norm(g, axis=-1, keepdims=True) + 1e-9)
def grow(p, g, length, target, k=12, curl=0.35, clump=None, out_=0.55, cl=0.7): # strands leave along the normal and bend toward a flow direction
    n = len(p); t = np.linspace(0, 1, k); L = length * rng.uniform(0.75, 1.15, n); path = np.zeros((n, k, 3)); path[:, 0] = p; dirn = g * out_ + target * 0.55; dirn /= np.linalg.norm(dirn, axis=-1, keepdims=True); ph = rng.uniform(0, 6.28, (n, 2))
    for i in range(1, k): dirn = dirn * 0.72 + target * 0.28; dirn /= np.linalg.norm(dirn, axis=-1, keepdims=True); path[:, i] = path[:, i - 1] + dirn * (L / (k - 1))[:, None]
    if clump is not None: # draw neighbouring strands together toward the tips
        c = rng.choice(n, clump, replace=False); idx = np.empty(n, int)
        for i in range(0, n, 2000): idx[i:i + 2000] = c[np.argmin(((p[i:i + 2000, None] - p[c][None]) ** 2).sum(-1), 1)]
        w = (t ** 1.4 * cl)[None, :, None]; path = path * (1 - w) + path[idx] * w + 0
    wob = np.stack([np.sin(t * 9 + ph[:, :1]), np.cos(t * 7 + ph[:, 1:]), np.sin(t * 8 + ph[:, 1:] * 2)], -1) * (t[None, :, None] * curl); return path + wob
RH, RB = hair('beard', 0.42, 0.93), hair('brow', 0.5, 0.9)
MB = -8.3 - 2.9 * YL; jaw = lambda p: (p[:, 1] > -1.5) & (p[:, 2] < -2.6 - 0.28 * np.clip(p[:, 1], 0, 9)) & (p[:, 2] > -13.5 - 2.6 * YL) & ~((np.abs(p[:, 0]) < 3.9) & (p[:, 2] > MB) & (p[:, 1] > 5.2))
p, g = surf(34000, ((-8, -1.5, -13.5 - 2.6 * YL), (8, 11, -2)), jaw); tgt = np.stack([p[:, 0] * 0.03, 0.3 + 0 * p[:, 0], -np.ones(len(p))], -1); tgt /= np.linalg.norm(tgt, axis=-1, keepdims=True); L = 19 - np.abs(p[:, 0]) * 0.8 + (p[:, 1] - 4) * 0.4
strands('beard', grow(p, g, np.maximum(6, L)[:, ], tgt, 16, 0.5, 1100, 0.7, 0.62) * 0.01, 0.00036, 0.0001, RH, HM)
p, g = surf(7000, ((-4.6, 7, -5.6), (4.6, 11.5, -3.6)), lambda p: (p[:, 1] > 7.6) & (p[:, 2] < -3.7) & (p[:, 2] > -5.35)); sd = np.sign(p[:, 0] + rng.normal(0, 0.25, len(p))); tgt = np.stack([sd * 0.95, 0.1 + 0 * sd, -0.62 + 0.5 * YL + 0 * sd], -1); tgt /= np.linalg.norm(tgt, axis=-1, keepdims=True); strands('tache', grow(p, g, 9.5, tgt, 14, 0.25, 240, 0.35, 0.72) * 0.01, 0.0004, 0.0001, RH, HM)
p, g = surf(2300, ((-6, 6, 1.2), (6, 10.8, 4.6)), lambda p: (np.abs(p[:, 0]) > 0.9) & (np.abs(p[:, 0]) < 5.5) & (np.abs(p[:, 2] - 2.35 - 0.27 * (np.abs(p[:, 0]) - 1) + 0.03 * (np.abs(p[:, 0]) - 3) ** 2) < 0.6) & (p[:, 1] > 5.5)); tgt = np.stack([np.sign(p[:, 0]) * 0.95, 0.1 + 0 * p[:, 0], 0.34 + 0 * p[:, 0]], -1); strands('brows', grow(p, g, 1.7, tgt, 8, 0.08, 60, 0.7) * 0.01, 0.00036, 0.0001, RB, HM)
# braids with gold rings
for s in (-1, 1):
    base = Vector((s * 0.05, 0.088, -0.115 - 0.026 * YL)); at = lambda u: base + Vector((s * 0.0018 * u, 0.012 - 0.0004 * u, -0.0125 * u)); pts = [at(i) for i in range(15)]
    for k in range(3):
        u = np.linspace(0, 14.5, 90); fine = np.array([[*(at(q) + Vector((math.sin(q * 1.15 + k * 2.094) * 0.0088, math.sin(q * 2.3 + k * 4.188) * 0.0055, 0)))] for q in u]); n = 700; ang, rr = rng.uniform(0, 6.28, n), np.sqrt(rng.uniform(0, 1, n)) * 0.0076; off = np.stack([np.cos(ang) * rr, np.sin(ang) * rr, 0 * rr], -1); strands('braid', fine[None] + off[:, None] * (np.linspace(1, 0.7, 90) + 0.12 * np.sin(u * 3))[None, :, None], 0.00036, 0.0003, RH, HM)
    for i in (7, 13): lathe('ring', [(0.0145, -0.008), (0.0175, -0.0095), (0.0185, 0), (0.0175, 0.0095), (0.0145, 0.008)], GD, 48, HM @ Matrix.Translation(pts[i]))
# ---------- helmet ----------
HT = HM @ Matrix.Translation((0, -0.012, 0.057)) @ Matrix.Rotation(math.radians(7), 4, 'X'); SQ = (0.9, 1.08)
lathe('dome', [(0.108 * math.cos(a) ** 0.82 if a < 1.56 else 0.0005, 0.118 * math.sin(a)) for a in np.linspace(0, 1.57, 26)], ST, 128, HT, SQ, 1, 0.004); lathe('band', [(0.108, -0.012), (0.1155, -0.012), (0.1165, -0.008), (0.1165, 0.018), (0.1155, 0.022), (0.108, 0.022)], DK, 128, HT, SQ, 1)
for z in (-0.0115, 0.0215): lathe('trim', [(0.114, z - 0.002), (0.1185, z - 0.0015), (0.1185, z + 0.0015), (0.114, z + 0.002)], GD, 128, HT, SQ, 1)
bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=0.0043); rv = bpy.context.object; rv.data.materials.append(GD); bpy.ops.object.shade_smooth(); rv.matrix_world = HT @ Matrix.Translation((0, 0, -0.03)); instances('rivet', rv, [HT @ Matrix.Translation((0.1165 * SQ[0] * math.cos(a), 0.1165 * SQ[1] * math.sin(a), 0.005)) for a in np.linspace(0, 6.283, 27)[:-1]], GD)
for ax in (0, 1): # crossed ridges over the dome
    pts = [((0.113 * math.cos(a) * SQ[0], 0, 0.122 * math.sin(a)) if ax else (0, 0.113 * math.cos(a) * SQ[1], 0.122 * math.sin(a))) for a in np.linspace(0.12, math.pi - 0.12, 40)]; tube('ridge', pts, 0.0085, DK if ax else GD, 16, HT, 0.6)
nv = [(-0.011, 0.126, 0.012), (0.011, 0.126, 0.012), (0.0135, 0.1275, -0.02), (0.0125, 0.131, -0.036), (0, 0.133, -0.045), (-0.0125, 0.131, -0.036), (-0.0135, 0.1275, -0.02)]; o = mesh('nasal', nv, [(0, 1, 2, 3, 4, 5, 6)], ST, M=HT, smooth=False); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = 0.006; m = o.modifiers.new('b', 'BEVEL'); m.width = 0.002; m.segments = 3
for s in (-1, 1): # horns
    pts = [(s * (0.092 + 0.1 * t + 0.035 * math.sin(t * 2.2)), -0.012 - 0.03 * t, 0.028 + 0.04 * t + 0.2 * t ** 2.1) for t in np.linspace(0, 1, 34)]; tube('horn', pts, [0.031 * (1 - t) ** 0.72 + 0.0014 + 0.0005 * math.sin(t * 95) * (1 - t) for t in np.linspace(0, 1, 34)], BN, 28, HT); d = Vector(pts[2]) - Vector(pts[0]); lathe('cuff', [(0.029, -0.012), (0.035, -0.011), (0.036, 0), (0.035, 0.011), (0.03, 0.013)], GD, 48, HT @ frame(pts[1], d), sub=1)
for s in (-1, 1): # cheek guards
    cv = [(s * 0.098, 0.05, -0.008), (s * 0.103, 0.0, -0.01), (s * 0.098, -0.03, -0.012), (s * 0.092, -0.022, -0.06), (s * 0.088, 0.018, -0.088), (s * 0.086, 0.045, -0.07)]; o = mesh('cheek', cv, [tuple(range(6)) if s > 0 else tuple(range(6))[::-1]], ST, M=HT, smooth=False); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = 0.005; m.offset = 0; m = o.modifiers.new('b', 'BEVEL'); m.width = 0.002; m.segments = 3
# ---------- torso ----------
def torso(p):
    q = np.stack([p[..., 0], np.abs(p[..., 1]), p[..., 2]], -1); d = ellip(p, (0.0, 0, 1.2), (0.175, 0.235, 0.22)); d = su(d, ellip(p, (0.035, 0, 1.0), (0.195, 0.225, 0.18)), 0.08); d = su(d, ball(q, (0.0, 0.215, 1.35), 0.085), 0.07); d = su(d, ellip(q, (0.12, 0.09, 1.27), (0.08, 0.105, 0.085)), 0.05); d = su(d, caps(p, (0, 0, 1.38), (0.05, 0, 1.5), 0.078), 0.05); return su(d, ellip(p, (0, 0, 0.84), (0.2, 0.235, 0.16)), 0.07)
def folds(p): return torso(p) + 0.006 * np.sin(p[..., 2] * 62 + np.sin(p[..., 1] * 17) * 2.2 + p[..., 0] * 9) * np.clip((1.12 - p[..., 2]) * 5, 0, 1) - 0.004
sculpt('tunic', folds, (-0.3, -0.36, 0.66), (0.33, 0.36, 1.6), 0.0065, BL, LEAN, 1, 2)
sculpt('cuirass', lambda p: np.maximum(np.maximum(torso(p) - 0.016, 1.03 + 0.05 * np.cos(p[..., 1] * 9) - p[..., 2]), p[..., 2] - 1.415 + 0.35 * np.clip(0.1 - np.abs(p[..., 1]), 0, 1)), (-0.32, -0.32, 0.98), (0.34, 0.32, 1.44), 0.005, LE, LEAN, 1, 1)
def onbody(y, z, off): # point on the chest at a given height
    x = np.linspace(0.05, 0.4, 700); P = np.stack([x, np.full_like(x, y), np.full_like(x, z)], -1); i = np.argmax(torso(P) > off); return P[i]
def nrm(p): e = 0.004; g = np.array([torso(p + d) - torso(p - d) for d in np.eye(3) * e]); return g / np.linalg.norm(g)
for row, z in enumerate((1.325, 1.255, 1.185, 1.115)): # steel plates, riveted on
    for c in range(-3, 4):
        y = c * 0.062; P = onbody(y, z, 0.02); n = nrm(P); M = LEAN @ frame(P, n, (0, 0, 1)) @ Matrix.Rotation(math.radians(7), 4, 'Y') @ Matrix.Translation((0, 0, 0.002 * (c % 2))); box('plate', (0.088, 0.0645, 0.005), ST if (row + c) % 5 else DK, M, 0.003)
        for yy in (-0.019, 0.019): o = bpy.data.objects.new('r', rv.data); o.matrix_world = M @ Matrix.Translation((0.03, yy, 0.0035)) @ Matrix.Scale(0.8, 4); bpy.context.scene.collection.objects.link(o)
ring_ = lambda z, off, k=90: [((0.01 + (0.2 + off) * math.cos(a)), (0.232 + off) * math.sin(a), z + 0.012 * math.cos(a)) for a in np.linspace(0, 6.283, k + 1)[:-1]]
tube('belt', ring_(0.965, 0.018), 0.029, LE2, 16, LEAN, 0.33, True); 
for zz in (-0.02, 0.02): tube('stitch', ring_(0.965 + zz, 0.029), 0.0022, GD, 8, LEAN, 1, True)
P = (0.248, 0, 0.978); M = LEAN @ frame(P, (1, 0, 0.03), (0, 0, 1)); lathe('buckle', [(0.0, 0.012), (0.03, 0.012), (0.034, 0.016), (0.047, 0.016), (0.052, 0.01), (0.053, 0)], GD, 64, M, sub=1); lathe('gem', [(0.0, 0.026), (0.012, 0.024), (0.02, 0.018), (0.023, 0.012)], (lambda m: m.set(Base_Color=(0.015, 0.08, 0.5, 1), Roughness=0.05, Coat_Weight=1.0).m)(Mat('gem')), 48, M, sub=1)
# strap across the chest
pts = [onbody(y, 1.4 - (y + 0.2) * 0.98, 0.034) for y in np.linspace(-0.19, 0.2, 30)]; tube('strap', pts, 0.022, LE2, 14, LEAN, 0.28)
# ---------- arms ----------
HA, HB = Vector(POSE['HA']), Vector(POSE['HB']); HD = (HB - HA).normalized(); SHD = POSE['shield']; grip = [HA + HD * g if g is not None else Vector(SHD[0]) - Vector(SHD[1]).normalized() * 0.07 for g in POSE['grips']]; SH = [Vector((0.03, 0.27, 1.355)), Vector((0.03, -0.27, 1.355))]
def elbow(a, b, l1, l2, pole): d = b - a; L = min(d.length, l1 + l2 - 1e-3); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x)); u = d.normalized(); pv = Vector(pole); pv = (pv - u * pv.dot(u)).normalized(); return a + u * x + pv * h
torus = None
for i, (sh, hd, pole) in enumerate(((SH[0], grip[0], POSE['poles'][0]), (SH[1], grip[1], POSE['poles'][1]))):
    wr = hd - HD.cross(Vector((0, 0, 1))).normalized() * (0.0) + (sh - hd).normalized() * 0.055; el = elbow(sh, wr, 0.3, 0.27, pole); ua, fa = (el - sh).normalized(), (wr - el).normalized()
    sculpt('sleeve', lambda p: su(caps(p, sh, el, 0.082, 0.066), ball(p, sh, 0.098), 0.05) + 0.003 * np.sin(p[..., 2] * 90), np.minimum(sh, el) - 0.13, np.maximum(sh, el) + 0.13, 0.007, DK, LEAN, 1, 1)
    # linked mail: rows of small steel rings around the upper arm
    if torus is None: bpy.ops.mesh.primitive_torus_add(major_radius=0.0068, minor_radius=0.00115, major_segments=14, minor_segments=6); torus = bpy.context.object; torus.data.materials.append(ST); bpy.ops.object.shade_smooth(); torus.location = (0, 0, -5)
    F = frame(sh, ua); mats = []
    for a in range(-6, 36):
        t = a * 0.0086; r = 0.0865 + (0.069 - 0.0865) * max(0, t) / 0.3 if t > 0 else 0.0865; r += 0.012 * max(0, 1 - abs(t) / 0.1); n = int(2 * math.pi * r / 0.0103)
        for b in range(n): th = 2 * math.pi * (b + (a % 2) * 0.5) / n; mats.append(LEAN @ F @ Matrix.Rotation(th, 4, 'Z') @ Matrix.Translation((r, 0, t)) @ Matrix.Rotation(math.radians(90), 4, 'Y') @ Matrix.Rotation(math.radians(24 if a % 2 else -24), 4, 'X'))
    instances('mail', torus, mats, ST)
    G = LEAN @ frame(el, fa, ua); lathe('elbow', [(0.0005, 0.05), (0.03, 0.045), (0.055, 0.03), (0.068, 0.005), (0.07, -0.01)], ST, 48, LEAN @ frame(el - (ua * -1 + fa).normalized() * -0.0 + ((ua - fa).normalized()) * 0.028, (ua - fa).normalized()), sub=1, thick=0.003)
    lathe('bracer', [(0.066, 0.02), (0.069, 0.024), (0.066, 0.06), (0.056, 0.13), (0.048, 0.2), (0.051, 0.215), (0.047, 0.218)], LE, 64, G, sub=1, thick=0.003)
    for k in range(9): th = k * 0.698; box('splint', (0.018, 0.0045, 0.15), ST, G @ Matrix.Rotation(th, 4, 'Z') @ Matrix.Translation((0, 0.0655, 0.125)) @ Matrix.Rotation(math.radians(6.6), 4, 'X'), 0.002)
    for z, r in ((0.045, 0.071), (0.19, 0.055)): tube('band', [(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 6.283, 49)[:-1]], 0.007, GD, 10, G, 0.5, True)
    # gloved hand closed round the haft
    HF = frame(hd, HD if POSE['grips'][i] is not None else (0, 0.3, 1), (sh - hd)); inv = HF.inverted(); wl = np.array(inv @ wr)
    fl = np.array(inv @ (wr - fa * 0.085))
    def hand(p, wl=wl, fl=fl):
        d = su(ellip(p, (0.04, 0.0, 0), (0.028, 0.034, 0.046)), caps(p, (0.045, 0, 0), wl, 0.031, 0.034), 0.03); d = su(d, caps(p, wl, fl, 0.034, 0.036), 0.02)
        for f in range(4):
            z = -0.034 + f * 0.0225; pr = None
            for a0, a1, r in ((0.35, 1.35, 0.0122), (1.35, 2.45, 0.0118), (2.45, 3.7, 0.0108)): R = 0.031; c = caps(p, (R * math.cos(a0), R * math.sin(a0), z), (R * math.cos(a1), R * math.sin(a1), z), r, r * 0.95); pr = c if pr is None else su(pr, c, 0.006)
            d = su(d, pr, 0.007)
        return su(d, su(caps(p, (0.03, -0.026, 0.02), (-0.006, -0.036, 0.034), 0.0142, 0.0125), caps(p, (-0.006, -0.036, 0.034), (-0.03, -0.018, 0.036), 0.0125, 0.011), 0.006), 0.01)
    sculpt('hand', hand, np.minimum((-0.06, -0.07, -0.08), np.minimum(wl, fl) - 0.045), np.maximum((0.12, 0.07, 0.09), np.maximum(wl, fl) + 0.045), 0.0023, LE2, LEAN @ HF, 1, 1)
# ---------- fur over the shoulders ----------
def fur_s(p): q = np.stack([p[..., 0], np.abs(p[..., 1]), p[..., 2]], -1); return su(su(caps(q, (0.02, 0.05, 1.455), (0.015, 0.285, 1.385), 0.088, 0.098), caps(q, (-0.1, 0.0, 1.42), (-0.1, 0.2, 1.36), 0.09), 0.06), torso(p) - 0.01, 0.03)
FM = Mat('furbase'); FM.set(Base_Color=(0.03, 0.02, 0.014, 1), Roughness=1.0); mask = lambda p: np.maximum(fur_s(p), np.maximum(1.315 - p[..., 2] + 0.0 * p[..., 0], (p[..., 0] - 0.105) - 0.0)); sculpt('furbase', mask, (-0.26, -0.42, 1.28), (0.16, 0.42, 1.58), 0.007, FM.m, LEAN, 1, 1)
fs = lambda p: fur_s(p * 0.01) * 100
p, g = surf(26000, ((-24, -41, 131), (11, 41, 158)), lambda p: p[:, 2] > 131.5, fs); tgt = np.stack([0.25 * g[:, 0], g[:, 1] * 0.6, -0.8 + 0 * g[:, 0]], -1); tgt /= np.linalg.norm(tgt, axis=-1, keepdims=True); strands('fur', grow(p, g, 7.4, tgt, 9, 0.5, 1300, 0.95) * 0.01, 0.00055, 0.00012, hair('fur', 0.72, 0.35, 0.4, 0.6), LEAN); strands('under', grow(p, g, 4.4, tgt, 6, 0.3, 2600, 1.0) * 0.01, 0.0005, 0.0002, hair('fur2', 0.88, 0.3, 0.5, 0.5), LEAN)
# clasp chain
tube('chain', [(0.17 + 0.03 * math.sin(t * 3.14), -0.115 + 0.23 * t, 1.385 - 0.045 * math.sin(t * 3.14)) for t in np.linspace(0, 1, 30)], 0.006, GD, 10, LEAN)
for s in (-1, 1): lathe('clasp', [(0, 0.014), (0.016, 0.012), (0.022, 0.006), (0.03, 0.006), (0.033, 0)], GD, 48, LEAN @ frame((0.165, s * 0.125, 1.39), (1, s * 0.35, 0.3)), sub=1)
# ---------- hammer ----------
HF = LEAN @ frame(HA, HD, (0, 0, 1)); L = (HB - HA).length; tube('haft', [(0, 0, z) for z in np.linspace(-0.05, L + 0.06, 40)], [0.0175 + 0.0012 * math.sin(z * 40) for z in np.linspace(0, 1, 40)], WD, 28, HF)
hx = [(0.0195 * math.cos(a), 0.0195 * math.sin(a), 0.0 + a / 6.283 * 0.0125) for a in np.linspace(0, 6.283 * 38, 38 * 20)]; tube('wrap', hx, 0.0056, LE2, 8, HF, 0.6); lathe('pommel', [(0, -0.09), (0.018, -0.086), (0.028, -0.07), (0.024, -0.052), (0.019, -0.045)], GD, 48, HF, sub=1)
HH = HF @ Matrix.Translation((0, 0, L)); box('core', (0.2, 0.125, 0.125), DK, HH, 0.012)
for s in (-1, 1): box('block', (0.075, 0.16, 0.16), ST, HH @ Matrix.Translation((s * 0.125, 0, 0)), 0.014); box('face', (0.022, 0.176, 0.176), DK, HH @ Matrix.Translation((s * 0.172, 0, 0)), 0.012); box('inlay', (0.012, 0.168, 0.168), GD, HH @ Matrix.Translation((s * 0.088, 0, 0)), 0.004); box('inlay', (0.01, 0.166, 0.166), GD, HH @ Matrix.Translation((s * 0.155, 0, 0)), 0.004)
for yz in ((0, 1), (1, 0)): # knotwork on the four long sides
    for s in (-1, 1):
        for ph in (0, math.pi):
            pts = [(x, *((0.022 * math.sin(x * 62 + ph), s * 0.0635) if yz[1] else (s * 0.0635, 0.022 * math.sin(x * 62 + ph)))) for x in np.linspace(-0.078, 0.078, 60)]; tube('knot', pts, 0.0042, GD, 8, HH)
lathe('socket', [(0.024, -0.1), (0.031, -0.098), (0.034, -0.08), (0.04, -0.066)], GD, 48, HH, sub=1); lathe('cap', [(0.036, 0.064), (0.032, 0.085), (0.018, 0.1), (0, 0.105)], GD, 48, HH, sub=1)
if SHD: # round shield: planked, painted, iron-bound
    n = Vector(SHD[1]).normalized(); SM = LEAN @ frame(SHD[0], n, (0, 0, 1)); PW = Mat('paint'); a_ = PW.noise(13, 9, 0.65); w_ = PW.noise(30, 8, 0.6, (0.12, 1, 1)); worn = PW.ramp(PW.mix(0.5, a_, w_), (0.46, (0, 0, 0)), (0.55, (1, 1, 1))); PW.col(PW.mix(worn, (0.02, 0.085, 0.26), (0.15, 0.07, 0.03))).rough(PW.ramp(a_, (0.3, g3(0.35)), (0.7, g3(0.7)))); PW.bump((w_, 0.5, 0.003), (a_, 0.3, 0.003))
    R = 0.35; bow = lambda x, y: 0.055 * (1 - (x * x + y * y) / (R * R))
    for k in range(-5, 5): # planks
        y0, y1 = k * 0.07 + 0.0012, (k + 1) * 0.07 - 0.0012; ys = np.linspace(max(-R + .004, y0), min(R - .004, y1), 5); vs, fs_ = [], []
        for j, y in enumerate(ys):
            h = math.sqrt(max(0, (R - 0.004) ** 2 - y * y)); 
            for x in np.linspace(-h, h, 26): vs.append((x, y, bow(x, y)))
        for j in range(4):
            for q in range(25): a = j * 26 + q; fs_.append((a, a + 1, a + 27, a + 26))
        o = mesh('plank', vs, fs_, PW.m, M=SM); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = 0.014; m = o.modifiers.new('b', 'BEVEL'); m.width = 0.0025; m.segments = 2
    tube('rim', [(R * math.cos(a), R * math.sin(a), 0) for a in np.linspace(0, 6.283, 121)[:-1]], 0.017, ST, 16, SM, 1, True); lathe('boss', [(0.0005, 0.135), (0.03, 0.128), (0.06, 0.108), (0.078, 0.08), (0.084, 0.064), (0.108, 0.06), (0.112, 0.05)], ST, 72, SM, sub=1); tube('bossrim', [(0.098 * math.cos(a), 0.098 * math.sin(a), 0.061) for a in np.linspace(0, 6.283, 73)[:-1]], 0.006, GD, 10, SM, 1, True)
    for k in range(4): # iron straps with gold rivets
        th = k * math.pi / 2 + 0.785; pts = [(x * math.cos(th), x * math.sin(th), bow(x, 0) + 0.006) for x in np.linspace(0.1, R - 0.01, 14)]; tube('strap', pts, 0.02, DK, 12, SM, 0.25)
        for x in (0.15, 0.22, 0.29): o = bpy.data.objects.new('r', rv.data); o.matrix_world = SM @ Matrix.Translation((x * math.cos(th), x * math.sin(th), bow(x, 0) + 0.011)) @ Matrix.Scale(1.5, 4); bpy.context.scene.collection.objects.link(o)
    for a in np.linspace(0, 6.283, 25)[:-1]: o = bpy.data.objects.new('r', rv.data); o.matrix_world = SM @ Matrix.Translation((R * math.cos(a), R * math.sin(a), 0.0155)) @ Matrix.Scale(1.2, 4); bpy.context.scene.collection.objects.link(o)
if len(sys.argv) > 5: q = (HM @ Vector((0, 0.06, -0.04))); LOOK = q; CAM = q + (Vector(CAM) - q).normalized() * 1.05
print('built', round(time.time() - T0), 's'); studio(CAM, LOOK, POSE['lens'], (res, int(res * 0.62)), spp); render(out); print('done', round(time.time() - T0), 's')
