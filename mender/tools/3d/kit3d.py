# Sculpting, strand and material helpers for rendering characters in Blender. Lengths are metres.
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from skimage import measure
rng = np.random.default_rng(7)
V = lambda *a: np.array(a, float)

# ---------- signed distance sculpting ----------
def ellip(p, c, r): c, r = np.array(c), np.array(r); q = (p - c) / r; k0 = np.linalg.norm(q, axis=-1); k1 = np.linalg.norm(q / r, axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def ball(p, c, r): return np.linalg.norm(p - np.array(c), axis=-1) - r
def caps(p, a, b, r0, r1=None):
    a, b = np.array(a, float), np.array(b, float); r1 = r0 if r1 is None else r1; ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(p - a - t[..., None] * ab, axis=-1) - (r0 + (r1 - r0) * t)
def su(a, b, k): h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def ss(a, b, k): h = np.clip(0.5 - 0.5 * (a + b) / k, 0, 1); return a * (1 - h) - b * h + k * h * (1 - h)
def sculpt(name, f, lo, hi, step, mat, M=None, scale=1.0, smooth=0):
    lo, hi = np.array(lo, float), np.array(hi, float); n = np.ceil((hi - lo) / step).astype(int) + 1
    ax = [lo[i] + np.arange(n[i]) * step for i in range(3)]; out = np.empty(n, np.float32)
    for i in range(0, n[0], 24): g = np.stack(np.meshgrid(ax[0][i:i + 24], ax[1], ax[2], indexing='ij'), -1); out[i:i + 24] = f(g)
    v, t, _, _ = measure.marching_cubes(out, 0.0, spacing=(step,) * 3); v = (v + lo) * scale
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); t = t[:, ::-1]; me.loops.add(len(t) * 3); me.loops.foreach_set('vertex_index', t.astype(np.int32).ravel()); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start', np.arange(0, len(t) * 3, 3, dtype=np.int32)); me.update(calc_edges=True); me.validate()
    me.polygons.foreach_set('use_smooth', np.ones(len(t), bool)); o = link(bpy.data.objects.new(name, me), mat)
    if M is not None: o.matrix_world = M
    if smooth: m = o.modifiers.new('s', 'SMOOTH'); m.factor = 0.5; m.iterations = smooth
    return o
def link(o, mat=None):
    bpy.context.scene.collection.objects.link(o)
    if mat: o.data.materials.append(mat)
    return o

# ---------- solid parts ----------
def mesh(name, v, f, mat, bevel=0, sub=0, M=None, smooth=True, seg=3):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, x)) for x in v], [], f); me.update(); o = link(bpy.data.objects.new(name, me), mat)
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    if bevel: m = o.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = seg; m.limit_method = 'ANGLE'; m.harden_normals = False
    if sub: m = o.modifiers.new('u', 'SUBSURF'); m.levels = m.render_levels = sub
    if M is not None: o.matrix_world = M
    return o
def box(name, size, mat, M=None, bevel=0.004):
    x, y, z = [s / 2 for s in size]; v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]; return mesh(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat, bevel=bevel, M=M)
def lathe(name, prof, mat, n=96, M=None, squash=(1, 1), sub=0, thick=0): # prof: [(radius, height)]
    v, f = [], []; k = len(prof)
    for i in range(n): a = 2 * math.pi * i / n; v += [(r * math.cos(a) * squash[0], r * math.sin(a) * squash[1], z) for r, z in prof]
    for i in range(n):
        for j in range(k - 1): a, b = i * k + j, ((i + 1) % n) * k + j; f.append((a, b, b + 1, a + 1))
    o = mesh(name, v, f, mat, M=M)
    if thick: m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = thick; m.offset = 1
    if sub: m = o.modifiers.new('u', 'SUBSURF'); m.levels = m.render_levels = sub
    return o
