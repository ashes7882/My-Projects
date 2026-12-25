# Nim, realistic: Blender's CC0 female sculpt, reshaped and dressed. Usage: nim2.py view out.png width samples
import sys, os, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); view, OUT, res, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); sys.argv = ['x', 'nim', 'x', '1', '1']; _k = (res, spp)
_s = open(os.path.join(HERE, 'cast3d.py')).read(); exec(_s[:_s.index("if who == 'rat':")]); _f = open(os.path.join(HERE, 'cast_folk.py')).read(); exec(_f[:_f.index("def knight(P):")]); res, spp = _k
from scipy.spatial import cKDTree; from scipy.ndimage import map_coordinates; from mathutils.bvhtree import BVHTree
D = np.load(os.path.join(HERE, 'hbase.npz')); R0, F_ = D['V'].astype(np.float64), D['F']; EL, ERD = np.array([D['eL'][0], abs(D['eL'][1]), D['eL'][2]]), float(D['er'])
g_ = lambda d, s: np.exp(-(d / s) ** 2); ay = np.abs(R0[:, 1]); sgn = np.sign(R0[:, 1]) * (lambda t: t * t * (3 - 2 * t))(np.clip(ay / 0.009, 0, 1)); X, Z = R0[:, 0], R0[:, 2]; V = R0.copy(); fr = np.clip((X - 0.06) / 0.05, 0, 1)
LP = {'1': dict(smile=0.35, full=0.55, col=(0.4, 0.165, 0.13), a=0.6, soft=1.7, gloss=0.42), '2': dict(smile=1.15, full=0.75, col=(0.42, 0.13, 0.115), a=0.72, soft=1.4, gloss=0.4), '3': dict(smile=0.45, full=1.75, col=(0.38, 0.1, 0.095), a=0.82, soft=1.1, gloss=0.32), '4': dict(smile=0.7, full=1.15, col=(0.25, 0.018, 0.03), a=0.95, soft=0.8, gloss=0.36)}[os.environ.get('LIPS', '2')]; STYLE = os.environ.get('HAIR', '2'); STREAK = os.environ.get('STREAK', '0') == '1'
# ---------- small, even changes that make the sculpt into one particular woman ----------
EYE = 1.13; de = np.sqrt((ay - EL[1]) ** 2 + (Z - EL[2]) ** 2); we = g_(de, 0.0215) * fr; V[:, 1] += sgn * (ay - EL[1]) * (EYE - 1) * we * 1.0; V[:, 2] += (Z - EL[2]) * (EYE - 1) * we; V[:, 2] -= 0.0011 * g_(np.hypot((ay - EL[1]) * 0.55, Z - (EL[2] + 0.0062)), 0.0052) * fr; V[:, 2] += 0.0016 * g_(np.hypot(ay - 0.0485, Z - 1.6115), 0.008) * fr # larger eyes, lifted at the outer corner
wj = np.clip((1.556 - Z) / 0.05, 0, 1) * np.clip((Z - 1.468) / 0.02, 0, 1) * np.clip((X - 0.02) / 0.05, 0, 1); V[:, 1] *= 1 - 0.085 * wj; V[:, 1] *= 1 - 0.03 * g_(Z - 1.565, 0.022) * fr # finer jaw and cheeks
wn = g_(np.hypot(ay - 0.0135, (Z - 1.5735) * 0.9), 0.0125) * fr; V[:, 1] -= sgn * 0.0017 * wn; V[:, 0] -= 0.0012 * g_(np.hypot(ay, Z - 1.578), 0.011) * fr; V[:, 2] += 0.0012 * g_(np.hypot(ay, Z - 1.574), 0.012) * fr # neater nose
V[:, 0] += 0.0011 * g_(np.hypot((ay - 0.0465) * 1.0, Z - 1.587), 0.016) * fr # cheekbones
ML = 1.5388; lipw = np.clip(1 - (ay / 0.0262) ** 2, 0, 1) ** 0.6; full = (g_(Z - (ML + 0.0052), 0.0042) * 0.0013 + g_(Z - (ML - 0.0056), 0.005) * 0.0017) * lipw * fr * LP['full']; V[:, 0] += full; V[:, 2] += (g_(Z - (ML + 0.0075), 0.0045) * 0.0007 - g_(Z - (ML - 0.0085), 0.005) * 0.0008) * lipw * fr * LP['full'] # fuller lips
smile = LP['smile']; wc = g_(np.hypot((ay - 0.026) * 0.8, Z - ML), 0.0145) * fr; V[:, 2] += 0.0030 * wc * smile; V[:, 1] += sgn * 0.0021 * wc * smile; V[:, 0] -= 0.0013 * wc * smile; V[:, 2] += 0.0007 * g_(ay - 0.013, 0.008) * g_(Z - ML, 0.007) * smile * fr; wk = g_(np.hypot(ay - 0.037, Z - 1.571), 0.0165) * fr; V[:, 2] += 0.0014 * wk * smile; V[:, 0] += 0.0010 * wk; V[:, 2] += 0.0007 * g_(np.hypot(ay - EL[1], Z - (EL[2] - 0.0085)), 0.0065) * fr # the start of a smile
# ---------- colour, painted by position ----------
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); BASE, RED, DEEP = np.array((0.47, 0.262, 0.168)), np.array((0.5, 0.17, 0.115)), np.array((0.29, 0.13, 0.075)); col = np.tile(BASE, (len(V), 1)); mixc = lambda c, w: col * (1 - w[:, None]) + c * w[:, None]
col = mixc(RED, 0.42 * g_(np.hypot(ay - 0.045, (Z - 1.578) * 1.15), 0.018) * fr); col = mixc(RED, 0.3 * g_(np.hypot(ay, Z - 1.575), 0.011) * fr); col = mixc(RED, 0.35 * (ay > 0.073)); col = mixc(DEEP, 0.42 * g_(np.hypot((ay - EL[1]) * 0.75, Z - (EL[2] + 0.0085)), 0.0085) * fr); col = mixc(DEEP * 0.55, 0.62 * g_(np.hypot((ay - EL[1] - 0.012) * 0.8, Z - (EL[2] + 0.006)), 0.0062) * fr); col = mixc(DEEP, 0.16 * g_(np.hypot((ay - EL[1]) * 0.8, Z - (EL[2] - 0.0125)), 0.006) * fr)
t_ = np.clip(ay / 0.0252, 0, 1.2); up = ML + 0.0098 - 0.0016 * g_(ay, 0.0024) + 0.0004 * g_(ay - 0.0055, 0.003) - 0.0094 * t_ ** 1.75; lo = ML - 0.0112 + 0.0108 * t_ ** 2.3; lipm = sm(-0.0007 * LP['soft'], 0.0007 * LP['soft'], np.minimum(up - Z, Z - lo)) * sm(0.0262, 0.0236, ay) * (X > 0.09); LIPC = np.array(LP['col']); col = mixc(LIPC, LP['a'] * lipm); col = mixc(np.array((0.16, 0.03, 0.03)), 0.75 * lipm * g_(Z - ML - 0.0002, 0.0009))
def mk(name, keep, mat): # the part of the model selected by keep, as a mesh with its colour
    ix = -np.ones(len(V), int); ix[keep] = np.arange(keep.sum()); f = F_[keep[F_].all(1)]; q = ix[f]; me = bpy.data.meshes.new(name); me.vertices.add(int(keep.sum())); me.vertices.foreach_set('co', V[keep].astype(np.float32).ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.astype(np.int32).ravel()); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(q), bool)); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([col[keep], lipm[keep][:, None]], 1).astype(np.float32).ravel()); return link(bpy.data.objects.new(name, me), mat)
