# Hock, the city of promises: the night market, the back alley, and the whole hill at night. Runs inside rooms3d.py.
SKYP[:] = [(0.05, 0.06, 0.11), (0.018, 0.035, 0.085), (0.008, 0.016, 0.055), (0.003, 0.007, 0.028)]
PLAS = []
for i, c in enumerate(((0.3, 0.25, 0.18), (0.2, 0.22, 0.24), (0.28, 0.19, 0.15), (0.17, 0.21, 0.19), (0.24, 0.22, 0.27))):
    m = Mat('plaster%d' % i); a, b = m.noise(1.7, 10, 0.7), m.noise(14, 8, 0.7); m.col(m.mix(m.cavity(0.25), [x * 0.12 for x in c], m.mix(m.ramp(a, (0.35, (0, 0, 0)), (0.68, (1, 1, 1))), [x * 0.42 for x in c], c))).set(Roughness=0.92); PLAS.append(m.bump((a, 0.5, 0.06), (b, 0.4, 0.012)).m)
TIM = wood((0.05, 0.026, 0.014)); TILE = [stone('tile%d' % i, c, var=0.35, moss=0.35) for i, c in enumerate(((0.05, 0.06, 0.1), (0.1, 0.05, 0.045), (0.045, 0.07, 0.075)))]; PANE = [emit('pane%d' % i, c, p) for i, (c, p) in enumerate((((1, 0.5, 0.14), 4.5), ((1, 0.62, 0.25), 2.6), ((0.2, 0.42, 0.9), 0.06)))]
GLOWS = [(1, 0.5, 0.1), (1, 0.24, 0.28), (0.12, 0.8, 0.7), (0.5, 0.28, 1), (1, 0.7, 0.2)]; GL = [emit('jar%d' % i, [x ** 1.7 for x in c], 3.4) for i, c in enumerate(GLOWS)]
JG = Mat('jarglass').set(Base_Color=(0.9, 0.95, 1, 1), Roughness=0.04, Transmission_Weight=1.0, IOR=1.12).m; CORK = wood((0.2, 0.12, 0.06)); JM = {}
def jar(p, s=1.0, k=None, light=0, hang=0): # a promise: glass, cork, and something alive inside
    k = int(rng.integers(5)) if k is None else k; M = T(p) @ Sc(s, s, s)
    if 'g' not in JM:
        for key, prof, mt in (('g', [(0, 0), (0.07, 0), (0.085, 0.02), (0.088, 0.13), (0.06, 0.175), (0.05, 0.19), (0.054, 0.205)], JG), ('c', [(0, 0.195), (0.048, 0.195), (0.052, 0.235), (0, 0.238)], CORK), ('r', [(0.05, 0.186), (0.06, 0.19), (0.05, 0.196)], IR)): o = lathe('j', prof, mt, 20); JM[key] = o.data; bpy.data.objects.remove(o)
        for i in range(5): o = lathe('j', [(0, 0.03), (0.03, 0.045), (0.044, 0.08), (0.03, 0.115), (0, 0.15)], GL[i], 16); JM[i] = o.data; bpy.data.objects.remove(o)
    for key in ('g', 'c', 'r', k): put(JM[key], M).visible_shadow = False
    if hang: tube('s', [Vector(p) + Vector((0, 0, 0.23 * s)), Vector(p) + Vector((0, 0, 0.23 * s + hang))], 0.006, IR, 5)
    LIT.append((Vector(p) + Vector((0, 0, 0.09 * s)), 0.42 * s))
    if light: point(Vector(p) + Vector((0, 0, 0.1 * s)), light, GLOWS[k], 0.05)
def string(a, b, n, sag, s=0.9, light=0, every=3): # jars on a line across the street
    a, b = Vector(a), Vector(b); f = lambda t: a.lerp(b, t) + Vector((0, 0, -sag * 4 * t * (1 - t))); tube('line', [f(t) for t in np.linspace(0, 1, 24)], 0.012, TIM, 6)
    for i in range(n): t = (i + 0.5) / n; h = U(0.05, 0.22); p = f(t); jar((p.x, p.y, p.z - 0.24 * s - h), s, None, light if i % every == every // 2 else 0, h)
_box = box
def box(name, size, mat, M=None, bevel=0.004): return put(brick(mat, 0), (M or Matrix.Identity(4)) @ Sc(*size)) if name in ('w', 'crate') else put(plain(mat), (M or Matrix.Identity(4)) @ Sc(*size))
PL = {}
def plain(mat):
    if mat.name not in PL: o = _box('pl', (1, 1, 1), mat, None, 0.05); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); PL[mat.name] = me
    return PL[mat.name]
