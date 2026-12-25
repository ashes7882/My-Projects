# Nim's performances. Key: t, lean, twist, head pitch, head turn, head tilt, left wrist, right wrist, left roll, left bend, right roll, right bend, hips, light, camera, look, lens
s = bpy.context.scene; KY = dict
def k(t, lean, twist, hp, ht, tl, L, R, Lr, Lb, Rr, Rb, hips, li, cam, look, lens): return (t, lean, twist, hp, ht, tl, *L, *R, Lr, Lb, Rr, Rb, *hips, li, *cam, *look, lens)
IDLE = lambda t, cam=(4.4, -1.55, 1.25), look=(0, 0, 0.9), lens=62: k(t, -2, -8, 2, -10, -7, (0.07, 0.19, 1.06), (0.27, -0.3, 1.33), 70, 35, 60, -12, (0, 0, 0), 1.0, cam, look, lens)
def firef(start, count, seed=5):
    """Fireflies pour out of the broken jar and past the glass."""
    def go():
        R = np.random.default_rng(seed); ms = [emit(c, p) for c, p in (((1, 0.5, 0.08), 7), ((1, 0.7, 0.2), 9), ((1, 0.32, 0.04), 6))]; bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=1); o0 = bpy.context.object; mes = []
        for m in ms: me = o0.data.copy(); me.materials.clear(); me.materials.append(m); mes.append(me)
        bpy.data.objects.remove(o0)
        for i in range(count):
            o = link(bpy.data.objects.new('ff', mes[i % 3])); o.visible_shadow = False; born = start + R.uniform(-0.2, 7) * (i > 24); F = at(min(N, born + 4)); c = Vector(F[19:22]); l = (Vector(F[22:25]) - c).normalized(); sd = l.cross(Vector((0, 0, 1))).normalized(); up = sd.cross(l); a, r_ = R.uniform(0, 6.28), 0.06 + 0.9 * R.random() ** 0.6; dp = R.uniform(0.7, 2.6); p0 = c + l * 0.42; p1 = c + l * dp + sd * math.cos(a) * r_ * dp * 0.62 + up * math.sin(a) * r_ * dp * 0.42; w1, w2, ph = R.uniform(0.3, 0.7), R.uniform(0.3, 0.7), R.uniform(0, 6.28); sz = R.uniform(0.004, 0.011)
            for f in range(-1, N + 2):
                u = max(0, min(1, (f - born) / 6)); u = 1 - (1 - u) ** 3; p = p0.lerp(p1, u) + sd * math.sin(f * w1 + ph) * 0.05 * u + up * math.cos(f * w2 + ph) * 0.05 * u; o.location = p; o.scale = [sz * (0.75 + 0.35 * math.sin(f * 1.1 + ph)) if f >= born else 1e-5] * 3; o.keyframe_insert('location', frame=f + 1); o.keyframe_insert('scale', frame=f + 1)
    return go
def jars(start, count, seed=8):
    """Every jar she owns, all at once."""
    def go():
        R = np.random.default_rng(seed); cols = [((1, 0.34, 0.04), 3.2), ((0.04, 0.8, 0.6), 2.4), ((0.38, 0.12, 1), 3.4), ((1, 0.09, 0.12), 3), ((1, 0.55, 0.1), 3)]; src = PARTS['jar']; gl = []
        for c, p in cols: me = src[3].data.copy(); me.materials.clear(); me.materials.append(emit(c, p)); gl.append(me)
        for i in range(count):
            born = start + (i / count) * 9; F = at(min(N, born + 6)); c = Vector(F[19:22]); l = (Vector(F[22:25]) - c).normalized(); sd = l.cross(Vector((0, 0, 1))).normalized(); up = sd.cross(l); a = i * 2.4 + R.uniform(-0.3, 0.3); r_ = 0.24 + 0.75 * R.random(); p0 = Vector((-0.02, R.uniform(-0.2, 0.2), R.uniform(0.85, 1.2))); p1 = c - l * 0.25 + sd * math.cos(a) * r_ * 0.95 + up * math.sin(a) * r_ * 0.62; T_ = R.uniform(7, 11) if i else 5.0
            if i == 0: p1 = c + l * 0.05
            ax = Vector(R.normal(size=3)).normalized(); sp = R.uniform(0.25, 0.6); k_ = i % 5; obs = [link(bpy.data.objects.new('fj', src[0].data)), link(bpy.data.objects.new('fj', src[1].data)), link(bpy.data.objects.new('fj', src[2].data)), link(bpy.data.objects.new('fj', gl[k_]))]
            for o in obs: o.rotation_mode = 'QUATERNION'; o.visible_shadow = False; [o.modifiers.new('u', 'SUBSURF') and None for _ in range(0)]
            for f in range(max(-1, int(born) - 1), N + 2):
                u = (f - born) / T_; p = p0.lerp(p1, max(0, u) ** 1.15) + Vector((0, 0, 0.22 * math.sin(min(1, max(0, u)) * 3.14))); m = T(p) @ Matrix.Rotation(f * sp + i, 4, ax) @ Matrix.Scale(1.15 if f >= born else 1e-4, 4) @ T((0, 0, -0.04)); [key(o, m, f + 1) for o in obs]
    return go