def tube(name, pts, rad, mat, n=20, M=None, flat=1.0, close=False): # swept circle; rad is a number or one per point
    pts = [Vector(p) for p in pts]; rad = [rad] * len(pts) if np.isscalar(rad) else rad; v, f = [], []; up = Vector((0.13, 0.27, 0.95)); 
    for i, p in enumerate(pts):
        d = ((pts[(i + 1) % len(pts)] if close else pts[min(i + 1, len(pts) - 1)]) - (pts[i - 1] if close or i else pts[0])).normalized(); a = d.cross(up).normalized(); b = d.cross(a).normalized(); up = -b if (-b).dot(up) > 0 else b
        for j in range(n): t = 2 * math.pi * j / n; v.append(p + a * math.cos(t) * rad[i] + b * math.sin(t) * rad[i] * flat)
    m = len(pts)
    for i in range(m if close else m - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; c, d2 = ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j; f.append((a, b, c, d2))
    if not close: f += [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]
    return mesh(name, v, f, mat, M=M)
def frame(p, z, x=(0, 0, 1)): # matrix at p whose Z axis runs along z
    z = Vector(z).normalized(); x = Vector(x); x = (x - z * x.dot(z)); x = x.normalized() if x.length > 1e-5 else z.orthogonal().normalized(); y = z.cross(x); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = Vector(p); return M
def strands(name, paths, r_root, r_tip, mat, M=None): # paths: array (count, points, 3)
    n, k, _ = paths.shape; c = bpy.data.hair_curves.new(name); c.add_curves([k] * n); c.position_data.foreach_set('vector', paths.astype(np.float32).ravel())
    t = np.linspace(0, 1, k); rad = (r_root + (r_tip - r_root) * t ** 1.6)[None] * rng.uniform(0.7, 1.25, (n, 1)); a = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', rad.astype(np.float32).ravel()); o = link(bpy.data.objects.new(name, c), mat)
    if M is not None: o.matrix_world = M
    return o
def instances(name, src, mats, mat): # many linked copies
    for i, m in enumerate(mats): o = bpy.data.objects.new(name, src.data); o.matrix_world = m; bpy.context.scene.collection.objects.link(o)

# ---------- materials ----------
class Mat:
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.b = next(n for n in s.t.nodes if n.type == 'BSDF_PRINCIPLED'); s.tc = s.n('ShaderNodeTexCoord')
    def n(s, k, **kw):
        x = s.t.nodes.new(k)
        for a, v in kw.items():
            if a.startswith('_'): x.inputs[a[1:].replace('_', ' ')].default_value = v
            else: setattr(x, a, v)
        return x
    def l(s, a, b): s.t.links.new(a, b)
    def set(s, **kw):
        for a, v in kw.items(): s.b.inputs[a.replace('_', ' ')].default_value = v
        return s
    def noise(s, scale, detail=8, rough=0.6, stretch=None):
        x = s.n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = scale; x.inputs['Detail'].default_value = detail; x.inputs['Roughness'].default_value = rough; src = s.tc.outputs['Object']
        if stretch: m = s.n('ShaderNodeMapping'); m.inputs['Scale'].default_value = stretch; s.l(src, m.inputs['Vector']); src = m.outputs['Vector']
        s.l(src, x.inputs['Vector']); return x.outputs[0]
    def ramp(s, src, *stops):
        x = s.n('ShaderNodeValToRGB'); e = x.color_ramp.elements
        while len(e) < len(stops): e.new(0.5)
        for i, (p, c) in enumerate(stops): e[i].position = p; e[i].color = (*c, 1) if len(c) == 3 else c
        s.l(src, x.inputs[0]); return x.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        x = s.n('ShaderNodeMix', data_type='RGBA', blend_type=mode); fi, ai, bi = x.inputs[0], x.inputs[6], x.inputs[7]
        for i, v in ((fi, f), (ai, a), (bi, b)):
            if hasattr(v, 'node'): s.l(v, i)
            else: i.default_value = v if np.isscalar(v) else (*v, 1)
        return x.outputs[2]
    def edge(s, r=0.004): # bright where corners are worn
        b = s.n('ShaderNodeBevel', samples=6); b.inputs['Radius'].default_value = r; g = s.n('ShaderNodeNewGeometry'); d = s.n('ShaderNodeVectorMath', operation='DOT_PRODUCT'); s.l(b.outputs[0], d.inputs[0]); s.l(g.outputs['Normal'], d.inputs[1]); return s.ramp(d.outputs['Value'], (0.86, (1, 1, 1)), (0.995, (0, 0, 0)))
    def cavity(s, dist=0.03): a = s.n('ShaderNodeAmbientOcclusion', samples=8); a.inputs['Distance'].default_value = dist; return s.ramp(a.outputs['AO'], (0.25, (0, 0, 0)), (0.85, (1, 1, 1)))
    def bump(s, *layers): # (height, strength, distance)
        prev = None
        for h, st, di in layers:
            x = s.n('ShaderNodeBump'); x.inputs['Strength'].default_value = st; x.inputs['Distance'].default_value = di; s.l(h, x.inputs['Height'])
            if prev: s.l(prev, x.inputs['Normal'])
            prev = x.outputs[0]
        s.l(prev, s.b.inputs['Normal']); return s
    def col(s, c): s.l(c, s.b.inputs['Base Color']); return s
    def rough(s, c): s.l(c, s.b.inputs['Roughness']); return s
g3 = lambda v: (v, v, v)
def steel(name='steel', tint=(0.52, 0.55, 0.6), dark=(0.07, 0.065, 0.07), wear=0.8, r=0.3):
    m = Mat(name); big, fine, scr = m.noise(9, 10, 0.65), m.noise(60, 8, 0.7), m.noise(40, 4, 0.6, (1, 1, 14)); base = m.mix(m.ramp(big, (0.38, (0, 0, 0)), (0.62, (1, 1, 1))), [x * 0.55 for x in tint], tint); base = m.mix(m.cavity(), dark, base); base = m.mix(m.edge(), base, [min(1, x * 1.65) for x in tint]); m.col(base).set(Metallic=1.0)
    m.rough(m.ramp(m.mix(0.5, big, fine), (0.3, g3(r - 0.1)), (0.7, g3(r + 0.28)))); return m.bump((big, 0.25, 0.004), (fine, 0.12, 0.001), (scr, 0.22, 0.0008)).m
def gold(): return steel('gold', (0.86, 0.58, 0.2), (0.12, 0.05, 0.015), r=0.26)
def leather(name, c, c2):
    m = Mat(name); a, b = m.noise(14, 9, 0.65), m.noise(230, 4, 0.6); v = m.n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); v.inputs['Scale'].default_value = 210; m.l(m.tc.outputs['Object'], v.inputs['Vector']); base = m.mix(m.ramp(a, (0.35, (0, 0, 0)), (0.68, (1, 1, 1))), c, c2); base = m.mix(m.cavity(0.02), [x * 0.2 for x in c], base); wear = m.ramp(m.mix(1.0, m.edge(0.003), m.ramp(m.noise(45, 6), (0.45, (0, 0, 0)), (0.6, (1, 1, 1))), 'MULTIPLY'), (0, (0, 0, 0)), (1, (0.55, 0.55, 0.55))); m.col(m.mix(wear, base, [min(1, x * 2.2 + 0.04) for x in c2]))
    m.rough(m.ramp(a, (0.3, g3(0.42)), (0.75, g3(0.72)))); return m.bump((a, 0.4, 0.004), (v.outputs['Distance'], 0.35, 0.0012), (b, 0.15, 0.0006)).m