def beam(M, a, b, w=0.13, d=0.1): a, b = Vector(a), Vector(b); L = (b - a).length; put(plain(TIM), M @ T((a + b) / 2) @ (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Sc(w, d, L))
def house(M, w, d, floors, k, lit=0.65, fh=1.75, roof=1.5, shop=False): # front faces -Y
    z, W, Dp = 0, w, d; pl = PLAS[k % 5]
    for f in range(floors):
        h = fh * U(0.93, 1.07); MM = M @ T((U(-0.03, 0.03), 0, z)) @ RX(U(-0.9, 0.9), 'Y'); box('w', (W, Dp, h), pl if f else ST, MM @ T((0, 0, h / 2)), 0.02); y = -Dp / 2 - 0.03
        beam(MM, (-W / 2, y, 0.07), (W / 2, y, 0.07), 0.17); beam(MM, (-W / 2, y, h - 0.07), (W / 2, y, h - 0.07), 0.17); n = max(2, int(W / 0.95)); xs = np.linspace(-W / 2 + 0.07, W / 2 - 0.07, n + 1); [beam(MM, (x, y, 0), (x, y, h)) for x in xs]
        for sgn in (-1, 1): [beam(MM @ RX(90 * sgn, 'Z'), (q, -W / 2 - 0.03, 0), (q, -W / 2 - 0.03, h)) for q in np.linspace(-Dp / 2 + 0.07, Dp / 2 - 0.07, 3)]; beam(MM @ RX(90 * sgn, 'Z'), (-Dp / 2, -W / 2 - 0.03, 0.07), (Dp / 2, -W / 2 - 0.03, 0.07), 0.17); beam(MM @ RX(90 * sgn, 'Z'), (-Dp / 2, -W / 2 - 0.03, h - 0.07), (Dp / 2, -W / 2 - 0.03, h - 0.07), 0.17)
        for i in range(n):
            c, g_ = (xs[i] + xs[i + 1]) / 2, xs[i + 1] - xs[i]
            if f == 0 and i == n // 2: box('door', (min(0.72, g_ * 0.8), 0.06, h * 0.72), WD2, MM @ T((c, y, h * 0.36)), 0.02); continue
            if U(0, 1) < 0.72:
                on = U(0, 1) < lit; ww, wh = g_ * 0.58, h * 0.46; box('pane', (ww, 0.03, wh), PANE[int(rng.integers(2))] if on else PANE[2], MM @ T((c, y + 0.01, h * 0.55)), 0); [beam(MM, a, b, 0.035, 0.05) for a, b in (((c, y - 0.01, h * 0.55 - wh / 2), (c, y - 0.01, h * 0.55 + wh / 2)), ((c - ww / 2, y - 0.01, h * 0.56), (c + ww / 2, y - 0.01, h * 0.56)))]; beam(MM, (c - ww / 2 - 0.05, y - 0.02, h * 0.55 - wh / 2), (c + ww / 2 + 0.05, y - 0.02, h * 0.55 - wh / 2), 0.07, 0.14); [box('sh', (ww * 0.42, 0.035, wh), WD2, MM @ T((c + s * ww * 0.72, y - 0.02, h * 0.55)) @ RX(s * U(4, 26), 'Z'), 0.01) for s in (-1, 1)]
            elif f: s = 1 if U(0, 1) < 0.5 else -1; beam(MM, (c - s * g_ / 2, y, 0.1), (c + s * g_ / 2, y, h - 0.1), 0.1)
        z += h; W += 0.26; Dp += 0.3
    R = M @ T((0, 0, z)); rh = roof * U(0.9, 1.25); hw = Dp / 2 + 0.28; tl = TILE[k % 3]; L = math.hypot(hw, rh); an = math.atan2(rh, hw); rows = max(5, int(L / 0.2))
    mesh('gable', [(-W / 2, -Dp / 2, 0), (-W / 2, Dp / 2, 0), (-W / 2, 0, rh * 0.93), (W / 2, -Dp / 2, 0), (W / 2, Dp / 2, 0), (W / 2, 0, rh * 0.93)], [(0, 2, 1), (3, 4, 5)], pl, M=R, smooth=False)
    for s in (-1, 1):
        for q in range(rows): t = (q + 0.5) / rows; put(brick(tl, q % 5), R @ T((U(-0.02, 0.02), s * hw * (1 - t), -0.06 + rh * t)) @ Matrix.Rotation(-s * an + s * 0.13, 4, 'X') @ Sc(W + 0.42, L / rows * 1.3, 0.055))
    box('ridge', (W + 0.46, 0.16, 0.12), TIM, R @ T((0, 0, rh)), 0.03)
    if U(0, 1) < 0.75: x, y = W * U(-0.3, 0.3), Dp * 0.2; [block((0.42, 0.42, 0.26), R @ T((x, y, rh * 0.45 + q * 0.27))) for q in range(4)]
    return z + rh
def stall(M, k, w=2.0): # counter, shelf of jars, striped awning; faces -Y
    CA, CB = [(cloth('aw%d' % i, a, [x * 1.7 for x in a]), cloth('awb%d' % i, (0.32, 0.28, 0.2), (0.5, 0.44, 0.34))) for i, a in enumerate(((0.05, 0.13, 0.13), (0.16, 0.03, 0.035), (0.14, 0.09, 0.02)))][k % 3]
    for q in range(5): box('pl', (w, 0.05, 0.17), WD, M @ T((0, -0.45, 0.1 + q * 0.18)), 0.012)
    box('top', (w + 0.16, 0.98, 0.07), WD, M @ T((0, 0, 0.98)), 0.02); [beam(M, (s * (w / 2 - 0.05), y, 0), (s * (w / 2 - 0.05), y, h), 0.09, 0.09) for s in (-1, 1) for y, h in ((-0.42, 2.15), (0.42, 2.6))]; box('shelf', (w - 0.1, 0.28, 0.05), WD, M @ T((0, 0.34, 1.62)), 0.01); n = 9
    for i in range(n):
        x0, x1 = -w / 2 - 0.12 + (w + 0.24) * i / n, -w / 2 - 0.12 + (w + 0.24) * (i + 1) / n; v = []
        for j in range(13): t = j / 12; y, z = 0.5 - 1.5 * t, 2.62 - 0.5 * t - 0.1 * math.sin(t * 3.14); v += [(x0, y, z), (x1, y, z)] if j < 12 else [(x0, y - 0.02, z - 0.2), ((x0 + x1) / 2, y - 0.02, z - 0.3), (x1, y - 0.02, z - 0.2)]
        o = mesh('awn', v, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(11)] + [(22, 23, 26, 25, 24)], CA if i % 2 else CB, M=M, smooth=False); o.modifiers.new('t', 'SOLIDIFY').thickness = 0.012
    for i in range(int(w / 0.24)): x = -w / 2 + 0.16 + i * 0.24; p = M @ Vector((x, 0.34, 1.65)); jar(p, U(0.8, 1.15), None, 14 if i % 4 == 1 else 0); p = M @ Vector((x + U(-0.03, 0.03), U(-0.25, 0.15), 1.02)); jar(p, U(0.85, 1.25), None, 16 if i % 4 == 3 else 0) if U(0, 1) < 0.85 else None
def lantern(p, w=60, s=1.0): p = Vector(p); [tube('w', [p + Vector((0.09 * s * math.cos(a), 0.09 * s * math.sin(a), 0)), p + Vector((0.09 * s * math.cos(a), 0.09 * s * math.sin(a), 0.26 * s))], 0.009, IR, 6) for a in np.linspace(0, 6.28, 7)[:-1]]; lathe('lr', [(0.001, 0.4 * s), (0.05 * s, 0.33 * s), (0.13 * s, 0.26 * s), (0, 0.25 * s)], IR, 24, T(p)); lathe('lb', [(0, 0), (0.11 * s, 0), (0.1 * s, -0.04 * s), (0, -0.05 * s)], IR, 24, T(p)); flame(p + Vector((0, 0, 0.02)), 0.55 * s, w)
def cobbles(x0, x1, y0, y1, h=lambda x, y: 0, sz=0.3):
    y, r = y0, 0
    while y < y1:
        x = x0 - (sz / 2 if r % 2 else 0)
        while x < x1: w = sz * U(0.75, 1.2); block((w - 0.02, sz * 0.92, 0.14), T((x + w / 2, y + sz / 2 + U(-0.02, 0.02), h(x, y) - 0.06 + U(-0.018, 0.018))) @ RX(U(-3, 3), 'X') @ RX(U(-3, 3), 'Y') @ RX(U(-5, 5), 'Z'), FL); x += w
        y += sz; r += 1
if place == 'market':
    rise = lambda x, y: 0.17 * max(0, int((y - 6.5) / 0.7)) if y > 6.5 else 0; cobbles(-3.7, 3.7, -7.6, 14.5, rise, 0.33)
    for s in (-1, 1):
        y = -6.5; k = 0 if s < 0 else 2
        while y < 15: w = U(2.7, 3.5); z = rise(0, y); house(T((s * (3.7 + 1.5), y + w / 2, z)) @ RX(-s * 90, 'Z'), w, 2.7, int(rng.integers(2, 4)), k, 0.75); y += w + 0.12; k += 1
        for i, y in enumerate((-3.0, 0.6, 4.2)): stall(T((s * 2.75, y + (0.8 if s > 0 else 0), 0)) @ RX(-s * 78, 'Z'), i + (s > 0), 2.1)
    house(T((-1.5, 17.2, 1.9)), 4.2, 3, 3, 1, 0.8); house(T((3.4, 18.4, 1.9)), 3.6, 3, 4, 4, 0.8); tower(0.6, 24, 0, 1.5, 12.5, 0.4, 4.2, 5); lathe('clock', [(0, 0), (1.0, 0), (1.0, 0.05), (0, 0.06)], emit('clk', (1, 0.8, 0.45), 3), 60, T((0.6, 22.35, 10.6)) @ RX(90, 'X')); [tube('h', [(0.6, 22.2, 10.6), (0.6 + r_ * math.sin(a), 22.2, 10.6 + r_ * math.cos(a))], 0.05, IR, 6) for a, r_ in ((2.95, 0.55), (0.2, 0.8))]
    for (y, z, n, sg) in ((-2.2, 5.0, 9, 0.75), (1.2, 5.5, 10, 0.85), (4.6, 5.4, 10, 0.7), (8.4, 6.6, 9, 0.8), (12, 7.4, 8, 0.8)): string((-3.6, y + U(-0.6, 0.6), z), (3.6, y + U(-0.6, 0.6), z + U(-0.3, 0.3)), n, sg, 1.15, 34, 3)
    for s, y in ((-1, -4.9), (1, -1.0), (-1, 2.7), (1, 6.6)): x = s * 3.42; tube('arm', [(s * 3.75, y, 2.75), (x - s * 0.25, y, 2.8)], 0.03, IR, 8); lantern((x - s * 0.25, y, 2.32), 90, 1.1)
    for i in range(9): s = -1 if i % 2 else 1; r_ = U(0.35, 0.5); box('crate', (r_, r_, r_), WD, T((s * U(1.9, 2.2), -5.6 + i * 1.55, r_ / 2)) @ RX(U(0, 90), 'Z'), 0.02); jar((s * 2.05, -5.6 + i * 1.55, r_), 1.1, None, 10 if i % 2 else 0)
    sky(tear=False, z=26); area((5, 2, 17), (0, 5, 0), 700, 5, (0.4, 0.58, 1.0)); area((0, -9, 6), (0, 2, 1), 120, 4, (0.45, 0.6, 1.0)); fog(0.012, (0.8, 0.9, 1.0), (30, 50, 22), (0, 12, 9)); cam, look, lens, expo, ambient = (0, -7.5, 2.9), (0, 3, 1.35), 28, 0.85, (0.012, 0.022, 0.045)
