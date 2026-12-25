# The performances. Each key: time, lean, twist, head pitch, head turn, staff grip, staff direction, right wrist, hand roll, hand bend, hips, flame, camera, look, lens
SWAP = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))); s = bpy.context.scene
def fire(name, core, edge, power, size): # glowing stuff: white-hot in the middle, ember-dark at the rim
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; L_ = t.links.new; tc = N('ShaderNodeTexCoord'); no = N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = size; no.inputs['Detail'].default_value = 5; L_(tc.outputs['Object'], no.inputs['Vector']); return m, t, N, L_, tc, no
def wing_mat():
    m, t, N, L_, tc, no = fire('wing', 0, 0, 0, 60); ln = N('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L_(tc.outputs['Object'], ln.inputs[0]); mm = N('ShaderNodeMath'); mm.operation = 'MULTIPLY_ADD'; mm.inputs[1].default_value = 12; L_(ln.outputs['Value'], mm.inputs[0]); q = N('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; q.inputs[1].default_value = 0.7; q.inputs[2].default_value = -0.35; L_(no.outputs[0], q.inputs[0]); L_(q.outputs[0], mm.inputs[2]); r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color = 0.05, (1, 0.62, 0.2, 1); e[1].position, e[1].color = 1.0, (0.55, 0.03, 0.0, 1)
    for p, c in ((0.42, (1, 0.25, 0.02, 1)), (0.7, (0.3, 0.02, 0.0, 1)), (0.8, (1, 0.36, 0.05, 1))): x = r.color_ramp.elements.new(p); x.color = c
    L_(mm.outputs[0], r.inputs[0]); em = N('ShaderNodeEmission'); em.inputs[1].default_value = 2.5; L_(r.outputs[0], em.inputs[0]); L_(em.outputs[0], N('ShaderNodeOutputMaterial').inputs[0]); return m
FW = [(0.0, 0.004), (0.012, 0.03), (0.034, 0.046), (0.062, 0.05), (0.066, 0.038), (0.052, 0.014), (0.03, 0.0), (0.0, -0.006)]; HW_ = [(0.0, -0.004), (0.03, -0.004), (0.046, -0.02), (0.042, -0.042), (0.026, -0.052), (0.01, -0.036), (0.0, -0.016)]
def swarm(start, count, seed=4, speed=1.0, lead=True, target=None):
    """Burning moths stream out of the lantern and past the camera."""
    def go():
        R = np.random.default_rng(seed); wm = wing_mat(); bm = bpy.data.materials.new('mbody'); bm.use_nodes = True; bm.node_tree.nodes.clear(); e = bm.node_tree.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 0.55, 0.16, 1); e.inputs[1].default_value = 6; bm.node_tree.links.new(e.outputs[0], bm.node_tree.nodes.new('ShaderNodeOutputMaterial').inputs[0]); proto = []
        for sg in (1, -1):
            vs = [(x * sg, y, 0.0006 * i) for i, w in enumerate((FW, HW_)) for x, y in w]; f = [tuple(range(len(FW))), tuple(range(len(FW), len(FW) + len(HW_)))]; me = bpy.data.meshes.new('w'); me.from_pydata(vs, [], [t[::sg] for t in f]); me.materials.append(wm); proto.append(me)
        bo = tube('mb', [(0, y, 0) for y in np.linspace(0.026, -0.03, 9)], [0.002, 0.0052, 0.006, 0.0062, 0.0058, 0.005, 0.0042, 0.003, 0.001], bm, 8); proto.append(bo.data); bpy.data.objects.remove(bo)
        for i in range(count):
            born = start + (0 if i < 5 else (i - 5) * MOVES.get('rate', 0.17)); obs = [link(bpy.data.objects.new('moth', me)) for me in proto]; k = R.uniform(0.55, 1.05); ph, w1, w2 = R.uniform(0, 6.28), R.uniform(0.5, 0.9), R.uniform(0.4, 0.8); F0 = at(born); cam0 = Vector(at(min(N, born + 9))[19:22]); look = (cam0 - Vector(F0[22:25])).normalized(); side = look.cross(Vector((0, 0, 1))).normalized(); up = side.cross(look); a_, rad = R.uniform(0, 6.28), 0.2 + 0.36 * R.random() ** 0.8; hv = Vector((0.1, 0, 1.6)) - LAMPS[int(min(N, max(0, round(born))))]; ha = math.atan2(hv.dot(up), hv.dot(side))
            while abs((a_ - ha + math.pi) % (2 * math.pi) - math.pi) < 0.85: a_ = R.uniform(0, 6.28)
            pass
            if lead and i == 0: a_, rad, k = 0.3, 0.03, 1.3 # one flies straight at the glass
            aim = cam0 + side * math.cos(a_) * rad * 1.5 + up * math.sin(a_) * rad * 0.95 + look * 0.5; T_ = R.uniform(10.0, 17.0) / speed if i else 6.0
            def pos(f):
                b0 = LAMPS[int(min(N, max(0, round(born))))]; u = max(0, (f - born) / T_); p = b0.lerp(aim, u ** 1.25 if i else u ** 1.5); sw = 0.13 * min(1, u * 4) * (0.35 if not i else 1); return p + side * math.sin(f * w1 + ph) * sw + up * (math.cos(f * w2 + ph * 2) * sw + 0.0) + (side * math.cos(a_) + up * math.sin(a_)) * (0.13 * math.sin(min(1, u) * 3.14) if i else 0)
            for ob in obs: ob.rotation_mode = 'QUATERNION'; ob.visible_shadow = False
            for f in range(max(-1, int(born) - 1), N + 2):
                p, q = pos(f), pos(f + 0.5); alive = f >= born; d = (q - p); d = d.normalized() if d.length > 1e-5 else look; upv = (up + side * 0.5 * math.sin(f * 0.6 + ph)).normalized(); y = (d * 0.55 + up * 0.75).normalized(); z = (look - y * look.dot(y)).normalized(); x = y.cross(z); B = Matrix(((x.x, y.x, z.x, p.x), (x.y, y.y, z.y, p.y), (x.z, y.z, z.z, p.z), (0, 0, 0, 1))) @ RX(18 * math.sin(f * 0.5 + ph), 'Z'); g = k * (min(1, (f - born + 0.6) / 2.5) if alive else 0.0001); fl = 22 + 44 * math.sin(f * 1.25 + ph)
                for j, ob in enumerate(obs): key(ob, B @ (RX(-fl if j == 0 else fl if j == 1 else 0, 'Y')) @ Matrix.Scale(max(1e-4, g), 4), f + 1)
    return go