def real_skin():
    m = Mat('rskin'); at = m.n('ShaderNodeVertexColor'); at.layer_name = 'Col'; mot, fine = m.noise(46, 6, 0.6), m.noise(420, 3, 0.55); c = m.mix(m.ramp(mot, (0.36, g3(0)), (0.68, g3(0.42))), at.outputs['Color'], tuple(RED * 0.92)); c = m.mix(m.ramp(m.noise(150, 4, 0.6), (0.62, g3(0)), (0.74, g3(0.22))), c, tuple(DEEP)); m.col(c); po = m.n('ShaderNodeTexVoronoi'); po.inputs['Scale'].default_value = 1500; m.l(m.tc.outputs['Object'], po.inputs['Vector']); wr = m.noise(700, 4, 0.6, (1, 1, 0.35)); ro = m.mix(at.outputs['Alpha'], m.ramp(m.mix(0.5, mot, fine), (0.3, g3(0.46)), (0.7, g3(0.6))), g3(LP['gloss'])); m.rough(ro); m.set(Subsurface_Weight=0.22, Subsurface_Radius=(1.0, 0.32, 0.16), Subsurface_Scale=0.0065, Specular_IOR_Level=0.42); return m.bump((po.outputs['Distance'], 0.1, 0.0003), (wr, 0.09, 0.0003), (mot, 0.05, 0.001)).m