elif place == 'alley':
    cobbles(-2.6, 2.6, -7.6, 9.4, lambda x, y: -0.05 * max(0, 1 - abs(x) * 1.4), 0.36)
    for s in (-1, 1):
        y = -7; k = 1 if s < 0 else 3
        while y < 9.2: w = U(2.6, 3.4); house(T((s * (2.5 + 1.45), y + w / 2, 0)) @ RX(-s * 90, 'Z'), w, 2.7, 4, k, 0.22); y += w + 0.05; k += 1
    for q in range(9): block((2.6, 0.4, 0.2), T((0, 9.2 + q * 0.34, 0.1 + q * 0.2)), FL)
    wall(-4, 4, 0, 6.2, T((0, 12.6, 0)), 0.6, 0.3, hole=lambda x, z: opening(1.05, 3.7)(x, z) and z > 1.7); arch(0, 3.7, 1.05, T((0, 12.6, 0)), 13, 0.32, 0.6); box('gl', (2.4, 0.04, 3.4), emit('beyond', (1, 0.5, 0.16), 1.6), T((0, 14.2, 3.4)), 0); area((0, 13.6, 3.4), (0, 4, 0), 700, 1.8, (1, 0.52, 0.2), 2.6)
    tube('arm', [(-2.3, 1.6, 3.2), (-1.55, 1.6, 3.3)], 0.035, IR, 8); lantern((-1.55, 1.6, 2.75), 230, 1.35); tube('arm', [(2.3, 6.4, 3.4), (1.6, 6.4, 3.5)], 0.035, IR, 8); lantern((1.6, 6.4, 2.95), 130, 1.2)
    for a, b, z in (((-2.2, -0.6), (2.2, 0.2), 4.7), ((-2.2, 3.6), (2.2, 3.0), 5.4)): # washing
        f = lambda t: Vector((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z - 0.5 * 4 * t * (1 - t))); tube('line', [f(t) for t in np.linspace(0, 1, 20)], 0.012, TIM, 6)
        for i in range(6): t = 0.12 + i * 0.145; p = f(t); w, h = U(0.36, 0.55), U(0.6, 1.0); c = (cloth('ws%d' % i, *[((0.3, 0.28, 0.24), (0.45, 0.42, 0.36)), ((0.06, 0.12, 0.14), (0.1, 0.2, 0.22)), ((0.2, 0.05, 0.045), (0.3, 0.08, 0.07))][i % 3])); v = [(p.x + (u - 0.5) * w, p.y + 0.05 * math.sin(u * 7 + q * 3) * q, p.z - q * h) for q in np.linspace(0, 1, 9) for u in np.linspace(0, 1, 7)]; o = mesh('wash', v, [(r_ * 7 + c_, r_ * 7 + c_ + 1, r_ * 7 + c_ + 8, r_ * 7 + c_ + 7) for r_ in range(8) for c_ in range(6)], c, sub=1); o.modifiers.new('t', 'SOLIDIFY').thickness = 0.01
    for x, y, r_ in ((-1.95, -1.6, 0.6), (-1.85, -0.85, 0.45), (2.0, 0.6, 0.65), (1.95, 1.4, 0.5), (2.0, 1.0, 0.42), (-2.0, 4.6, 0.6), (1.9, -3.2, 0.55)): box('crate', (r_, r_, r_), WD, T((x, y, r_ / 2 + (0.6 if r_ == 0.42 else 0))) @ RX(U(-20, 20), 'Z'), 0.02)
    for x, y in ((-1.9, 0.4), (-2.05, 1.1), (1.9, 3.4), (2.0, 4.1)): [lathe('brl', [(0, 0), (0.26, 0), (0.33, 0.25), (0.34, 0.42), (0.33, 0.6), (0.26, 0.85), (0, 0.85)], WD, 28, T((x, y, 0)))] + [lathe('hp', [(r_, z - 0.025), (r_ + 0.012, z - 0.025), (r_ + 0.012, z + 0.025), (r_, z + 0.025)], IR, 32, T((x, y, 0))) for z, r_ in ((0.12, 0.3), (0.3, 0.338), (0.56, 0.338), (0.74, 0.3))]
    CH = [emit('chalk%d' % i, c, 1.5) for i, c in enumerate(((1, 0.85, 0.5), (0.4, 0.85, 1), (1, 0.45, 0.5)))] # children's chalk drawings, still faintly alight
    def chalk(P, M, k): tube('ch', [M @ Vector((x, 0, z)) for x, z in P], 0.014, CH[k], 5)
    circ = lambda x, z, r_, n=22: [(x + r_ * math.cos(a), z + r_ * math.sin(a)) for a in np.linspace(0, 6.4, n)]
    for s, y, z, sc_ in ((-1, 0.2, 1.35, 0.9), (1, -0.9, 1.5, 1.0), (-1, 5.4, 1.5, 1.1), (1, 2.4, 1.6, 0.8)):
        M = T((s * 2.42, y, z)) @ RX(s * 90, 'Z') @ Sc(sc_, sc_, sc_); chalk(circ(0, 0.3, 0.16), M, 0); [chalk([(0.21 * math.cos(a), 0.3 + 0.21 * math.sin(a)), (0.31 * math.cos(a), 0.3 + 0.31 * math.sin(a))], M, 0) for a in np.linspace(0, 6.28, 10)[:-1]]
        for dx, k in ((-0.45, 1), (0.45, 2)): chalk(circ(dx, -0.1, 0.09), M, k); chalk([(dx, -0.19), (dx, -0.45), (dx - 0.1, -0.62)], M, k); chalk([(dx, -0.45), (dx + 0.1, -0.62)], M, k); chalk([(dx, -0.28), (0.0 if dx else 0, -0.33)], M, k)
    for i in range(7): jar(((-1.5, -1.4, 1.75, 1.6, -1.6, 1.7, -1.75)[i], (-2.4, -2.1, -2.0, 2.4, 3.2, 5.2, -0.8)[i], (0, 0, 0, 0, 0, 0, 0.6)[i]), 1.0, None, 12)
    tube('sg', [(2.4, -0.2, 3.5), (1.55, -0.2, 3.55)], 0.03, IR, 8); [bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13, location=p) or bpy.context.object.data.materials.append(GD) or bpy.ops.object.shade_smooth() for p in ((1.6, -0.2, 3.25), (1.95, -0.2, 3.25), (1.775, -0.2, 2.98))]
    sky(tear=False, z=26); area((2, -2, 14), (0, 3, 0), 420, 3, (0.35, 0.55, 1.0)); area((0, -9, 5), (0, 2, 1), 90, 3, (0.4, 0.58, 1.0)); fog(0.02, (0.8, 0.9, 1.0), (14, 40, 16), (0, 6, 7)); cam, look, lens, expo, ambient = (0, -7.4, 2.7), (0, 3, 1.5), 28, 0.95, (0.01, 0.02, 0.04)
