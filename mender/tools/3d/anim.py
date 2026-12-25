# Rigged Odo: builds the model once, then moves body, head, beard, arms and hammer through a swing with real motion blur.
# Usage: anim.py bash|gate outdir width samples [first last [step]]
import sys, time, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) or '.'); from kit3d import *
T0 = time.time(); move, outdir, res, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(outdir, exist_ok=True); clear()
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'odo_rig')
def elbow(a, b, l1, l2, pole): d = b - a; L = min(d.length, l1 + l2 - 1e-3); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x)); u = d.normalized(); pv = Vector(pole); pv = (pv - u * pv.dot(u)).normalized(); return a + u * x + pv * h
if os.path.exists(CACHE + '.blend'):
    import pickle; bpy.ops.wm.open_mainfile(filepath=CACHE + '.blend'); d_ = pickle.load(open(CACHE + '.pkl', 'rb')); ob_ = bpy.data.objects; E = {g: (ob_[n], k) for g, (n, k) in d_['E'].items()}; groups = {g: [ob_[n] for n in v] for g, v in d_['groups'].items()}; BP = Vector(d_['BP']); SH = [Vector(q) for q in d_['SH']]; HA, HB = Vector(d_['HA']), Vector(d_['HB']); POSE = dict(grips=(0.12, 0.36)); print('rig loaded', round(time.time() - T0), 's')