CLOTH = (V[:, 2] < 1.312) & (np.abs(V[:, 1]) < 0.145) # everything under her clothes is left out
SKIN = real_skin(); mk('nim', (V[:, 2] > 1.02) & ~CLOTH, SKIN)
# ---------- distances to her head and body, for hair and clothes; centimetres ----------
nrm = D['N']; tree = cKDTree(V[::3] * 100); near = lambda p: tree.query(p, workers=-1); vn = nrm[::3]; vs = V[::3] * 100
def grid(lo, hi, st): n = [int((b - a) / st) + 1 for a, b in zip(lo, hi)]; G = np.stack(np.meshgrid(*[a + st * np.arange(k) for a, k in zip(lo, n)], indexing='ij'), -1); d, i = near(G.reshape(-1, 3)); s_ = np.sign(((G.reshape(-1, 3) - vs[i]) * vn[i]).sum(-1)); return np.array(lo, float), st, (d * s_).reshape(n).astype(np.float32)
def sdf(g): lo, st, a = g; return lambda p: map_coordinates(a, np.moveaxis((np.asarray(p) - lo) / st, -1, 0), order=1, mode='nearest')
cache = os.path.join(HERE, 'nim2_grid.npz'); HG_, BG_ = grid((-22, -26, 100), (24, 26, 182), 0.5), None; head = sdf(HG_); print('grids', round(time.time() - T0), 's', flush=True)
# ---------- eyes ----------
def eye_mat():
    m = Mat('reye'); s = m.n('ShaderNodeSeparateXYZ'); m.l(m.tc.outputs['Object'], s.inputs[0]); com = m.n('ShaderNodeCombineXYZ'); m.l(s.outputs[1], com.inputs[0]); m.l(s.outputs[2], com.inputs[1]); r = m.n('ShaderNodeVectorMath', operation='LENGTH'); m.l(com.outputs[0], r.inputs[0]); rr = m.n('ShaderNodeMath', operation='MULTIPLY'); rr.inputs[1].default_value = 100; m.l(r.outputs['Value'], rr.inputs[0]) # in centimetres from the centre of the iris
    an = m.n('ShaderNodeMath', operation='ARCTAN2'); m.l(s.outputs[1], an.inputs[0]); m.l(s.outputs[2], an.inputs[1]); c2 = m.n('ShaderNodeCombineXYZ'); a5 = m.n('ShaderNodeMath', operation='MULTIPLY'); a5.inputs[1].default_value = 5.5; m.l(an.outputs[0], a5.inputs[0]); m.l(a5.outputs[0], c2.inputs[0]); r5 = m.n('ShaderNodeMath', operation='MULTIPLY'); r5.inputs[1].default_value = 1.6; m.l(rr.outputs[0], r5.inputs[0]); m.l(r5.outputs[0], c2.inputs[1]); fb = m.n('ShaderNodeTexNoise'); fb.inputs['Scale'].default_value = 3.2; fb.inputs['Detail'].default_value = 8; fb.inputs['Roughness'].default_value = 0.7; m.l(c2.outputs[0], fb.inputs['Vector'])
    I = 0.7; iris_ = m.mix(m.ramp(fb.outputs[0], (0.36, g3(0)), (0.66, g3(1))), (0.09, 0.03, 0.008), (0.46, 0.2, 0.042)); iris_ = m.mix(m.ramp(rr.outputs[0], (0.24, g3(0.75)), (0.42, g3(0))), iris_, (0.42, 0.17, 0.03)); iris_ = m.mix(m.ramp(rr.outputs[0], (I - 0.13, g3(0)), (I - 0.015, g3(0.93))), iris_, (0.02, 0.008, 0.004)); pup = m.ramp(rr.outputs[0], (0.285, g3(1)), (0.31, g3(0))); iris_ = m.mix(pup, iris_, (0.001, 0.001, 0.001)); vein = m.ramp(m.noise(260, 6, 0.7), (0.6, g3(0)), (0.74, g3(0.35))); scl = m.mix(vein, m.ramp(rr.outputs[0], (0.6, (0.62, 0.58, 0.55)), (0.98, (0.52, 0.36, 0.31))), (0.45, 0.13, 0.1)); m.col(m.mix(m.ramp(rr.outputs[0], (I - 0.015, g3(0)), (I + 0.035, g3(1))), iris_, scl)); m.set(Roughness=0.22, Coat_Weight=1.0, Coat_Roughness=0.0, Coat_IOR=1.5, Subsurface_Weight=0.06, Subsurface_Scale=0.002); return m.m
EM = eye_mat(); Er = ERD * EYE * 0.985; EC = {}
for s in (-1, 1): bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=Er); o = bpy.context.object; o.data.materials.append(EM); bpy.ops.object.shade_smooth(); c = Vector((EL[0] - 0.0009, s * EL[1], EL[2] + 0.0002)); EC[s] = c; tgt = Vector((2.7, -0.8, 1.615)); o.matrix_world = T(c) @ Vector((1, 0, 0)).rotation_difference((tgt - c).normalized()).to_matrix().to_4x4()
# ---------- lids: found by looking from the front for the edge of each eye ----------
hk = (V[:, 2] > 1.585) & (V[:, 2] < 1.64) & (V[:, 0] > 0.07); ix = -np.ones(len(V), int); ix[hk] = np.arange(hk.sum()); q = ix[F_[hk[F_].all(1)]]; bvh = BVHTree.FromPolygons(V[hk].tolist(), q.tolist()); LID = {}
for s in (-1, 1):
    U_, Up, Lo = [], [], []
    for u in np.linspace(-0.0175, 0.0185, 73):
        y = s * (EL[1] + u); vis = []
        for w in np.linspace(-0.011, 0.013, 97):
            d2 = Er ** 2 - u * u - w * w
            if d2 <= 0: continue
            xe = EC[s].x + math.sqrt(d2); h = bvh.ray_cast(Vector((0.3, y, EC[s].z + w)), Vector((-1, 0, 0))); vis.append((w, h[0] is None or h[0].x < xe))
        on_ = [w for w, v_ in vis if v_]
        if len(on_) > 3: U_.append(u); Up.append(max(on_)); Lo.append(min(on_))
    LID[s] = (np.array(U_), np.poly1d(np.polyfit(U_, Up, 5)), np.poly1d(np.polyfit(U_, Lo, 5)))
