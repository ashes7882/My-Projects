# The places of the story. Usage: rooms3d.py hall|cellar|library|yard|road|paper|page|title out.png width samples
import sys, time, os, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from kit3d import *
T0 = time.time(); place, out, res, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); clear(); T = Matrix.Translation; RX = lambda a, ax: Matrix.Rotation(math.radians(a), 4, ax); Sc = lambda *s: Matrix.Diagonal((*s, 1)); U = rng.uniform; LIT = []
INK = place in ('paper', 'page')
def emit(name, c, power):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = power; t.links.new(e.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0]); return m
def stone(name, c, wet=0.0, moss=0.0, var=0.5):
    m = Mat(name); oi = m.n('ShaderNodeObjectInfo'); gm = m.n('ShaderNodeNewGeometry'); wn = m.n('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 0.9; wn.inputs['Detail'].default_value = 6; m.l(gm.outputs['Position'], wn.inputs['Vector']); a, b = m.noise(6, 10, 0.68), m.noise(34, 8, 0.7); tint = m.ramp(oi.outputs['Random'], (0, [x * (1 - var) for x in c]), (0.5, c), (1, [min(1, x * (1 + var * 0.7)) for x in c])); col = m.mix(m.ramp(a, (0.3, (0, 0, 0)), (0.72, (1, 1, 1))), [x * 0.35 for x in c], tint); col = m.mix(m.edge(0.012), col, [min(1, x * 1.9) for x in c]); col = m.mix(m.cavity(0.1), [x * 0.1 for x in c], col)
    if moss: col = m.mix(m.ramp(m.mix(0.4, wn.outputs[0], a), (0.52, (0, 0, 0)), (0.64, g3(moss))), col, (0.035, 0.06, 0.018))
    m.col(col); ro = m.ramp(wn.outputs[0], (0.4, g3(0.82 - wet * 0.72)), (0.62, g3(0.82))); m.rough(ro); return m.bump((a, 0.5, 0.03), (b, 0.45, 0.008)).m
STONE = dict(hall=(0.17, 0.15, 0.17), cellar=(0.16, 0.13, 0.11), library=(0.15, 0.12, 0.12), yard=(0.15, 0.15, 0.18), road=(0.14, 0.14, 0.16), title=(0.13, 0.13, 0.17), paper=(0.5, 0.48, 0.44), page=(0.35, 0.34, 0.32), market=(0.12, 0.13, 0.16), alley=(0.11, 0.12, 0.15), hock=(0.1, 0.11, 0.15), loft=(0.12, 0.11, 0.13), gallery=(0.2, 0.18, 0.2), vault=(0.12, 0.14, 0.17))[place]
ST, FL = stone('stone', STONE, moss=0.7 if place in ('yard', 'road', 'cellar', 'title') else 0), stone('floor', [x * 0.8 for x in STONE], wet=0.85, moss=0.35 if place in ('yard', 'road', 'cellar') else 0); GD, IR, WD, WD2 = gold(), steel('iron', (0.13, 0.125, 0.13), r=0.45), wood((0.1, 0.048, 0.02)), wood((0.06, 0.03, 0.016)); RED, BLUE = cloth('red', (0.16, 0.008, 0.01), (0.3, 0.018, 0.02)), cloth('blue', (0.015, 0.03, 0.09), (0.03, 0.06, 0.16)); FIRE = emit('fire', (1, 0.42, 0.09), 28); THREAD = emit('thread', (1, 0.03, 0.015), 5)
BR = {}
def brick(mat, seed): # a few chipped blocks, reused everywhere
    k = (mat.name, seed)
    if k not in BR:
        o = box('br', (1, 1, 1), mat, bevel=0.05); m = o.modifiers.new('s', 'SUBSURF'); m.subdivision_type = 'SIMPLE'; m.levels = m.render_levels = 3; tx = bpy.data.textures.new('c%d' % seed, 'CLOUDS'); tx.noise_scale = 0.35 + seed * 0.07; d = o.modifiers.new('d', 'DISPLACE'); d.texture = tx; d.strength = 0.09; d.mid_level = 0.5; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); BR[k] = me
    return BR[k]
def put(me, M): o = bpy.data.objects.new('i', me); o.matrix_world = M; bpy.context.scene.collection.objects.link(o); return o
def block(size, M, mat=None): return put(brick(mat or ST, int(rng.integers(5))), M @ Sc(*size))
def wall(x0, x1, z0, z1, M, bw=0.62, bh=0.3, hole=None, mat=None, depth=0.3): # in the XZ plane of M
    z, r = z0, 0
    while z < z1 - 0.01:
        x = x0 - (bw / 2 if r % 2 else 0)
        while x < x1:
            w = bw * U(0.8, 1.2); a, b = max(x, x0), min(x + w, x1)
            if b - a > 0.08 and not (hole and hole((a + b) / 2, z + bh / 2)): block((b - a - 0.014, depth + U(-0.03, 0.05), bh - 0.014), M @ T(((a + b) / 2, 0, z + bh / 2)) @ RX(U(-0.6, 0.6), 'Y'), mat)
            x += w
        z += bh; r += 1
def arch(cx, z, r, M, n=13, w=0.3, d=0.45, point=1.0, mat=None): # voussoirs round a pointed opening
    for i in range(n): a = math.pi * (i + 0.5) / n; x, zz = math.cos(a) * r, math.sin(a) * r * point; block((math.pi * r / n * (1 + (point - 1) * 0.6), d, w), M @ T((cx + x * (1 + w / r / 2), 0, z + zz * (1 + w / r / 2))) @ Matrix.Rotation(-(a - math.pi / 2), 4, 'Y'), mat)
def opening(r, h, point=1.0): return lambda x, z: abs(x) < r + 0.05 and (z < h or (x / r) ** 2 + ((z - h) / (r * point)) ** 2 < 1.12)
def floor(x0, x1, y0, y1, bx=0.8, by=0.6, mat=None, jag=0.012):
    y, r = y0, 0
    while y < y1:
        x = x0 - (bx / 2 if r % 2 else 0)
        while x < x1: w = bx * U(0.75, 1.25); block((w - 0.016, by - 0.016, 0.16), T((x + w / 2, y + by / 2, -0.085 + U(-jag, jag))) @ RX(U(-0.7, 0.7), 'X') @ RX(U(-0.7, 0.7), 'Y'), mat or FL); x += w
        y += by; r += 1