else:
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'odo.py')).read()
    groups = {}; cur = ['body']; seen = set()
    def tag(name):
        for o in bpy.context.scene.objects:
            if o.name in seen: continue
            seen.add(o.name); g = cur[0]
            if g.startswith('head') and o.name.split('.')[0] in ('beard', 'braid', 'ring'): g = 'beard' + g[4:]
            groups.setdefault(g, []).append(o)
        cur[0] = name
    POSE = dict(lean=0, twist=0, head=(0, 0), HA=(0.2, -0.05, 1.05), HB=(0.72, -0.05, 1.79), grips=(0.12, 0.36), poles=((0, 1, -0.7), (-0.15, -1, -0.75)), yell=1, shield=None, cam=(2, 0, 1.3), look=(0, 0, 1.4), lens=40)
    part = lambda a, b: src[src.index(a):src.index(b)]
    exec(part("ST, DK, GD =", "# ---------- head:")); headsrc = part("# ---------- head:", "# ---------- helmet"); 
    for v, y in (('A', 0.3), ('B', 1.0)): tag('head' + v); YL = y; POSE['yell'] = y; exec(headsrc)
    tag('head'); exec(part("# ---------- helmet", "# ---------- torso")); tag('body'); exec(part("# ---------- torso", "# ---------- arms"))
    arms = part("# ---------- arms", "# ---------- fur over").replace("    sculpt('sleeve'", "    tag('ua%d' % i); REST['ua%d' % i] = frame(sh, ua, pole_(pole, ua)); REST['fa%d' % i] = frame(el, fa, pole_(pole, fa))\n    sculpt('sleeve'").replace("    G = LEAN @ frame(el, fa, ua); lathe('elbow'", "    tag('fa%d' % i); G = LEAN @ frame(el, fa, ua); lathe('elbow'").replace("    # gloved hand closed", "    tube('gaunt', [el + fa * 0.17, el + fa * 0.23, wr, wr + fa * 0.035, wr + fa * 0.062], [0.045, 0.043, 0.039, 0.035, 0.022], LE2, 28, LEAN)\n    tag('ham')\n    # gloved hand closed").replace("d = su(d, caps(p, wl, fl, 0.034, 0.036), 0.02)", "d = su(d, ball(p, wl, 0.036), 0.02)")
    REST = {}; pole_ = lambda p, d: Vector(p); exec(arms); tag('body'); exec(part("# ---------- fur over", "# ---------- hammer")); tag('ham'); exec(part("# ---------- hammer", "if SHD:")); REST['ham'] = HF.copy(); REST['head'] = HM.copy(); REST['body'] = Matrix.Identity(4); BP = Vector((0, 0.075, -0.09)); REST['beard'] = HM @ Matrix.Translation(BP)
    # ---------- legs: heavy trousers and fur-topped boots, planted ----------
    tag('legs'); TR = cloth('trousers', (0.035, 0.022, 0.016), (0.08, 0.05, 0.034))
    for s in (-1, 1):
        hip, kn, an = V(0, s * 0.12, 0.9), V(0.13 if s < 0 else 0.2, s * 0.25, 0.5), V(-0.06 if s < 0 else 0.1, s * 0.3, 0.13); sculpt('leg', lambda p: su(caps(p, hip, kn, 0.125, 0.09), caps(p, kn, an, 0.088, 0.066), 0.05) + 0.004 * np.sin(p[..., 2] * 70 + p[..., 0] * 20), np.minimum(np.minimum(hip, kn), an) - 0.15, np.maximum(np.maximum(hip, kn), an) + 0.15, 0.009, TR, None, 1, 2)
        sculpt('boot', lambda p: np.maximum(su(caps(p, an + V(0, 0, 0.17), an + V(-0.01, 0, -0.03), 0.088, 0.075), ellip(p, an + V(0.085, s * 0.02, -0.07), (0.17, 0.075, 0.072)), 0.05), -(p[..., 2])), an - V(0.16, 0.16, 0.16), an + V(0.3, 0.16, 0.32), 0.007, LE, None, 1, 1)
        for z in (0.02, 0.1): tube('bstrap', [(an[0] + 0.092 * math.cos(a), an[1] + 0.092 * math.sin(a), an[2] + z) for a in np.linspace(0, 6.283, 41)[:-1]], 0.012, LE2, 10, None, 0.5, True)
        top = an + V(0, 0, 0.19); a, h_ = rng.uniform(0, 6.28, 2600), rng.uniform(-0.03, 0.03, 2600); n_ = np.stack([np.cos(a), np.sin(a), 0 * a], -1); p_ = top + n_ * 0.085 + np.stack([0 * a, 0 * a, h_], -1); tg = n_ * 0.35 + np.array((0, 0, -0.9)); strands('bootfur', grow(p_ * 100, n_, 5.5, tg / np.linalg.norm(tg, axis=-1, keepdims=True), 8, 0.35, 260, 0.9) * 0.01, 0.0005, 0.00012, bpy.data.materials['fur'])
    tag('none')
    E = {}
    for g, obs in groups.items():
        key = {'headA': 'head', 'headB': 'head', 'beardA': 'beard', 'beardB': 'beard'}.get(g, g)
        if key not in REST: continue
        e = bpy.data.objects.new('E_' + g, None); bpy.context.scene.collection.objects.link(e); e.rotation_mode = 'QUATERNION'; E[g] = (e, key); inv = REST[key].inverted()
        for o in obs: M0 = o.matrix_world.copy() if o.parent is None else None; o.parent = e; o.matrix_parent_inverse = inv
    import pickle
    pickle.dump(dict(E={g: (e.name, k) for g, (e, k) in E.items()}, groups={g: [o.name for o in v] for g, v in groups.items()}, REST={k: [list(r) for r in m] for k, m in REST.items()}, BP=list(BP), SH=[list(q) for q in SH], HA=list(HA), HB=list(HB)), open(CACHE + '.pkl', 'wb')); bpy.ops.wm.save_as_mainfile(filepath=CACHE + '.blend', compress=False)
    print('rigged', round(time.time() - T0), 's', {k: len(v) for k, v in groups.items()})