def cloth(name, c, c2):
    m = Mat(name); w1 = m.n('ShaderNodeTexWave', bands_direction='X'); w2 = m.n('ShaderNodeTexWave', bands_direction='Z')
    for w in (w1, w2): w.inputs['Scale'].default_value = 190; w.inputs['Distortion'].default_value = 1.2; m.l(m.tc.outputs['Object'], w.inputs['Vector'])
    a = m.noise(7, 8, 0.6); m.col(m.mix(m.cavity(0.04), [x * 0.25 for x in c], m.mix(m.ramp(a, (0.35, (0, 0, 0)), (0.7, (1, 1, 1))), c, c2))).set(Roughness=0.92, Sheen_Weight=0.35); return m.bump((a, 0.5, 0.012), (w1.outputs[0], 0.4, 0.0012), (w2.outputs[0], 0.4, 0.0012)).m
def wood(c=(0.16, 0.075, 0.03)):
    m = Mat('wood'); a = m.noise(26, 9, 0.65, (1, 1, 0.07)); m.col(m.mix(m.cavity(0.02), (0.012, 0.006, 0.003), m.ramp(a, (0.32, [x * 0.35 for x in c]), (0.55, c), (0.74, [x * 2.3 for x in c])))).rough(m.ramp(a, (0.3, g3(0.4)), (0.7, g3(0.65)))); return m.bump((a, 0.55, 0.002)).m
def bone():
    m = Mat('bone'); a = m.noise(16, 9, 0.6, (1, 1, 0.25)); z = m.n('ShaderNodeSeparateXYZ'); m.l(m.tc.outputs['Generated'], z.inputs[0]); m.col(m.mix(m.cavity(0.03), (0.08, 0.04, 0.02), m.ramp(a, (0.3, (0.32, 0.2, 0.1)), (0.6, (0.72, 0.58, 0.4))))).set(Roughness=0.38, Subsurface_Weight=0.15, Subsurface_Scale=0.01); return m.bump((a, 0.5, 0.003)).m
def skin(base=(0.62, 0.34, 0.235), flush=(0.62, 0.17, 0.12), spots=(), scale=0.01): # spots: ((x, y, z), radius) in object space where blood shows
    m = Mat('skin'); mot, pore = m.noise(55, 6, 0.6), m.n('ShaderNodeTexVoronoi'); pore.inputs['Scale'].default_value = 900; m.l(m.tc.outputs['Object'], pore.inputs['Vector']); c = m.mix(m.ramp(mot, (0.35, (0, 0, 0)), (0.7, (0.55, 0.55, 0.55))), base, flush)
    for p, r in spots:
        d = m.n('ShaderNodeVectorMath', operation='DISTANCE'); d.inputs[1].default_value = p; m.l(m.tc.outputs['Object'], d.inputs[0]); c = m.mix(m.ramp(d.outputs['Value'], (0.0, (0.7, 0.7, 0.7)), (min(1, r), (0, 0, 0))), c, flush)
    c = m.mix(m.cavity(0.012), [x * 0.45 for x in flush], c); m.col(c).set(Subsurface_Weight=0.35, Subsurface_Radius=(1.0, 0.32, 0.16), Subsurface_Scale=scale, Specular_IOR_Level=0.5); wr = m.noise(190, 6, 0.62, (0.7, 1, 2.2)); m.rough(m.ramp(mot, (0.3, g3(0.36)), (0.7, g3(0.54)))); return m.bump((wr, 0.38, 0.0012), (pore.outputs['Distance'], 0.3, 0.0006)).m