def point(p, w, c=(1, 0.48, 0.16), size=0.07): l = bpy.data.lights.new('p', 'POINT'); l.energy = w; l.color = c; l.shadow_soft_size = size; o = link(bpy.data.objects.new('p', l)); o.location = p; return o
def area(p, look, w, size, c, sy=None):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = w; l.size = size; l.color = c
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = link(bpy.data.objects.new('a', l)); o.location = p; o.rotation_euler = (Vector(look) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
def flame(p, s=1.0, w=60, light=True):
    lathe('flame', [(0.001, 0), (0.035, 0.03), (0.05, 0.08), (0.042, 0.16), (0.02, 0.27), (0.001, 0.36)], FIRE, 24, T(p) @ Sc(s, s, s), sub=1); LIT.append((Vector(p) + Vector((0, 0, 0.14 * s)), s))
    if light: point(Vector(p) + Vector((0, 0, 0.2 * s)), w)
def torch(p, n, s=1.0, w=70): # iron bracket on a wall, n = direction it leans out
    p, n = Vector(p), Vector(n); tip = p + n * 0.28 * s + Vector((0, 0, 0.35 * s)); tube('st', [p + n * 0.05 + Vector((0, 0, -0.1 * s)), tip], [0.022 * s, 0.038 * s], WD, 12); tube('ho', [tip + Vector((0.055 * s * math.cos(a), 0.055 * s * math.sin(a), -0.02)) for a in np.linspace(0, 6.283, 25)[:-1]], 0.012 * s, IR, 8, close=True); block((0.12 * s, 0.05, 0.3 * s), frame(p + n * 0.02, Vector((0, 0, 1)), n.cross(Vector((0, 0, 1)))), IR); tube('br', [p + n * 0.03 + Vector((0, 0, 0.06 * s)), p + n * 0.2 * s + Vector((0, 0, 0.12 * s))], 0.012 * s, IR, 8); flame(tip + Vector((0, 0, 0.0)), 1.15 * s, w)
def candle(p, h=0.16, w=5): lathe('wax', [(0, h), (0.022, h), (0.026, h - 0.01), (0.028, 0), (0, 0)], WAX, 20, T(p)); flame(Vector(p) + Vector((0, 0, h)), 0.22, w)
WAX = Mat('wax').set(Base_Color=(0.75, 0.62, 0.42, 1), Roughness=0.5, Subsurface_Weight=0.5, Subsurface_Scale=0.02).m
def pillar(x, y, h, r=0.3, mat=None):
    mat = mat or ST; block((r * 3, r * 3, 0.22), T((x, y, 0.11)), mat); lathe('pb', [(r * 1.4, 0.22), (r * 1.42, 0.3), (r * 1.15, 0.38), (r * 1.2, 0.44), (r, 0.5)], mat, 48, T((x, y, 0))); 
    for k in range(int((h - 1.0) / 0.55)): lathe('dr', [(0, 0), (r * 0.985, 0.0), (r, 0.012), (r * (1 + U(-0.012, 0.012)), 0.27), (r, 0.533), (r * 0.985, 0.545), (0, 0.545)], mat, 40, T((x, y, 0.5 + k * 0.55)))
    z = 0.5 + int((h - 1.0) / 0.55) * 0.55; lathe('cp', [(r, z), (r * 1.12, z + 0.06), (r * 1.05, z + 0.12), (r * 1.5, z + 0.34), (r * 1.55, z + 0.4)], mat, 48, T((x, y, 0))); block((r * 3.3, r * 3.3, 0.2), T((x, y, z + 0.5)), mat)
def banner(p, n, w=0.75, h=2.2, mat=None, sign='needle'):
    p, n = Vector(p), Vector(n); R = frame(p, Vector((0, 0, 1)), n.cross(Vector((0, 0, 1)))); v, f = [], []; nu, nv = 12, 26
    for j in range(nv + 1):
        for i in range(nu + 1): u, t = i / nu - 0.5, j / nv; dip = 0.22 * (1 - abs(u) * 2) if j == nv else 0; v.append((u * w, 0.035 * math.sin(u * 9 + t * 2) * t - 0.05, -t * h - dip * t ** 6))
    for j in range(nv):
        for i in range(nu): a = j * (nu + 1) + i; f.append((a, a + 1, a + nu + 2, a + nu + 1))
    o = mesh('ban', v, f, mat or RED, sub=1); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = 0.012; o.matrix_world = R; e = [(-w / 2, k) for k in range(0)]
    tube('rod', [(-w * 0.6, -0.05, 0.02), (w * 0.6, -0.05, 0.02)], 0.022, GD, 12, R); s = -1 if (R.to_3x3() @ Vector((0, 1, 0))).dot(n) < 0 else 1; y = -0.05 + s * 0.045
    for x in (-w * 0.44, w * 0.44): tube('hem', [(x, y + 0.035 * math.sin(x / w * 9 + t * 2) * t, -t * h) for t in np.linspace(0.01, 0.98, 20)], 0.01, GD, 6, R)
    tube('needle', [(0, y, -h * 0.25), (0, y, -h * 0.72)], [0.03, 0.004], GD, 10, R); tube('eye', [(0.045 * math.cos(a), y, -h * 0.22 + 0.075 * math.sin(a)) for a in np.linspace(0, 6.28, 25)[:-1]], 0.012, GD, 8, R, close=True); tube('thr', [(0.16 * math.sin(t * 9) * (1 - t * 0.4), y + 0.012 * math.cos(t * 9), -h * (0.25 + 0.42 * t)) for t in np.linspace(0, 1, 60)], 0.009, GD, 6, R)
def fbm(x, y, o=5, s=0): 
    r = 0
    for i in range(o): f = 2 ** i; r += (np.sin(x * f * 1.3 + i * 5.1 + s + 1.7 * np.sin(y * f * 0.9 + i)) * np.cos(y * f * 1.1 + i * 3.3 + 1.3 * np.sin(x * f * 0.7))) / f ** 1.05
    return r
def terrain(x0, x1, y0, y1, fn, mat, n=220):
    X, Y = np.meshgrid(np.linspace(x0, x1, n), np.linspace(y0, y1, n)); Z = fn(X, Y); v = np.stack([X, Y, Z], -1).reshape(-1, 3); return mesh('ter', v, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)], mat)
def grass(fn, box_, count, keep=lambda x, y: True, h=0.2, c=((0.03, 0.05, 0.015), (0.07, 0.085, 0.025))):
    m = Mat('grass'); hi = m.n('ShaderNodeHairInfo'); m.col(m.ramp(hi.outputs['Random'], (0, c[0]), (1, c[1]))).set(Roughness=0.6); P = []
    while len(P) < count:
        x, y = U(box_[0], box_[1]), U(box_[2], box_[3])
        if keep(x, y) and fbm(np.array(x * 0.9), np.array(y * 0.9), 3, 4) > -0.25 + U(-0.4, 0.4): P.append((x, y, float(fn(np.array(x), np.array(y)))))
    P = np.array(P); t = np.linspace(0, 1, 6); L = h * rng.uniform(0.4, 1.3, len(P)); a = rng.uniform(0, 6.28, len(P)); b = rng.uniform(0.2, 0.8, len(P)); path = P[:, None] + np.stack([np.cos(a)[:, None] * t ** 2 * (L * b)[:, None], np.sin(a)[:, None] * t ** 2 * (L * b)[:, None], t * L[:, None] - 0.02], -1); strands('grass', path, 0.005, 0.0008, m.m)