# ---------- the swing ----------
v3 = lambda *a: np.array(a, float)
KEYS = {
 'idle': dict(N=(0, 1, 0.3), roar=99, cut=99, keys=[(t, 2, -10, 0, 2, (0.29, -0.05, 1.16), (0.16, -0.5, 0.86), (0, 0, 0), (4.6, -1.75, 1.3), (0.06, -0.06, 1.06), 62) for t in (0, 15, 30)]),
 'bash': dict(N=(-0.25, 0.1, 1), roar=11, cut=19, keys=[ # time, lean, twist, head pitch, head turn, grip centre, haft direction, hips, camera, look, lens
    (0, -3, -54, -4, 46, (0.29, -0.13, 1.44), (-0.32, -0.5, 0.8), (0, 0, 0), (2.35, 0.05, 1.42), (0.05, -0.02, 1.5), 46),
    (10, -8, -76, -3, 60, (0.25, -0.2, 1.42), (-0.74, -0.5, 0.52), (-0.07, 0, -0.03), (2.15, 0.02, 1.42), (0.03, 0.0, 1.5), 47),
    (12.5, -2, -58, -6, 50, (0.29, -0.27, 1.4), (-0.56, -0.8, 0.26), (0.0, 0, -0.05), (2.1, -0.02, 1.4), (0.08, -0.05, 1.48), 43),
    (14.5, 7, -28, -10, 26, (0.37, -0.28, 1.4), (-0.12, -0.98, 0.12), (0.1, 0, -0.07), (2.0, -0.14, 1.38), (0.25, -0.2, 1.44), 36),
    (16, 12, -6, -13, 8, (0.44, -0.18, 1.4), (0.22, -0.96, 0.12), (0.18, 0, -0.08), (1.85, -0.34, 1.38), (0.45, -0.42, 1.42), 30),
    (17.5, 15, 8, -15, -6, (0.48, -0.08, 1.4), (0.42, -0.9, 0.12), (0.24, 0, -0.08), (1.72, -0.52, 1.38), (0.7, -0.62, 1.4), 27),
    (19, 19, 10, -17, -4, (0.44, 0.16, 1.36), (0.42, 0.9, 0.05), (0.26, 0, -0.08), (2.35, 0.06, 1.2), (0.3, 0.27, 1.42), 35),
    (23, 15, 22, -16, -14, (0.4, 0.24, 1.37), (0.12, 0.98, 0.16), (0.24, 0, -0.06), (2.27, 0.05, 1.2), (0.3, 0.28, 1.43), 36),
    (30, 13, 25, -15, -17, (0.39, 0.25, 1.37), (0.05, 0.98, 0.2), (0.23, 0, -0.05), (2.16, 0.03, 1.21), (0.3, 0.27, 1.45), 37)]),
 'gate': dict(N=(0, 1, 0), roar=9, cut=99, keys=[
    (0, -4, -22, -8, -6, (0.24, 0.0, 1.72), (-0.35, 0.05, 0.93), (0, 0, 0), (2.5, -1.35, 0.95), (0.08, 0, 1.66), 45),
    (9, -15, -24, 0, -6, (0.1, 0.0, 1.8), (-0.86, 0.05, 0.5), (-0.05, 0, -0.04), (2.4, -1.3, 0.85), (0.03, 0, 1.62), 47),
    (12, -4, -22, -6, -6, (0.3, 0.0, 1.84), (-0.1, 0.0, 1), (0.0, 0, -0.03), (2.35, -1.28, 0.75), (0.18, -0.02, 1.55), 40),
    (14, 18, -20, -16, -6, (0.52, 0.0, 1.62), (0.75, 0, 0.66), (0.08, 0, -0.08), (2.4, -1.33, 0.7), (0.47, -0.13, 1.08), 31),
    (15.5, 42, -18, -30, -8, (0.5, 0.0, 1.36), (0.95, 0, 0.12), (0.12, 0, -0.17), (2.5, -1.37, 0.66), (0.6, -0.2, 0.6), 29),
    (16.5, 50, -18, -36, -8, (0.46, 0.0, 1.3), (0.97, 0, -0.06), (0.12, 0, -0.22), (2.52, -1.38, 0.66), (0.62, -0.21, 0.55), 30),
    (19, 50, -18, -35, -8, (0.46, 0.0, 1.3), (0.97, 0, -0.06), (0.12, 0, -0.22), (2.52, -1.38, 0.66), (0.6, -0.2, 0.57), 30),
    (30, 50, -18, -41, -11, (0.46, 0.0, 1.3), (0.97, 0, -0.06), (0.12, 0, -0.22), (2.36, -1.28, 0.66), (0.56, -0.18, 0.6), 31)])}[move]