elif place == 'loft': # Nim's home: the room behind the big clock
    PLK = [wood(c) for c in ((0.13, 0.07, 0.035), (0.1, 0.052, 0.026), (0.15, 0.085, 0.04))]; DK = wood((0.055, 0.03, 0.018)); BZ = Mat('bronze').set(Base_Color=(0.42, 0.22, 0.07, 1), Metallic=0.6, Roughness=0.45).m; CZ, CR, CY = 3.75, 2.45, 9.2
    for i in range(24): # floorboards
        x = -4.6 + i * 0.4; y = -8 - U(0, 2)
        while y < 9.2: L = U(2.2, 3.6); box('fl', (0.385, L - 0.02, 0.1), PLK[int(rng.integers(3))], T((x + 0.2, y + L / 2, -0.05 + U(-0.008, 0.008))) @ RX(U(-0.6, 0.6), 'Y')); y += L
    wall(-4.8, 4.8, 0, 8.4, T((0, CY, 0)), 0.62, 0.32, hole=lambda x, z: math.hypot(x, z - CZ) < CR + 0.12)
    ringp = lambda r_, y, n=90: [(r_ * math.cos(a), y, CZ + r_ * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
    lathe('face', [(0, 0), (CR + 0.1, 0), (CR + 0.1, 0.05), (0, 0.06)], emit('clk', (1, 0.70, 0.34), 1.9), 96, T((0, CY + 0.32, CZ)) @ RX(90, 'X')); tube('rim', ringp(CR + 0.1, CY - 0.1), 0.17, BZ, 14, close=True); tube('rim2', ringp(CR * 0.70, CY + 0.12), 0.05, IR, 8, close=True); tube('hub', ringp(0.3, CY + 0.05), 0.09, BZ, 10, close=True)
    for k in range(12): a = k * math.pi / 6; tube('sp', [(0.3 * math.sin(a), CY + 0.12, CZ + 0.3 * math.cos(a)), (CR * math.sin(a), CY + 0.12, CZ + CR * math.cos(a))], 0.03, IR, 6); tube('nm', [(CR * 0.76 * math.sin(a), CY + 0.2, CZ + CR * 0.76 * math.cos(a)), (CR * 0.93 * math.sin(a), CY + 0.2, CZ + CR * 0.93 * math.cos(a))], 0.075 if k % 3 else 0.12, DK, 8)
    for a, L, w_ in ((-0.18, 1.25, 0.12), (0.42, 1.95, 0.085)): tube('hd', [(-0.35 * math.sin(a), CY + 0.22, CZ - 0.35 * math.cos(a)), (L * 0.6 * math.sin(a), CY + 0.22, CZ + L * 0.6 * math.cos(a)), (L * math.sin(a), CY + 0.22, CZ + L * math.cos(a))], [w_, w_ * 1.1, 0.02], DK, 8)
    def gear(p, r_, n, th=0.16, spokes=5, tilt=0.0, mat=None): # a cog standing upright, facing the room
        M = T(p) @ RX(90, 'X') @ RX(tilt, 'Z'); m_ = mat or BZ; lathe('gr', [(r_ * 0.76, -th / 2), (r_, -th / 2), (r_, th / 2), (r_ * 0.76, th / 2), (r_ * 0.76, -th / 2)], m_, 72, M); lathe('gh', [(0, -th * 0.8), (r_ * 0.2, -th * 0.8), (r_ * 0.2, th * 0.8), (0, th * 0.8)], m_, 32, M)
        for k in range(n): box('th', (0.62 * 2 * math.pi * r_ / n * 0.75, 0.17 * r_ ** 0.5, th), m_, M @ RX(360 * k / n, 'Z') @ T((0, r_ + 0.07 * r_ ** 0.5, 0)), 0.02)
        for k in range(spokes): box('sk', (r_ * 0.11, r_ * 0.62, th * 0.7), m_, M @ RX(360 * k / spokes, 'Z') @ T((0, r_ * 0.48, 0)), 0.02)
    gear((-3.35, 8.5, 5.0), 1.25, 24, 0.2, 6, 4); gear((-3.75, 8.2, 2.85), 0.72, 14, 0.18, 5, 9, IR); gear((3.45, 8.5, 5.5), 0.95, 18, 0.2, 5, 0); gear((3.75, 8.3, 3.95), 0.55, 11, 0.16, 4, 5, IR); tube('ax', [(0, CY + 0.1, CZ), (0, 7.4, CZ)], 0.07, IR, 10); gear((0, 7.5, CZ), 0.34, 10, 0.12, 4, 0)
    for s in (-1, 1): # planked walls, rafters and the slope of the roof
        for i in range(40): y = -8 + i * 0.44; box('wl', (0.07, 0.425, 3.5), PLK[int(rng.integers(3))], T((s * 4.45 + U(-0.012, 0.012), y + 0.22, 1.75)))
        for i in range(12): t = (i + 0.5) / 12; box('rf', (0.5, 17.4, 0.05), DK, T((s * 4.6 * (1 - t), 0.6, 3.45 + 4.2 * t + 0.12)) @ RX(s * 42.4, 'Y'))
        for y in (-5.6, -2.7, 0.2, 3.1, 6.0, 8.7): beam(Matrix.Identity(4), (s * 4.5, y, 3.3), (0, y, 7.55), 0.2, 0.17); beam(Matrix.Identity(4), (s * 4.32, y, 0), (s * 4.32, y, 3.5), 0.2, 0.17); beam(Matrix.Identity(4), (s * 4.3, y, 2.5), (s * 3.3, y, 4.3), 0.12, 0.1)
    for y in (-2.7, 3.1, 8.7): beam(Matrix.Identity(4), (-3.0, y, 4.72), (3.0, y, 4.72), 0.2, 0.17) if y != 8.7 else None
    beam(Matrix.Identity(4), (0, -8, 7.5), (0, 9, 7.5), 0.2, 0.2)
    for (y, z, n_, sg) in ((-1.2, 4.35, 8, 0.75), (2.2, 4.6, 9, 0.8), (5.6, 4.9, 8, 0.75)): string((-4.2, y + U(-0.4, 0.4), z), (4.2, y + U(-0.4, 0.4), z + U(-0.2, 0.2)), n_, sg, 1.15, 26, 3)
    # the workbench, where sunlight is made out of fireflies
    box('tb', (1.05, 3.3, 0.1), PLK[2], T((-3.7, 2.3, 1.0))); [box('lg', (0.1, 0.1, 0.96), DK, T((-3.7 + dx, 2.3 + dy, 0.48))) for dx in (-0.42, 0.42) for dy in (-1.5, 1.5)]
    for i in range(11): jar((-3.95 + (i % 2) * 0.46 + U(-0.05, 0.05), 0.95 + i * 0.27, 1.05), U(0.85, 1.25), 0 if i % 3 else 4, 8 if i % 4 == 1 else 0)
    for z in (1.95, 2.65): box('sh', (0.42, 3.0, 0.06), DK, T((-4.2, 2.3, z))); [jar((-4.18, 1.0 + k * 0.33 + U(-0.05, 0.05), z + 0.03), U(0.8, 1.15), None, 0) for k in range(8)]
    # the bed: patchwork, stolen one square at a time
    box('bf', (1.5, 3.0, 0.3), DK, T((3.55, 2.9, 0.22))); box('hb', (1.6, 0.12, 1.15), DK, T((3.55, 4.45, 0.6))); box('mt', (1.4, 2.85, 0.26), cloth('mat', (0.4, 0.36, 0.3), (0.55, 0.5, 0.42)), T((3.55, 2.9, 0.48)), 0.08); QC = [cloth('q%d' % i, c, [x * 1.5 for x in c]) for i, c in enumerate(((0.25, 0.04, 0.05), (0.3, 0.16, 0.03), (0.05, 0.12, 0.17), (0.16, 0.06, 0.18), (0.06, 0.14, 0.07), (0.34, 0.27, 0.18)))]
    for i in range(4):
        for j in range(6): box('q', (0.385, 0.37, 0.07), QC[(i * 2 + j * 3 + (i * j) % 3) % 6], T((2.98 + i * 0.38, 1.66 + j * 0.365, 0.66 + 0.03 * math.sin(i * 1.7 + j))) @ RX(U(-3, 3), 'X') @ RX(U(-3, 3), 'Y'), 0.03)
    for j in range(6): box('q', (0.07, 0.37, 0.42), QC[(j * 5 + 1) % 6], T((2.78, 1.66 + j * 0.365, 0.45)), 0.03)
    box('pl', (1.0, 0.55, 0.22), cloth('pil', (0.55, 0.5, 0.42), (0.7, 0.66, 0.56)), T((3.55, 4.05, 0.72)) @ RX(8, 'X'), 0.09)
    for x, y, r_, z in ((3.7, -0.6, 0.62, 0), (3.6, -1.35, 0.5, 0), (3.72, -0.7, 0.42, 0.62), (-3.8, -0.7, 0.6, 0), (-3.7, -1.5, 0.48, 0), (2.9, 7.6, 0.6, 0), (3.6, 7.5, 0.7, 0), (-2.6, 7.7, 0.55, 0)): box('crate', (r_, r_, r_), WD, T((x, y, r_ / 2 + z)) @ RX(U(-14, 14), 'Z'), 0.02)
    for p, k in (((3.72, -0.7, 1.04), 0), ((-3.8, -0.7, 0.6), 4), ((3.6, -1.35, 0.5), 1), ((2.9, 7.6, 0.6), 2), ((-2.6, 7.7, 0.55), 0), ((-2.7, 0.2, 0.0), 0), ((2.35, 0.7, 0.0), 4), ((-2.9, 4.9, 0.0), 0), ((2.3, 5.4, 0.0), 3), ((-2.3, -2.6, 0), 0), ((2.75, -2.5, 0), 4)): jar(p, U(1.0, 1.35), k, 12)
    box('rug', (3.0, 4.4, 0.03), cloth('rug', (0.2, 0.035, 0.05), (0.3, 0.06, 0.07)), T((0, 1.6, 0.012))); [box('rg', (2.7, 0.12, 0.035), cloth('rg%d' % k, (0.4, 0.22, 0.05), (0.55, 0.32, 0.08)), T((0, -0.35 + k * 3.9, 0.014))) for k in (0, 1)]
    area((0, 8.9, CZ), (0, 0, 0.4), 620, 3.4, (1, 0.66, 0.30)); area((0, -8, 5.5), (0, 2, 1), 110, 4, (0.45, 0.58, 1.0)); area((0, 0, 7.0), (0, 1, 0), 60, 3, (0.5, 0.6, 1.0)); fog(0.012, (1.0, 0.92, 0.8), (12, 24, 12), (0, 2, 4)); cam, look, lens, expo, ambient = (0, -7.4, 2.7), (0, 3, 1.75), 27, 0.75, (0.012, 0.018, 0.035)
elif place == 'gallery': # the Lamplighter's house: a hall with four hundred lamps, and one that is far too bright
    DK = wood((0.05, 0.024, 0.015)); BZ = Mat('bronze').set(Base_Color=(0.5, 0.27, 0.08, 1), Metallic=0.6, Roughness=0.4).m; MB, MW = stone('mblk', (0.03, 0.03, 0.045), var=0.2), stone('mwht', (0.42, 0.39, 0.36), var=0.15); CU, CU2 = cloth('cur', (0.24, 0.02, 0.035), (0.4, 0.05, 0.06)), cloth('crp', (0.22, 0.02, 0.035), (0.34, 0.045, 0.055)); PLW = Mat('panel').set(Base_Color=(0.075, 0.055, 0.075, 1), Roughness=0.8).m
    for i in range(13): # a chequered marble floor
        for j in range(24): x, y = -4.55 + i * 0.76, -8.4 + j * 0.76; box('fl', (0.745, 0.745, 0.1), MB if (i + j) % 2 else MW, T((x, y, -0.05)))
    box('crp', (1.9, 17.0, 0.03), CU2, T((0, 0.4, 0.012))); [box('cg', (0.10, 17.0, 0.036), BZ, T((s * 0.84, 0.4, 0.014))) for s in (-1, 1)]
    for s in (-1, 1): # the shelves
        box('wl', (0.1, 18, 7.2), PLW, T((s * 4.75, 0.6, 3.6)))
        for q, z in enumerate((0.35, 1.12, 1.89, 2.66, 3.43, 4.20, 4.97)):
            box('sh', (0.62, 17.4, 0.06), DK, T((s * 4.42, 0.4, z))); box('sl', (0.05, 17.4, 0.05), BZ, T((s * 4.10, 0.4, z + 0.02)))
            for k in range(29): y = -7.6 + k * 0.58 + U(-0.06, 0.06); jar((s * (4.36 + U(-0.06, 0.06)), y, z + 0.03), U(1.55, 2.05), (0, 4, 0, 1, 4, 0, 2, 4, 3)[int(rng.integers(9))], 9 if (k * 3 + q * 5) % 23 == 0 else 0)
        for y in (-6.4, -3.4, -0.4, 2.6, 5.6, 8.4): box('up', (0.34, 0.22, 6.2), DK, T((s * 4.2, y, 3.1))); box('uc', (0.44, 0.34, 0.16), BZ, T((s * 4.2, y, 5.55))); box('ub', (0.44, 0.34, 0.24), BZ, T((s * 4.2, y, 0.12)))
        box('cor', (0.6, 17.6, 0.4), DK, T((s * 4.4, 0.4, 5.95))); box('cog', (0.1, 17.6, 0.1), BZ, T((s * 4.08, 0.4, 5.85)))
        box('rail', (0.06, 17.4, 0.06), BZ, T((s * 3.98, 0.4, 4.45)))
    for dx in (-0.21, 0.21): tube('ld', [(3.05, -1.2 + dx, 0), (3.97, -1.2 + dx, 4.5)], 0.045, DK, 8) # a ladder on a rail
    for q in range(11): t = (q + 0.7) / 11.4; tube('lr', [(3.05 + 0.92 * t, -1.41, 4.5 * t), (3.05 + 0.92 * t, -0.99, 4.5 * t)], 0.03, DK, 8)
    wall(-4.8, 4.8, 0, 7.2, T((0, 9.2, 0)), 0.9, 0.45, hole=opening(1.95, 3.2)); arch(0, 3.2, 1.95, T((0, 9.05, 0)), 19, 0.36, 0.5, mat=MW); [pillar(s * 2.75, 8.6, 5.6, 0.27, MW) for s in (-1, 1)]
    # the lamp in the alcove, behind its curtains
    box('bk', (4.4, 0.1, 5.6), PLW, T((0, 11.2, 2.8))); lathe('bigb', [(0, 0), (1.0, 0), (1.05, 0.12), (0.5, 0.3), (0.34, 0.9), (0.6, 1.15), (0.95, 1.25), (0.98, 1.4), (0, 1.4)], BZ, 64, T((0, 10.2, 0))); lathe('bigl', [(0, 1.38), (0.86, 1.4), (1.16, 2.1), (1.12, 2.8), (0.7, 3.45), (0, 3.6)], emit('clk', (1, 0.78, 0.40), 4.2), 64, T((0, 10.2, 0))); [tube('cage', [(0.92 * math.cos(a), 10.2 + 0.92 * math.sin(a), 1.4), (1.22 * math.cos(a), 10.2 + 1.22 * math.sin(a), 2.1), (1.18 * math.cos(a), 10.2 + 1.18 * math.sin(a), 2.8), (0.74 * math.cos(a), 10.2 + 0.74 * math.sin(a), 3.5), (0.1 * math.cos(a), 10.2 + 0.1 * math.sin(a), 3.8)], 0.045, BZ, 8) for a in np.linspace(0.26, 6.54, 13)[:-1]]; lathe('crn', [(0, 3.55), (0.62, 3.55), (0.4, 3.9), (0.12, 4.1), (0.2, 4.3), (0, 4.45)], BZ, 48, T((0, 10.2, 0)))
    for s in (-1, 1): # curtains, drawn back in folds and tied
        nu, nv = 46, 40; v = []
        for j in range(nv + 1):
            t = j / nv; w = 1.25 - 0.78 * math.exp(-((t - 0.62) / 0.24) ** 2) - 0.12 * t; z = 5.0 - 4.95 * t
            for i in range(nu + 1): u = i / nu; v.append((s * (2.08 - u * w), 9.42 + 0.10 * math.sin(u * 31 + t * 1.5) * (0.6 + 0.4 * w), z))
        o = mesh('curt', v, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], CU, sub=0); o.modifiers.new('t', 'SOLIDIFY').thickness = 0.03; tube('tie', [(s * 2.12, 9.25, 1.9), (s * 1.85, 9.2, 1.95), (s * 1.60, 9.28, 2.05)], 0.06, BZ, 10)
    tube('rod', [(-2.2, 9.35, 5.05), (2.2, 9.35, 5.05)], 0.06, BZ, 10)
    for R_, z, n_ in ((1.55, 5.05, 12), (0.95, 5.55, 8)): # a chandelier
        tube('ch', [(R_ * math.cos(a), 2.2 + R_ * math.sin(a), z) for a in np.linspace(0, 6.283, 61)[:-1]], 0.055, BZ, 10, close=True); [jar((R_ * math.cos(a), 2.2 + R_ * math.sin(a), z + 0.05), 1.25, 0 if k % 3 else 4, 16 if k % 4 == 0 else 0) for k, a in enumerate(np.linspace(0, 6.283, n_ + 1)[:-1])]; [tube('cw', [(R_ * math.cos(a), 2.2 + R_ * math.sin(a), z), (0, 2.2, 6.9)], 0.02, BZ, 6) for a in np.linspace(0, 6.283, 5)[:-1]]
    tube('cc', [(0, 2.2, 6.7), (0, 2.2, 7.6)], 0.04, BZ, 8)
    for i in range(9): y = -7.8 + i * 2.1; box('bm', (9.6, 0.3, 0.34), DK, T((0, y, 6.55)))
    for x in (-3.2, -1.1, 1.1, 3.2): box('bl', (0.24, 17.6, 0.26), DK, T((x, 0.6, 6.62)))
    box('cl', (9.8, 18, 0.08), PLW, T((0, 0.6, 6.82)))
    for s, y in ((-1, -2.0), (1, 3.4), (-1, 5.2)): # glass cases with the dearest lights in them
        box('cs', (0.85, 0.85, 0.9), DK, T((s * 2.55, y, 0.45))); box('ct', (0.95, 0.95, 0.07), BZ, T((s * 2.55, y, 0.93))); jar((s * 2.55, y, 0.97), 2.7, 0 if y < 4 else 4, 40); [tube('ce', [(s * 2.55 + dx, y + dy, 0.95), (s * 2.55 + dx, y + dy, 1.95)], 0.02, BZ, 6) for dx in (-0.4, 0.4) for dy in (-0.4, 0.4)]; [tube('cf', [(s * 2.55 - 0.4, y + d_, 1.95), (s * 2.55 + 0.4, y + d_, 1.95)], 0.02, BZ, 6) for d_ in (-0.4, 0.4)]; [tube('cf', [(s * 2.55 + d_, y - 0.4, 1.95), (s * 2.55 + d_, y + 0.4, 1.95)], 0.02, BZ, 6) for d_ in (-0.4, 0.4)]
    [area((s * 3.4, 0.5, 2.8), (-s * 1.5, 0.5, 0), 210, 6, (1, 0.62, 0.28), 3.5) for s in (-1, 1)]; area((0, 9.0, 2.6), (0, -2, 0.6), 520, 2.2, (1, 0.74, 0.38)); area((0, 2.2, 5.0), (0, 2, 0), 120, 1.6, (1, 0.7, 0.36)); area((0, -8, 5.5), (0, 2, 1), 130, 4, (0.5, 0.58, 1.0)); fog(0.012, (1.0, 0.92, 0.8), (12, 26, 12), (0, 2, 4)); cam, look, lens, expo, ambient = (0, -7.4, 2.6), (0, 3, 1.95), 27, 0.55, (0.014, 0.016, 0.032)
elif place == 'vault': # under the Lamplighter's house: the people who could not pay
    DK = wood((0.05, 0.03, 0.02)); BZ = Mat('bronze').set(Base_Color=(0.45, 0.25, 0.08, 1), Metallic=0.6, Roughness=0.4).m; CP = Mat('copper').set(Base_Color=(0.5, 0.2, 0.09, 1), Metallic=0.6, Roughness=0.4).m; PIPE = emit('pipe', (1, 0.66, 0.24), 2.6); BRK = [stone('brk%d' % i, c, var=0.4) for i, c in enumerate(((0.11, 0.12, 0.15), (0.09, 0.1, 0.13), (0.13, 0.13, 0.15)))]; PALE = Mat('pale').set(Base_Color=(0.34, 0.36, 0.42, 1), Roughness=0.8).m; SH = cloth('sheet', (0.3, 0.33, 0.4), (0.42, 0.46, 0.54)); BL = [cloth('bl%d' % i, c, [x * 1.4 for x in c]) for i, c in enumerate(((0.10, 0.13, 0.19), (0.13, 0.12, 0.18), (0.09, 0.15, 0.17)))]; TG = Mat('tag').set(Base_Color=(0.62, 0.58, 0.48, 1), Roughness=0.8).m
    floor(-4.6, 4.6, -8.4, 9.6, 1.0, 0.8, jag=0.02)
    for s in (-1, 1): wall(-8.6, 9.6, 0, 2.7, T((s * 4.55, 0, 0)) @ RX(90, 'Z'), 0.7, 0.34, mat=ST)
    for j in range(29): # the brick vault
        y = -8.4 + j * 0.64
        for i in range(19): a = math.pi * (i + 0.5 + (0.5 if j % 2 else 0) - 0.25) / 19; block((0.70, 0.62, 0.22), T((4.42 * math.cos(a), y + 0.32, 2.62 + 3.6 * math.sin(a))) @ Matrix.Rotation(-(a - math.pi / 2), 4, 'Y'), BRK[int(rng.integers(3))])
    for y in (-6.6, -2.4, 1.8, 6.0): arch(0, 2.62, 4.0, T((0, y, 0)), 25, 0.42, 0.55, point=0.82); [block((0.62, 0.7, 0.5), T((s * 4.05, y, 0.25 + q * 0.5))) for s in (-1, 1) for q in range(5)]; [block((0.8, 0.86, 0.2), T((s * 4.05, y, 2.58))) for s in (-1, 1)]
    wall(-4.6, 4.6, 0, 7.0, T((0, 9.5, 0)), 0.74, 0.36)
    # the beds, with a tag on every one
    for s in (-1, 1):
        for n_, y in enumerate((-5.4, -3.6, -1.2, 0.6, 3.0, 4.8)):
            y += 0.25 * s; [tube('bp', [(s * x, y + dy, 0), (s * x, y + dy, h_)], 0.035, IR, 8) for x, h_ in ((1.72, 0.74), (3.86, 1.16)) for dy in (-0.46, 0.46)]; [tube('br', [(s * x, y - 0.46, h_), (s * x, y + 0.46, h_)], 0.03, IR, 8) for x, h_ in ((1.72, 0.72), (3.86, 1.13), (3.86, 0.8))]; [tube('bs', [(s * 1.72, y + dy, 0.4), (s * 3.86, y + dy, 0.4)], 0.035, IR, 8) for dy in (-0.46, 0.46)]
            box('mt', (2.05, 0.88, 0.18), SH, T((s * 2.79, y, 0.5)), 0.05); box('pw', (0.5, 0.7, 0.16), SH, T((s * 3.55, y, 0.68)), 0.07); k = (n_ + (s > 0)) % 3
            for c_, r_ in (((2.70, 0.64), (0.62, 0.34, 0.21)), ((2.15, 0.62), (0.46, 0.27, 0.17)), ((1.90, 0.66), (0.14, 0.24, 0.20)), ((3.08, 0.66), (0.30, 0.38, 0.20))): bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=18, radius=1); o = bpy.context.object; o.data.materials.append(BL[k]); bpy.ops.object.shade_smooth(); o.matrix_world = T((s * c_[0], y, c_[1])) @ Sc(*r_)
            box('bk', (1.52, 0.96, 0.07), BL[k], T((s * 2.46, y, 0.60)), 0.03); [box('bh', (1.50, 0.05, 0.28), BL[k], T((s * 2.46, y + dy, 0.50)), 0.02) for dy in (-0.47, 0.47)]; box('bt', (0.16, 0.98, 0.09), SH, T((s * 3.16, y, 0.66)), 0.03)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.155); o = bpy.context.object; o.data.materials.append(PALE); bpy.ops.object.shade_smooth(); o.matrix_world = T((s * 3.50, y, 0.84)) @ Sc(1.1, 0.92, 0.95); lathe('cap', [(0.165, 0), (0.15, 0.08), (0.09, 0.2), (0.03, 0.32), (0, 0.34)], SH, 24, T((s * 3.58, y, 0.86)) @ RX(s * 62, 'Y')); box('tg', (0.02, 0.24, 0.16), TG, T((s * 1.69, y, 0.56)), 0.01)
            tube('pi', [(s * 3.3, y + 0.30, 0.86), (s * 3.62, y + 0.42, 1.2), (s * 3.94, y + 0.44, 1.7), (s * 3.98, y + 0.44, 2.6), (s * 3.55, y + 0.44, 4.1), (s * 2.5, y + 0.44, 5.25), (s * 1.1, y + 0.44, 5.72), (s * 0.1, y + 0.44, 5.62)], 0.042, PIPE, 10); [lathe('rg', [(0.045, -0.05), (0.085, -0.04), (0.085, 0.04), (0.045, 0.05)], BZ, 16, T((s * 3.98, y + 0.44, z))) for z in (1.75, 2.5)]; lathe('fn', [(0.03, 0), (0.05, 0.05), (0.15, 0.13), (0.14, 0.14), (0, 0.06)], BZ, 20, T((s * 3.24, y + 0.24, 0.92)) @ RX(180, 'X')); LIT.append((Vector((s * 3.98, y + 0.44, 2.1)), 0.32))
    tube('mp', [(0, -8.4, 5.6), (0, 6.6, 5.6), (0, 7.7, 5.4), (0, 8.1, 4.7), (0, 8.1, 4.1)], 0.13, PIPE, 16); [tube('mr', [(0.17 * math.cos(a), y, 5.6 + 0.17 * math.sin(a)) for a in np.linspace(0, 6.283, 21)[:-1]], 0.05, BZ, 8, close=True) for y in np.arange(-7.6, 6.8, 1.2)]
    # the still: everybody's light, boiled down
    lathe('fu', [(0, 0), (1.35, 0), (1.35, 0.14), (1.15, 0.2), (1.1, 0.95), (1.25, 1.02), (1.25, 1.14), (0, 1.14)], CP, 64, T((0, 8.1, 0))); lathe('st', [(0, 1.12), (0.7, 1.16), (1.22, 1.6), (1.36, 2.1), (1.2, 2.65), (0.75, 3.1), (0, 3.2)], emit('clk', (1, 0.72, 0.30), 3.2), 72, T((0, 8.1, 0))); lathe('sc', [(0, 3.05), (0.8, 3.02), (0.72, 3.25), (0.42, 3.5), (0.3, 4.1), (0.36, 4.2), (0, 4.24)], CP, 56, T((0, 8.1, 0)))
    [tube('sb', [(r_ * math.cos(a), 8.1 + r_ * math.sin(a), z) for r_, z in ((0.75, 1.15), (1.26, 1.6), (1.41, 2.1), (1.24, 2.66), (0.78, 3.08))], 0.05, CP, 8) for a in np.linspace(0.2, 6.48, 11)[:-1]]; tube('sr', [(1.42 * math.cos(a), 8.1 + 1.42 * math.sin(a), 2.1) for a in np.linspace(0, 6.283, 61)[:-1]], 0.055, CP, 8, close=True)
    for s in (-1, 1): tube('co', [(s * 0.35, 8.0, 3.9), (s * 1.3, 7.9, 4.1), (s * 2.0, 7.8, 3.4), (s * 2.0, 7.8, 1.9), (s * 2.0, 7.8, 1.32)], 0.06, CP, 10); box('tb', (1.7, 0.7, 0.08), DK, T((s * 2.4, 7.7, 0.86))); [box('tl', (0.08, 0.08, 0.84), DK, T((s * 2.4 + dx, 7.7 + dy, 0.42))) for dx in (-0.78, 0.78) for dy in (-0.28, 0.28)]; [jar((s * 2.4 - 0.62 + k * 0.31, 7.7 + U(-0.12, 0.12), 0.9), U(1.35, 1.7), 0 if k % 2 else 4, 14 if k == 2 else 0) for k in range(5)]
    for x, y, r_ in ((-1.35, -6.4, 0.5), (1.5, -7.0, 0.55), (3.6, 7.0, 0.6), (-3.7, 7.1, 0.5)): box('crate', (r_, r_, r_), WD, T((x, y, r_ / 2)) @ RX(U(-20, 20), 'Z'), 0.02)
    [jar((x, y, z), s_, k, 10) for x, y, z, s_, k in ((-1.35, -6.4, 0.5, 1.3, 2), (1.05, -3.4, 0, 1.2, 2), (-1.0, 0.6, 0, 1.2, 2), (1.0, 3.6, 0, 1.2, 2))]
    area((0, 7.0, 2.4), (0, -2, 0.4), 420, 2.0, (1, 0.68, 0.30)); area((0, -8, 5.0), (0, 2, 1), 190, 4, (0.42, 0.62, 1.0)); [area((0, y, 5.0), (0, y, 0), 60, 3.0, (0.40, 0.66, 1.0)) for y in (-4, 1.5)]; [area((s * 3.7, 0, 3.0), (s * 2.6, 0, 0), 60, 7, (1, 0.66, 0.30), 0.4) for s in (-1, 1)]; fog(0.018, (0.8, 0.92, 1.0), (12, 26, 12), (0, 2, 4)); cam, look, lens, expo, ambient = (0, -7.6, 2.75), (0, 3, 1.6), 27, 0.7, (0.012, 0.02, 0.036)