def sun_r(f): u = max(0, min(1, (f - 13) / 5)); return 0.0005 + (0.27 * (1 - (1 - u) ** 3) + 0.05 * max(0, f - 18) / 9) * (1 + 0.025 * math.sin(f * 1.8)) * (u > 0)
def sun():
    """The lantern swells into a small sun."""
    m, t, N_, L_, tc, no = fire('sun', 0, 0, 0, 3.2); no.noise_dimensions = '4D'; lw = N_('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.35; ad = N_('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.9; L_(no.outputs[0], ad.inputs[0]); L_(lw.outputs['Facing'], ad.inputs[2]); r = N_('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color = 0.45, (1, 0.66, 0.16, 1); e[1].position, e[1].color = 1.25 if False else 1.0, (0.85, 0.1, 0.0, 1); x = r.color_ramp.elements.new(0.72); x.color = (1, 0.36, 0.02, 1); L_(ad.outputs[0], r.inputs[0]); em = N_('ShaderNodeEmission'); em.inputs[1].default_value = 3.6; L_(r.outputs[0], em.inputs[0]); tr = N_('ShaderNodeBsdfTransparent'); mx = N_('ShaderNodeMixShader'); r2 = N_('ShaderNodeValToRGB'); e = r2.color_ramp.elements; e[0].position, e[0].color = 0.72, (0, 0, 0, 1); e[1].position, e[1].color = 0.99, (1, 1, 1, 1); L_(lw.outputs['Facing'], r2.inputs[0]); L_(r2.outputs[0], mx.inputs[0]); L_(em.outputs[0], mx.inputs[1]); L_(tr.outputs[0], mx.inputs[2]); L_(mx.outputs[0], N_('ShaderNodeOutputMaterial').inputs[0])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=1); o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); o.visible_shadow = False; o.rotation_mode = 'QUATERNION'
    for f in range(-1, N + 2):
        r_ = sun_r(f); key(o, T(LAMPS[f]) @ RX(f * 5, 'Z') @ Matrix.Scale(r_, 4), f + 1); no.inputs['W'].default_value = f * 0.07; no.inputs['W'].keyframe_insert('default_value', frame=f + 1)
MOVES = {
 'idle': dict(keyw=190, lampw=14, face=lambda f: 'C', hook=(0.55, 0.8, 0), n=1, tall=1, keys=[(t, 2, -10, 0, 0, (0.24, 0.36, 1.02), (0.02, 0.05, 1), (0.3, -0.24, 1.16), 150, 20, (0, 0, 0), 1.0, (4.6, -1.7, 1.3), (0.06, 0.06, 1.04), 62) for t in (0, 1)]),
 'heart': dict(keyw=140, lampw=14, face=lambda f: 'C', hook=(0.75, -0.65, 0), n=1, keys=[
    (0, 4, -14, -3, 2, (0.3, 0.15, 1.0), (0.02, 0.06, 1), (0.36, -0.17, 1.2), 150, 25, (0, 0, 0), 1.0, (2.0, -0.8, 1.4), (0.14, 0.0, 1.47), 44),
    (1, 4, -14, -3, 2, (0.3, 0.15, 1.0), (0.02, 0.06, 1), (0.36, -0.17, 1.2), 150, 25, (0, 0, 0), 1.0, (2.0, -0.8, 1.4), (0.14, 0.0, 1.47), 44)]),
 'flame': dict(keyw=150, lampw=15, shut=0.3, face=lambda f: 'A' if f < 11 else 'B', hook=(0.7, -0.7, 0), n=29, gust=lambda f: 0.1 * max(0, min(1, (f - 13) / 3)), extra=swarm(13, 84), keys=[
    (0, 8, -18, 4, 8, (0.27, 0.2, 1.06), (0.04, 0.02, 1), (0.36, -0.13, 1.33), 130, 20, (0, 0, 0), 0.8, (1.85, -0.8, 1.46), (0.18, 0.0, 1.5), 50),
    (6, 9, -22, 6, 8, (0.25, 0.21, 1.07), (0.03, 0.02, 1), (0.36, -0.09, 1.36), 130, 20, (0, 0, 0), 1.3, (1.8, -0.78, 1.46), (0.18, 0.0, 1.5), 51),
    (10.5, -2, -36, 0, 24, (0.1, 0.25, 1.1), (-0.14, 0.05, 1), (0.3, -0.2, 1.34), 130, 10, (-0.05, 0, -0.02), 1.6, (1.8, -0.75, 1.44), (0.14, 0.0, 1.5), 46),
    (14, 15, 14, -6, -28, (0.42, 0.17, 1.09), (0.5, 0.04, 0.85), (0.05, -0.5, 1.3), 90, 0, (0.08, 0, -0.03), 3.0, (1.95, -0.62, 1.38), (0.34, 0.0, 1.47), 39),
    (18, 17, 18, -8, -34, (0.44, 0.17, 1.09), (0.55, 0.04, 0.83), (-0.02, -0.54, 1.34), 90, 0, (0.09, 0, -0.03), 2.6, (2.0, -0.62, 1.37), (0.34, 0.0, 1.47), 39),
    (28, 16, 16, -7, -32, (0.44, 0.17, 1.09), (0.53, 0.04, 0.84), (0.0, -0.54, 1.33), 90, 0, (0.08, 0, -0.03), 2.0, (1.92, -0.6, 1.37), (0.34, 0.0, 1.48), 41)]),
 'sun': dict(keyw=120, lampw=22, face=lambda f: 'A' if f < 10 else 'B', hook=(0.35, 0.9, 0), n=30, burst=13, gust=lambda f: 0.14 * max(0, min(1, (f - 13) / 3)) * (1 + 0.25 * math.sin(f * 1.3)), extra=sun, keys=[
    (0, 8, 6, 7, 2, (0.3, 0.27, 0.95), (0.03, 0.0, 1), (0.3, -0.12, 1.12), 120, 10, (0, 0, -0.04), 0.7, (2.1, -0.5, 1.2), (0.05, 0.12, 1.5), 44),
    (6, 10, 8, 10, 2, (0.3, 0.27, 0.9), (0.03, 0.0, 1), (0.3, -0.1, 1.08), 120, 10, (0, 0, -0.07), 1.0, (2.05, -0.48, 1.16), (0.05, 0.13, 1.48), 44),
    (13, -6, -10, -5, 8, (0.16, 0.36, 1.52), (0.04, 0.1, 1), (0.1, -0.58, 1.5), 60, -10, (0, 0, 0.0), 3.0, (2.1, -0.42, 0.95), (0.05, 0.17, 1.66), 39),
    (18, -7, -12, -7, 10, (0.15, 0.37, 1.56), (0.03, 0.12, 1), (0.06, -0.6, 1.56), 60, -14, (0, 0, 0.0), 9.0, (2.2, -0.42, 0.9), (0.05, 0.18, 1.69), 40),
    (29, -6, -11, -6, 10, (0.15, 0.37, 1.57), (0.03, 0.12, 1), (0.07, -0.6, 1.58), 60, -14, (0, 0, 0.0), 10.0, (2.1, -0.4, 0.9), (0.05, 0.19, 1.7), 41)])}[move]
exec(open(os.path.join(HERE, 'moth_play.py')).read())