print('eye opening', [(round(LID[s][0][0] * 1000, 1), round(LID[s][0][-1] * 1000, 1), round(float(LID[s][1](0)) * 1000, 1), round(float(LID[s][2](0)) * 1000, 1)) for s in (-1, 1)]); LN = flat('lnr', (0.01, 0.006, 0.006), 0.5); ls = []
def on_skin(y, z, off=0.0): h = bvh.ray_cast(Vector((0.3, y, z)), Vector((-1, 0, 0))); return (h[0] + h[1] * off) if h[0] else None
for s in (-1, 1):
    u0, u1 = LID[s][0][0], LID[s][0][-1]; P = []
    for t in np.linspace(0.06, 1, 30): u = u0 + (u1 - u0) * t; p = on_skin(s * (EL[1] + u), EC[s].z + float(LID[s][1](u)) + 0.0007, 0.0001); P.append(p) if p else None
    for k in range(1, 5): p = on_skin(P[-1].y + s * 0.0011, P[-1].z + 0.00075, 0.0001); P.append(p) if p else None
    n = len(P); tube('liner', P, [0.0003 + 0.0009 * min(1, i / (n - 8)) if i < n - 5 else 0.0012 * (n - i) / 6 + 0.00005 for i in range(n)], LN, 8, flat=0.5)
    for i in range(210): # upper lashes, longer toward the outside
        t = U(0.05, 0.99); u = u0 + (u1 - u0) * t; p = on_skin(s * (EL[1] + u), EC[s].z + float(LID[s][1](u)) + 0.0003, 0.0); L_ = (0.0062 + 0.0048 * t) * U(0.75, 1.1); fan = (t - 0.42) * 0.95 + U(-0.12, 0.12)
        if p: ls.append([p + Vector((0.9 * v_ * L_, s * fan * v_ * L_, (-0.22 * v_ + 0.95 * v_ * v_) * L_)) for v_ in np.linspace(0, 1, 7)])
    for i in range(80):
        t = U(0.25, 0.97); u = u0 + (u1 - u0) * t; p = on_skin(s * (EL[1] + u), EC[s].z + float(LID[s][2](u)) - 0.0003, 0.0); L_ = (0.0028 + 0.0016 * t) * U(0.7, 1.1)
        if p: ls.append([p + Vector((0.75 * v_ * L_, s * (t - 0.4) * 0.9 * v_ * L_, (-0.1 * v_ - 0.55 * v_ * v_) * L_)) for v_ in np.linspace(0, 1, 7)])
strands('lash', np.array([[list(a) for a in r_] for r_ in ls]), 0.0001, 0.00002, LN); br = [] # brows, hair by hair
HRB = hair('brow', 0.86, 0.5, 0.35, 0.2); hk2 = (V[:, 2] > 1.6) & (V[:, 2] < 1.67) & (V[:, 0] > 0.05); ix[:] = -1; ix[hk2] = np.arange(hk2.sum()); bvh = BVHTree.FromPolygons(V[hk2].tolist(), ix[F_[hk2[F_].all(1)]].tolist())
bz = np.poly1d(np.polyfit([0.0115, 0.022, 0.034, 0.0445, 0.0545], [1.6285, 1.6318, 1.6352, 1.6358, 1.6312], 4)); bw = lambda t: 0.0031 * (1 - 0.72 * t ** 1.5) * min(1, 0.55 + t * 3)
for s in (-1, 1):
    for i in range(620):
        t = U(0, 1) ** 0.9; y = 0.0115 + 0.043 * t; w = U(-1, 1); p = on_skin(s * y, float(bz(y)) + w * bw(t)); sl = float(np.polyder(bz)(y)); L_ = 0.0058 * U(0.65, 1.1) * (1 - 0.3 * t)
        if p is None: continue
        d_ = Vector((0.0, s * 1.0, sl + (0.95 * (1 - t) ** 2.2 - 0.42 * w * (0.35 + t)))).normalized(); pts = []
        for v_ in np.linspace(0, 1, 6): r_ = p + d_ * L_ * v_; h = on_skin(r_.y, r_.z, 0.00012 + 0.0005 * math.sin(v_ * 2.6)); pts.append(h or r_)
        br.append(pts)