else: # hock: the whole hill, the clock, and a dawn that is only a line
    hill = lambda x, y: 17 * math.exp(-((x / 9.5) ** 2 + ((y - 38) / 11.5) ** 2)) - 1.5; gz = lambda X, Y: 17 * np.exp(-((X / 9.5) ** 2 + ((Y - 38) / 11.5) ** 2)) - 1.9 + 0.15 * fbm(X * 0.4, Y * 0.4, 4); terrain(-90, 90, 2, 110, gz, stone('ground', (0.03, 0.032, 0.04), moss=0.4), 200); proto = []
    for q in range(6): # a few whole houses, reused
        bpy.context.view_layer.update(); before = set(bpy.data.objects); hgt = house(I4 if 'I4' in globals() else Matrix.Identity(4), U(2.0, 2.9), 2.2, int(rng.integers(2, 4)), q, 0.7); bpy.context.view_layer.update(); new = [o for o in bpy.data.objects if o not in before]; proto.append([(o.data, o.matrix_world.copy()) for o in new]); [bpy.data.objects.remove(o) for o in new]
    placed = []
    for i in range(2600):
        a, r_ = U(math.pi * 0.86, math.pi * 2.14), U(2.6, 19); x, y = r_ * math.cos(a) * 1.02, 38 + r_ * math.sin(a) * 1.05
        if any((x - u) ** 2 + (y - v) ** 2 < 5.6 for u, v in placed): continue
        placed.append((x, y)); M = T((x, y, hill(x, y) - 0.5)) @ RX(math.degrees(math.atan2(x, -(y - 38)) * 0.7) + U(-16, 16), 'Z'); [put(me, M @ m_) for me, m_ in proto[int(rng.integers(6))]]
        if U(0, 1) < 0.8: jar((x + U(-1, 1), y - 1.7, hill(x, y - 1.7) + U(0.6, 2.2)), U(1.6, 2.4), None, 42 if len(placed) % 3 == 0 else 0)
        if len(placed) > 190: break
    print('houses', len(placed)); z0 = hill(0, 38) - 0.6; tower(0, 39, z0, 2.0, 12.5, 0.42, 6.0, 4); [tower(s * 3.0, 40, z0 - 0.5, 1.0, 8.2, 0.36, 3.2, 3) for s in (-1, 1)]; cz = z0 + 9.6
    lathe('face', [(0, 0), (1.55, 0), (1.55, 0.06), (0, 0.08)], emit('clk', (1, 0.78, 0.42), 2.6), 72, T((0, 36.75, cz)) @ RX(90, 'X')); lathe('rim', [(1.5, -0.12), (1.78, -0.12), (1.78, 0.14), (1.5, 0.14), (1.5, -0.12)], GD, 72, T((0, 36.7, cz)) @ RX(90, 'X')); [tube('tk', [(1.2 * math.sin(a), 36.55, cz + 1.2 * math.cos(a)), (1.42 * math.sin(a), 36.55, cz + 1.42 * math.cos(a))], 0.05, IR, 6) for a in np.linspace(0, 6.283, 13)[:-1]]; [tube('hd', [(-0.2 * r_ * math.sin(a), 36.5, cz - 0.2 * r_ * math.cos(a)), (r_ * math.sin(a), 36.5, cz + r_ * math.cos(a))], [0.1, 0.03], IR, 8) for a, r_ in ((3.05, 0.85), (0.1, 1.25))]
    n0 = set(bpy.data.objects)
    # the rooftop the heroes stand on
    y = -8
    while y < 1.6: put(brick(TILE[0], int(rng.integers(5))), T((0, y, -0.25 - 0.02 * (y + 8))) @ RX(-4, 'X') @ Sc(0.01, 0.01, 0.01)); y += 1
    for q in range(30):
        yy = -8 + q * 0.3; xx = -6 - (q % 2) * 0.17
        while xx < 6: w = U(0.3, 0.38); put(brick(TILE[(q // 9) % 3 if 0 else 0], int(rng.integers(5))), T((xx + w / 2, yy, -0.1 + U(-0.012, 0.012))) @ RX(7, 'X') @ Sc(w - 0.015, 0.4, 0.05)); xx += w
    box('eave', (13, 0.22, 0.2), TIM, T((0, 1.05, -0.12)), 0.03); [jar((x, U(-3.5, 0.6), -0.04), U(1.2, 1.7), None, 40) for x in (-2.6, -2.05, 2.3, 2.75, -1.5)]; [[block((0.5, 0.5, 0.26), T((s * 3.5, -1.4, 0.1 + q * 0.27))) for q in range(6)] for s in (-1, 1)]
    bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o not in n0]: o.matrix_world = T((0, 0, 5.2)) @ o.matrix_world
    LIT[:] = [(p + Vector((0, 0, 5.2)), k) if p.y < 1.6 else (p, k) for p, k in LIT]
    if os.environ.get('DAY'): # the same city, on the first morning in twenty years
        [bpy.data.objects.remove(o_) for o_ in list(bpy.data.objects) if o_.type == 'LIGHT']; LIT[:] = []
        sky(tear=False, y=125, w=320, h=210, z=44); L_ = bpy.data.lights.new('sun', 'SUN'); L_.energy = 7.5; L_.color = (1, 0.80, 0.52); L_.angle = 0.02; o_ = link(bpy.data.objects.new('sun', L_)); o_.rotation_euler = (Vector((0, 34, 6)) - Vector((46, 4, 34))).to_track_quat('-Z', 'Y').to_euler(); cam, look, lens, H, expo, ambient = (0, -8.4, 7.8), (0, 18, 10.6), 27, 1.9, 0.9, (0.50, 0.62, 0.95)
    else:
        m = emit('dawn', (1, 0.55, 0.18), 3.2); mesh('dawn', [(-160, 118, 6.6), (160, 118, 6.6), (160, 118, 7.6), (-160, 118, 7.6)], [(0, 1, 2, 3)], m); m2 = emit('dawn2', (0.75, 0.24, 0.09), 0.5); mesh('dawn2', [(-160, 118.5, -6), (160, 118.5, -6), (160, 118.5, 11), (-160, 118.5, 11)], [(0, 1, 2, 3)], m2)
        sky(tear=False, y=125, w=320, h=210, z=44); area((14, 0, 26), (0, 32, 4), 9000, 8, (0.4, 0.58, 1.0)); area((-26, 20, 22), (0, 36, 8), 6000, 8, (0.35, 0.5, 1.0)); area((0, 70, 9), (0, 30, 6), 9000, 14, (1, 0.5, 0.2)); area((3, -9, 6), (0, -2, 0), 160, 3, (0.45, 0.6, 1.0)); fog(0.0042, (0.75, 0.86, 1.0), (110, 90, 40), (0, 38, 16), 0.5); cam, look, lens, H, expo, ambient = (0, -8.4, 7.8), (0, 18, 10.6), 27, 1.9, 1.05, (0.01, 0.018, 0.04)
