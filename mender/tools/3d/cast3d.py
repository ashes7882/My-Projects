# Standing figures for the battle screen. Usage: cast3d.py name out.png height samples   (sculpted in centimetres, facing +x)
import sys, time, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from kit3d import *
T0 = time.time(); who, out, res, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); clear(); T = Matrix.Translation; RX = lambda a, ax: Matrix.Rotation(math.radians(a), 4, ax); Sc = lambda *s: Matrix.Diagonal((*s, 1)); U = rng.uniform; C = 0.01; I4 = Matrix.Identity(4)
src = open(os.path.join(HERE, 'odo.py')).read(); exec(src[src.index("def surf(n,"):src.index("RH, RB =")].replace("f=head", "f=None"))
CAM = dict(az=-27, el=9, lens=75); LIGHT = {}
def emit(c, p): m = bpy.data.materials.new('em'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = p; t.links.new(e.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0]); return m
def flat(name, c, r=0.5, **k): return Mat(name).set(Base_Color=(*c, 1), Roughness=r, **k).m
def sc(name, f, lo, hi, step, mat, smooth=1): return sculpt(name, f, lo, hi, step, mat, None, C, smooth)
sy = lambda p: np.stack([p[..., 0], np.abs(p[..., 1]), p[..., 2]], -1)
def bal(p, r, mat, s=(1, 1, 1), M=None): bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r * C); o = bpy.context.object; o.data.materials.append(mat); bpy.ops.object.shade_smooth(); o.matrix_world = T(Vector(p) * C) @ (M or I4) @ Sc(*s); return o
def tb(pts, r, mat, n=14, **k): return tube('t', [Vector(p) * C for p in pts], [x * C for x in r] if not np.isscalar(r) else r * C, mat, n, **k)
def eye(p, r, look=(1, 0, 0), c1=(0.7, 0.35, 0.03), c2=(0.4, 0.12, 0.01), big=0.6, glow=0.5, slit=False):
    m = iris(c1, c2); nt = m.node_tree; k = next(n for n in nt.nodes if n.type == 'MATH'); k.inputs[1].default_value = 100 * big; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); nt.links.new(b.inputs['Base Color'].links[0].from_socket, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow
    if slit: cx = next(n for n in nt.nodes if n.type == 'COMBXYZ'); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 0.45; nt.links.new(cx.inputs[1].links[0].from_socket, mu.inputs[0]); nt.links.new(mu.outputs[0], cx.inputs[1])
    o = bal(p, 1.27, m); o.matrix_world = T(Vector(p) * C) @ Vector((0, 0, 1)).rotation_difference(Vector(look)).to_matrix().to_4x4() @ Sc(r / 1.27, r / 1.27, r / 1.27); return o
def fur(f, box_, n, length, flow, rad, mat, keep=lambda p: p[:, 2] > -99, clump=0, curl=0.25, k=8, lift=0.5):
    if os.environ.get('LINES'): return # only shapes wanted: the fur is drawn in ink later
    p, g_ = surf(n, box_, keep, f); tg = flow(p, g_); tg = tg / (np.linalg.norm(tg, axis=-1, keepdims=True) + 1e-6); L = length(p) if callable(length) else np.full(len(p), float(length)); strands('fur', grow(p, g_, L, tg, k, curl, clump or max(8, n // 40), lift, 0.45) * C, rad * C, rad * C * 0.25, mat)
def tooth(a, b, r, mat): tb([Vector(a).lerp(Vector(b), t) for t in np.linspace(0, 1, 7)], [r * (1 - t) ** 0.7 + 0.03 for t in np.linspace(0, 1, 7)], mat, 12)
def sheet(name, fn, nu, nv, mat, thick=0.4, inner=None, sub=1, close=True): # fn(u, angle or 0..1) -> cm
    v = [Vector(fn(i / nu, (2 * math.pi * j / nv) if close else j / nv)) * C for i in range(nu + 1) for j in range(nv + (0 if close else 1))]; w = nv if close else nv + 1; f = [(i * w + j, i * w + (j + 1) % w, (i + 1) * w + (j + 1) % w, (i + 1) * w + j) for i in range(nu) for j in range(nv)]; f = [q[::-1] for q in f] if close and inner else f; o = mesh(name, v, f, mat); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = thick * C; m.offset = 0
    if inner: o.data.materials.append(inner); m.material_offset = 1
    if sub: m = o.modifiers.new('u', 'SUBSURF'); m.levels = m.render_levels = sub
    return o
def edge(fn, u, r, mat, nv=160): tb([fn(u, 2 * math.pi * j / nv) for j in range(nv)], r, mat, 8, close=True)
fold = lambda a, k=0: 0.5 * math.sin(a * 7 + k + 1.2 * math.sin(a * 2)) + 0.35 * math.sin(a * 12 + 2 + k) + 0.2 * math.sin(a * 19 + 1)
GOLD, STEEL, DARK, IRON = gold(), steel(), steel('dark', (0.2, 0.2, 0.23), r=0.38), steel('iron', (0.14, 0.135, 0.14), r=0.45); BONE, WOOD = bone(), wood(); LEA, LEB = leather('la', (0.05, 0.022, 0.01), (0.13, 0.058, 0.024)), leather('lb', (0.02, 0.012, 0.01), (0.06, 0.035, 0.025)); REDC = cloth('redc', (0.16, 0.008, 0.01), (0.32, 0.018, 0.02)); THR = flat('thr', (0.5, 0.012, 0.01), 0.6); VOID = flat('void', (0.003, 0.003, 0.004), 1.0); PINK = skin((0.5, 0.2, 0.17), (0.45, 0.08, 0.07)); FANG = flat('fang', (0.68, 0.58, 0.4), 0.25, Subsurface_Weight=0.3, Subsurface_Scale=0.004, Coat_Weight=0.5)
def paw(p, s, mat, d=1): sc('paw', lambda q: su(ellip(q, p, (3.4 * s, 2.6 * s, 1.9 * s)), np.minimum.reduce([caps(q, (p[0] + 1.5 * s, p[1] + k * 1.5 * s, p[2]), (p[0] + 5 * s, p[1] + k * 2.1 * s, p[2] - 0.6 * s), 0.95 * s, 0.6 * s) for k in (-1, 0, 1)]), 0.8 * s), np.array(p) - 7 * s, np.array(p) + 8 * s, 0.32 * s, mat); [tooth((p[0] + 5 * s, p[1] + k * 2.1 * s, p[2] - 0.5 * s), (p[0] + 7.3 * s, p[1] + k * 2.4 * s, p[2] - 1.5 * s), 0.42 * s, FANG) for k in (-1, 0, 1)]
def glove(p, axis, s, mat, side=1): # a fist round a shaft; axis = the shaft
    M = frame(Vector(p) * C, axis, (1, 0, 0)) @ Sc(s, s * side, s)
    def f(q):
        d = su(ellip(q, (-1.6, 0, 0), (2.9, 3.6, 4.6)), caps(q, (-3, 0, 0), (-6, 0, 0), 2.9, 3.0), 1.5)
        for i in range(4): z = -3.3 + 2.2 * i; d = su(d, np.minimum(caps(q, (0.4, -3.2, z), (3.1, -1.6, z), 1.25), caps(q, (3.1, -1.6, z), (2.6, 2.0, z), 1.2)), 0.5)
        return su(d, caps(q, (-1, 3.2, 2.5), (3.0, 2.6, 4.0), 1.35, 1.1), 0.7)
    return sculpt('fist', f, (-9, -6.5, -7), (6, 6.5, 7), 0.32, mat, M, C, 1)
def orb(p, r, c, power, light=20): bal(p, r, emit(c, power)); L = bpy.data.lights.new('o', 'POINT'); L.energy = light; L.color = c; L.shadow_soft_size = r * C * 0.4; o = link(bpy.data.objects.new('o', L)); o.location = Vector(p) * C; [setattr(x, 'visible_shadow', False) for x in [bpy.context.object]]
def stitches(pts, n, w=1.5): # little cross-ties along a seam, given as (point, normal) samples
    for i in range(n): p, q, nrm = pts(i / max(1, n - 1)); p, q, nrm = Vector(p), Vector(q), Vector(nrm).normalized(); d = (q - p).normalized(); s = d.cross(nrm).normalized(); tb([p + s * w * t + nrm * (0.35 * (1 - t * t) + 0.05) + d * 0.25 * t for t in np.linspace(-1, 1, 7)], 0.24, THR, 6)

if who == 'rat':
    def f(p):
        q = sy(p); d = su(ellip(p, (-3, 0, 15), (18, 10.5, 12)), ellip(p, (12, 0, 14.5), (10, 8, 9)), 6); d = su(d, ball(q, (-11, 6.5, 11), 8.4), 4); d = su(d, ellip(p, (22, 0, 18), (9, 7, 7)), 4); d = su(d, caps(p, (26, 0, 17), (36.5, 0, 13.6), 4.9, 1.9), 3); d = su(d, ellip(q, (30, 2.3, 14.4), (4, 2.3, 2.4)), 1.4); d = su(d, caps(q, (12, 6, 10), (14.5, 7.5, 3), 3.6, 2.2), 2.5); d = su(d, caps(q, (-12, 9.5, 8), (-5, 10.5, 2.6), 3.8, 2.4), 2.5); d = ss(d, ellip(q, (27, 5.2, 19.6), (2.3, 1.7, 1.8)), 0.8); d = ss(d, caps(q, (28, 2.4, 11.6), (35, 1.2, 11.4), 0.5), 0.7); return d
    B = ((-22, -13, 0), (40, 13, 29)); BS = flat('b', (0.07, 0.055, 0.055), 0.8); sc('rat', f, (-24, -16, -1), (42, 16, 31), 0.42, BS); G = hair('g', 0.8, 0.35, 0.35, 0.5); fur(f, B, 60000, lambda p: np.where(p[:, 0] > 24, 1.1, 2.9), lambda p, g_: np.stack([-np.ones(len(p)), 0.1 * p[:, 1] * 0.2, -0.35 + 0 * p[:, 0]], -1), 0.06, G, lambda p: ~((p[:, 2] < 4.4) | ((np.abs(p[:, 0] + 3) < 6.3) & (np.abs(p[:, 2] - 19) < 5.6) & (p[:, 1] < -3)) | ((p[:, 0] > 35))), k=6)
    for s in (-1, 1):
        ef = lambda p, s=s: ss(ellip(p, (16.5, s * 7.8, 27), (2.0, 6.0, 6.8)), ellip(p, (18.6, s * 8, 27), (1.8, 4.9, 5.6)), 0.5); sc('ear', ef, (12, s * 8 - 8, 18), (21, s * 8 + 8, 36), 0.26, PINK); eye((27.4, s * 5.0, 19.8), 1.9, (0.75, s * 0.65, 0.12), (1.0, 0.12, 0.03), (0.6, 0.0, 0.0), 0.4, 1.4); paw((16.5, s * 7.8, 1.6), 0.8, PINK); paw((-2, s * 11, 1.6), 0.95, PINK); tb([(27, s * 3.6, 22.6), (28.7, s * 5.2, 22.3), (29.6, s * 6.4, 21.2)], [0.6, 0.95, 0.5], BS)
        for k in range(7): a = (k - 3) * 0.13; tb([(35.5, s * 1.9, 13.8), (38, s * (6 + k * 0.4), 14.2 + a * 11), (39, s * (12.5 + k * 0.6), 13 + a * 26)], [0.075, 0.055, 0.02], FANG, 5)
    bal((37.6, 0, 14.4), 1.55, skin((0.45, 0.1, 0.09), (0.4, 0.03, 0.03)), (1, 1.15, 0.9)); [tooth((35, y, 12.4), (35.9, y * 1.1, 8.3), 0.85, FANG) for y in (-0.8, 0.8)]; tb([(-19 - 26 * t, 9 * math.sin(t * 5), 11 - 9.5 * t ** 0.6 + 17 * t ** 3.2) for t in np.linspace(0, 1, 50)], [1.9 * (1 - t * 0.85) * (1 + 0.07 * math.sin(t * 240)) for t in np.linspace(0, 1, 50)], PINK, 16)
    v = []; n = 14 # the red patch, laid on the flank
    for i in range(n + 1):
        for j in range(n + 1):
            q = np.array([-3 + (i / n - 0.5) * 12, -16.0, 19 + (j / n - 0.5) * 10.6])
            for _ in range(30): d = float(f(q[None])[0]); q[1] += d * 0.7; q[2] += 0
            v.append(Vector((q[0], q[1] - 0.5, q[2])) * C)
    mesh('patch', v, [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(n) for j in range(n)], REDC).modifiers.new('t', 'SOLIDIFY').thickness = 0.5 * C; W = lambda i, j: v[i * (n + 1) + j] / C
    for k in range(5): i = 1 + k * 3; [tb([W(i, j) + Vector((0, -0.6, dz * 1.5 * t)) + Vector((0, -0.5 * (1 - t * t), 0)) for t in np.linspace(-1, 1, 6)], 0.28, flat('st', (0.75, 0.6, 0.4), 0.7), 6) for j, dz in ((0, 1), (n, 1))]; [tb([W(j, i) + Vector((1.5 * t, -0.6 - 0.5 * (1 - t * t), 0)) for t in np.linspace(-1, 1, 6)], 0.28, flat('st', (0.75, 0.6, 0.4), 0.7), 6) for j in (0, n)]
    CAM.update(az=-48, el=10)
elif who == 'slime':
    f = lambda p: su(ellip(p, (0, 0, 13), (21, 21, 19)) + 0.5 * np.sin(p[..., 0] * 0.35) * np.sin(p[..., 1] * 0.4 + p[..., 2] * 0.3), np.minimum.reduce([ellip(p, (23 * math.cos(a), 23 * math.sin(a), 0), (7, 7, 3.4)) for a in np.arange(0, 6.2, 0.7)] + [ellip(p, (0, 0, 0), (26, 26, 3.2))]), 6); g_ = lambda p: np.maximum(f(p), -p[..., 2] - 0.0)
    m = Mat('jelly').set(Base_Color=(0.1, 0.75, 0.55, 1), Roughness=0.06, Transmission_Weight=0.82, IOR=1.28, Subsurface_Weight=0.4, Subsurface_Radius=(0.1, 0.6, 0.45), Subsurface_Scale=0.05, Coat_Weight=1.0); va = m.n('ShaderNodeVolumeAbsorption'); va.inputs[0].default_value = (0.08, 0.8, 0.55, 1); va.inputs[1].default_value = 7; m.l(va.outputs[0], next(n for n in m.t.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Volume']); sc('jelly', g_, (-33, -33, -1), (33, 33, 36), 0.7, m.m, 2); BU = flat('bub', (0.75, 1, 0.9), 0.02, Transmission_Weight=1.0, IOR=0.8)
    for i in range(16): a, r_ = U(0, 6.28), U(4, 15); bal((r_ * math.cos(a), r_ * math.sin(a), U(5, 25)), U(0.6, 2.2), BU)
    for s in (-1, 1): eye((17.3, s * 6.4, 18), 3.9, (0.95, s * 0.02, 0.05), (1.0, 0.8, 0.1), (0.75, 0.35, 0.0), 0.46, 0.7, True); sc('lid', lambda p, s=s: np.maximum(ball(p, (17.0, s * 6.4, 18), 4.5), -(p[..., 2] - 19.6 + 0.34 * s * (p[..., 1] - s * 6.4))), (11, s * 6.4 - 6, 12), (23, s * 6.4 + 6, 24), 0.26, m.m)
    tb([(20.4 - 0.05 * abs(y) ** 1.7 * 0.6, y, 10.2 + 0.12 * abs(y) ** 1.3 * -0.5) for y in np.linspace(-4, 4, 12)], 0.55, VOID, 8); KEY = [(0, -5, 8), (0, 5, 11)]; tb(KEY, 0.8, GOLD); tb([(0, -7.5 + 2.6 * math.cos(a), 7.4 + 2.6 * math.sin(a)) for a in np.linspace(0, 6.28, 25)[:-1]], 0.7, GOLD, 8, close=True); [tb([(0, y, 9.6 + 0.2 * y), (0, y + 0.8, 6.6 + 0.2 * y)], 0.7, GOLD) for y in (2.5, 4.6)]
    LF = Mat('leaf'); LF.col(LF.ramp(LF.noise(20), (0.3, (0.05, 0.16, 0.02)), (0.7, (0.16, 0.36, 0.05)))).set(Roughness=0.4, Subsurface_Weight=0.2, Subsurface_Scale=0.01); tb([(0, 0, 30), (0.6, 0, 36), (-0.4, 0.5, 42)], [1.4, 1.0, 0.8], LF.m)
    for a, l_, z in ((-0.7, 15, 42), (2.2, 14, 41.5), (0.7, 10, 42), (3.7, 9, 42)): sheet('lf', lambda u, t, a=a, l_=l_, z=z: ((u * l_) * math.cos(a) - (t - 0.5) * l_ * 0.62 * math.sin(math.pi * min(1, u * 0.96 + 0.03)) ** 0.8 * math.sin(a), (u * l_) * math.sin(a) + (t - 0.5) * l_ * 0.62 * math.sin(math.pi * min(1, u * 0.96 + 0.03)) ** 0.8 * math.cos(a), z + 7 * u - 8.5 * u * u + abs(t - 0.5) * 3), 16, 8, LF.m, 0.25, close=False)
    CAM.update(az=-20, el=12)
elif who == 'bat':
    f = lambda p: su(su(ellip(p, (0, 0, 40), (8.6, 8, 10.4)), ellip(p, (4.5, 0, 52), (8.2, 8, 7.6)), 3), su(ellip(p, (11.5, 0, 50.4), (3.6, 3.4, 2.7)), ellip(sy(p), (9.4, 3.4, 49.6), (3, 2.6, 2.4)), 1.2), 1.6); BS = flat('b', (0.075, 0.03, 0.018), 0.8); g_ = lambda p: ss(ss(f(p), ellip(sy(p), (9.8, 3.7, 54), (3, 2.5, 2.5)), 0.7), ellip(p, (14, 0, 47.4), (4, 3.6, 1.7)), 0.5); sc('bat', g_, (-12, -12, 27), (18, 12, 63), 0.32, BS); G = hair('g', 0.72, 0.9, 0.35, 0.5); fur(g_, ((-10, -10, 28), (17, 10, 62)), 42000, lambda p: np.where(p[:, 0] > 9.5, 0.9, 2.9), lambda p, g_: np.stack([-0.25 + 0 * p[:, 0], p[:, 1] * 0.05, -np.ones(len(p))], -1), 0.055, G, lambda p: p[:, 0] < 13, k=6); sc('nose', lambda p: su(ball(sy(p), (14.8, 0.8, 51.3), 1.0), ball(p, (14.9, 0, 52.2), 1.0), 0.6), (12, -3, 49), (17, 3, 55), 0.15, PINK); bal((12, 0, 47.2), 2.6, flat('m', (0.12, 0.01, 0.012), 0.4), (0.8, 1.1, 0.7))
    MEM = Mat('mem'); a = MEM.noise(16, 8, 0.6); MEM.col(MEM.ramp(a, (0.3, (0.05, 0.012, 0.01)), (0.7, (0.15, 0.035, 0.022)))).set(Roughness=0.5, Subsurface_Weight=0.12, Subsurface_Scale=0.02, Subsurface_Radius=(1, 0.3, 0.1)); v_ = MEM.n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); v_.inputs['Scale'].default_value = 26; MEM.l(MEM.tc.outputs['Object'], v_.inputs['Vector']); MEM = MEM.bump((a, 0.4, 0.004), (v_.outputs['Distance'], 0.5, 0.002)).m
    for s in (-1, 1):
        sc('ear', lambda p, s=s: ss(ellip(p, (2.4, s * 6.2, 63.4), (2.2, 3.9, 8.6)), ellip(p, (4.6, s * 6.3, 62.8), (2.0, 2.9, 7.2)), 0.5), (-2, s * 6.2 - 6, 53), (7, s * 6.2 + 6, 74), 0.28, PINK if 0 else BS); eye((9.9, s * 3.8, 54.1), 2.4, (0.95, s * 0.2, 0.0), (1.0, 0.6, 0.05), (0.8, 0.2, 0.0), 0.42, 1.2, True); tooth((14.0, s * 1.7, 48.8), (14.3, s * 1.75, 44.6), 0.62, FANG)
        S_, E_, W_ = Vector((-1, s * 7, 46)), Vector((-4, s * 22, 57)), Vector((-1, s * 31, 66)); tips = [Vector((-6, s * 63, 60)), Vector((-3, s * 55, 38)), Vector((0, s * 39, 27)), Vector((2, s * 21, 26)), Vector((-2, s * 6.5, 33))]; tb([S_, (S_ + E_) / 2 + Vector((0, 0, 1)), E_, (E_ + W_) / 2, W_], [2.1, 1.7, 1.5, 1.2, 1.3], BS); hub_ = [W_, W_, W_, E_, S_]
        def ray(i, u): a, b = hub_[i], tips[i]; m_ = (a + b) / 2 + Vector((3, 0, 5 if i < 3 else 0)); return a * (1 - u) ** 2 + m_ * 2 * u * (1 - u) + b * u * u
        [tb([ray(i, u) for u in np.linspace(0, 1, 12)], [0.95 * (1 - 0.8 * u) for u in np.linspace(0, 1, 12)], BS, 10) for i in range(4)]; tooth(W_, W_ + Vector((4, s * 1, 5)), 0.9, FANG)
        for i in range(4): sheet('mb', lambda u, t, i=i: (lambda P: P + Vector((-2.6 * math.sin(math.pi * t) * u, 0, 6.5 * math.sin(math.pi * t) * u ** 3)))(ray(i, u).lerp(ray(i + 1, u), t)), 18, 14, MEM, 0.16, close=False)
        for k in (-1, 0, 1): tooth((1.5, s * 3.6 + k * 0.9, 30), (3.4, s * 3.7 + k * 1.4, 26.6), 0.5, FANG)
    CAM.update(az=-16, el=4)
elif who == 'spider':
    BS = flat('b', (0.05, 0.02, 0.013), 0.6); TH_ = cloth('thread', (0.42, 0.3, 0.18), (0.62, 0.48, 0.3)); G = hair('g', 0.8, 0.75, 0.35, 0.5); hf = lambda p: su(ellip(p, (13, 0, 19), (10, 9, 7.6)), ellip(p, (21, 0, 18), (6, 6.6, 5.6)), 3); sc('ceph', hf, (0, -12, 8), (30, 12, 30), 0.36, BS); fur(hf, ((1, -11, 9), (29, 11, 29)), 26000, 1.7, lambda p, g_: np.stack([-np.ones(len(p)), 0 * p[:, 0], 0.15 + 0 * p[:, 0]], -1), 0.055, G, k=5)
    ab = lambda x: 14.5 * math.sqrt(max(0, 1 - ((x + 16) / 19) ** 2)); bal((-16, 0, 25), 13.6, BS, (1.35, 1, 1), I4); coil = []
    for i in range(1500): t = i / 1500; x = 0.5 - 33 * t; r_ = ab(x) + 0.25 + 0.35 * math.sin(t * 91); a = t * 2 * math.pi * 33; coil.append((x + 0.8 * math.sin(a * 0.5), r_ * math.cos(a), 25 + r_ * math.sin(a)))
    tb(coil, 0.62, TH_, 7); [tb([(x + 0.6 * math.sin(a * 2), (ab(x) + 1.0) * math.cos(a), 25 + (ab(x) + 1.0) * math.sin(a)) for a in np.linspace(0, 6.283, 90)[:-1]], 0.72, THR, 7, close=True) for x in (-6, -8, -17, -19, -28)]; [lathe('sp', [(0, -0.8 * C), (r_ * C, -0.8 * C), (r_ * C, 0.8 * C), (0, 0.8 * C)], WOOD, 48, T(Vector((x, 0, 25)) * C) @ RX(90, 'Y')) for x, r_ in ((1.5, 9), (-34, 7.5))]
    for s in (-1, 1):
        for k, (a, ln) in enumerate(((0.75, 1.0), (0.22, 0.98), (-0.3, 1.0), (-0.85, 1.12))):
            d = Vector((math.sin(a), s * math.cos(a), 0)); b0 = Vector((14 - k * 2.6, s * 6.5, 18)); P = [b0, b0 + d * 13 * ln + Vector((0, 0, 17)), b0 + d * 30 * ln + Vector((0, 0, 12)), b0 + d * 37 * ln + Vector((0, 0, -18))]; pts = []; 
            for i in range(3): pts += [P[i].lerp(P[i + 1], t) for t in np.linspace(0, 1, 9)[:-1]]
            pts.append(P[3]); rr = [2.1 * (1 - 0.8 * i / 24) * (1.25 if i in (8, 16) else 1) for i in range(25)]; tb(pts, rr, BS, 12); h_ = []
            for q in range(420): i = int(U(0, 24)); c = Vector(pts[i]).lerp(Vector(pts[i + 1]), U(0, 1)); n_ = Vector(rng.normal(size=3)).normalized(); h_.append([c + n_ * rr[i] * 0.9 + n_ * 2.0 * t + Vector((0, 0, -0.8 * t * t)) for t in (0, 0.5, 1)])
            strands('lh', np.array([[list(x) for x in r_] for r_ in h_]) * C, 0.05 * C, 0.01 * C, G)
        for x, y, z, r_ in ((25.6, 2.3, 20.4, 1.75), (24.8, 5.2, 19.6, 1.35), (23, 1.9, 23.2, 1.1), (21.5, 5.0, 23, 1.0)): bal((x, s * y, z), r_, flat('ey', (0.55, 0.01, 0.01), 0.04, Coat_Weight=1.0, Emission_Color=(1, 0.05, 0.02, 1), Emission_Strength=1.2))
        sc('chel', lambda p, s=s: ellip(p, (26.4, s * 2.3, 14.8), (2.4, 2.1, 3.6)), (22, s * 2.3 - 4, 9), (31, s * 2.3 + 4, 20), 0.25, BS); tb([(27, s * 2.4, 12.6), (28.6, s * 2.5, 9.2), (27.4, s * 1.7, 6.0)], [1.2, 0.85, 0.08], flat('fg', (0.02, 0.008, 0.006), 0.12, Coat_Weight=1.0))
    CAM.update(az=-38, el=16)
elif who == 'ghost':
    m = Mat('spirit'); lw = m.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.42; a = m.noise(5, 8, 0.6); m.col(m.ramp(a, (0.3, (0.14, 0.26, 0.36)), (0.7, (0.38, 0.55, 0.68)))).set(Roughness=0.7, Subsurface_Weight=0.4, Subsurface_Scale=0.05, Emission_Strength=0.3); m.l(m.ramp(lw.outputs['Facing'], (0.1, (0.0, 0.015, 0.03)), (0.95, (0.25, 0.7, 1.0))), m.b.inputs['Emission Color']); zz = m.n('ShaderNodeSeparateXYZ'); m.l(m.tc.outputs['Object'], zz.inputs[0]); m.l(m.ramp(zz.outputs[2], (0.0, g3(0.0)), (0.22, g3(0.86)), (0.5, g3(0.95))), m.b.inputs['Alpha']); GH = m.bump((a, 0.4, 0.01)).m
    prof = lambda u: 4 + 13.5 * math.sin(min(1, u * 2.4) * math.pi / 2) if u < 0.42 else 17.5 + 13 * ((u - 0.42) / 0.58) ** 1.4; rag = lambda a: 5 * math.sin(a * 5) + 4 * math.sin(a * 9 + 1) + 3 * math.sin(a * 17); fn = lambda u, a: (prof(u) * math.cos(a) * (1 + 0.13 * u ** 2 * fold(a)) - 8 * u ** 3, prof(u) * math.sin(a) * (1 + 0.13 * u ** 2 * fold(a)) + 5 * math.sin(u * 4) * u, 82 - 74 * u - rag(a) * u ** 6); sheet('gh', fn, 60, 180, GH, 0.5)
    sc('hood', lambda p: ss(ellip(p, (5, 0, 66), (14.5, 14.8, 16)), ellip(p, (15, 0, 65), (9, 9.6, 11.4)), 2.5), (-12, -17, 48), (22, 17, 84), 0.5, GH); bal((8.6, 0, 65), 9.6, flat('dk', (0.004, 0.012, 0.02), 1.0), (0.75, 0.98, 1.12)); CY = emit((0.25, 0.85, 1.0), 9); [bal((15.6, s * 4, 66.6), 2.0, CY, (0.5, 1, 1.35)) for s in (-1, 1)]
    HB = cloth('hat', (0.03, 0.018, 0.035), (0.07, 0.04, 0.075)); HM = T(Vector((3, 0, 79)) * C) @ RX(-7, 'Y') @ RX(6, 'X'); lathe('brim', [(9 * C, 0.6 * C), (15 * C, 0.0), (20.5 * C, 1.4 * C), (21 * C, 2 * C), (20.4 * C, 2.1 * C), (15 * C, 1 * C), (9 * C, 1.6 * C)], HB, 80, HM, sub=1); lathe('top', [(12.4 * C, 0.4 * C), (12.2 * C, 6 * C), (13.2 * C, 16 * C), (13 * C, 17 * C), (12 * C, 17.4 * C), (0, 17 * C)], HB, 80, HM, sub=1); lathe('band', [(12.7 * C, 1.2 * C), (12.6 * C, 5 * C), (12.3 * C, 5.1 * C)], REDC, 80, HM); sc('bow', lambda p: su(np.minimum(ellip(p, (18.4, 4.4, 49.6), (1.9, 4.4, 3.4)), ellip(p, (18.4, -4.4, 49.6), (1.9, 4.4, 3.4))), ball(p, (18.9, 0, 49.6), 1.9), 0.8), (14, -11, 44), (23, 11, 56), 0.28, REDC)
    for s in (-1, 1): tb([(6, s * 15, 47), (13, s * 24, 43), (19, s * 25, 49)], [5, 4.4, 3.6], GH); sc('glv', lambda p, s=s: su(ellip(p, (21, s * 25.5, 52), (3, 3.6, 4)), np.minimum.reduce([caps(p, (21, s * 25.5 + k * 1.9, 54), (22.5 + abs(k) * -0.5, s * 25.5 + k * 3.0, 60 - abs(k) * 0.8), 1.25, 0.9) for k in (-1.4, -0.45, 0.45, 1.4)] + [caps(p, (21, s * 23, 51), (23, s * 19.4, 54.5), 1.3, 1.0)]), 1.1), (14, s * 25.5 - 9, 45), (27, s * 25.5 + 9, 63), 0.32, GH)
    orb((9, 0, 30), 0.1, (0.2, 0.75, 1.0), 0, 26); CAM.update(az=-22, el=5)
elif who in ('mimic', 'chest', 'chestOpen'):
    L_, W_, H_ = 44, 28, 20; op = {'mimic': -38, 'chest': 0, 'chestOpen': -72}[who]; HG = T(Vector((-W_ / 2, 0, H_)) * C) @ RX(op, 'Y')
    for k in range(4): z = 2.6 + k * 5.0; [box('pl', (1.8 * C, L_ * C, 4.8 * C), WOOD, T(Vector((s * (W_ / 2 - 0.9), 0, z)) * C), 0.004) for s in (-1, 1)]; [box('pl', (W_ * C, 1.8 * C, 4.8 * C), WOOD, T(Vector((0, s * (L_ / 2 - 0.9), z)) * C), 0.004) for s in (-1, 1)]
    box('bt', (W_ * C, L_ * C, 1.5 * C), WOOD, T(Vector((0, 0, 0.9)) * C)); lid = lambda a, r_=0: ((W_ / 2) + (W_ / 2 + r_) * math.cos(a), (11 + r_) * math.sin(a))
    for k in range(7):
        a0, a1 = math.pi * k / 7 + 0.012, math.pi * (k + 1) / 7 - 0.012; v = [Vector((x, y, z)) * C for y in (-L_ / 2, L_ / 2) for r_ in (0, -1.8) for a in (a0, (a0 + a1) / 2, a1) for x, z in [lid(a, r_)]]; mesh('lp', v, [(0, 1, 7, 6), (1, 2, 8, 7), (3, 9, 10, 4), (4, 10, 11, 5), (0, 6, 9, 3), (2, 5, 11, 8), (0, 3, 4, 1), (1, 4, 5, 2), (6, 7, 10, 9), (7, 8, 11, 10)], WOOD, bevel=0.003, M=HG)
    for s in (-1, 1): v = [Vector((W_ / 2 + (W_ / 2 - 1.2) * math.cos(a), s * (L_ / 2 - 1), 10 * math.sin(a))) * C for a in np.linspace(0, math.pi, 16)]; o = mesh('end', v, [tuple(range(16))], WOOD, M=HG, smooth=False); o.modifiers.new('t', 'SOLIDIFY').thickness = 1.6 * C
    for y in (-L_ / 2 + 2.6, -8, 8, L_ / 2 - 2.6):
        v = []; [v.extend([Vector((lid(a, 0.7)[0], y - 1.9, lid(a, 0.7)[1])) * C, Vector((lid(a, 0.7)[0], y + 1.9, lid(a, 0.7)[1])) * C]) for a in np.linspace(0, math.pi, 28)]; o = mesh('st', v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(27)], GOLD, M=HG); o.modifiers.new('t', 'SOLIDIFY').thickness = 0.7 * C; box('sf', (0.8 * C, 3.8 * C, H_ * C), GOLD, T(Vector((W_ / 2 + 0.3, y, H_ / 2 + 0.3)) * C), 0.002)
        for z in (3, 10, 17): bal((W_ / 2 + 0.9, y, z), 0.8, GOLD)
        for a in (0.35, 0.9, 1.5): o = bal((0, 0, 0), 0.8, GOLD); o.matrix_world = HG @ T(Vector((lid(a, 1.0)[0], y, lid(a, 1.0)[1])) * C)
    for z in (1.6, H_ - 1.4): box('hb', (0.9 * C, L_ * C, 2.6 * C), GOLD, T(Vector((W_ / 2 + 0.35, 0, z)) * C), 0.002); [box('hb', (W_ * C, 0.9 * C, 2.6 * C), GOLD, T(Vector((0, s * (L_ / 2 + 0.3), z)) * C), 0.002) for s in (-1, 1)]
    box('lr', (1.0 * C, L_ * C, 2.4 * C), GOLD, HG @ T(Vector((W_ + 0.3, 0, 1.2)) * C), 0.002); box('lockp', (1.6 * C, 9 * C, 9 * C), GOLD, (T(Vector((W_ / 2 + 0.9, 0, H_ - 5)) * C)), 0.006); bal((W_ / 2 + 1.9, 0, H_ - 4.2), 1.3, VOID, (0.4, 1, 1)); box('kh', (0.8 * C, 0.9 * C, 3 * C), VOID, T(Vector((W_ / 2 + 1.8, 0, H_ - 6)) * C), 0)
    if who == 'mimic':
        GUM = flat('gum', (0.22, 0.015, 0.03), 0.22, Subsurface_Weight=0.4, Subsurface_Scale=0.02, Coat_Weight=0.6); box('in', ((W_ - 4) * C, (L_ - 4) * C, 2 * C), GUM, T(Vector((0, 0, H_ - 3)) * C), 0.008); o = mesh('in2', [Vector((x, y, 0.6)) * C for x in (3, W_ - 2.4) for y in (-L_ / 2 + 2, L_ / 2 - 2)], [(0, 1, 3, 2)], GUM, M=HG, smooth=False)
        for i in range(11): y = -L_ / 2 + 3.4 + i * 3.73; l_ = 7.5 + 2.5 * (i % 2) + U(-0.8, 0.8); tooth((W_ / 2 - 1.4, y, H_ - 1), (W_ / 2 + 0.6, y + U(-0.6, 0.6), H_ + l_ * 0.8), 1.75, FANG); A, B = HG @ (Vector((W_ - 1.4, y + 1.6, 1)) * C) / C, HG @ (Vector((W_ + 0.4, y + 1.6 + U(-0.6, 0.6), -l_)) * C) / C; tooth(A, B, 1.75, FANG)
        for s in (-1, 1): [tooth((W_ / 2 - 6 - k * 5, s * (L_ / 2 - 1.8), H_ - 1), (W_ / 2 - 6 - k * 5, s * (L_ / 2 - 1.2), H_ + 5), 1.4, FANG) for k in range(3)]
        TN = Mat('tongue'); a = TN.noise(60, 6, 0.6); TN.col(TN.ramp(a, (0.3, (0.35, 0.03, 0.06)), (0.7, (0.6, 0.1, 0.13)))).set(Roughness=0.2, Subsurface_Weight=0.4, Subsurface_Scale=0.015, Coat_Weight=0.8); sheet('tng', lambda u, t: (-6 + 34 * u - 6 * max(0, u - 0.62) * 0, (t - 0.5) * (15 - 6 * u ** 3) * (1 if u < 0.93 else math.sqrt(max(0.02, 1 - ((u - 0.93) / 0.075) ** 2))) + 4 * u * u, H_ + 0.4 + 5 * math.sin(u * 2.6) - 30 * max(0, u - 0.52) ** 1.35 - 1.7 * (1 - abs(t - 0.5) * 2) ** 2), 40, 12, TN.bump((a, 0.5, 0.004)).m, 2.6, close=False)
        for s in (-1, 1): e = HG @ (Vector((W_ - 4.4, s * 9, 11.4)) * C) / C; bal(e, 5.2, WOOD, (0.9, 1.05, 1.0)); eye(e + Vector((2.0, 0, 0.6)), 4.3, (0.98, s * 0.03, -0.1), (1.0, 0.62, 0.05), (0.8, 0.22, 0.0), 0.5, 1.0, True); tb([e + Vector((4.6, s * -5.2, 2.0)), e + Vector((5.8, 0, 4.2)), e + Vector((4.4, s * 5, 5.8))], [1.2, 1.9, 1.1], WOOD)
        orb((2, 0, 27), 0.1, (1, 0.3, 0.1), 0, 7)
    if who == 'chestOpen':
        CO = [lathe('coin', [(0, 0), (2.2 * C, 0), (2.3 * C, 0.1 * C), (2.3 * C, 0.4 * C), (1.8 * C, 0.42 * C), (1.75 * C, 0.33 * C), (0, 0.33 * C)], GOLD, 28)]
        for i in range(260): r_ = U(0, 1) ** 0.5; a = U(0, 6.28); x, y = 11 * r_ * math.cos(a), 19 * r_ * math.sin(a); o = bpy.data.objects.new('coin', CO[0].data); bpy.context.scene.collection.objects.link(o); o.matrix_world = T(Vector((x, y, 16 + 8.5 * (1 - r_ ** 1.6) + U(-1, 0.6))) * C) @ RX(U(-38, 38), 'X') @ RX(U(-38, 38), 'Y')
        CO[0].location = (0, 0, -1); [bal((U(-7, 9), U(-14, 14), 23 + U(0, 2)), U(1.3, 2.1), flat('gem', c, 0.03, Transmission_Weight=0.85, IOR=1.7, Coat_Weight=1.0), (1, 1, 0.85)) for c in ((0.8, 0.02, 0.04), (0.03, 0.25, 0.8), (0.02, 0.6, 0.2), (0.8, 0.02, 0.04), (0.5, 0.1, 0.8))]; orb((2, 0, 34), 0.1, (1, 0.65, 0.25), 0, 14)
    CAM.update(az=-30, el=14)
elif who == 'grave':
    m = Mat('gst'); a, b_ = m.noise(9, 10, 0.68), m.noise(50, 8, 0.7); z = m.n('ShaderNodeSeparateXYZ'); m.l(m.tc.outputs['Object'], z.inputs[0]); c = m.mix(m.ramp(a, (0.3, g3(0)), (0.7, g3(1))), (0.09, 0.09, 0.11), (0.24, 0.24, 0.28)); c = m.mix(m.edge(0.01), c, (0.4, 0.4, 0.45)); m.col(m.mix(m.ramp(a, (0.5, g3(0)), (0.62, g3(0.8))), c, (0.05, 0.09, 0.025))).set(Roughness=0.85); GS = m.bump((a, 0.6, 0.02), (b_, 0.4, 0.005)).m
    f = lambda p: np.maximum(np.maximum(np.abs(p[..., 0]) - 5.5, np.where(p[..., 2] < 42, np.abs(p[..., 1]) - 17, np.hypot(p[..., 1], p[..., 2] - 42) - 17)), -p[..., 2]) * 1.0; g_ = lambda p: ss(np.maximum(f(p) + 0.22 * np.sin(p[..., 1] * 1.3 + 2 * np.sin(p[..., 2] * 0.4)) * np.sin(p[..., 2] * 0.9 + p[..., 0]), -(p[..., 2] + p[..., 1] * 0.55 - 6) * 0 - 99), np.minimum(np.maximum(np.maximum(np.abs(p[..., 1]) - 1.7, np.abs(p[..., 2] - 36) - 11), 4 - p[..., 0]), np.maximum(np.maximum(np.abs(p[..., 1]) - 7, np.abs(p[..., 2] - 39.5) - 1.7), 4 - p[..., 0])), 0.5); sc('gr', g_, (-8, -20, -1), (8, 20, 62), 0.45, GS, 2); sc('mound', lambda p: np.maximum(ellip(p, (0, 0, -2), (20, 27, 7)) + 0.6 * np.sin(p[..., 0]) * np.sin(p[..., 1] * 0.9), -p[..., 2]), (-23, -30, -1), (23, 30, 8), 0.6, flat('soil', (0.035, 0.028, 0.02), 0.95)); n = 5000; a = U(0, 6.28, n); r_ = U(0.35, 1.05, n); P0 = np.stack([19 * r_ * np.cos(a), 26 * r_ * np.sin(a), 4.5 * np.clip(1 - r_ ** 2, 0, 1)], -1); t = np.linspace(0, 1, 5)[None, :, None]; d = np.stack([rng.normal(0, 2, n), rng.normal(0, 2, n), U(3, 8, n)], -1); strands('grass', (P0[:, None] + d[:, None] * t) * C, 0.13 * C, 0.02 * C, flat('gg', (0.045, 0.085, 0.02), 0.6)); tb([(6.2, -12 + 20 * t, 4 + 26 * t + 3 * math.sin(t * 14)) for t in np.linspace(0, 1, 40)], 0.35, THR, 6); CAM.update(az=-24, el=8)
exec(open(os.path.join(HERE, 'cast_folk.py')).read()) if os.path.exists(os.path.join(HERE, 'cast_folk.py')) else None
if who in ('fibfox', 'whopbeast'): exec(open(os.path.join(HERE, 'cast_beast.py')).read())
if who[:4] == 'soot': exec(open(os.path.join(HERE, 'cast_cub.py')).read())
if who[:4] == 'lamp': exec(open(os.path.join(HERE, 'cast_lamp.py')).read())
if who == 'bail': exec(open(os.path.join(HERE, 'cast_bail.py')).read())
if who == 'wick': exec(open(os.path.join(HERE, 'cast_wick.py')).read())
if who == 'hush': exec(open(os.path.join(HERE, 'cast_owl.py')).read())
if who[:4] == 'wolf': exec(open(os.path.join(HERE, 'cast_wolf.py')).read())
if who == 'mutt': exec(open(os.path.join(HERE, 'cast_mutt.py')).read())
if who[:4] == 'smud': exec(open(os.path.join(HERE, 'cast_smudge.py')).read())
if who == 'twig': exec(open(os.path.join(HERE, 'cast_twig.py')).read())
if who[:4] == 'deer': exec(open(os.path.join(HERE, 'cast_deer.py')).read())

# ---------- frame it and render, feet at the bottom ----------
s = bpy.context.scene; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); P = []
for o in s.objects:
    if o.type == 'MESH' and o.location.z > -0.5: P += [o.matrix_world @ Vector(c) for c in o.bound_box]
    elif o.type == 'CURVES': a = np.empty(len(o.data.points) * 3, np.float32); o.data.position_data.foreach_get('vector', a); a = a.reshape(-1, 3); P += [o.matrix_world @ Vector(a.min(0)), o.matrix_world @ Vector(a.max(0))]
P = np.array([list(p) for p in P]); lo, hi = P.min(0), P.max(0); ctr = Vector((lo + hi) / 2); size = float(np.linalg.norm(hi - lo)); HEAD = os.environ.get('HEAD'); (ctr, size) = (Vector((float(os.environ.get('HX', 0.03)), 0, float(HEAD))), float(os.environ.get('HSIZE', 0.42))) if HEAD else (ctr, size); az, el = math.radians(CAM['az']), math.radians(CAM['el']); d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))); dist = size * CAM['lens'] / 36 * (1.0 if HEAD else 1.12)
studio(ctr + d * dist, ctr, CAM['lens'], (res, res), spp, rimw=LIGHT.get('rim', 330) * size ** 2 / 2.2, keyw=LIGHT.get('key', 230) * size ** 2 / 2.2, **LIGHT.get('kw', {}))
for l in [o for o in s.objects if o.type == 'LIGHT' and o.data.type == 'AREA']: l.location = ctr + (l.location - ctr) * (size / 1.5); l.data.size *= size / 1.5
if os.environ.get('LINES'):
    import json; M = {}
    for i_, m_ in enumerate(bpy.data.materials): m_.pass_index = i_ + 1; M[i_ + 1] = [m_.name, sum(1 for o_ in s.objects if o_.type in ('MESH', 'CURVE') and m_.name in [x.name for x in o_.data.materials if x])]
    ON = {}
    for i_, o_ in enumerate(s.objects): o_.pass_index = i_ + 1; ON[i_ + 1] = o_.name
    vl = s.view_layers[0]; vl.use_pass_normal = vl.use_pass_z = vl.use_pass_object_index = vl.use_pass_material_index = vl.use_pass_position = True; c_ = s.cycles; c_.samples = spp; c_.use_denoising = False; c_.max_bounces = 0; c_.use_adaptive_sampling = False; f_ = s.render.image_settings
    if hasattr(f_, 'media_type'): f_.media_type = 'MULTI_LAYER_IMAGE'
    if os.environ.get('ONLY'): # one part by itself, so that what it hides can be drawn too: ONLY=tl or ONLY=-tl
        w_ = os.environ['ONLY'].lstrip('-').split(','); no = os.environ['ONLY'][0] == '-'; [bpy.data.objects.remove(o_) for o_ in list(s.objects) if o_.type == 'MESH' and (o_.name.split('.')[0] in w_) == no]
    f_.file_format = 'OPEN_EXR_MULTILAYER'; f_.color_depth = '32'; render(out); json.dump({'mats': M, 'objs': ON, 'd': list(d), 'C': C}, open(out + '.json', 'w')); print(who, 'shapes done', round(time.time() - T0), 's', flush=True); sys.exit()
render(out); im = bpy.data.images.load(out); a = np.array(im.pixels[:], np.float32).reshape(res, res, 4); ys, xs = np.where(a[..., 3] > 0.03); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; a = a[y0:y1, x0:x1]; n = bpy.data.images.new('o', x1 - x0, y1 - y0, alpha=True); n.pixels = a.ravel(); n.filepath_raw = out; n.file_format = 'PNG'; n.save(); print(who, 'done', round(time.time() - T0), 's', (x1 - x0, y1 - y0), 'real height', round(float(hi[2] - lo[2]) * 100), 'cm', flush=True)