def hair(name, melanin, red, rough=0.32, rnd=0.35):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); h = t.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'MELANIN'; o = t.nodes.new('ShaderNodeOutputMaterial'); i = h.inputs; i['Melanin'].default_value = melanin; i['Melanin Redness'].default_value = red; i['Roughness'].default_value = rough; i['Radial Roughness'].default_value = 0.4; i['Random Color'].default_value = rnd; i['Coat'].default_value = 0.15; c = t.nodes.new('ShaderNodeHairInfo'); t.links.new(c.outputs['Random'], i['Random']); t.links.new(h.outputs[0], o.inputs[0]); return m
def iris(c1, c2):
    m = Mat('eye'); s = m.n('ShaderNodeSeparateXYZ'); m.l(m.tc.outputs['Object'], s.inputs[0]); com = m.n('ShaderNodeCombineXYZ'); m.l(s.outputs[0], com.inputs[0]); m.l(s.outputs[1], com.inputs[1]); r = m.n('ShaderNodeVectorMath', operation='LENGTH'); m.l(com.outputs[0], r.inputs[0]); k = m.n('ShaderNodeMath', operation='MULTIPLY'); k.inputs[1].default_value = 100; m.l(r.outputs['Value'], k.inputs[0])
    m.col(m.ramp(k.outputs[0], (0.0, (0.002, 0.002, 0.002)), (0.215, (0.002, 0.002, 0.002)), (0.24, c1), (0.42, c2), (0.53, [x * 0.12 for x in c2]), (0.6, (0.74, 0.68, 0.64)), (1, (0.62, 0.45, 0.4)))).set(Roughness=0.08, Coat_Weight=1.0, Coat_Roughness=0.02, Subsurface_Weight=0.05); return m.m

# ---------- studio ----------
def studio(cam, look, lens, res, samples, rim=(0.45, 0.68, 1.0), key=(1.0, 0.86, 0.7), rimw=420, keyw=260):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = 0.03; s.cycles.use_denoising = True; s.cycles.max_bounces = 8; s.cycles.transparent_max_bounces = 12; s.render.film_transparent = True; s.render.resolution_x, s.render.resolution_y = res; s.view_settings.view_transform = 'AgX'
    try: s.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    c = bpy.data.cameras.new('c'); c.lens = lens; o = link(bpy.data.objects.new('c', c)); o.location = cam; o.rotation_euler = (Vector(look) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); s.camera = o; f = (Vector(look) - Vector(cam)).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f)
    def area(p, w, size, col): l = bpy.data.lights.new('l', 'AREA'); l.energy = w; l.size = size; l.color = col; q = link(bpy.data.objects.new('l', l)); q.location = p; q.rotation_euler = (Vector(look) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    L = Vector(look); area(L - f * 1.8 - r * 1.7 + u * 1.9, keyw, 0.9, key); area(L + f * 1.9 + r * 1.5 + u * 1.3, rimw, 0.8, rim); area(L + f * 1.7 - r * 1.9 + u * 0.7, rimw * 0.75, 0.7, (1.0, 0.55, 0.25)); area(L - f * 2.4 + r * 1.9 - u * 0.2, keyw * 0.22, 2.2, (0.7, 0.8, 1.0))
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; t = w.node_tree; bg = next(n for n in t.nodes if n.type == 'BACKGROUND'); g = t.nodes.new('ShaderNodeTexGradient'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, math.radians(90), 0); mp.inputs['Location'].default_value = (0.5, 0, 0); tc = t.nodes.new('ShaderNodeTexCoord'); cr = t.nodes.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].color = (0.05, 0.035, 0.045, 1); e[1].color = (0.3, 0.34, 0.45, 1); t.links.new(tc.outputs['Generated'], mp.inputs[0]); t.links.new(mp.outputs[0], g.inputs[0]); t.links.new(g.outputs[0], cr.inputs[0]); t.links.new(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.55
def clear(): bpy.ops.wm.read_factory_settings(use_empty=True)
def render(path): bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
