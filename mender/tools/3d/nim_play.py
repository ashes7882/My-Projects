# Turns Nim's keys into motion and renders.
K = np.array(MOVES['keys'], float); tm, FL = K[:, 0], K[:, 1:]
def at(t):
    t = min(max(t, tm[0]), tm[-1]); i = min(int(np.searchsorted(tm, t, 'right')) - 1, len(tm) - 2); h = tm[i + 1] - tm[i]; u = (t - tm[i]) / h; d = np.diff(FL, axis=0) / np.diff(tm)[:, None]
    def sl(j):
        if j == 0 or j == len(tm) - 1: return d[0] * 0
        a, b = d[j - 1], d[j]; return np.where(a * b > 0, 2 * a * b / (a + b + 1e-12 * np.sign(a + b + 1e-30)), 0)
    a, b = FL[i], FL[i + 1]; return (2 * u ** 3 - 3 * u ** 2 + 1) * a + (u ** 3 - 2 * u ** 2 + u) * h * sl(i) + (-2 * u ** 3 + 3 * u ** 2) * b + (u ** 3 - u ** 2) * h * sl(i + 1)
def elbow(a, b, l1, l2, pole): d = b - a; L = min(d.length, l1 + l2 - 1e-3); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x)); u = d.normalized(); pv = Vector(pole); pv = (pv - u * pv.dot(u)).normalized(); return a + u * x + pv * h
def solve(t):
    f = at(t); hp = Vector(f[15:18]) if 0 else Vector(f[15:18]); B = T(hp) @ T((0, 0, 0.95)) @ RX(f[1], 'Z') @ RX(f[0], 'Y') @ T((0, 0, -0.95)); M = {'body': B}; M['head'] = B @ T(NECK) @ RX(f[3], 'Z') @ RX(f[2], 'Y') @ RX(f[4], 'X') @ T((0.028, 0, 0.115)) @ Matrix.Scale(HS, 4)
    for i, (w, ro, be) in enumerate(((f[5:8], f[11], f[12]), (f[8:11], f[13], f[14]))):
        sh = B @ SH[i]; hd = Vector(w); d = (hd - sh).length
        if d > UA + FA - 0.012: hd = sh + (hd - sh).normalized() * (UA + FA - 0.012)
        pole = B.to_3x3() @ Vector((-0.55, 0.75 if i == 0 else -0.75, -0.6)); el = elbow(sh, hd, UA, FA, pole); ua, fa = (el - sh).normalized(), (hd - el).normalized(); M['ua%d' % i] = frame(sh, ua, pole); M['fa%d' % i] = frame(el, fa, Vector((0, 0, -1))); H_ = M['fa%d' % i] @ T((0, 0, FA)) @ RX(ro, 'Z') @ RX(be, 'Y'); M['hl' if i == 0 else 'hr'] = H_; M['gl' if i == 0 else 'gr'] = H_
    M['jar'] = M['gl' if MOVES.get('jar') == 2 else 'gr'] @ T((0.034 * 0.9, 0, 0.086 * 0.9)) @ RX(90 if MOVES.get('jar') == 2 else -90, 'X') @ T((0, 0, -0.014)); M['fly'] = M['jar'] @ T((0, 0, 0.0)); return M, f
def key(ob, M, f):
    l, r, c = M.decompose()
    if ob.animation_data and ob.rotation_quaternion.dot(r) < 0: r.negate()
    ob.location, ob.rotation_quaternion, ob.scale = l, r, c; [ob.keyframe_insert(p, frame=f) for p in ('location', 'rotation_quaternion', 'scale')]
N = MOVES['n']; LAMP = bpy.data.lights.new('lamp', 'POINT'); LAMP.color = (1, 0.55, 0.18); LAMP.shadow_soft_size = 0.03; LO = link(bpy.data.objects.new('lamp', LAMP)); [setattr(o, 'visible_shadow', False) for o in PARTS['jar'] + PARTS['fly']]; TRK = {}
for n_ in [n for o in PARTS['jar'] for sl_ in o.material_slots for n in sl_.material.node_tree.nodes if n.type == 'EMISSION']: n_.inputs[1].default_value = 1.7; n_.inputs[0].default_value = (1, 0.36, 0.05, 1)
for f in range(-1, N + 2):
    M, F = solve(f)
    if 'warp' in MOVES: MOVES['warp'](f, M)
    for g, e in E.items(): b = 'head' if g.startswith('head') else g; (key(e, M[b], f + 1) if b in M else None)
    TRK[f] = M['jar'].translation.copy(); LO.location = TRK[f]; LO.keyframe_insert('location', frame=f + 1); LAMP.energy = 2.6 * max(0.02, F[18]) ** 1.2; LAMP.keyframe_insert('energy', frame=f + 1)
studio((2, 0, 1.3), (0, 0, 1.2), 40, (res, int(res * MOVES.get('tall', 0.62))), spp, rimw=MOVES.get('rim', 300), keyw=MOVES.get('keyw', 185), key=(1.0, 0.9, 0.8), rim=(0.4, 0.75, 1.0)); cam = s.camera; cam.rotation_mode = 'QUATERNION'
for f in range(-1, N + 2):
    F = at(f); c, l = Vector(F[19:22]), Vector(F[22:25]); r = (l - c).to_track_quat('-Z', 'Y')
    if f > -1 and cam.rotation_quaternion.dot(r) < 0: r.negate()
    cam.location, cam.rotation_quaternion, cam.data.lens = c, r, F[25]; cam.keyframe_insert('location', frame=f + 1); cam.keyframe_insert('rotation_quaternion', frame=f + 1); cam.data.keyframe_insert('lens', frame=f + 1)
from bpy_extras.object_utils import world_to_camera_view as w2c; import json; tr_ = []
for f in range(N): s.frame_set(f + 1); bpy.context.view_layer.update(); q = w2c(s, cam, TRK[f]); tr_.append([round(q.x, 3), round(1 - q.y, 3)])
json.dump(tr_, open(os.path.join(outdir, 'track.json'), 'w'))
if 'extra' in MOVES: MOVES['extra']()
for ac in bpy.data.actions:
    for lay in ac.layers:
        for st_ in lay.strips:
            for cb in st_.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
s.render.use_motion_blur = N > 1; s.render.motion_blur_shutter = MOVES.get('shut', 0.5); a, b, st = (ARGS + [0, N - 1, 1][len(ARGS):])[:3]
for f in range(a, b + 1, st):
    v, hd = MOVES['face'](f), MOVES['hands'](f)
    for g, obs in PARTS.items():
        hide = g in ('headA', 'headB', 'headC') and g[-1] != v or g in ('hl', 'hr', 'gl', 'gr') and g not in hd or g == 'jar' and not MOVES.get('jaron', lambda f: MOVES.get('jar', 0))(f) or g == 'fly' and not MOVES.get('flyon', lambda f: 0)(f)
        for o in obs: o.hide_render = bool(hide)
    s.render.use_motion_blur = N > 1 and f not in MOVES.get('sharp', ()); s.frame_set(f + 1); print('jar', [(o.name, [round(x, 2) for x in o.matrix_world.translation], [round(x, 2) for x in o.dimensions], o.hide_render) for o in PARTS['jar']][:2]) if f == a else None; t0 = time.time(); render(os.path.join(outdir, '%02d.png' % f)); print('frame', f, round(time.time() - t0, 1), 's', flush=True)