K = KEYS['keys']; tm = [k[0] for k in K]; flat = np.array([[*k[1:5], *k[5], *k[6], *k[7], *k[8], *k[9], k[10]] for k in K], float)
def at(t): # smooth through the keys, never overshooting; a cut starts a new shot
    c = KEYS['cut']; idx = [i for i, q in enumerate(tm) if (q >= c) == (t >= c - 0.75)]; T, F = np.array(tm)[idx], flat[idx]; t = min(max(t, T[0]), T[-1]); i = min(int(np.searchsorted(T, t, 'right')) - 1, len(T) - 2); h = T[i + 1] - T[i]; u = (t - T[i]) / h; d = np.diff(F, axis=0) / np.diff(T)[:, None]
    def sl(j):
        if j == 0 or j == len(T) - 1: return d[0 if j == 0 else -1] * (0.0 if j == 0 or c > 90 or t >= c else 1.0)
        a, b = d[j - 1], d[j]; return np.where(a * b > 0, 2 * a * b / (a + b + 1e-12 * np.sign(a + b + 1e-30)), 0)
    a, b = F[i], F[i + 1]; return (2 * u ** 3 - 3 * u ** 2 + 1) * a + (u ** 3 - 2 * u ** 2 + u) * h * sl(i) + (-2 * u ** 3 + 3 * u ** 2) * b + (u ** 3 - u ** 2) * h * sl(i + 1)
SWAP = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
def solve(t):
    f = at(t); lean, tw, h0, h1 = f[:4]; C, D, hp = Vector(f[4:7]), Vector(f[7:10]).normalized(), Vector(f[10:13]); L = Matrix.Translation(hp) @ Matrix.Translation((0, 0, 0.95)) @ Matrix.Rotation(math.radians(tw), 4, 'Z') @ Matrix.Rotation(math.radians(lean), 4, 'Y') @ Matrix.Translation((0, 0, -0.95))
    out_ = {'body': L, 'head': L @ Matrix.Translation((0.105, 0, 1.6)) @ Matrix.Rotation(math.radians(h0), 4, 'Y') @ Matrix.Rotation(math.radians(h1), 4, 'Z') @ Matrix.Scale(1.16, 4) @ SWAP}; HA_ = C - D * 0.24; X = Vector(KEYS['N']).cross(D); HF_ = frame(HA_, D, X); out_['ham'] = L @ HF_
    for i in (0, 1):
        hd = HA_ + D * POSE['grips'][i]; sh = SH[i].copy(); sh.x += 0.05 * max(0, min(1, hd.x * 2)); wr = hd + (sh - hd).normalized() * 0.055; d = (wr - sh).length
        if d > 0.555: sh += (wr - sh).normalized() * (d - 0.555) # the shoulder follows the reach
        cross = max(0, min(1, (15.5 - t) / 2.5)) if move == 'bash' and i == 0 else 0; pole = Vector((-0.1, 1 if i == 0 else -1, -0.75)).lerp(Vector((1.0, 0.25, -0.5)), cross); el = elbow(sh, wr, 0.3, 0.27, pole); ua, fa = (el - sh).normalized(), (wr - el).normalized(); out_['ua%d' % i] = L @ frame(sh, ua, pole); out_['fa%d' % i] = L @ frame(el, fa, pole)
    return out_, f
pole_ = None
if move == 'bash': # the camera flies in to meet the hammer: at the blow its face fills the lens
    for j, dist in ((5, 0.17),):
        M, _ = solve(tm[j]); hl = (HB - HA).length; P_ = M['ham'] @ Vector((0.17, 0, hl)); P0_ = M['ham'] @ Vector((0, 0, hl)); n_ = (P_ - P0_).normalized(); flat[j][13:16] = P_ + n_ * dist; flat[j][16:19] = P0_; flat[j][19] = 26; print('blow', [round(q, 2) for q in P_])
    a_, b_ = flat[3].copy(), flat[5].copy(); flat[4][13:20] = a_[13:20] * 0.5 + b_[13:20] * 0.5
