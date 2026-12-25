# Moth, the Lamplighter: sculpted, rigged and animated.
# Usage: moth.py flame|heart|sun outdir width samples [first last [step]]
import sys, time, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from kit3d import *
import pickle
from mathutils import Quaternion
T0 = time.time(); move, outdir, res, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(outdir, exist_ok=True); clear(); I4 = Matrix.Identity(4); T = Matrix.Translation; RX = lambda a, ax: Matrix.Rotation(math.radians(a), 4, ax)
UA, FA = 0.28, 0.26; SH = [Vector((0.0, 0.195, 1.37)), Vector((0.0, -0.195, 1.37))]; HS = 1.1; BP = Vector((0, 0.07, -0.1)); CACHE = os.path.join(HERE, 'moth_rig')
def elbow(a, b, l1, l2, pole): d = b - a; L = min(d.length, l1 + l2 - 1e-3); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x)); u = d.normalized(); pv = Vector(pole); pv = (pv - u * pv.dot(u)).normalized(); return a + u * x + pv * h
def build():
    src = open(os.path.join(HERE, 'odo.py')).read(); G = globals(); exec(src[src.index("def surf(n,"):src.index("RH, RB =")].replace("f=head", "f=None"), G)
    groups, cur, seen = {}, ['none'], set()
    def tag(name):
        for o in bpy.context.scene.objects:
            if o.name not in seen: seen.add(o.name); groups.setdefault(cur[0], []).append(o)
        cur[0] = name
    PU, PD, LI = cloth('purple', (0.05, 0.012, 0.085), (0.13, 0.035, 0.2)), cloth('deep', (0.018, 0.006, 0.035), (0.045, 0.014, 0.075)), cloth('lining', (0.012, 0.006, 0.02), (0.03, 0.014, 0.045)); GD, IR, WD, LE = gold(), steel('iron', (0.16, 0.15, 0.15), r=0.45), wood((0.1, 0.052, 0.026)), leather('leather', (0.05, 0.022, 0.01), (0.13, 0.058, 0.024))
    SK = skin((0.55, 0.32, 0.225), (0.52, 0.14, 0.1), scale=0.0045, spots=(((0, 0.125, -0.034), 0.03), ((0.05, 0.072, -0.012), 0.03), ((-0.05, 0.072, -0.012), 0.03))); SH2 = skin((0.55, 0.32, 0.225), (0.5, 0.15, 0.11), scale=0.004); HW, HB_ = hair('white', 0.055, 0.25, 0.3, 0.25), hair('brow', 0.09, 0.2, 0.3, 0.3)
    def cloth_sheet(name, fn, nu, nv, mat, close=True, thick=0.004, sub=1, inner=None): # fn(u, angle) -> point
        v, f = [], []
        for i in range(nu + 1):
            for j in range(nv): v.append(fn(i / nu, 2 * math.pi * j / nv))
        for i in range(nu):
            for j in range(nv): a, b = i * nv + j, i * nv + (j + 1) % nv; f.append((a, b, b + nv, a + nv))
        o = mesh(name, v, f, mat); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = thick; m.offset = 0
        if inner: o.data.materials.append(inner); m.material_offset = 1
        m = o.modifiers.new('u', 'SUBSURF'); m.levels = m.render_levels = sub; return o
    edge = lambda name, fn, u, r, nv=160: tube(name, [fn(u, 2 * math.pi * j / nv) for j in range(nv)], r, GD, 10, None, 0.7, True)
    # ---------- head, in centimetres: x = left/right, y = forward, z = up ----------
    for variant, YL, SM_ in (('A', 0.12, 0.0), ('B', 1.0, 0.0), ('C', 0.0, 1.0)): # murmuring, crying out, smiling
        tag('head' + variant); JD = 2.4 * YL
        def head(p):
            q = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); d = ellip(p, (0, -1.4, 3), (7.1, 9.3, 9)); d = su(d, ellip(p, (0, 2.3, -5.2 - JD * 0.35), (5.5, 6.2, 6.3 + JD * 0.35)), 3.0); d = su(d, ball(q, (4.55, 5.5, -1.0 + 0.35 * SM_), 2.3 + 0.2 * SM_), 1.8); d = ss(d, ellip(q, (6.3, 5.6, -5.3), (1.7, 3.0, 2.7)), 1.6); d = su(d, caps(q, (0.7, 8.4, 2.3 + 0.2 * SM_), (4.7, 6.9, 2.7), 1.05, 0.95), 1.2); d = su(d, ellip(p, (0, 7.5, -6.4), (3.2, 2.3, 2.2)), 1.6); d = su(d, ellip(p, (0, 6.9, -10.6 - JD), (2.3, 2.5, 2.1)), 1.7)
            d = ss(d, ellip(q, (3.2, 9.4, 0.5), (2.2, 1.9, 1.55)), 1.1); d = su(d, caps(p, (0, 8.4, 1.9), (0, 11.6, -2.3), 0.72, 1.1), 0.9); d = su(d, ball(p, (0, 10.1, 0.3), 0.92), 0.8); d = su(d, ball(p, (0, 12.1, -3.3), 1.42), 0.8); d = su(d, ball(q, (1.4, 10.6, -3.5), 0.95), 0.6); d = ss(d, ellip(q, (0.7, 11.2, -4.5), (0.46, 0.8, 0.5)), 0.3)
            e = np.array((3.25, 7.35, 0.45)); r = q - e; lid = np.abs(np.linalg.norm(r, axis=-1) - 1.36) - 0.17; op = np.abs(r[..., 2] + 0.02 + 0.12 * r[..., 0] + 0.2 * SM_ * (0.6 - r[..., 0] ** 2)) - (0.4 - 0.14 * SM_ - 0.14 * r[..., 0] ** 2 + 0.06 * YL); lid = np.maximum(lid, -op); lid = np.maximum(lid, -(r[..., 1] + 0.1)); d = su(d, lid, 0.35); d = su(d, caps(q, (1.9, 8.3, -1.35), (4.6, 7.5, -1.25), 0.42, 0.3), 0.5)
            d = su(d, ellip(q - np.array((7.5, -0.6, -0.2)), (0, 0, 0), (1.0, 2.2, 3.5)), 0.5); d = ss(d, ellip(q, (8.45, -0.2, 0.1), (0.6, 1.35, 2.3)), 0.4)
            d = ss(d, caps(q, (1.95, 10.1, -3.5), (3.9 + 0.35 * SM_, 7.7, -6.6), 0.4), 0.6)
            for k, (z, w) in enumerate(((4.9, 0.26), (5.9, 0.26), (6.9, 0.24), (7.9, 0.2))): d = d + 0.2 * np.exp(-((p[..., 2] - z + 0.035 * p[..., 0] ** 2 + 0.12 * np.sin(p[..., 0] * 1.7 + k)) / w) ** 2) * np.clip(p[..., 1] / 6, 0, 1)
            an = np.arctan2(q[..., 2] - 0.5, q[..., 0] - 4.4); rr = np.hypot(q[..., 2] - 0.5, q[..., 0] - 4.4); d = d + 0.11 * (0.6 + SM_) * np.clip(np.sin(an * 11), 0, 1) * np.exp(-((rr - 1.8) / 0.9) ** 2) * np.clip(q[..., 1] / 5, 0, 1) * (q[..., 0] > 4.4)
            if YL > 0.05: d = ss(d, ellip(p, (0, 9.2, -6.9 - JD * 0.42), (2.8, 4.2, 0.4 + 1.8 * YL)), 0.5)
            else: d = ss(d, caps(q, (0, 10.3, -6.75), (2.6, 8.7, -6.25), 0.16), 0.35)
            return d
        sculpt('face', head, (-9.8, -12.5, -16), (9.8, 15, 13.5), 0.13, SK, I4, 0.01, 1)
        if YL > 0.5:
            TH = Mat('teeth').set(Base_Color=(0.6, 0.5, 0.33, 1), Roughness=0.25, Subsurface_Weight=0.3, Subsurface_Scale=0.004).m; TG = Mat('tongue').set(Base_Color=(0.36, 0.07, 0.07, 1), Roughness=0.25, Subsurface_Weight=0.4, Subsurface_Scale=0.006).m; MT = Mat('mouth').set(Base_Color=(0.05, 0.006, 0.008, 1), Roughness=0.4).m; zt, zb = -5.6, -9.4
            for up in (1, -1):
                for i in range(-3, 4): a = i * 0.27; c = V(math.sin(a) * 2.5, 5.2 + math.cos(a) * 2.7, zt if up > 0 else zb); sculpt('tooth', lambda p, c=c: ellip(p, c, (0.4, 0.32, 0.68)), c - 0.95, c + 0.95, 0.08, TH, I4, 0.01)
            sculpt('tongue', lambda p: ellip(p, (0, 5.4, zb + 0.4), (1.7, 2.6, 0.65)), (-2.4, 2, zb - 1), (2.4, 9, zb + 2), 0.12, TG, I4, 0.01, 1); sculpt('gullet', lambda p: ellip(p, (0, 4.2, -7.4), (3.0, 2.2, 3.2)), (-3.6, 1.6, -12), (3.6, 7, -3), 0.2, MT, I4, 0.01)
        MB = -8.0 - 2.7 * YL; jaw = lambda p: (p[:, 1] > -2) & (p[:, 2] < -3.4 - 0.24 * np.clip(p[:, 1], 0, 9)) & (p[:, 2] > -14 - 2.4 * YL) & ~((np.abs(p[:, 0]) < 3.6) & (p[:, 2] > MB) & (p[:, 1] > 5))
        tag('beard' + variant); p, g = surf(30000, ((-7.5, -2, -14 - 2.4 * YL), (7.5, 11, -3)), jaw, head); tg = np.stack([-p[:, 0] * 0.012, 0.62 + 0 * p[:, 0], -np.ones(len(p))], -1); tg /= np.linalg.norm(tg, axis=-1, keepdims=True); L = 33 - np.abs(p[:, 0]) * 2.0 + (p[:, 1] - 4) * 0.7; strands('beard', grow(p, g, np.maximum(9, L), tg, 20, 0.75, 700, 0.6, 0.66) * 0.01, 0.00036, 0.0001, HW)
        p, g = surf(6500, ((-4.2, 7, -6), (4.2, 11.8, -3.9)), lambda p: (p[:, 1] > 7.4) & (p[:, 2] < -4.0) & (p[:, 2] > -5.6), head); sd = np.sign(p[:, 0] + rng.normal(0, 0.25, len(p))); tg = np.stack([sd * (0.62 + 0.25 * YL), 0.16 + 0 * sd, -0.8 + 0.35 * YL + 0 * sd], -1); tg /= np.linalg.norm(tg, axis=-1, keepdims=True); strands('tache', grow(p, g, 13.5, tg, 16, 0.4, 170, 0.35, 0.74) * 0.01, 0.0004, 0.0001, HW)
        tag('head' + variant); p, g = surf(2600, ((-5.8, 6, 1.4), (5.8, 10.8, 4.4)), lambda p: (np.abs(p[:, 0]) > 0.8) & (np.abs(p[:, 0]) < 5.4) & (np.abs(p[:, 2] - 2.6 - 0.75 * SM_ - (0.2 - 0.52 * SM_) * (np.abs(p[:, 0]) - 1) + 0.03 * (np.abs(p[:, 0]) - 3) ** 2) < 0.6) & (p[:, 1] > 5.4), head); sx = np.sign(p[:, 0]); tg = np.stack([sx * 0.85, 0.35 + 0 * sx, 0.28 - 0.3 * np.clip((np.abs(p[:, 0]) - 3) / 2, 0, 1)], -1); strands('brows', grow(p, g, 3.6, tg, 9, 0.28, 90, 0.9) * 0.01, 0.00038, 0.0001, HB_)
    tag('head'); EY = iris((0.62, 0.3, 0.05), (0.3, 0.11, 0.015))
    for s in (-1, 1): bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.0127); o = bpy.context.object; o.data.materials.append(EY); bpy.ops.object.shade_smooth(); o.matrix_world = T((s * 0.0325, 0.0735, 0.0045)) @ Vector((0, 0, 1)).rotation_difference(Vector((0.05, 1, -0.05))).to_matrix().to_4x4()
    p, g = surf(15000, ((-9, -12, -8), (9, 3, 5)), lambda p: (p[:, 1] < 1.6) & (p[:, 2] < 4.5) & (p[:, 2] > -7), head); tg = np.stack([p[:, 0] * 0.035, -0.25 + 0 * p[:, 0], -np.ones(len(p))], -1); tg /= np.linalg.norm(tg, axis=-1, keepdims=True); strands('hair', grow(p, g, 24.0, tg, 16, 0.6, 520, 0.4, 0.62) * 0.01, 0.00036, 0.0001, HW)
    # ---------- hat ----------
    HT = T((0, -0.012, 0.066)) @ RX(13, 'X'); at = lambda q: HT @ Vector(q)
    brim = lambda u, a: at(((0.098 + 0.185 * u) * 0.92 * math.cos(a), (0.106 + (0.185 - 0.06 * max(0, math.sin(a)) ** 2) * u) * math.sin(a), 0.004 - 0.03 * u + u * u * (0.03 * math.sin(a * 2 + 0.6) + 0.018 * math.sin(a * 5 + 1.1) + 0.03 * math.cos(a) ** 2) + 0.004 * math.sin(a * 9 + u * 7))); cloth_sheet('brim', brim, 16, 120, PU, thick=0.006, inner=LI); edge('brimtrim', brim, 1.0, 0.0038, 240)
    def spine(u): return Vector((0.02 * math.sin(u * 5), -0.02 * u - 0.2 * u ** 2.6, 0.38 * u - 0.13 * u ** 4 - 0.01 * (1 - u) ** 8))
    def cone(u, a): c, c2 = spine(u), spine(min(1, u + 0.01)) if u < 0.99 else spine(1) * 2 - spine(0.99); d = (c2 - c).normalized(); X = Vector((1, 0, 0)); Y = d.cross(X).normalized(); r = 0.112 * (1 - u) ** 0.86 + 0.007; r *= 1 + 0.075 * math.sin(u * 38 + math.sin(a) * 2.2) * min(1, u * 6) * (1 - u * 0.5) + 0.035 * math.sin(a * 3 + u * 9); return at(c + X * math.cos(a) * r * 0.93 + Y * math.sin(a) * r * -1.03)
    cloth_sheet('cone', cone, 60, 72, PU, thick=0.004); band = lambda u, a: cone(0.02 + u * 0.115, a) + (cone(0.02 + u * 0.115, a) - at(spine(0.02 + u * 0.115))).normalized() * 0.0045; cloth_sheet('band', band, 6, 96, LE, thick=0.004); edge('bandt', band, 0.0, 0.0028); edge('bandt', band, 1.0, 0.0028)
    # a gold moth pinned to the band
    def moth_mesh(name, mat, k=1.0):
        fw = [(0.0, 0.004), (0.012, 0.03), (0.034, 0.046), (0.062, 0.05), (0.066, 0.038), (0.052, 0.014), (0.03, 0.0), (0.0, -0.006)]; hw = [(0.0, -0.004), (0.03, -0.004), (0.046, -0.02), (0.042, -0.042), (0.026, -0.052), (0.01, -0.036), (0.0, -0.016)]; out_ = []
        for s in (1, -1):
            vs = [(x * s * k, y * k, 0.0006 * i) for i, w in enumerate((fw, hw)) for x, y in w]; n = len(fw); f = [tuple(range(n)), tuple(range(n, n + len(hw)))]; f = [t[::-1] for t in f] if s < 0 else f; o = mesh(name + 'w', vs, f, mat, smooth=False); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = 0.0012 * k; out_.append(o)
        out_.append(tube(name + 'b', [(0, y * k, 0) for y in np.linspace(0.026, -0.03, 9)], [k * r for r in (0.002, 0.0052, 0.006, 0.0062, 0.0058, 0.005, 0.0042, 0.003, 0.001)], mat, 12)); return out_
    front = band(0.5, math.pi / 2); PM = T(front + Vector((0, 0.006, 0))) @ RX(80, 'X')
    for o in moth_mesh('pin', GD, 0.95): o.matrix_world = PM @ o.matrix_world
    # ---------- robe ----------
    tag('body')
    def torso(p):
        q = np.stack([p[..., 0], np.abs(p[..., 1]), p[..., 2]], -1); d = ellip(p, (0, 0, 1.2), (0.145, 0.185, 0.23)); d = su(d, ellip(p, (0.015, 0, 1.0), (0.155, 0.18, 0.2)), 0.08); d = su(d, ball(q, (0, 0.165, 1.36), 0.068), 0.07); d = su(d, caps(p, (-0.01, 0, 1.38), (0.035, 0, 1.52), 0.07), 0.05); return d + 0.005 * np.sin(q[..., 1] * 62 + p[..., 2] * 4) * np.clip((1.3 - p[..., 2]) * 4, 0, 1)
    sculpt('chest', torso, (-0.25, -0.3, 0.78), (0.25, 0.3, 1.6), 0.006, PD, None, 1, 1)
    def fold(a, u): return 0.5 * math.sin(a * 9 + 1.2 * math.sin(a * 2)) + 0.35 * math.sin(a * 15 + 2 + u * 2) + 0.2 * math.sin(a * 23 + 1)
    mantle = lambda u, a: Vector((0.004 + (0.085 + (0.165 - 0.045 * max(0, math.cos(a)) ** 2) * u ** 0.75) * math.cos(a) * (1 + 0.055 * fold(a, u) * u), (0.088 + 0.235 * u ** 0.62) * math.sin(a) * (1 + 0.045 * fold(a, u) * u), 1.485 - 0.05 * u - 0.225 * u ** 1.9 - 0.03 * u * max(0, math.cos(a)))); cloth_sheet('mantle', mantle, 20, 150, PU, thick=0.006, inner=LI); edge('mtrim', mantle, 1.0, 0.0048, 300); edge('mtrim2', mantle, 0.93, 0.0022, 300)
    collar = lambda u, a: Vector((0.018 + (0.088 + 0.03 * u) * math.cos(a), (0.09 + 0.035 * u) * math.sin(a), 1.47 + 0.075 * u - 0.05 * u * max(0, math.cos(a)) ** 2)); cloth_sheet('collar', collar, 8, 90, PD, thick=0.008); edge('ctrim', collar, 1.0, 0.0034)
    star = lambda r: [(r * (1 if i % 2 == 0 else 0.42) * math.cos(math.pi / 2 + i * math.pi / 5), r * (1 if i % 2 == 0 else 0.42) * math.sin(math.pi / 2 + i * math.pi / 5), 0) for i in range(10)]
    for i in range(46): u, a = 0.35 + 0.5 * rng.random(), rng.uniform(0, 6.28); c = mantle(u, a); n = (mantle(u + 0.01, a) - c).cross(mantle(u, a + 0.02) - c).normalized(); n = -n if n.dot(c - Vector((0, 0, 1.2))) < 0 else n; o = mesh('star', star(rng.uniform(0.005, 0.0105)), [tuple(range(10))], GD, smooth=False); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = 0.0016; o.matrix_world = frame(c + n * 0.0045, n)
    for o in moth_mesh('clasp', GD, 1.05): o.matrix_world = frame(mantle(0.32, 0.0) + Vector((0.012, 0, -0.012)), (0.8, 0, 0.6), (0, 1, 0)) @ RX(0, 'Z') @ o.matrix_world
    tag('skirt'); skirt = lambda u, a: Vector((0.012 + (0.165 + 0.2 * u ** 1.3) * math.cos(a) * (1 + (0.03 + 0.1 * u) * fold(a, u)), (0.188 + 0.2 * u ** 1.3) * math.sin(a) * (1 + (0.03 + 0.1 * u) * fold(a, u)), 1.06 - 1.05 * u)); cloth_sheet('skirt', skirt, 44, 220, PU, thick=0.006, inner=LI); edge('sktrim', skirt, 1.0, 0.008, 400); edge('sktrim', skirt, 0.96, 0.003, 400)
    for i in range(60): u, a = 0.12 + 0.8 * rng.random(), rng.uniform(0, 6.28); c = skirt(u, a); n = (skirt(u + 0.01, a) - c).cross(skirt(u, a + 0.02) - c).normalized(); n = -n if n.x * math.cos(a) + n.y * math.sin(a) < 0 else n; o = mesh('star', star(rng.uniform(0.006, 0.013)), [tuple(range(10))], GD, smooth=False); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = 0.0016; o.matrix_world = frame(c + n * 0.0048, n)
    for k in range(2): tube('rope', [(0.012 + (0.176 + 0.006 * math.cos(a * 40 + k * math.pi)) * math.cos(a), (0.2 + 0.006 * math.cos(a * 40 + k * math.pi)) * math.sin(a), 1.055 + 0.0075 * math.sin(a * 40 + k * math.pi) + 0.012 * math.cos(a)) for a in np.linspace(0, 6.283, 401)[:-1]], 0.0085, GD, 8, None, 1, True)
    for j, (y, l) in enumerate(((0.03, 0.3), (0.055, 0.24))): tube('cord', [(0.2 + 0.012 * math.sin(t * 5), y + 0.01 * t, 1.05 - l * t) for t in np.linspace(0, 1, 24)], 0.0062, GD, 8); q = rng.normal(size=(500, 2)) * 0.0045; e = np.array((0.2 + 0.012 * math.sin(5), y + 0.01, 1.05 - l)); strands('tassel', np.stack([e + np.stack([q[:, 0] * (1 + 2 * t), q[:, 1] * (1 + 2 * t), 0 * q[:, 0] - 0.07 * t], -1) for t in np.linspace(0, 1, 6)], 1), 0.0005, 0.0003, GD)
    box('pouch', (0.05, 0.1, 0.095), LE, T((0.13, -0.165, 0.96)) @ RX(-50, 'Z'), 0.02); box('flap', (0.056, 0.106, 0.045), LE, T((0.133, -0.168, 0.988)) @ RX(-50, 'Z'), 0.014)
    # ---------- arms, each modelled along +z from its own joint ----------
    for i in (0, 1):
        tag('ua%d' % i); sculpt('upper', lambda p: caps(p, (0, 0, 0), (0, 0, UA), 0.068, 0.06) + 0.0045 * np.sin(p[..., 2] * 75 + 3 * np.sin(np.arctan2(p[..., 1], p[..., 0]) * 2)), (-0.1, -0.1, -0.1), (0.1, 0.1, UA + 0.1), 0.006, PU, None, 1, 1)
        tag('fa%d' % i); bell = lambda u, a: Vector(((0.062 + 0.052 * u ** 1.4) * math.cos(a) * (1 + 0.09 * u * fold(a, u)) + 0.02 * u * u, (0.062 + 0.036 * u ** 1.4) * math.sin(a) * (1 + 0.09 * u * fold(a, u)), -0.03 + (FA - 0.005) * u + 0.022 * u * math.cos(a))); cloth_sheet('bell', bell, 24, 110, PU, thick=0.005, inner=LI); edge('cuff', bell, 1.0, 0.0042, 220); edge('cuff', bell, 0.93, 0.002, 220); sculpt('arm', lambda p: caps(p, (0, 0, 0.05), (0, 0, FA + 0.01), 0.036, 0.0265), (-0.05, -0.05, 0), (0.05, 0.05, FA + 0.05), 0.004, SH2, None, 1, 1)
        for zz in (0.17, 0.18, 0.19): tube('wrap', [(0.032 * math.cos(a), 0.032 * math.sin(a), zz + 0.004 * math.sin(a * 2)) for a in np.linspace(0, 6.283, 41)[:-1]], 0.0058, LI, 8, None, 1, True)
    tag('hnd') # open hand: fingers along +z, palm facing +x
    def ohand(p):
        d = su(ellip(p, (0, 0, 0.05), (0.0165, 0.04, 0.047)), caps(p, (0, 0, -0.03), (0, 0, 0.03), 0.026, 0.027), 0.02)
        for f, (y, sp, L) in enumerate(((0.031, 0.2, 0.92), (0.0105, 0.06, 1.05), (-0.0105, -0.07, 1.0), (-0.0305, -0.22, 0.8))):
            c = np.array((0.0, y, 0.088 - abs(f - 1.4) * 0.004)); ang = 0.05 + 0.07 * f; fin = None
            for l, r0, r1, da in ((0.041, 0.0098, 0.0088, 0.3), (0.027, 0.009, 0.0082, 0.36), (0.022, 0.0082, 0.0066, 0.2)): dr = np.array((math.sin(ang), math.sin(sp) * math.cos(ang), math.cos(sp) * math.cos(ang))); e = c + dr * l * L; s_ = caps(p, c, e, r0, r1); s_ = np.minimum(s_, ball(p, c, r0 * 1.07)); fin = s_ if fin is None else su(fin, s_, 0.004); c = e; ang += da
            d = su(d, fin, 0.008)
        th = su(caps(p, (0.006, 0.026, 0.025), (0.022, 0.058, 0.052), 0.0145, 0.011), caps(p, (0.022, 0.058, 0.052), (0.03, 0.073, 0.083), 0.0105, 0.0078), 0.005); return su(d, th, 0.012)
    sculpt('open', ohand, (-0.04, -0.075, -0.06), (0.09, 0.1, 0.2), 0.0019, SH2, None, 1, 1)
    # ---------- staff: the origin sits in the gripping hand ----------
    tag('staff'); r_ = lambda t: 0.0155 + 0.0035 * math.sin(t * 9) + 0.002 * math.sin(t * 31 + 1) + 0.0035 * max(0, t - 0.8) * 5
    pts = [(0.012 * math.sin(z * 5), 0.01 * math.sin(z * 7 + 1), z) for z in np.linspace(-1.0, 0.44, 90)]; c = Vector(pts[-1]); cr = [(c.x + 0.085 - 0.085 * math.cos(a) * (1 - a * 0.06), c.y + 0.004 * a, c.z + 0.105 * math.sin(a) * (1 - a * 0.05)) for a in np.linspace(0.05, 3.6, 40)]; P = pts + cr; tube('staff', P, [r_(i / len(P)) * (1 if i < 95 else 1 - 0.55 * (i - 95) / 35) for i in range(len(P))], WD, 22)
    for i, z in enumerate((-0.35, 0.2, 0.34)): bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.012); o = bpy.context.object; o.scale = (1, 1, 1.7); o.data.materials.append(WD); bpy.ops.object.shade_smooth(); a = i * 2.3; o.location = (0.012 * math.sin(z * 5) + 0.013 * math.cos(a), 0.01 * math.sin(z * 7 + 1) + 0.013 * math.sin(a), z)
    hx = [(0.0195 * math.cos(a) + 0.002, 0.0195 * math.sin(a) + 0.008, -0.14 + a / 6.283 * 0.0095) for a in np.linspace(0, 6.283 * 30, 30 * 18)]; tube('wrap', hx, 0.0045, LE, 8, None, 0.7); lathe('ferrule', [(0.019, -1.02), (0.021, -0.99), (0.02, -0.95), (0.018, -0.94)], IR, 40, None, sub=1); lathe('collar', [(0.02, 0.4), (0.026, 0.405), (0.026, 0.425), (0.02, 0.43)], GD, 40, T((0.01, 0, 0)), sub=1)
    HOOK = Vector(cr[-4]) + Vector((0.0, 0, -0.012)); wl = np.array((0.06, 0.0, -0.045))
    def grip_(p):
        d = su(ellip(p, (0.038, 0.0, 0), (0.024, 0.031, 0.043)), caps(p, (0.042, 0, 0), wl, 0.026, 0.0265), 0.025)
        for f in range(4):
            z = -0.031 + f * 0.0208; pr = None
            for a0, a1, r in ((0.3, 1.35, 0.0108), (1.35, 2.5, 0.0102), (2.5, 3.8, 0.0092)): R = 0.0272; c = caps(p, (R * math.cos(a0), R * math.sin(a0), z), (R * math.cos(a1), R * math.sin(a1), z), r, r * 0.94); pr = c if pr is None else su(pr, c, 0.004)
            d = su(d, pr, 0.0055)
        return su(d, su(caps(p, (0.028, -0.023, 0.018), (-0.004, -0.032, 0.031), 0.0125, 0.0108), caps(p, (-0.004, -0.032, 0.031), (-0.028, -0.016, 0.034), 0.0108, 0.0088), 0.005), 0.008)
    sculpt('grip', grip_, (-0.05, -0.06, -0.09), (0.11, 0.06, 0.07), 0.0019, SH2, None, 1, 1)
    # ---------- lantern: hangs from the origin ----------
    tag('lamp')
    for k, z in enumerate((-0.008, -0.026, -0.044)): tube('link', [(0.0075 * math.cos(a) * (k % 2), 0.0075 * math.cos(a) * (1 - k % 2), z + 0.012 * math.sin(a)) for a in np.linspace(0, 6.283, 25)[:-1]], 0.0018, IR, 8, None, 1, True)
    lathe('roof', [(0.001, -0.052), (0.009, -0.056), (0.012, -0.066), (0.02, -0.072), (0.036, -0.084), (0.062, -0.1), (0.066, -0.105), (0.058, -0.107)], GD, 72, None, sub=1); lathe('vent', [(0.022, -0.069), (0.026, -0.0695), (0.026, -0.076), (0.022, -0.078)], IR, 48, None, sub=1); lathe('base', [(0.052, -0.222), (0.064, -0.224), (0.067, -0.232), (0.06, -0.242), (0.036, -0.25), (0.014, -0.256), (0.008, -0.268), (0.001, -0.272)], GD, 72, None, sub=1); lathe('floor', [(0.001, -0.22), (0.052, -0.221)], IR, 48)
    for k in range(6): a = k * math.pi / 3; tube('post', [((0.052 + 0.006 * math.sin((z + 0.105) / -0.118 * math.pi)) * math.cos(a), (0.052 + 0.006 * math.sin((z + 0.105) / -0.118 * math.pi)) * math.sin(a), z) for z in np.linspace(-0.104, -0.224, 14)], 0.0036, GD, 10)
    for z in (-0.143, -0.186): tube('hoop', [(0.0565 * math.cos(a), 0.0565 * math.sin(a), z) for a in np.linspace(0, 6.283, 73)[:-1]], 0.0021, GD, 8, None, 1, True)
    gl = Mat('glass').set(Base_Color=(1, 0.93, 0.8, 1), Roughness=0.03, Transmission_Weight=1.0, IOR=1.15); lathe('glass', [(0.0465, -0.106), (0.0485, -0.13), (0.049, -0.165), (0.0485, -0.2), (0.0465, -0.222)], gl.m, 64, None, sub=1); lathe('candle', [(0.0, -0.186), (0.013, -0.187), (0.0145, -0.19), (0.0145, -0.221)], Mat('wax').set(Base_Color=(0.8, 0.62, 0.36, 1), Roughness=0.5, Subsurface_Weight=0.6, Subsurface_Scale=0.02).m, 32, None, sub=1)
    tag('flame'); fm = bpy.data.materials.new('fire'); fm.use_nodes = True; t = fm.node_tree; t.nodes.clear(); em = t.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (1, 0.46, 0.1, 1); em.inputs[1].default_value = 38; ou = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(em.outputs[0], ou.inputs[0]); lathe('flame', [(0.0005, 0.0), (0.0065, 0.006), (0.0095, 0.015), (0.0085, 0.027), (0.0045, 0.042), (0.0005, 0.056)], fm, 32, None, sub=1)
    tag('end'); names = {}; 
    for g, obs in groups.items():
        if g in ('none', 'end'): continue
        e = bpy.data.objects.new('E_' + g, None); bpy.context.scene.collection.objects.link(e); e.rotation_mode = 'QUATERNION'; names[g] = (e.name, [o.name for o in obs])
        for o in obs: o.parent = e
    pickle.dump(dict(names=names, HOOK=list(HOOK)), open(CACHE + '.pkl', 'wb')); bpy.ops.wm.save_as_mainfile(filepath=CACHE + '.blend', compress=False); print('built', round(time.time() - T0), 's', {g: len(v[1]) for g, v in names.items()})
if not os.path.exists(CACHE + '.blend'): build(); clear()
bpy.ops.wm.open_mainfile(filepath=CACHE + '.blend'); D_ = pickle.load(open(CACHE + '.pkl', 'rb')); E = {g: bpy.data.objects[n] for g, (n, _) in D_['names'].items()}; PARTS = {g: [bpy.data.objects[n] for n in v] for g, (_, v) in D_['names'].items()}; HOOK = Vector(D_['HOOK']); print('ready', round(time.time() - T0), 's')
exec(open(os.path.join(HERE, 'moth_moves.py')).read())
