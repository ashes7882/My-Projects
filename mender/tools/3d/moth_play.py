# Turns keys into motion, moves the rig, and renders.
K = MOVES['keys']; tm = np.array([k[0] for k in K], float); FL = np.array([[*k[1:5], *k[5], *k[6], *k[7], k[8], k[9], *k[10], k[11], *k[12], *k[13], k[14]] for k in K], float)
def at(t):
    t = min(max(t, tm[0]), tm[-1]); i = min(int(np.searchsorted(tm, t, 'right')) - 1, len(tm) - 2); h = tm[i + 1] - tm[i]; u = (t - tm[i]) / h; d = np.diff(FL, axis=0) / np.diff(tm)[:, None]
    def sl(j):
        if j == 0 or j == len(tm) - 1: return d[0] * 0
        a, b = d[j - 1], d[j]; return np.where(a * b > 0, 2 * a * b / (a + b + 1e-12 * np.sign(a + b + 1e-30)), 0)
    a, b = FL[i], FL[i + 1]; return (2 * u ** 3 - 3 * u ** 2 + 1) * a + (u ** 3 - 2 * u ** 2 + u) * h * sl(i) + (-2 * u ** 3 + 3 * u ** 2) * b + (u ** 3 - u ** 2) * h * sl(i + 1)
def solve(t):
    f = at(t); C, D, R, hp = Vector(f[4:7]), Vector(f[7:10]).normalized(), Vector(f[10:13]), Vector(f[15:18]); L = T(hp) @ T((0, 0, 1.0)) @ RX(f[1], 'Z') @ RX(f[0], 'Y') @ T((0, 0, -1.0)); M = {'body': L, 'skirt': T(hp * 0.8) @ T((0, 0, 1.0)) @ RX(f[1] * 0.7, 'Z') @ RX(f[0] * 0.35, 'Y') @ T((0, 0, -1.0))}
    M['head'] = L @ T((0.105, 0, 1.61)) @ RX(f[2], 'Y') @ RX(f[3], 'Z') @ Matrix.Scale(HS, 4) @ SWAP
    # hands and staff are placed in the world, so the lantern goes exactly where it is sent
    hk = Vector(MOVES['hook']); M['staff'] = frame(C, D, hk); Li = L.copy()
    for i, hd in ((0, C + M['staff'].to_3x3() @ Vector((0.05, 0, -0.04))), (1, R)):
        sh = Li @ SH[i]; d = (hd - sh).length
        if d > UA + FA - 0.015: sh = sh + (hd - sh).normalized() * (d - (UA + FA - 0.015))
        pole = Vector((-0.35, 0.8 if i == 0 else -0.8, -0.8)); el = elbow(sh, hd, UA, FA, pole); ua, fa = (el - sh).normalized(), (hd - el).normalized(); M['ua%d' % i] = frame(sh, ua, pole); M['fa%d' % i] = frame(el, fa, Vector((0, 0, -1)))
    M['hnd'] = M['fa1'] @ T((0, 0, FA)) @ RX(f[13], 'Z') @ RX(f[14], 'Y'); M['lamp'] = T(M['staff'] @ HOOK); return M, f
def key(ob, M, f, sc=True):
    l, r, sc_ = M.decompose(); 
    if ob.animation_data and ob.rotation_quaternion.dot(r) < 0: r.negate()
    ob.location, ob.rotation_quaternion, ob.scale = l, r, sc_
    for p in ('location', 'rotation_quaternion', 'scale'): ob.keyframe_insert(p, frame=f)