FR = range(0, 31); prev = Vector((0, 0, 0)); vel = Vector((0, 0, 0))
for f in np.arange(-1, 32, 1.0): # beard lags behind the head
    M, F = solve(f); q = M['head'] @ BP
    if f == -1 or abs(f - KEYS['cut']) < 0.5: prev = q; vel = Vector((0, 0, 0))
    vel = vel * 0.55 + (q - prev) * 0.45; prev = q; loc = (M['head'].to_3x3().inverted() @ vel) * 1; ax = max(-0.5, min(0.5, loc.y * 5.5)), max(-0.5, min(0.5, loc.x * 5.5)); M['beard'] = M['head'] @ Matrix.Translation(BP) @ Matrix.Rotation(ax[0], 4, 'X') @ Matrix.Rotation(-ax[1], 4, 'Y')
    for g, (e, key) in E.items():
        l, r, s = M[key].decompose(); 
        if e.animation_data and e.rotation_quaternion.dot(r) < 0: r.negate()
        e.location, e.rotation_quaternion, e.scale = l, r, s
        for p in ('location', 'rotation_quaternion', 'scale'): e.keyframe_insert(p, frame=int(f) + 1)
def layers(ob):
    a = ob.animation_data.action
    try: return a.fcurves
    except AttributeError: return [c for l in a.layers for st in l.strips for b in st.channelbags for c in b.fcurves]
studio((2, 0, 1.3), (0, 0, 1.4), 40, (res, int(res * (1.25 if move == 'idle' else 0.62))), spp, rimw=460, keyw=300); s = bpy.context.scene; cam = s.camera
for f in np.arange(-1, 32, 1.0):
    F = at(f); c, l = Vector(F[13:16]), Vector(F[16:19]); cam.location = c; cam.rotation_mode = 'QUATERNION'; r = (l - c).to_track_quat('-Z', 'Y'); 
    if f > -1 and cam.rotation_quaternion.dot(r) < 0: r.negate()
    cam.rotation_quaternion = r; cam.data.lens = F[19]; cam.keyframe_insert('location', frame=int(f) + 1); cam.keyframe_insert('rotation_quaternion', frame=int(f) + 1); cam.data.keyframe_insert('lens', frame=int(f) + 1)
for ob in [e for e, _ in E.values()] + [cam, cam.data]:
    for c in layers(ob):
        for k in c.keyframe_points: k.interpolation = 'CONSTANT' if abs(k.co[0] - (KEYS['cut'])) < 0.5 and KEYS['cut'] < 90 else 'LINEAR'