def fly_jar(f, M): # the jar leaves her hand and comes straight at the glass
    if f >= 13:
        u = min(1.15, (f - 13) / 4.0); M0, _ = solve(13); p0 = M0['jar'].translation; F = at(17); c = Vector(F[19:22]); l = (Vector(F[22:25]) - c).normalized(); M['jar'] = T(p0.lerp(c + l * 0.13, u ** 1.1) + Vector((0, 0, 0.05 * math.sin(min(1, u) * 3.14)))) @ Matrix.Rotation(f * 0.75, 4, Vector((0.3, 1, 0.4)).normalized()) @ T((0, 0, -0.04))
def thread():
    """Gold winds itself round her wrist, white hot where it is still being sewn."""
    hot, gold_ = emit((1, 0.62, 0.2), 40), emit((1, 0.42, 0.07), 3.4); n = 96; par = E['fa1']; seg = []
    for i in range(n):
        q = lambda t: Vector(((3.12 + 0.1 * math.sin(t * 40)) * math.cos(t * 2 * math.pi * 4.4), (3.12 + 0.1 * math.sin(t * 40)) * math.sin(t * 2 * math.pi * 4.4), FA * 100 - 6.6 + 6.4 * t + 0.35 * math.sin(t * 17))); a, b = i / n, (i + 1.15) / n; o = tb([q(a + (b - a) * j / 4) for j in range(5)], 0.17, gold_, 8); o.parent = par; o.visible_shadow = False; born = 3 + 17 * i / n
        for f, s_ in ((born - 0.6, 0.0001), (born, 1.0)): o.delta_scale = (s_,) * 3; o.keyframe_insert('delta_scale', frame=f + 1)
    tip = link(bpy.data.objects.new('tip', bpy.data.meshes.new_from_object(bal((0, 0, 0), 0.42, hot)))); bpy.data.objects.remove(bpy.context.object); tip.parent = par; tl = bpy.data.lights.new('tl', 'POINT'); tl.color = (1, 0.6, 0.2); tl.shadow_soft_size = 0.004; to = link(bpy.data.objects.new('tl', tl)); to.parent = par
    for f in range(-1, N + 2):
        i = max(0, min(n - 1, int((f - 3) / 17 * n))); t = i / n; p = Vector((3.12 * math.cos(t * 2 * math.pi * 4.4), 3.12 * math.sin(t * 2 * math.pi * 4.4), FA * 100 - 6.6 + 6.4 * t + 0.35 * math.sin(t * 17))) * C; on_ = 3 <= f <= 20
        for o in (tip, to): o.location = p * (1.0 if o is tip else 1.0) + (Vector((p.x, p.y, 0)).normalized() * 0.012 if o is to else Vector((0, 0, 0))); o.keyframe_insert('location', frame=f + 1)
        tip.scale = [1.0 if on_ else 1e-4] * 3; tip.keyframe_insert('scale', frame=f + 1); tl.energy = (1.5 + 0.5 * math.sin(f * 2.3)) if on_ else 0.25; tl.keyframe_insert('energy', frame=f + 1)
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 1.6; M_, _ = solve(12); e = link(bpy.data.objects.new('foc', None)); e.location = M_['fa1'] @ Vector((0, 0, FA - 0.03)); cam.data.dof.focus_object = e
MOVES = {
 'idle': dict(n=1, tall=1.55, face=lambda f: 'A', hands=lambda f: ('hl', 'gr'), jar=1, keys=[IDLE(0), IDLE(1)]),
 'bust': dict(n=1, tall=1.15, face=lambda f: 'A', hands=lambda f: ('hl', 'gr'), jar=1, keys=[IDLE(0, (2.5, -0.95, 1.5), (0.02, -0.02, 1.4), 62), IDLE(1, (2.5, -0.95, 1.5), (0.02, -0.02, 1.4), 62)]),
 'portrait': dict(n=1, tall=1.3, face=lambda f: 'A', hands=lambda f: ('hl', 'gr'), jar=1, keys=[IDLE(0, (2.6, -0.98, 1.5), (0.03, -0.03, 1.37), 78), IDLE(1, (2.6, -0.98, 1.5), (0.03, -0.03, 1.37), 78)]),
 'face': dict(n=1, tall=1.0, face=lambda f: 'A', hands=lambda f: ('hl', 'gr'), jar=1, keys=[IDLE(0, (2.1, -0.85, 1.6), (0.03, 0.0, 1.55), 118), IDLE(1, (2.1, -0.85, 1.6), (0.03, 0.0, 1.55), 118)]),
 'needle': dict(n=29, rim=360, sharp=(18, 19), face=lambda f: 'A' if f < 11 or f > 18 else 'B', hands=lambda f: ('hl', 'hr') if f < 19 else ('hl', 'gr'), jar=1, jaron=lambda f: f >= 19, keys=[
    k(0, 1, -10, 3, 4, -7, (0.26, 0.2, 1.16), (0.3, -0.16, 1.28), 60, 20, 95, 10, (0, 0, 0), 0.05, (2.1, -0.75, 1.52), (0.05, 0, 1.45), 56),
    k(6, 3, -14, 4, 8, -9, (0.27, 0.17, 1.2), (0.31, -0.12, 1.34), 60, 20, 60, 14, (0, 0, -0.01), 0.05, (2.05, -0.73, 1.52), (0.05, 0, 1.46), 57),
    k(10.5, -5, -44, 0, 36, 4, (0.36, 0.12, 1.34), (-0.12, -0.42, 1.36), 60, 10, 60, -20, (-0.05, 0, -0.04), 0.05, (1.95, -0.66, 1.5), (0.05, 0, 1.45), 48),
    k(14.5, 16, 14, -6, -8, 0, (0.0, 0.42, 1.24), (0.46, -0.24, 1.5), 90, 0, 90, -10, (0.12, 0, -0.05), 0.05, (1.5, -0.42, 1.5), (0.2, 0, 1.47), 36),
    k(17.6, 22, 34, -10, -24, 3, (-0.14, 0.44, 1.2), (0.62, 0.02, 1.5), 90, 0, 80, -34, (0.2, 0, -0.06), 0.05, (0.98, -0.02, 1.53), (0.3, 0.02, 1.49), 27),
    k(18.4, 22, 38, -10, -26, 3, (-0.15, 0.44, 1.2), (0.6, 0.12, 1.48), 90, 0, 80, -34, (0.2, 0, -0.06), 0.05, (0.95, 0.0, 1.53), (0.3, 0.03, 1.49), 27),
    k(18.6, -3, -16, 0, 0, -8, (0.05, 0.21, 1.06), (0.3, -0.24, 1.5), 70, 35, 60, -12, (0, 0, 0), 1.0, (2.2, -0.8, 1.48), (0.06, -0.02, 1.44), 58),
    k(28, -4, -13, 1, -4, -11, (0.05, 0.21, 1.06), (0.28, -0.27, 1.46), 70, 35, 60, -12, (0, 0, 0), 1.0, (2.1, -0.76, 1.49), (0.06, -0.02, 1.45), 60)]),
 'jar': dict(n=29, rim=360, shut=0.4, face=lambda f: 'A' if f < 9 or f > 19 else 'B', hands=lambda f: ('hl', 'gr') if f < 13 else ('hl', 'hr'), jar=1, jaron=lambda f: f < 18, warp=fly_jar, extra=firef(17.4, 120), keys=[
    k(0, -1, -10, 2, 2, -10, (0.06, 0.2, 1.06), (0.3, -0.3, 1.42), 70, 35, 60, -12, (0, 0, 0), 0.8, (1.95, -0.7, 1.55), (0.05, -0.02, 1.5), 62),
    k(5, 1, -13, 2, 5, -13, (0.08, 0.2, 1.08), (0.31, -0.27, 1.45), 70, 35, 60, -12, (0, 0, 0), 1.0, (1.92, -0.69, 1.55), (0.05, -0.02, 1.5), 63),
    k(9.5, -12, -44, -4, 38, 2, (0.4, 0.14, 1.45), (-0.16, -0.36, 1.72), 80, 0, 60, -30, (-0.06, 0, -0.03), 1.6, (1.95, -0.62, 1.42), (0.0, -0.04, 1.5), 44),
    k(13, 12, 18, -4, -12, 0, (-0.02, 0.4, 1.3), (0.44, -0.12, 1.66), 80, 0, 60, 0, (0.1, 0, -0.04), 1.8, (1.75, -0.36, 1.42), (0.15, -0.02, 1.48), 36),
    k(17, 20, 30, -8, -24, 2, (-0.12, 0.42, 1.2), (0.52, 0.06, 1.34), 80, 0, 60, 10, (0.12, 0, -0.05), 0.3, (1.7, -0.34, 1.42), (0.18, 0.0, 1.46), 35),
    k(22, 4, -4, 0, -6, -6, (0.04, 0.24, 1.08), (0.2, -0.3, 1.28), 70, 35, 60, 0, (0.02, 0, 0), 0.8, (1.8, -0.42, 1.44), (0.08, 0.0, 1.46), 42),
    k(28, -2, -10, 0, -4, -9, (0.05, 0.21, 1.06), (0.26, -0.24, 1.42), 70, 35, 60, 0, (0, 0, 0), 0.8, (1.85, -0.46, 1.46), (0.06, 0.0, 1.46), 44)]),
 'burst': dict(n=30, rim=380, shut=0.4, face=lambda f: 'A' if f < 11 else 'B', hands=lambda f: ('hl', 'hr'), jar=0, extra=jars(12.5, 46), keys=[
    k(0, 6, -8, 8, 4, -6, (0.26, -0.02, 1.2), (0.28, 0.02, 1.12), 60, 20, 60, 20, (0, 0, -0.01), 0.3, (2.3, -0.5, 1.35), (0.04, 0, 1.36), 50),
    k(8, 15, -10, 14, 6, -3, (0.24, -0.1, 1.14), (0.25, 0.1, 1.06), 60, 20, 60, 20, (0, 0, -0.06), 0.3, (2.25, -0.48, 1.28), (0.04, 0, 1.33), 50),
    k(13, -9, -5, -10, 3, 0, (0.06, 0.5, 1.56), (0.06, -0.5, 1.56), 0, -10, 0, -10, (0, 0, 0), 2.6, (2.0, -0.3, 1.12), (0.04, 0, 1.43), 40),
    k(18, -11, -6, -13, 3, 2, (0.02, 0.52, 1.62), (0.02, -0.52, 1.62), 0, -14, 0, -14, (0, 0, 0.01), 3.0, (2.1, -0.32, 1.08), (0.04, 0, 1.44), 40),
    k(29, -9, -8, -11, 3, 3, (0.03, 0.51, 1.6), (0.03, -0.51, 1.6), 0, -14, 0, -14, (0, 0, 0.01), 2.4, (1.98, -0.3, 1.1), (0.04, 0, 1.46), 42)]),
 'thread': dict(n=34, rim=300, keyw=110, face=lambda f: 'C' if f < 9 else 'B' if f < 24 else 'C', hands=lambda f: ('hl', 'hr'), jar=0, extra=thread, keys=[
    k(0, 4, -16, 10, 2, 0, (0.2, 0.2, 1.12), (0.42, -0.13, 1.36), 60, 20, 150, 8, (0, 0, 0), 0.02, (1.12, -0.56, 1.52), (0.3, -0.08, 1.475), 50),
    k(6, 4, -16, 13, 0, 0, (0.22, 0.18, 1.14), (0.42, -0.13, 1.37), 60, 20, 150, 8, (0, 0, 0), 0.02, (1.08, -0.54, 1.52), (0.31, -0.085, 1.475), 52),
    k(12, -1, -20, 8, 4, 5, (0.34, 0.0, 1.27), (0.41, -0.14, 1.42), 60, 20, 170, 20, (-0.02, 0, 0), 0.02, (1.05, -0.53, 1.53), (0.3, -0.09, 1.49), 52),
    k(22, -3, -20, 10, 4, 3, (0.33, -0.02, 1.28), (0.41, -0.14, 1.43), 60, 20, 180, 16, (-0.02, 0, 0), 0.02, (1.03, -0.52, 1.54), (0.3, -0.09, 1.495), 53),
    k(33, 2, -16, 11, 2, -3, (0.2, 0.18, 1.14), (0.42, -0.13, 1.41), 60, 20, 180, 10, (0, 0, 0), 0.02, (1.1, -0.55, 1.55), (0.29, -0.08, 1.5), 49)]),
}[move]
exec(open(os.path.join(HERE, 'nim_play.py')).read())