strands('brow', np.array([[list(a) for a in r_] for r_ in br]), 0.000075, 0.00002, HRB); print('face', round(time.time() - T0), 's', flush=True)
# ---------- hair ----------
HR, HSV = hair('nh', 0.9, 0.55, 0.24, 0.12), hair('ns', 0.025, 0.1, 0.24, 0.12); PART = 1.3; HV = V[::2] * 100; LINEZ = lambda x: np.interp(x, [-20, -5, 0.5, 3.2, 5.2, 7.6, 10.2, 13, 17], [152.5, 153, 156, 160.2, 163.4, 166.2, 168.0, 169.0, 169.0])
SCALP = (HV[:, 2] > LINEZ(HV[:, 0])) & ~((np.abs(HV[:, 1]) > 7.35) & (HV[:, 0] > -2.5) & (HV[:, 0] < 4.4) & (HV[:, 2] < 164.2)); RT = HV[SCALP]; grad = lambda p, d: (lambda g: g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9))(np.stack([head(p + e) - d for e in np.eye(3) * 0.35], -1))
def mane(n, L, mat, root, clumps, off, cl, k=34, wave=0.35, r0=0.0075, front=False, back=0.0, sweep=0, frizz=0.05):
    c0 = RT[root(RT)]; p = c0[rng.integers(0, len(c0), n)] + rng.normal(0, 0.05, (n, 3)); ci = rng.choice(n, min(clumps, n), replace=False); near_ = ci[cKDTree(p[ci]).query(p)[1]]; c = rng.uniform(0, 1, n)[near_]; ind = rng.uniform(0, 1, n); lay = off[0] + (off[1] - off[0]) * (0.55 * c + 0.45 * ind); ln = L * (0.88 + 0.16 * c) * rng.uniform(0.93, 1.05, n); side = np.where(p[:, 1] > PART, 1.0, -1.0); q = p.copy(); path = np.zeros((n, k, 3)); path[:, 0] = q; dr = None
    for i in range(1, k):
        t = i / (k - 1); a_ = np.abs(q[:, 1]); gone = np.clip(np.clip((a_ - 5.0) / 2.6, 0, 1) + np.clip((-q[:, 0] - 5.5) / 3, 0, 1), 0, 1); w = np.stack([(-0.45 - 0.45 * back) * (1 - gone) - 0.1 * back * gone, side * (1.0 - 0.97 * gone), 0.14 - 1.4 * gone], -1)
        if sweep: gs = np.clip((a_ - 4.6) / 2.0, 0, 1); w = np.stack([(0.18 - 0.9 * t) * (1 - gs) - 0.14 * gs, side * (1.15 * (1 - gs) + 0.05), (-0.02 - 0.55 * t) * (1 - gs) - 1.25 * gs], -1)
        if sweep == 2: gs = np.clip((a_ - 5.6) / 2.0, 0, 1); w = np.stack([np.where(q[:, 2] > 166.5, 0.5, 0.05) - 0.25 * gs, side * (0.3 + 0.9 * np.clip(t * 1.5, 0, 1)) * (1 - gs) + side * 0.12, -0.75 - 0.35 * gs], -1)
        w[:, 2] -= 0.3 * t; low = np.clip((153.5 - q[:, 2]) / 4, 0, 1); w[:, 0] += np.where(front, 0.85 * low * (q[:, 0] < 9.0), -0.9 * low * (q[:, 0] > -7.5)); w[:, 1] -= side * np.where(front, 0.55, 0.3) * low * (a_ > np.where(front, 7.4, 6.5)); w /= np.linalg.norm(w, axis=1, keepdims=True); dr = w if dr is None else dr * 0.6 + w * 0.4; q = q + dr * (ln / (k - 1))[:, None]
        for _ in range(2): d = head(q); g = grad(q, d); want = lay * min(1, t * 7) + 0.05; q = q + g * (np.clip(want - d, 0, 1.6) + np.where((d > want) & (gone < 0.5), np.maximum(want - d, -0.8) * 0.7, 0))[:, None]
        path[:, i] = q
    t = np.linspace(0, 1, k); w = (np.clip(t * 1.5, 0, 1) ** 1.2 * cl)[None, :, None]; path = path * (1 - w) + (path[near_] + (p - p[near_])[:, None] * 0.6) * w; ph = c * 6.28; s_ = np.clip((t - 0.32) / 0.68, 0, 1); path[..., 1] += wave * np.sin(t * 10 + ph[:, None]) * s_; path[..., 0] += wave * 0.8 * np.cos(t * 9 + ph[:, None] * 1.7) * s_; i2 = rng.uniform(0, 6.28, (n, 2)); path[..., 1] += frizz * np.sin(t * 13 + i2[:, :1]) * t; path[..., 0] += frizz * np.cos(t * 11 + i2[:, 1:]) * t; bad = ((np.abs(path[..., 1]) < 6.0) & (path[..., 2] < 159) & (path[..., 0] > -1.5)) | ((np.abs(path[..., 1]) < 5.2) & (path[..., 0] > 9.0) & (path[..., 2] < (163.6 if sweep == 2 else 166.0))) | ((head(path) < -0.25) & (t[None] > 0.12) & (path[..., 2] < 160)); keep_ = np.flatnonzero(~bad.any(1)); strands('hair', path[keep_] * C, r0 * C, r0 * 0.4 * C, mat)