LAMP = bpy.data.lights.new('lamp', 'POINT'); LAMP.color = (1, 0.56, 0.2); LAMP.shadow_soft_size = 0.02; LO = link(bpy.data.objects.new('lamp', LAMP)); N = MOVES['n']
for o in PARTS['flame'] + [o for o in PARTS['lamp'] if o.name.startswith('glass')]: o.visible_shadow = False
prev = vel = lp = lv = None; sway = Vector((0, 0)); LAMPS = {}
gust = MOVES.get('gust', lambda f: 0.0)
for f in range(-1, N + 2):
    M, F = solve(f); q = M['head'] @ BP; h = M['lamp'].translation.copy()
    if f == -1: prev, vel, lp, lv = q, Vector((0, 0, 0)), h, Vector((0, 0, 0))
    vel = vel * 0.55 + (q - prev) * 0.45; prev = q; loc = M['head'].to_3x3().inverted() @ vel; g = gust(f); dn = M['head'].to_3x3().normalized().inverted() @ Vector((0, 0, -1)); a, b = max(-0.6, min(0.45, loc.y * 3.5 + g + 0.75 * math.atan2(dn.y, -dn.z))), max(-0.35, min(0.35, loc.x * 3.5 + 0.4 * g * math.sin(f * 1.7) + 0.75 * math.atan2(dn.x, -dn.z))); M['beard'] = M['head'] @ T(BP) @ Matrix.Rotation(a, 4, 'X') @ Matrix.Rotation(-b, 4, 'Y') @ T(-BP)
    ac = (h - lp) - lv; lv = h - lp; lp = h; sway = sway * 0.78 + Vector((-(ac.x) * 5, -(ac.y) * 5)); sw = (max(-0.7, min(0.7, sway.x)), max(-0.7, min(0.7, sway.y))); M['lamp'] = M['lamp'] @ Matrix.Rotation(sw[0], 4, 'Y') @ Matrix.Rotation(-sw[1], 4, 'X'); I_ = max(0.02, F[18]); M['flame'] = M['lamp'] @ T((0, 0, -0.184)) @ Matrix.Diagonal((I_ ** 0.4 * (1 + 0.06 * math.sin(f * 2.1)), I_ ** 0.4, I_ ** 0.55 * (1 + 0.1 * math.sin(f * 1.6 + 1)), 1)); LAMPS[f] = M['lamp'] @ Vector((0, 0, -0.15))
    for g_, e in E.items(): k = g_[:-1] if g_.startswith(('head', 'beard')) and g_[-1] in 'ABC' else g_; key(e, M[k], f + 1)
    LO.location = LAMPS[f]; LO.keyframe_insert('location', frame=f + 1); LAMP.energy = MOVES.get('lampw', 7) * I_ ** 1.2; LAMP.keyframe_insert('energy', frame=f + 1)
studio((2, 0, 1.3), (0, 0, 1.4), 40, (res, int(res * (1.25 if MOVES.get('tall') else 0.62))), spp, rimw=MOVES.get('rim', 330), keyw=MOVES.get('keyw', 120), key=(0.72, 0.78, 1.0), rim=(0.42, 0.55, 1.0)); cam = s.camera; cam.rotation_mode = 'QUATERNION'
for f in range(-1, N + 2):
    F = at(f); c, l = Vector(F[19:22]), Vector(F[22:25]); r = (l - c).to_track_quat('-Z', 'Y')
    if f > -1 and cam.rotation_quaternion.dot(r) < 0: r.negate()
    cam.location, cam.rotation_quaternion, cam.data.lens = c, r, F[25]; cam.keyframe_insert('location', frame=f + 1); cam.keyframe_insert('rotation_quaternion', frame=f + 1); cam.data.keyframe_insert('lens', frame=f + 1)
from bpy_extras.object_utils import world_to_camera_view as w2c; import json; tr_ = []
for f in range(N): s.frame_set(f + 1); bpy.context.view_layer.update(); q = w2c(s, cam, LAMPS[f]); q2 = w2c(s, cam, LAMPS[f] + cam.matrix_world.to_3x3() @ Vector((0, sun_r(f), 0))); tr_.append([round(q.x, 3), round(1 - q.y, 3)] + ([round(q2.y - q.y, 3)] if move == 'sun' else []))
json.dump(tr_, open(os.path.join(outdir, 'track.json'), 'w'))
if 'extra' in MOVES: MOVES['extra']()
for ac in bpy.data.actions:
    for lay in ac.layers:
        for st_ in lay.strips:
            for cb in st_.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
s.render.use_motion_blur = N > 1; s.render.motion_blur_shutter = MOVES.get('shut', 0.5); args = [int(a) for a in sys.argv[5:]]; a, b, st = (args + [0, N - 1, 1][len(args):])[:3]
for f in range(a, b + 1, st):
    v = MOVES['face'](f)
    for g_, obs in PARTS.items():
        if g_[-1] in 'ABC' and g_.startswith(('head', 'beard')):
            for o in obs: o.hide_render = g_[-1] != v
    s.frame_set(f + 1); t0 = time.time(); render(os.path.join(outdir, '%02d.png' % f)); print('frame', f, round(time.time() - t0, 1), 's', flush=True)