if move == 'gate': # flagstones, and the rubble thrown up where the hammer lands
    SG = Mat('stone'); a_ = SG.noise(3, 10, 0.65); b_ = SG.noise(24, 8, 0.7); SG.col(SG.mix(SG.cavity(0.05), (0.012, 0.01, 0.012), SG.ramp(a_, (0.3, (0.07, 0.062, 0.066)), (0.7, (0.2, 0.18, 0.175))))).rough(SG.ramp(b_, (0.3, g3(0.5)), (0.7, g3(0.85)))); SG.bump((a_, 0.5, 0.03), (b_, 0.6, 0.008))
    # the floor dissolves into the dark away from the blow
    tr = SG.n('ShaderNodeBsdfTransparent'); mx = SG.n('ShaderNodeMixShader'); ge = SG.n('ShaderNodeNewGeometry'); dv = SG.n('ShaderNodeVectorMath', operation='DISTANCE'); dv.inputs[1].default_value = (0.75, -0.15, 0); SG.l(ge.outputs['Position'], dv.inputs[0]); mt = SG.n('ShaderNodeMath', operation='DIVIDE'); mt.inputs[1].default_value = 4.0; SG.l(dv.outputs['Value'], mt.inputs[0]); SG.l(SG.ramp(mt.outputs[0], (0.24, (1, 1, 1)), (0.68, (0, 0, 0))), mx.inputs[0]); outp = next(n for n in SG.t.nodes if n.type == 'OUTPUT_MATERIAL'); SG.l(tr.outputs[0], mx.inputs[1]); SG.l(SG.b.outputs[0], mx.inputs[2]); SG.l(mx.outputs[0], outp.inputs[0])
    M, _ = solve(16.5); hit = M['ham'] @ Vector((0.17, 0, (HB - HA).length)); print('hammer lands at', [round(q, 2) for q in hit]); top = hit.z - 0.02
    s.cycles.transparent_max_bounces = 64
    for i in range(-9, 6):
        for j in range(-9, 9):
            x, y = i * 0.46 + (j % 2) * 0.23, j * 0.4
            if math.hypot(x - 0.75, y + 0.15) > 2.75: continue
            d = math.hypot(x - hit.x, y - hit.y); tilt = 0.32 * max(0, 1 - d / 0.75); o = box('slab', (0.45, 0.39, 0.12), SG.m, Matrix.Translation((x, y, -0.06)), 0.012); n = Vector((y - hit.y, hit.x - x, 0)); n = n.normalized() if n.length > 1e-3 else Vector((1, 0, 0)); o.rotation_mode = 'QUATERNION'; q0 = o.rotation_quaternion.copy(); o.keyframe_insert('rotation_quaternion', frame=17); o.keyframe_insert('location', frame=17); from mathutils import Quaternion; o.rotation_quaternion = Quaternion(n, tilt); o.location.z += -0.05 * max(0, 1 - d / 0.4) + 0.035 * max(0, 1 - abs(d - 0.6) / 0.3); o.keyframe_insert('rotation_quaternion', frame=19); o.keyframe_insert('location', frame=19)
    for i in range(95):
        r0 = 0.007 + 0.034 * rng.random() ** 2.2 + (0.022 if i % 12 == 0 else 0); pts = rng.normal(size=(14, 3)); pts /= np.linalg.norm(pts, axis=1, keepdims=True); sculpt('rock', lambda p: np.max(np.stack([(p @ k) - r0 * w_ for k, w_ in zip(pts, 0.7 + 0.35 * rng.random(14))], -1), -1), (-r0 * 1.7,) * 3, (r0 * 1.7,) * 3, r0 / 7, SG.m); o = bpy.context.scene.objects[-1]; a = rng.uniform(0, 6.28); sp = rng.uniform(1.2, 4.6); vz = rng.uniform(1.0, 4.6) * (1.25 if r0 < 0.02 else 0.75); p0 = Vector((hit.x + math.cos(a) * 0.1, hit.y + math.sin(a) * 0.1, 0.0)); w = rng.uniform(-9, 9, 3)
        for f in range(16, 32): tt = max(0, (f - 16.5) / 24 * 0.62); z = p0.z + vz * tt - 4.9 * tt * tt * 1.6; o.location = (p0.x + math.cos(a) * sp * tt, p0.y + math.sin(a) * sp * tt, max(-0.12 if tt == 0 else r0 * 0.4, z)); o.rotation_euler = [q * tt for q in w]; o.keyframe_insert('location', frame=f + 1); o.keyframe_insert('rotation_euler', frame=f + 1)
    for l in [o for o in s.objects if o.type == 'LIGHT']: l.data.energy *= 1.15
s.render.use_motion_blur = True; s.render.motion_blur_shutter = 0.55
args = [int(a) for a in sys.argv[5:]]; a, b, st = (args + [0, 30, 1][len(args):])[:3]
A, B = [o for g in ('headA', 'beardA') for o in groups[g]], [o for g in ('headB', 'beardB') for o in groups[g]]
for f in range(a, b + 1, st):
    roar = f >= KEYS['roar']
    for o in A: o.hide_render = roar
    for o in B: o.hide_render = not roar
    s.render.use_motion_blur = move != 'idle' and not (move == 'bash' and f in (18, 19)); s.frame_set(f + 1); t = time.time(); render(os.path.join(outdir, '%02d.png' % f)); print('frame', f, round(time.time() - t, 1), 's', flush=True)