def combto(n, tie, mat, root, clumps=500, off=(0.12, 0.9), cl=0.3, r0=0.0075, k=22): # hair drawn back smoothly to one point
    c0 = RT[root(RT)]; p = c0[rng.integers(0, len(c0), n)] + rng.normal(0, 0.05, (n, 3)); tie = np.array(tie, float); q = p.copy(); L = np.linalg.norm(p - tie, axis=1) * 1.22; path = np.zeros((n, k, 3)); path[:, 0] = q; lay = off[0] + (off[1] - off[0]) * rng.uniform(0, 1, n); ci = rng.choice(n, clumps, replace=False); nr_ = ci[cKDTree(p[ci]).query(p)[1]]
    for i in range(1, k):
        t = i / (k - 1); d_ = tie - q; ds = np.linalg.norm(d_, axis=1, keepdims=True); q = q + d_ / (ds + 1e-6) * np.minimum(ds, (L / (k - 1))[:, None])
        if t < 0.9: d = head(q); g = grad(q, d); q = q + g * np.clip(lay * min(1, t * 6) - d, -0.7, 1.6)[:, None]
        path[:, i] = q
    t = np.linspace(0, 1, k); w = (np.clip(t * 1.4, 0, 1) * cl)[None, :, None]; path = path * (1 - w) + (path[nr_] + (p - p[nr_])[:, None] * 0.7) * w; strands('hair', path * C, r0 * C, r0 * 0.8 * C, mat)
def lock(n, pts, rad, mat, wave=0.5, r0=0.0075, k=40, fray=0.25): # a bundle of hair along a curve; rad(t) is its half width
    P = np.array([list(v) for v in spline(pts, k * 2)]); u = np.linspace(0, len(P) - 1, k); cen = np.stack([np.interp(u, np.arange(len(P)), P[:, a]) for a in range(3)], -1); t = np.linspace(0, 1, k); d_ = np.gradient(cen, axis=0); d_ /= np.linalg.norm(d_, axis=1, keepdims=True); e_ = np.cross(d_[0], (0.31, 0.2, 0.93)); e_ /= np.linalg.norm(e_); E1 = []
    for v in d_: e_ = e_ - v * (e_ @ v); e_ /= np.linalg.norm(e_); E1.append(e_) # carried along the curve, so it never twists
    e1 = np.array(E1); e2 = np.cross(d_, e1); a, rr = rng.uniform(0, 6.28, n), np.sqrt(rng.uniform(0, 1, n)); ra = np.array([rad(v) for v in t]); ph = rng.uniform(0, 6.28, (n, 2)); cg = np.round(a * 3) / 3
    o1 = rr[:, None] * np.cos(a)[:, None] * ra + wave * np.sin(t * 12 + cg[:, None] * 2) * t + fray * np.sin(t * 15 + ph[:, :1]) * t; o2 = rr[:, None] * np.sin(a)[:, None] * ra + wave * 0.8 * np.cos(t * 11 + cg[:, None] * 3) * t + fray * np.cos(t * 13 + ph[:, 1:]) * t; ln = rng.uniform(0.86, 1.0, n); path = cen[None] + o1[..., None] * e1[None] + o2[..., None] * e2[None]
    if ln.min() < 1: ks = np.clip((np.arange(k)[None] * ln[:, None]), 0, k - 1); i0 = ks.astype(int); i1 = np.minimum(i0 + 1, k - 1); f_ = (ks - i0)[..., None]; I_ = np.arange(n)[:, None]; path = path[I_, i0] * (1 - f_) + path[I_, i1] * f_
    strands('hair', path * C, r0 * C, r0 * 0.4 * C, mat)
ALL = lambda p: p[:, 2] > 0; FRONT = lambda w: (lambda p: (p[:, 0] > 9.0) & (np.abs(p[:, 1] - PART) < w)); baby = lambda n=3200: mane(n, 4.2, HR, lambda p: (p[:, 2] < LINEZ(p[:, 0]) + 1.1) & (p[:, 0] > 1), n, (0.03, 0.4), 0.0, wave=0.1, front=True, sweep=1, frizz=0.3, r0=0.0042); fly = lambda n, L: mane(n, L, HR, lambda p: p[:, 2] > 166, n, (1.2, 2.8), 0.0, wave=0.7, frizz=0.45, r0=0.0045)
if STYLE == '1': # long, sleek and straight, parted in the middle
    PART = 0.0; mane(52000, 62, HR, ALL, 1500, (0.1, 1.25), 0.2, wave=0.12, back=0.55, frizz=0.03); mane(15000, 54, HR, lambda p: (p[:, 0] > 1) & (np.abs(p[:, 1]) < 4.5), 420, (0.3, 1.35), 0.25, wave=0.15, front=True, frizz=0.03); baby(); fly(250, 50)
elif STYLE == '2': # long loose waves from a side parting
    PART = 2.2; mane(50000, 58, HR, ALL, 260, (0.3, 2.6), 0.55, wave=1.7, back=0.5, frizz=0.12); mane(17000, 48, HR, lambda p: (p[:, 0] > 1) & (np.abs(p[:, 1] - PART) < 5), 90, (0.7, 2.7), 0.62, wave=1.9, front=True, frizz=0.12); mane(9000, 30, HR, FRONT(3.6), 40, (0.5, 1.9), 0.62, wave=1.5, front=True, sweep=1, frizz=0.12); baby(); fly(500, 44)