def tower(x, y, z, r, h, bh=0.34, roof=1.6, lit=3, crown=True, rm=None):
    n = max(8, int(2 * math.pi * r / (bh * 1.9))); 
    for j in range(int(h / bh)):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (j % 2)) / n
            if math.sin(a) > 0.35: continue # the far side is never seen
            block((2 * math.pi * r / n - 0.02, bh * 0.9, bh - 0.02), T((x + r * math.cos(a), y + r * math.sin(a), z + (j + 0.5) * bh)) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z'))
    lathe('core', [(r * 0.98, z), (r * 0.98, z + h)], ST, 40, T((x, y, 0))); top = z + h
    if crown:
        lathe('crown', [(r, top - 0.2), (r * 1.18, top), (r * 1.18, top + 0.15), (0, top + 0.15)], ST, 48, T((x, y, 0)))
        for i in range(n): a = 2 * math.pi * i / n; block((bh * 0.95, bh * 0.6, bh * 1.2), T((x + r * 1.13 * math.cos(a), y + r * 1.13 * math.sin(a), top + 0.15 + bh * 0.55)) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z'))
    if roof: lathe('roof', [(r * 1.12, top + 0.15), (r * 0.78, top + 0.15 + roof * 0.33), (r * 0.36, top + 0.15 + roof * 0.72), (0.02, top + 0.15 + roof)], rm or ROOF, 48, T((x, y, 0))); tube('fin', [(x, y, top + roof), (x, y, top + roof + 0.7)], [0.03, 0.006], GD, 8)
    for i in range(lit): a, zz = -math.pi / 2 + U(-0.7, 0.7), z + h * (0.35 + 0.5 * (i + U(0, 0.6)) / max(1, lit)); w = min(0.2, r * 0.2); lathe('win', [(0, 0), (w, 0), (w, 0.01)], WIN, 4) if 0 else None; M = T((x + (r + bh * 0.46) * math.cos(a), y + (r + bh * 0.46) * math.sin(a), zz)) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z'); box('win', (w, 0.02, w * 2.2), WIN, M); lathe('wtop', [(0, -0.01), (w / 2, -0.01), (w / 2, 0.01), (0, 0.01)], WIN, 20, M @ T((0, 0, w * 1.1)) @ RX(90, 'X'))
WIN = emit('win', (1, 0.5, 0.14), 7); ROOF = stone('roof', (0.035, 0.03, 0.06), var=0.2)
SKYP = [(0.16, 0.035, 0.05), (0.045, 0.022, 0.075), (0.012, 0.016, 0.06), (0.006, 0.01, 0.035)]
def sky(y=60, w=150, h=90, z=20, tear=True, tx=0, tz=0, ts=1.0):
    m = bpy.data.materials.new('sky'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new; tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sp.inputs[0]); base = N('ShaderNodeValToRGB'); L(sp.outputs[2], base.inputs[0]); e = base.color_ramp.elements; e[0].position, e[0].color = 0.25, (*SKYP[0], 1); e[1].position, e[1].color = 0.8, (*SKYP[3], 1); q = e.new(0.42); q.color = (*SKYP[1], 1); q = e.new(0.58); q.color = (*SKYP[2], 1)
    mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.05, 1, 0.13); L(tc.outputs['Object'], mp.inputs['Vector']); no = N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1.0; no.inputs['Detail'].default_value = 10; no.inputs['Roughness'].default_value = 0.6; no.inputs['Distortion'].default_value = 0.6; L(mp.outputs[0], no.inputs['Vector']); cr = N('ShaderNodeValToRGB'); L(no.outputs[0], cr.inputs[0]); cr.color_ramp.elements[0].position = 0.44; cr.color_ramp.elements[1].position = 0.75; mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'ADD'; L(cr.outputs[0], mx.inputs[0]); L(base.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (0.05, 0.025, 0.07, 1)
    vo = N('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 0.55; L(tc.outputs['Object'], vo.inputs['Vector']); sr = N('ShaderNodeValToRGB'); L(vo.outputs['Distance'], sr.inputs[0]); sr.color_ramp.elements[0].position = 0.0; sr.color_ramp.elements[0].color = (1, 1, 1, 1); sr.color_ramp.elements[1].position = 0.05; sr.color_ramp.elements[1].color = (0, 0, 0, 1); m2 = N('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'ADD'; m2.inputs[0].default_value = 0.8; L(mx.outputs[2], m2.inputs[6]); L(sr.outputs[0], m2.inputs[7]); em = N('ShaderNodeEmission'); em.inputs[1].default_value = 1.0; L(m2.outputs[2], em.inputs[0]); L(em.outputs[0], N('ShaderNodeOutputMaterial').inputs[0])
    mesh('sky', [(-w / 2, y, z - h / 2), (w / 2, y, z - h / 2), (w / 2, y, z + h / 2), (-w / 2, y, z + h / 2)], [(0, 1, 2, 3)], m)
    if tear: # the rip, and the red thread that holds it
        n = 46; sp_ = [(tx + ts * (22 * (t - 0.5) + 1.3 * math.sin(t * 19) + 0.7 * math.sin(t * 47)), tz + ts * (15 * (t - 0.5) + 1.1 * math.sin(t * 13 + 1) + 0.6 * math.sin(t * 41))) for t in np.linspace(0, 1, n)]; wd = [ts * 2.3 * math.sin(math.pi * t) ** 0.8 * (0.75 + 0.4 * math.sin(t * 33)) for t in np.linspace(0, 1, n)]; yy = y - 1; v = []
        for (x, zz), k in zip(sp_, wd): v += [(x - 0.5 * k + U(-0.15, 0.15) * ts, yy, zz + 0.75 * k + U(-0.2, 0.2) * ts), (x + 0.5 * k + U(-0.15, 0.15) * ts, yy, zz - 0.75 * k + U(-0.2, 0.2) * ts)]
        f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)]; mesh('tear', v, f, emit('tear', (1, 0.14, 0.03), 2.6), smooth=False); vv = [(x + (cx - x) * -0.28, yy + 0.3, zz + (cz - zz) * -0.28) for (x, _, zz), (cx, cz) in zip(v, [p for p in sp_ for _ in (0, 1)])]; mesh('tear2', vv, f, emit('tear2', (0.7, 0.02, 0.03), 1.1), smooth=False)
        for i in range(5, n - 4, 5): (x, zz), k = sp_[i], wd[i]; s = 1 if (i // 5) % 2 else -1; tube('stitch', [(x - k * (0.95 + 0.12 * s) * 1.1 * q_ - 0.2 * s, yy - 0.4 - 0.5 * (1 - q_ * q_), zz + k * 1.25 * q_ + 0.4 * s * q_) for q_ in np.linspace(-1.15, 1.15, 14)], 0.17 * ts, THREAD, 8)
def dead_tree(x, y, z, s, seed):
    R = np.random.default_rng(seed)
    def grow(p, d, l, r, k):
        pts = [p]; 
        for i in range(6): d = (d + Vector(R.normal(0, 0.16, 3)) + Vector((0, 0, 0.04))).normalized(); pts.append(pts[-1] + d * l / 6)
        tube('br', pts, [r * (1 - 0.45 * i / 6) for i in range(7)], WD2, 10)
        if k: 
            for _ in range(3 if k > 2 else 2): grow(pts[int(R.integers(3, 7))], (d + Vector(R.normal(0, 0.75, 3)) + Vector((0, 0, 0.1))).normalized(), l * R.uniform(0.55, 0.78), r * 0.5, k - 1)
    grow(Vector((x, y, z)), Vector((R.normal(0, 0.12), 0, 1)).normalized(), 1.9 * s, 0.15 * s, 4)
def fog(d, c=(1, 1, 1), size=(40, 60, 16), at=(0, 15, 6), an=0.35):
    m = bpy.data.materials.new('fog'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); v = t.nodes.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value = d; v.inputs['Color'].default_value = (*c, 1); v.inputs['Anisotropy'].default_value = an; t.links.new(v.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs['Volume']); box('fog', size, m, T(at), 0)
cam, look, lens, H, ambient, expo, dof = (0, -7.6, 3.3), (0, 3, 0.95), 30, 1.2, (0.02, 0.024, 0.045), 0.0, None
if place == 'hall':
    floor(-4.5, 4.5, -7.5, 11); M = T((0, 11, 0)); wall(-4.6, 4.6, 0, 8.4, M, hole=lambda x, z: opening(1.25, 2.4, 1.25)(x, z) or x * x + (z - 6.1) ** 2 < 1.15); arch(0, 2.4, 1.25, M, 15, 0.36, 0.7, 1.25)
    for s in (-1, 1):
        for k in range(8): block((0.34, 0.7, 0.3), M @ T((s * 1.45, 0, 0.15 + k * 0.3)))
        wall(-7.5, 11, 0, 8, T((s * 4.6, 0, 0)) @ RX(90, 'Z'), 0.8, 0.4, hole=lambda x, z: z > 3 and ((x - 1.2) % 4.0 - 2) ** 2 < 0.36 and z < 6.4)
        for y in (-4.6, -0.6, 3.4, 7.4): pillar(s * 2.95, y, 7.6, 0.33); torch((s * 2.95 - s * 0.33, y - 0.05, 2.35), (-s, -0.3, 0), 1.25, 62)
        for y in (-4.6, -0.6, 3.4, 7.4): arch(0, 7.0, 2.0, T((s * 2.95, y + 2.0, 0)) @ RX(90, 'Z'), 13, 0.3, 0.55, 1.0) if y < 7 else None
        for y in (-0.6, 3.4, 7.4): banner((s * 2.95, y - 0.4, 6.2), (0, -1, 0), 0.72, 2.5, RED if y != 3.4 else BLUE)
        for y in (-0.8, 3.2, 7.2): area((s * 6.4, y + 2.0 - 0, 7.2), (s * 0.4, y - 0.6, 0), 1500, 1.0, (0.42, 0.58, 1.0), 3)
    for k, (dx, c) in enumerate(((0, RED),)): v = [(x, y, 0.016 + 0.006 * math.sin(y * 3 + x * 4)) for y in np.linspace(-7.6, 10.6, 90) for x in np.linspace(-1.0, 1.0, 9)]; mesh('carpet', v, [(j * 9 + i, j * 9 + i + 1, j * 9 + i + 10, j * 9 + i + 9) for j in range(89) for i in range(8)], RED)
    for s in (-1, 1): tube('trim', [(s * 0.9, y, 0.03 + 0.006 * math.sin(y * 3 + s * 3.6)) for y in np.linspace(-7.6, 10.6, 80)], 0.016, GD, 6, flat=0.4)
    for i in range(9): x = -1.12 + i * 0.28; tube('bar', [(x, 11.05, 0), (x, 11.05, 4)], 0.035, IR, 10)
    for z in (0.5, 1.2, 1.9, 2.6, 3.3): tube('bar', [(-1.3, 11.02, z), (1.3, 11.02, z)], 0.03, IR, 10)
    area((0, 12.6, 2.2), (0, 0, 0.6), 420, 2.4, (1.0, 0.45, 0.16), 3); lathe('rim', [(1.02, -0.15), (1.2, -0.15), (1.2, 0.15), (1.02, 0.15), (1.02, -0.15)], GD, 64, T((0, 10.85, 6.1)) @ RX(90, 'X'))
    cols = [(0.9, 0.08, 0.05), (0.08, 0.2, 0.9), (0.95, 0.5, 0.08), (0.25, 0.08, 0.7)]
    for i in range(12):
        a0, a1 = i * math.pi / 6 + 0.03, (i + 1) * math.pi / 6 - 0.03; g = emit('gl%d' % i, cols[i % 4], 2.2); mesh('gl', [(0.3 * math.cos(a0), 11, 6.1 + 0.3 * math.sin(a0)), (1.0 * math.cos(a0), 11, 6.1 + 1.0 * math.sin(a0)), (1.03 * math.cos((a0 + a1) / 2), 11, 6.1 + 1.03 * math.sin((a0 + a1) / 2)), (1.0 * math.cos(a1), 11, 6.1 + 1.0 * math.sin(a1)), (0.3 * math.cos(a1), 11, 6.1 + 0.3 * math.sin(a1))], [(0, 1, 2, 3, 4)], g, smooth=False)
    lathe('boss', [(0, 0), (0.24, 0.0), (0.24, 0.06), (0, 0.09)], emit('mid', (1, 0.75, 0.3), 7), 40, T((0, 11, 6.1)) @ RX(90, 'X')); area((0, 10.7, 6.2), (0, 0, 0), 240, 1.8, (0.9, 0.6, 0.6)); fog(0.015); expo = 0.45
elif place == 'cellar':
    floor(-4.2, 4.2, -7.5, 9, 0.62, 0.5, jag=0.025); M = T((0, 9, 0)); wall(-4.2, 4.2, 0, 4.4, M, hole=opening(0.95, 1.6)); arch(0, 1.6, 0.95, M, 11, 0.32, 0.6)
    for s in (-1, 1):
        wall(-7.5, 9, 0, 2.3, T((s * 4.0, 0, 0)) @ RX(90, 'Z'), 0.7, 0.34)
        for k in range(5): block((0.32, 0.6, 0.32), M @ T((s * 1.1, 0, 0.16 + k * 0.32)))
        for y in (-3.4, 0.2, 3.8, 7.2):
            for k in range(6): block((0.62, 0.62, 0.36), T((s * 3.55, y, 0.18 + k * 0.36)) @ RX(U(-2, 2), 'Z'))
    for y in (-3.4, 0.2, 3.8, 7.2): arch(0, 2.2, 3.3, T((0, y, 0)), 21, 0.42, 0.62, 0.72)
    v = []; n = 28
    for y in np.linspace(-7.5, 9, 40):
        for i in range(n + 1): a = math.pi * i / n; v.append((3.9 * math.cos(a), y, 2.3 + 2.75 * math.sin(a)))
    mesh('vault', v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(39) for i in range(n)], ST)
    def barrel(M, s=1.0):
        n = 18; pr = [(0.27, -0.42), (0.325, -0.2), (0.345, 0), (0.325, 0.2), (0.27, 0.42)]
        for i in range(n): a = 2 * math.pi * i / n; v = []; [v.extend([((r + d) * math.cos(a + e * 0.165), (r + d) * math.sin(a + e * 0.165), z)]) for r, z in pr for d, e in ((0, -1), (0, 1), (-0.03, 1), (-0.03, -1))]; f = [(4 * j + k, 4 * j + (k + 1) % 4, 4 * j + 4 + (k + 1) % 4, 4 * j + 4 + k) for j in range(4) for k in range(4)] + [(0, 3, 2, 1), (16, 17, 18, 19)]; mesh('stave', v, f, WD, bevel=0.006, M=M @ Sc(s, s, s))
        for z, r in ((-0.33, 0.302), (-0.14, 0.343), (0.14, 0.343), (0.33, 0.302)): lathe('hoop', [(r, z - 0.025), (r + 0.01, z - 0.025), (r + 0.01, z + 0.025), (r, z + 0.025)], IR, 48, M @ Sc(s, s, s))
        for z in (-0.38, 0.38): lathe('lid', [(0, z - 0.012), (0.255, z - 0.012), (0.255, z + 0.012), (0, z + 0.012)], WD, 32, M @ Sc(s, s, s))
    for x, y, z, r in ((-2.7, 0.9, 0.43, 0), (-2.25, 1.75, 0.43, 0), (-2.95, 2.3, 0.43, 0), (-2.55, 1.4, 1.29, 0), (2.9, 5.4, 0.35, 1), (2.9, 6.15, 0.35, 1), (2.95, 5.78, 0.95, 1), (2.55, -1.6, 0.43, 0), (-3.1, 5.6, 0.43, 0), (-2.5, 6.0, 0.43, 0)): barrel(T((x, y, z)) @ (RX(90, 'X') @ RX(10, 'Y') if r else RX(U(0, 360), 'Z')))
    for x, y, s in ((2.4, 1.6, 0.7), (2.7, 2.45, 0.6), (-2.6, -2.2, 0.65), (2.5, 1.7, 0.5)):
        z = s / 2 if s != 0.5 else 0.95; M2 = T((x, y, z)) @ RX(U(-20, 20), 'Z')
        for ax in range(3):
            for sg in (-1, 1):
                for k in range(4): d = [0.03, 0.03, 0.03]; A, B = (ax + 1) % 3, (ax + 2) % 3; d[A] = s / 4 - 0.006; d[B] = s; c = [0, 0, 0]; c[ax] = sg * s / 2; c[A] = (k - 1.5) * s / 4; box('pl', d, WD, M2 @ T(c), 0.005)
    torch((-3.22, 0.2 - 0.32, 1.7), (0.5, -1, 0), 1.2, 170); torch((3.22, 3.8 - 0.32, 1.7), (-0.5, -1, 0), 1.2, 170); torch((-3.22, 7.2 - 0.32, 1.7), (0.5, -1, 0), 1.2, 120); torch((1.75, 8.8, 1.7), (0, -1, 0), 1.0, 80); area((0, 10.6, 1.4), (0, 0, 0.6), 160, 1.6, (0.35, 0.75, 0.6), 2); area((0, -8, 3.4), (0, 2, 0.4), 230, 3, (0.5, 0.65, 0.9)); fog(0.03, (0.9, 1, 0.92)); cam, look, lens, expo = (0, -7.0, 2.7), (0, 3, 0.9), 29, 1.0
elif place == 'library':
    floor(-4.2, 4.2, -7.5, 10, 0.5, 1.6, mat=WD, jag=0.004); wall(-4.4, 4.4, 0, 8, T((0, 10, 0)), hole=lambda x, z: abs(x) < 1.05 and 1.2 < z < 5.2 or (z >= 5.2 and (x / 1.05) ** 2 + ((z - 5.2) / 1.3) ** 2 < 1.05)); arch(0, 5.2, 1.05, T((0, 10, 0)), 13, 0.3, 0.6, 1.25)
    covers = [leather('b%d' % i, c, [min(1, x * 2.2) for x in c]) for i, c in enumerate(((0.12, 0.012, 0.012), (0.012, 0.04, 0.03), (0.015, 0.025, 0.08), (0.1, 0.05, 0.015), (0.05, 0.03, 0.02), (0.06, 0.012, 0.05)))]; BK = [box('bk', (1, 1, 1), c, bevel=0.06).data for c in covers]; PG = Mat('pages').set(Base_Color=(0.6, 0.5, 0.33, 1), Roughness=0.9).m
    for o in [o for o in bpy.context.scene.objects if o.name.startswith('bk')]:
        dg = bpy.context.evaluated_depsgraph_get(); BK[BK.index(o.data)] = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    def shelf(M, w, h, rows): # faces -Y
        for x in (-w / 2, w / 2): box('sd', (0.09, 0.42, h), WD2, M @ T((x, 0, h / 2)), 0.01)
        box('back', (w, 0.03, h), WD2, M @ T((0, 0.2, h / 2)), 0); block((w + 0.24, 0.52, 0.16), M @ T((0, 0, h + 0.08)), WD2)
        for r in range(rows + 1): box('sh', (w, 0.4, 0.045), WD2, M @ T((0, 0, 0.08 + r * (h - 0.12) / rows)), 0.006)
        for r in range(rows):
            x = -w / 2 + 0.07; z = 0.105 + r * (h - 0.12) / rows; mh = (h - 0.12) / rows - 0.09
            while x < w / 2 - 0.12:
                t_, bh = U(0.035, 0.085), mh * U(0.62, 0.97)
                if U(0, 1) < 0.06: x += U(0.08, 0.2); continue
                put(BK[int(rng.integers(6))], M @ T((x + t_ / 2, -0.03 + U(-0.03, 0.02), z + bh / 2)) @ RX(U(-1, 1) if U(0, 1) < 0.88 else 9, 'Y') @ Sc(t_, 0.27, bh)); x += t_ + 0.004
    for s in (-1, 1):
        for i, y in enumerate((-5.0, -2.2, 0.6, 3.4, 6.2, 8.8)): shelf(T((s * 3.75, y, 0)) @ RX(-s * 90, 'Z'), 2.5, 5.2, 9)
        shelf(T((s * 2.75, 9.6, 0)), 2.0, 5.2, 9)
        for y in (-3.6, -0.8, 2.0, 4.8, 7.5): torch((s * 3.5, y, 2.4), (-s, -0.2, 0), 0.9, 26)
    for i in range(7): x = -0.9 + i * 0.3; tube('mul', [(x, 10, 1.2), (x, 10, 6.6)], 0.022, IR, 8)
    for z in np.arange(1.6, 6.4, 0.5): tube('mul', [(-1.1, 10, z), (1.1, 10, z)], 0.018, IR, 8)
    mesh('glass', [(-1.1, 10.15, 1.2), (1.1, 10.15, 1.2), (1.1, 10.15, 6.6), (-1.1, 10.15, 6.6)], [(0, 1, 2, 3)], emit('moon', (0.32, 0.5, 1.0), 2.6)); area((0, 9.7, 4.2), (0, 0, 0), 900, 1.9, (0.45, 0.62, 1.0), 4.4)
    M = T((-2.4, 1.0, 0)) @ RX(12, 'Y') @ RX(90, 'Z')
    for x in (-0.25, 0.25): tube('lad', [M @ Vector((x, 0, 0)), M @ Vector((x, 0, 4.6))], 0.03, WD, 10)
    for z in np.arange(0.3, 4.5, 0.32): tube('rung', [M @ Vector((-0.25, 0, z)), M @ Vector((0.25, 0, z))], 0.018, WD, 8)
    for k in range(26):
        s = -1 if k % 2 else 1; cx, cy = s * U(2.3, 3.0), [-1.6, 3.0, 6.6, 0.2][k % 4] + U(-0.3, 0.3); hgt = (k // 4) * 0.075 + 0.04; put(BK[int(rng.integers(6))], T((s * 2.75 + U(-0.05, 0.05), [-1.6, 3.0, 6.6, 0.2][k % 4], hgt)) @ RX(U(0, 360), 'Z') @ Sc(0.3, 0.4, 0.072))
    for x, y in ((-2.7, -1.0), (2.65, 1.0), (-2.6, 5.4), (2.6, 5.0)): 
        for q in range(3): candle((x + U(-0.12, 0.12), y + U(-0.12, 0.12), 0), U(0.1, 0.26), 5)
    v = [(x, y, 0.02) for y in np.linspace(-7.6, 9.4, 60) for x in np.linspace(-1.35, 1.35, 9)]; mesh('rug', v, [(j * 9 + i, j * 9 + i + 1, j * 9 + i + 10, j * 9 + i + 9) for j in range(59) for i in range(8)], cloth('rug', (0.03, 0.012, 0.06), (0.07, 0.025, 0.11)))
    for s in (-1, 1):
        for q in (1.22, 1.08): tube('trim', [(s * q, y, 0.026) for y in np.linspace(-7.6, 9.4, 30)], 0.014, GD, 6, flat=0.4)
    fog(0.03); expo = 0.5
elif place in ('yard', 'road', 'title'):
    if place == 'yard':
        path = lambda x, y: np.abs(x - 0.25 * np.sin(y * 0.5)) < 1.35 + 0.05 * y * 0; gz = lambda x, y: -0.02 + 0.045 * fbm(x * 0.8, y * 0.8, 4) + 0.12 * np.clip((np.abs(x) - 1.6) / 3, 0, 1); soil = stone('soil', (0.045, 0.036, 0.03), moss=0.9); terrain(-12, 12, -8, 14, gz, soil)
        y = -7.6
        while y < 11.6:
            x = -1.5
            while x < 1.5: w = U(0.28, 0.5); (block((w - 0.02, 0.34, 0.16), T((x + w / 2 + 0.25 * math.sin(y * 0.5) + U(-0.03, 0.03), y, -0.03 + U(-0.02, 0.02))) @ RX(U(-8, 8), 'Z'), FL) if U(0, 1) < 0.95 and not (abs(x) > 1.15 and U(0, 1) < 0.5) else None); x += w
            y += 0.36
        grass(gz, (-7, 7, -7, 12), 46000, lambda x, y: abs(x - 0.25 * math.sin(y * 0.5)) > 1.2 + U(-0.1, 0.5), 0.24); M = T((0, 12, 0)); wall(-9, 9, 0, 6.0, M, 0.72, 0.36, hole=opening(1.35, 2.5, 1.1), depth=0.5); arch(0, 2.5, 1.35, M, 15, 0.42, 0.95, 1.1)
        for s in (-1, 1):
            for k in range(7): block((0.42, 0.95, 0.36), M @ T((s * 1.58, 0, 0.18 + k * 0.36)))
            tower(s * 3.5, 11.7, 0, 1.15, 8.2, 0.36, 2.6, 3); tower(s * 8.2, 13, 0, 1.4, 7.0, 0.4, 2.4, 2); torch((s * 2.15, 11.55, 2.2), (0, -1, 0), 1.7, 170); banner((s * 3.5, 10.3, 6.4), (0, -1, 0), 0.85, 2.7)
            for q in range(3): dead_tree(s * (4.6 + q * 1.1), 2.0 + q * 2.8, 0, 1.0 + 0.2 * q, 11 + q + (s > 0) * 7)
            for y in (-3.4, 1.2, 5.8): lathe('post', [(0.05, 0), (0.05, 1.3), (0.09, 1.34), (0.09, 1.4), (0, 1.42)], IR, 16, T((s * 1.95, y, 0))); flame((s * 1.95, y, 1.42), 0.85, 46)
        for x in np.arange(-9, 9.1, 0.8): block((0.45, 0.55, 0.55), M @ T((x, 0, 6.28)))
        for i in range(10): x = -1.26 + i * 0.28; tube('bar', [(x, 12.05, 0.1), (x, 12.05, 4.2)], 0.045, IR, 10); lathe('tip', [(0.045, 0.1), (0.001, -0.06)], IR, 10, T((x, 12.05, 0)))
        for z in (0.6, 1.4, 2.2, 3.0): tube('bar', [(-1.4, 12.0, z), (1.4, 12.0, z)], 0.04, IR, 10)
        sky(tx=1.5, tz=24.5, ts=0.95, z=22); area((9, -3, 15), (0, 6, 1), 1700, 5, (0.42, 0.52, 1.0)); area((-2, 40, 26), (0, 6, 1), 2600, 9, (1.0, 0.22, 0.12)); area((0, 14, 2), (0, 4, 0), 200, 2, (1, 0.45, 0.2)); fog(0.006, (0.85, 0.85, 1.0), (60, 50, 26), (0, 14, 12)); expo = 0.7
    else:
        tall = place == 'title'; px = lambda y: 1.5 * np.sin(y * 0.16) * np.clip((y + 7) / 12, 0, 1); hill = lambda y: 0.0 + np.clip((y - 6) / 26, 0, 1) ** 1.4 * 5.0
        gz = lambda x, y: hill(y) + 0.05 * fbm(x * 0.7, y * 0.7, 5) + np.clip((np.abs(x - px(y)) - 1.4) / 5, 0, 1) * (0.55 + 0.5 * fbm(x * 0.25, y * 0.25, 4, 2)); soil = stone('soil', (0.04, 0.033, 0.03), moss=0.95); terrain(-26, 26, -8, 40, gz, soil, 330)
        for i in range(620): y = -7.6 + (i / 620) ** 0.9 * 36; x = float(px(y)) + U(-1.1, 1.1); s = U(0.22, 0.46); block((s, s * U(0.7, 1.1), 0.16), T((x, y, float(gz(np.array(x), np.array(y))) - 0.03)) @ RX(U(0, 90), 'Z') @ RX(U(-4, 4), 'X'), FL)
        grass(gz, (-9, 9, -7, 20), 60000, lambda x, y: abs(x - float(px(y))) > 1.0 + U(0, 0.5), 0.27)
        for i, (sx, y) in enumerate(((-1, -3.2), (1, 0.5), (-1, 4.4), (1, 8.6), (-1, 13.0), (1, 18.0))): x = float(px(y)) + sx * 1.65; z = float(gz(np.array(x), np.array(y))); tube('post', [(x, y, z - 0.1), (x + sx * 0.03, y, z + 1.7), (x - sx * 0.12, y, z + 1.95), (x - sx * 0.34, y, z + 1.92)], [0.05, 0.04, 0.032, 0.022], WD2, 10); lathe('lan', [(0.01, 0.0), (0.09, -0.07), (0.1, -0.09), (0.07, -0.1), (0.07, -0.28), (0.09, -0.3), (0.01, -0.33)], IR, 6, T((x - sx * 0.34, y, z + 1.9))) if 0 else [tube('w', [(x - sx * 0.34 + 0.07 * math.cos(a), y + 0.07 * math.sin(a), z + 1.62), (x - sx * 0.34 + 0.07 * math.cos(a), y + 0.07 * math.sin(a), z + 1.82)], 0.007, IR, 6) for a in np.linspace(0, 6.28, 7)[:-1]]; lathe('lr', [(0.001, 0.12), (0.05, 0.05), (0.1, 0), (0.09, -0.015), (0, -0.015)], IR, 24, T((x - sx * 0.34, y, z + 1.83))); lathe('lb', [(0, 0), (0.085, 0), (0.085, -0.03), (0, -0.05)], IR, 24, T((x - sx * 0.34, y, z + 1.62))); flame((x - sx * 0.34, y, z + 1.63), 0.5, 48)
        for i, (x, y, s) in enumerate(((-4.4, 0.5, 1.25), (4.7, 3.0, 1.4), (-5.6, 7.5, 1.5), (6.4, 10, 1.6), (-3.9, 14, 1.3), (4.6, 17.5, 1.5), (3.6, -3.5, 0.9))): dead_tree(x, y, float(gz(np.array(x), np.array(y))) - 0.1, s, 30 + i)
        for i in range(30): s = -1 if i % 2 else 1; y = U(-6, 24); x = float(px(y)) + s * U(1.9, 7); r = U(0.12, 0.5); block((r, r * 1.2, r * 0.8), T((x, y, float(gz(np.array(x), np.array(y))) + r * 0.1)) @ RX(U(0, 360), 'Z') @ RX(U(-25, 25), 'X'))
        bx, by, bz = 0.6, 36, 5.2; crag = lambda X, Y: bz - 9 + 9.6 * np.exp(-(((X - bx) / 9.5) ** 2 + ((Y - by) / 7) ** 2) ** 1.6) + 0.9 * np.abs(fbm(X * 0.35, Y * 0.35, 6)); terrain(-18, 20, 26, 46, crag, ST, 260); q = bz + 0.4
        for x, y, r, h, rf in ((bx, by + 1, 2.3, 13.5, 5.2), (bx - 3.6, by - 0.6, 1.35, 9.2, 3.6), (bx + 3.7, by - 0.4, 1.45, 8.0, 3.8), (bx - 5.8, by + 1.4, 1.1, 6.4, 3.0), (bx + 6.0, by + 1, 1.15, 5.6, 3.0), (bx + 1.7, by - 1.4, 0.9, 10.6, 3.2), (bx - 1.5, by - 1.8, 0.7, 7.4, 2.4)): tower(x, y, q - 1.2, r, h, 0.42, rf, 5 if r > 1.3 else 3)
        wall(bx - 6, bx + 6, q - 1, q + 3.4, T((0, by - 2.3, 0)), 0.8, 0.42, hole=lambda x, z: abs(x - bx) < 0.85 and z < q + 1.3, depth=0.5); [block((0.42, 0.5, 0.5), T((x, by - 2.3, q + 3.7))) for x in np.arange(bx - 6, bx + 6, 0.8)]; box('gate', (1.7, 0.05, 2.6), WIN, T((bx, by - 2.1, q)), 0); point((bx, by - 4.5, q + 1.6), 500)
        sky(y=80, w=230, h=150, z=30, tx=6 if tall else 13, tz=48 if tall else 35, ts=1.7 if tall else 1.35); area((16, 2, 22), (0, 12, 2), 5200, 8, (0.42, 0.52, 1.0)); area((10, 62, 34), (0, 14, 2), 9000, 12, (1.0, 0.22, 0.12)); area((-24, 16, 24), (bx, by, 12), 15000, 7, (0.45, 0.58, 1.0)); fog(0.0042, (0.82, 0.84, 1.0), (90, 72, 46), (0, 27, 18), 0.5); expo = 0.9
        if tall: cam, look, lens, H = (0, -8.2, 1.7), (0.3, 14, 5.0), 25, 1.9
        else: cam, look, lens = (0, -7.6, 3.0), (0.2, 6, 2.0), 27
elif place in ('market', 'alley', 'hock', 'loft', 'gallery', 'vault'): exec(open(os.path.join(HERE, 'rooms_kept.py')).read())
else: # the Ink: a world of paper and black water
    PA = Mat('paper'); a = PA.noise(5, 8, 0.6); f_ = PA.noise(120, 4, 0.6); PA.col(PA.mix(PA.cavity(0.15), (0.1, 0.095, 0.085), PA.ramp(a, (0.3, (0.5, 0.48, 0.43)), (0.7, (0.78, 0.76, 0.7))))).set(Roughness=0.9); PA = PA.bump((a, 0.3, 0.02), (f_, 0.2, 0.002)).m; BLK = Mat('ink').set(Base_Color=(0.004, 0.004, 0.005, 1), Roughness=0.06, Coat_Weight=1.0); w_ = BLK.noise(1.3, 4, 0.5); BLK = BLK.bump((w_, 0.12, 0.05)).m; INKM = Mat('inkd').set(Base_Color=(0.006, 0.006, 0.007, 1), Roughness=0.35).m; mesh('water', [(-14, -9, 0), (14, -9, 0), (14, 30, 0), (-14, 30, 0)], [(0, 1, 2, 3)], BLK)
    def sheet(M, w, h, curl, mat=None, lines=0, seed=0):
        n = 16; pt = lambda u, t: Vector((u * w, curl * (u * u * 2 + 0.4 * math.sin(t * 5 + seed) * u) + curl * 0.6 * (t - 0.5) ** 2, t * h)); v = [pt(i / n - 0.5, j / n) for j in range(n + 1) for i in range(n + 1)]; o = mesh('sheet', v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], mat or PA, sub=1, M=M); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = 0.012
        for k in range(lines): t = 0.9 - k * 0.8 / max(1, lines); u0, u1 = -0.4, 0.4 - (U(0.1, 0.5) if k % 5 == 4 else 0); x = u0; 
        for k in range(lines):
            t, x = 0.92 - k * 0.84 / lines, -0.42
            while x < 0.4: l_ = min(U(0.03, 0.12), 0.42 - x); tube('txt', [pt(q, t + 0.0015 * math.sin(q * 160)) + Vector((0, -0.014, 0)) for q in np.linspace(x, x + l_, 7)], 0.32 * h / lines * 0.5 * U(0.7, 1), INKM, 5, M, flat=0.25); x += l_ + 0.022
    if place == 'paper':
        v = []; yy = np.linspace(-9, 16, 120); [v.extend([(x + 0.3 * math.sin(y * 0.6), y, 0.05 + 0.02 * math.sin(y * 2 + x * 3) + 0.05 * abs(x) ** 3 * 0.1) for x in np.linspace(-1.7, 1.7, 13)]) for y in yy]; o = mesh('way', v, [(j * 13 + i, j * 13 + i + 1, j * 13 + i + 14, j * 13 + i + 13) for j in range(119) for i in range(12)], PA); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = 0.04
        for s in (-1, 1):
            for r in range(3):
                for k in range(11): y = -6 + k * 2.1 + U(-0.4, 0.4); sheet(T((s * (2.9 + r * 1.5 + U(-0.2, 0.3)), y + r * 0.7, -0.4)) @ RX(s * (62 + U(-16, 16)) + (0 if s > 0 else 0), 'Z') @ RX(U(-9, 5), 'X') @ RX(U(-5, 5), 'Y'), U(1.7, 2.5), U(3.2, 5.4) + r * 1.5, U(0.2, 0.55), lines=20 if r == 0 else 0, seed=k)
        for k in range(24): sheet(T((U(-3.2, 3.2), U(1, 14), U(3.2, 8))) @ RX(U(0, 360), 'Z') @ RX(U(-70, 70), 'X'), U(0.3, 0.6), U(0.4, 0.8), 0.25, seed=k)
        for k in range(16): tube('thr', [(U(-0.01, 0.01) + 1.4 * math.sin(t * 6 + 1) * (0.2 + t), -7 + t * 24, 0.1 + 0.03 * math.sin(t * 40) + 2.8 * max(0, t - 0.55) ** 2 * 8) for t in np.linspace(0, 1, 160)], 0.022, THREAD, 8) if k == 0 else None
        area((0, 20, 7), (0, 0, 0.5), 2600, 6, (1, 0.95, 0.86), 8); area((-1.5, -8, 6), (2.6, 4, 2), 900, 3, (1, 0.97, 0.92)); area((1.5, -8, 6), (-2.6, 4, 2), 900, 3, (0.9, 0.94, 1.0)); fog(0.016, (1, 1, 1)); expo = -0.8
        for y in np.arange(-6.8, 14, 0.42):
            x = -1.35
            while x < 1.25: l_ = min(U(0.1, 0.4), 1.35 - x); tube('txt', [(q_ + 0.3 * math.sin(y * 0.6), y + 0.012 * math.sin(q_ * 60), 0.1 + 0.02 * math.sin(y * 2 + q_ * 3)) for q_ in np.linspace(x, x + l_, 8)], 0.045 * U(0.7, 1), INKM, 6, flat=0.3); x += l_ + 0.1
    else: # a hall drawn in ink, on an open book
        floor(-4.5, 4.5, -7.5, 12, 1.1, 0.9, mat=stone('pf', (0.42, 0.41, 0.38), wet=0.7, var=0.25))
        for s in (-1, 1):
            for k, y in enumerate((-4.6, -1.4, 1.8, 5.0, 8.2)):
                z = 0
                for q in range(17): hgt = U(0.24, 0.46); w = U(1.15, 1.45); M = T((s * 3.1 + U(-0.09, 0.09), y + U(-0.09, 0.09), z + hgt / 2)) @ RX(U(-14, 14), 'Z'); box('pgs', (w * 0.95, w * 0.72, hgt * 0.8), PA, M, 0.01); [box('cv', (w, w * 0.78, hgt * 0.1), INKM, M @ T((0, 0, e * hgt * 0.45)), 0.012) for e in (-1, 1)]; box('spine', (0.05, w * 0.78, hgt), INKM, M @ T((-s * w * 0.49, 0, 0)), 0.02); [box('bd', (0.062, 0.05, hgt * 1.01), GD if q % 4 == 0 else PA, M @ T((-s * w * 0.49, e * w * 0.25, 0)), 0.004) for e in (-1, 1)]; z += hgt
            for k in range(5): sheet(T((s * 4.9, -5 + k * 3.4, 0)) @ RX(s * 90, 'Z'), 3.3, 8.5, 0.25, lines=26, seed=k)
        for k in range(9): a = math.pi * (k + 0.5) / 9; pass
        lathe('moon', [(0, 0), (2.3, 0), (2.3, 0.05), (0, 0.06)], emit('moon', (1, 0.96, 0.86), 3.0), 80, T((0, 17, 5.2)) @ RX(90, 'X')); lathe('ring', [(2.5, -0.1), (2.75, -0.1), (2.75, 0.1), (2.5, 0.1), (2.5, -0.1)], INKM, 80, T((0, 16.6, 5.2)) @ RX(90, 'X'))
        for a in np.linspace(0, 6.283, 13)[:-1]: tube('spk', [(0.2 * math.cos(a), 16.5, 5.2 + 0.2 * math.sin(a)), (2.6 * math.cos(a), 16.5, 5.2 + 2.6 * math.sin(a))], 0.05, INKM, 8)
        for k in range(26): r = U(0.15, 0.75); lathe('blot', [(0, 0.012), (r * 0.9, 0.01), (r, 0.0)], BLK, 40, T((U(-3, 3), U(-6, 10), 0.012)) @ Sc(1, U(0.5, 0.8), 1))
        for k in range(18): sheet(T((U(-2.6, 2.6), U(2, 13), U(3.6, 8))) @ RX(U(0, 360), 'Z') @ RX(U(-70, 70), 'X'), U(0.3, 0.55), U(0.4, 0.75), 0.25, seed=k)
        tube('thr', [(1.1 * math.sin(t * 7) * (1 - t * 0.6), -7.4 + t * 22, 0.05 + 0.02 * math.sin(t * 50) + 26 * max(0, t - 0.7) ** 2) for t in np.linspace(0, 1, 170)], 0.022, THREAD, 8)
        for s in (-1, 1):
            for y in (-3.0, 0.2, 3.4, 6.6):
                for q in range(3): candle((s * 2.2 + U(-0.15, 0.15), y + U(-0.15, 0.15), 0), U(0.14, 0.4), 9)
        area((0, 16, 5.4), (0, 0, 0), 4200, 4, (1, 0.96, 0.88)); area((-2, -9, 6), (0, 3, 1), 260, 4, (0.9, 0.93, 1.0)); fog(0.026, (1, 1, 1)); expo = 0.05
def grade(p): # bloom, contrast and a dark frame, as a film colourist would
    im = bpy.data.images.load(p); w_, h_ = im.size; a = np.array(im.pixels[:], np.float32).reshape(h_, w_, 4); c_ = a[..., :3]; b = np.clip(c_ - 0.62, 0, 1)
    from scipy.ndimage import gaussian_filter as gf
    k = w_ / 270; glow = sum(np.stack([gf(b[..., i], r_ * k) for i in range(3)], -1) * g_ for r_, g_ in ((2.5, 0.5), (9, 0.45), (24, 0.35))); c_ = c_ + glow * np.array((1.0, 0.8, 0.62) if not INK else (1, 1, 1)); lum = c_.mean(-1, keepdims=True); c_ = lum + (c_ - lum) * (1.18 if not INK else 1.0); c_ = np.clip(c_, 0, 1); c_ = c_ * c_ * (3 - 2 * c_) * 0.55 + c_ * 0.45
    y_, x_ = np.mgrid[0:h_, 0:w_]; d = np.hypot((x_ / w_ - 0.5) * 1.15, (y_ / h_ - 0.52) * 0.95); c_ = c_ * (1 - 0.75 * np.clip((d - 0.3) / 0.45, 0, 1) ** 1.6)[..., None]; a[..., :3] = np.clip(c_, 0, 1); im.pixels = a.ravel(); im.filepath_raw = p; im.file_format = 'PNG'; im.save()
s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.04; c.use_denoising = True; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.volume_bounces = 0; c.sample_clamp_indirect = 4; c.volume_step_rate = 4; s.render.resolution_x, s.render.resolution_y = res, int(res * H); s.view_settings.view_transform = 'AgX'; s.view_settings.exposure = expo
try: s.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (*ambient, 1)
cd = bpy.data.cameras.new('c'); cd.lens = lens; cd.clip_end = 400; co = link(bpy.data.objects.new('c', cd)); co.location = cam; co.rotation_euler = (Vector(look) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); s.camera = co; bpy.context.view_layer.update()
from bpy_extras.object_utils import world_to_camera_view as w2c
F = [];
for p, k in LIT: q = w2c(s, co, p); F.append([round(q.x, 3), round(1 - q.y, 3), round(0.36 * k * lens / 36 / q.z, 4)]) if q.z > 0 and -0.05 < q.x < 1.05 and -0.05 < q.y < 1.05 else None
json.dump(F, open(out.replace('.png', '.json'), 'w')); print('built', round(time.time() - T0), 's', len(bpy.context.scene.objects), 'objects', len([o for o in bpy.context.scene.objects if o.type == 'LIGHT']), 'lights', flush=True)
if os.environ.get('LINES'): # only shapes: which object, which way it faces, how far away
    for i_, o_ in enumerate(bpy.context.scene.objects): o_.pass_index = i_ % 32000 + 1
    for o_ in list(bpy.context.scene.objects):
        if o_.type == 'LIGHT' or (o_.type == 'MESH' and any(m_ and m_.use_nodes and any(l_.to_socket.name == 'Volume' for l_ in m_.node_tree.links) for m_ in o_.data.materials)): bpy.data.objects.remove(o_)
    s.world.use_nodes and [setattr(n_.inputs[1], 'default_value', 0) for n_ in s.world.node_tree.nodes if n_.type == 'BACKGROUND']; [s.world.node_tree.links.remove(l_) for l_ in list(s.world.node_tree.links) if l_.to_socket.name == 'Volume']
    vl = s.view_layers[0]; vl.use_pass_normal = vl.use_pass_z = vl.use_pass_object_index = vl.use_pass_diffuse_color = True; c.samples = spp; c.use_denoising = False; c.max_bounces = 0; f_ = s.render.image_settings
    if hasattr(f_, 'media_type'): f_.media_type = 'MULTI_LAYER_IMAGE'
    f_.file_format = 'OPEN_EXR_MULTILAYER'; f_.color_depth = '16'; render(out); print(place, 'lines done', round(time.time() - T0), 's', flush=True); sys.exit()
render(out); grade(out); print(place, 'done', round(time.time() - T0), 's', flush=True)