elif STYLE == '3': # long, with soft curtain bangs
    PART = 0.3; mane(50000, 56, HR, ALL, 700, (0.2, 1.9), 0.4, wave=0.7, back=0.55); mane(13000, 46, HR, lambda p: (p[:, 0] > 1) & (np.abs(p[:, 1] - PART) < 5), 200, (0.5, 2.0), 0.45, wave=0.9, front=True); BANG = 1; mane(12000, 12.5, HR, lambda p: (p[:, 0] > 8.5) & (np.abs(p[:, 1] - PART) < 5.2), 190, (0.5, 1.5), 0.5, wave=0.15, front=True, sweep=2, frizz=0.12); baby(1800); fly(350, 44)
elif STYLE == '4': # a high ponytail, with loose strands at the face
    TIE = (-5.2, 0.0, 170.6); combto(64000, TIE, HR, ALL, 900, (0.1, 0.8)); lock(24000, [TIE, (-9.5, -1.0, 173.2), (-13.5, -4.0, 168), (-13.0, -8.0, 156), (-10.5, -11.5, 143), (-8, -12.0, 128)], lambda t: 0.9 + 2.9 * math.sin(min(1, t * 1.15 + 0.05) * 3.0) ** 0.8, HR, 0.9); [tb([(TIE[0] - 0.2 + 1.15 * math.cos(a) * 0.45 - q_ * 0.35, 1.3 * math.sin(a), TIE[2] + 0.2 + 1.25 * math.cos(a) + q_ * 0.1) for a in np.linspace(0, 6.28, 30)[:-1]], 0.32, GOLD, 8, close=True) for q_ in (0, 1.6)]
    for s_ in (-1, 1): lock(620, [(10.0, s_ * 4.8, 168.0), (11.0, s_ * 6.6, 165.6), (10.2, s_ * 7.9, 161), (9.8, s_ * 8.1, 155), (10.6, s_ * 7.2, 149.5), (10.4, s_ * 6.9, 146.5)], lambda t: 0.42 * (1 - 0.6 * t) + 0.06, HR, 0.3, fray=0.22)
    baby(5200)
elif STYLE == '5': # a wavy cut to the shoulders
    PART = 2.0; mane(50000, 30, HR, ALL, 240, (0.35, 2.9), 0.55, wave=1.5, back=0.25, frizz=0.14); mane(14000, 27, HR, lambda p: (p[:, 0] > 1) & (np.abs(p[:, 1] - PART) < 5), 80, (0.7, 2.8), 0.6, wave=1.6, front=True, frizz=0.14); mane(9000, 21, HR, FRONT(3.8), 40, (0.5, 2.0), 0.6, wave=1.2, front=True, sweep=1, frizz=0.14); baby(); fly(450, 26)
else: # a loose braid over one shoulder
    PART = 2.0; TIE = (-1.5, -7.2, 154.5); combto(46000, TIE, HR, lambda p: p[:, 0] < 11.5, 420, (0.2, 1.7), 0.42); combto(9000, TIE, HR, lambda p: p[:, 0] >= 9.5, 60, (0.4, 1.9), 0.55); cen = spline([TIE, (3.4, -10.2, 149.5), (10.6, -10.2, 143), (16.2, -9.6, 135.5), (19.6, -9.0, 127)], 60); m_ = len(cen)
    for b_ in range(3):
        Q = []
        for i, c in enumerate(cen): t = i / (m_ - 1); ph = t * 6.28 * 3.6 + b_ * 2.094; w_ = 1.35 * (1 - 0.35 * t); d_ = (cen[min(i + 1, m_ - 1)] - cen[max(i - 1, 0)]).normalized(); sx = d_.cross(Vector((1, -0.35, 0))).normalized(); nx = sx.cross(d_); Q.append(c + sx * w_ * math.sin(ph) + nx * 0.75 * w_ * math.sin(2 * ph))
        lock(5200, Q[::3], lambda t: 1.15 * (1 - 0.35 * t), HR, 0.0, k=70, fray=0.12)
    e = cen[-1]; lock(2600, [e, e + Vector((0.3, 0.1, -3)), e + Vector((0.2, 0.2, -8))], lambda t: 0.7 + 0.9 * math.sin(t * 3), HR, 0.3); [tb([e + Vector((0.95 * math.cos(a), 0.95 * math.sin(a), 0.5 - q_ * 0.45)) for a in np.linspace(0, 6.28, 26)[:-1]], 0.24, GOLD, 8, close=True) for q_ in (0, 1, 2)]
    for s_ in (-1, 1): lock(460, [(10.4, s_ * 4.4, 168.4), (11.4, s_ * 6.2, 166.0), (10.0, s_ * 7.9, 160.5), (9.4, s_ * 8.3, 153.5), (10.4, s_ * 7.4, 147)], lambda t: 0.55 * (1 - 0.5 * t) + 0.08, HR, 0.5, fray=0.25)
    baby(4600); fly(300, 14)
if STREAK: mane(900, 44 if STYLE in '123' else 24, HSV, lambda p: (p[:, 0] > 11.4) & (p[:, 1] < PART - 0.5) & (p[:, 1] > PART - 1.5), 8, (1.0, 1.7), 0.6, wave=1.3 if STYLE in '25' else 0.5, front=True, sweep=1)
print('hair', round(time.time() - T0), 's', flush=True)
# ---------- clothes and gold ----------
TEAL, CRM = cloth('teal', (0.006, 0.055, 0.058), (0.018, 0.12, 0.118)), cloth('cream', (0.36, 0.31, 0.24), (0.52, 0.46, 0.37)); B = lambda p: head(p); Y = lambda p: np.abs(p[..., 1]); VN = lambda p: np.where(p[..., 0] > -1, 1.0 + 0.42 * np.clip(p[..., 2] - 117, 0, 40) - Y(p), -9)
sc('wrap', lambda p: np.maximum(shell(B(p) - 0.45, 0.65), np.maximum(np.maximum(p[..., 2] - 133.4 - 0.25 * np.sin(p[..., 1] * 0.9), 112 - p[..., 2]), Y(p) - 17.0)) + 0.07 * np.sin(p[..., 2] * 2.4 + p[..., 1] * 0.25), (-14, -18, 110), (20, 18, 137), 0.32, CRM); arm_ = lambda p: 6.4 - np.sqrt((p[..., 0] * 0.85) ** 2 + ((p[..., 2] - 137.5) * 0.7) ** 2 + (np.clip(19.0 - Y(p), 0, 99) * 1.35) ** 2)
sc('vest', lambda p: np.maximum(np.maximum(shell(B(p) - 1.05, 0.8), np.maximum(VN(p), arm_(p))), np.maximum(np.maximum(p[..., 2] - np.where(p[..., 0] < -1.5, 142, 147), 111 - p[..., 2]), Y(p) - 16.4 + 0.16 * np.clip(p[..., 2] - 128, 0, 30))), (-16, -19, 108), (21, 19, 149), 0.3, TEAL, 2)
def fx(y, z, off=0.2):
    q = np.array((24.0, y, z))
    for _ in range(60): q[0] -= float(B(q[None])[0]) * 0.7
    return Vector((q[0] + off, y, z))
for s in (-1, 1): tb([fx(s * (1.0 + 0.42 * max(0, z - 117)), z, 1.25) for z in np.linspace(112, 143.5, 34)], 0.26, GOLD, 8)
tb([fx(5.6 * t, 135.5 + 12.5 * abs(t) ** 0.85, 0.12) for t in np.linspace(-0.8, 0.8, 50)], 0.085, GOLD, 6); lathe('coin', [(0, 0), (1.15 * C, 0), (1.2 * C, 0.18 * C), (0, 0.2 * C)], GOLD, 48, T(fx(0, 134.8, 0.25) * C) @ RX(70, 'Y')); [tb([(1.2, s * 7.9 + 0.35 * math.sin(a), 155.3 + 1.5 * math.cos(a) - 1.5) if 0 else (1.6 + 1.5 * math.sin(a), s * 8.1, 154.0 + 1.5 * math.cos(a)) for a in np.linspace(0, 6.28, 40)[:-1]], 0.13, GOLD, 8, close=True) for s in (-1, 1)]
CAMS = {'lips': ((2.6, -0.62, 1.6), (0.07, -0.002, 1.572), 285, 1.0), 'hair': ((2.7, -0.82, 1.6), (0.015, -0.012, 1.553), 172, 1.22), 'face': ((2.6, -0.72, 1.625), (0.055, -0.004, 1.592), 215, 1.0), 'front': ((2.7, -0.05, 1.61), (0.055, 0, 1.592), 215, 1.0), 'portrait': ((2.7, -0.82, 1.6), (0.035, -0.004, 1.535), 168, 1.25)}; cam, look, lens, tall = CAMS[view]
studio(cam, look, lens, (res, int(res * tall)), spp, rimw=125, keyw=105, key=(1.0, 0.91, 0.82), rim=(0.45, 0.72, 1.0)); s = bpy.context.scene; l = bpy.data.lights.new('fill', 'AREA'); l.energy = 16; l.size = 1.6; l.color = (1, 0.93, 0.86); o = link(bpy.data.objects.new('fill', l)); o.location = (2.2, 0.9, 1.75); o.rotation_euler = (Vector((0.05, 0, 1.55)) - o.location).to_track_quat('-Z', 'Y').to_euler(); s.camera.data.clip_start = 0.01; [setattr(q.data, 'energy', q.data.energy * 0.3) for q in s.objects if q.type == 'LIGHT' and q.data.color[0] > 0.98 and q.data.color[2] < 0.3]; s.view_settings.look = 'AgX - Base Contrast'; print('ready', round(time.time() - T0), 's', flush=True); render(OUT); print('done', round(time.time() - T0), 's')
