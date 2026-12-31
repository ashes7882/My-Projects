"""A place to fight in, as real geometry that the phone can draw: python arena3d.py <out folder> <samples> [market]
Metres; x to the right, y away from our side, z up. Our side stands near y = -3, theirs near y = +4, and there are buildings all the way round, because the camera turns.
Every corner carries: place, texture place, which surface, a tint, how much it glows by itself, and how much light falls on it (worked out by Blender).
Written: <name>.json, and <name>.bin: every corner as planes of differences, squeezed. All surfaces are little grids, so the triangles need not be written down. js/arena.js reads them.
"""
import bpy, sys, json, math, random, numpy as np
from mathutils import Vector, Matrix
A = sys.argv[1:]; OUT = A[0].rstrip('/') + '/'; SPP = int(A[1]); R = random.Random(11); pi = math.pi
L = {n: i for i, n in enumerate(['cobble', 'blocks', 'planks', 'beam', 'plaster', 'roof', 'cloth', 'plain', 'flags'])}; SIZE = dict(cobble=3.0, blocks=2.6, planks=1.3, beam=0.62, plaster=3.4, roof=2.3, cloth=1.6, plain=1.4)
P, UV, MAT, TINT, GLOW, NRM, TRI, LAMPS, GRIDS = [], [], [], [], [], [], [], [], []
class At: # a corner of the world to build in: u to the right, v towards the square, w up
    def __init__(s, o=(0, 0, 0), a=0, lean=(0, 0)): s.o = Vector(o); s.r = Vector((math.cos(a), math.sin(a), 0)); s.n = Vector((math.sin(a), -math.cos(a), 0)); s.l = lean
    def __call__(s, u, v, w): return s.o + s.r * (u + s.l[0] * w) + s.n * (v + s.l[1] * w) + Vector((0, 0, w))
    def d(s, u, v, w): return s.r * u + s.n * v + Vector((0, 0, w))
W0 = At()
def quad(a, b, c, d, n, mat, tint=(1, 1, 1), glow=0.0, step=1.1, along=None, scale=1.0, shift=None, round_=None): # round_: which way each of the four corners faces, for things that are round; a b c d go round; n: which way it faces; along: the direction the texture runs in
    a, b, c, d = map(Vector, (a, b, c, d)); m = (b - a).cross(d - a); n = Vector(n); ra = list(round_) if round_ else None
    if m.length < 1e-9: m = (c - b).cross(d - c)
    if m.dot(n) < 0:
        b, d = d, b
        if ra: ra[1], ra[3] = ra[3], ra[1]
    m = (b - a).cross(d - a); m = (m if m.length > 1e-9 else (c - b).cross(d - c)).normalized(); e = Vector(along) if along else (b - a); e = (e - m * e.dot(m)).normalized(); f = m.cross(e); k = 1 / (SIZE[mat] * scale); sh = shift or (R.random(), R.random())
    nu = max(1, math.ceil(max((b - a).length, (c - d).length) / step)); nv = max(1, math.ceil(max((d - a).length, (c - b).length) / step)); o = len(P)
    GRIDS.append((o, nu + 1, nv + 1))
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, v = i / nu, j / nv; p = (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v; P.append(p[:]); UV.append((p.dot(e) * k + sh[0], p.dot(f) * k + sh[1])); MAT.append(L[mat]); TINT.append(tint); GLOW.append(glow); NRM.append(((ra[0] * (1 - u) + ra[1] * u) * (1 - v) + (ra[3] * (1 - u) + ra[2] * u) * v).normalized()[:] if ra else m[:])
    for j in range(nv):
        for i in range(nu): q = o + j * (nu + 1) + i; TRI.extend((q, q + 1, q + nu + 2, q, q + nu + 2, q + nu + 1))
def box(T, c, size, mat, tint=(1, 1, 1), glow=0.0, rot=0, tilt=0, step=1.1, faces='udlrfb', long=None, scale=1.0): # c: the middle; size along u, v, w; rot: turned about the upright; tilt: leaning to the side (about v)
    hu, hv, hw = [q / 2 for q in size]; cr, sr, ct, st = math.cos(rot), math.sin(rot), math.cos(tilt), math.sin(tilt)
    def q(u, v, w): u, w = u * ct - w * st, u * st + w * ct; return T(c[0] + u * cr - v * sr, c[1] + u * sr + v * cr, c[2] + w)
    def dr(u, v, w): u, w = u * ct - w * st, u * st + w * ct; return T.d(u * cr - v * sr, u * sr + v * cr, w)
    ax = long if long is not None else max(range(3), key=lambda i: size[i]); al = dr(*[(1, 0, 0), (0, 1, 0), (0, 0, 1)][ax]); al2 = dr(1, 0, 0) if ax != 0 else dr(0, 1, 0)
    F = dict(u=((-hu, -hv, hw), (hu, -hv, hw), (hu, hv, hw), (-hu, hv, hw), (0, 0, 1)), d=((-hu, -hv, -hw), (hu, -hv, -hw), (hu, hv, -hw), (-hu, hv, -hw), (0, 0, -1)), l=((-hu, -hv, -hw), (-hu, hv, -hw), (-hu, hv, hw), (-hu, -hv, hw), (-1, 0, 0)), r=((hu, -hv, -hw), (hu, hv, -hw), (hu, hv, hw), (hu, -hv, hw), (1, 0, 0)), f=((-hu, hv, -hw), (hu, hv, -hw), (hu, hv, hw), (-hu, hv, hw), (0, 1, 0)), b=((-hu, -hv, -hw), (hu, -hv, -hw), (hu, -hv, hw), (-hu, -hv, hw), (0, -1, 0)))
    for k in faces: a = F[k]; n = dr(*a[4]); quad(q(*a[0]), q(*a[1]), q(*a[2]), q(*a[3]), n, mat, tint, glow, step, al if abs(al.dot(n)) < 0.5 else al2, scale)
def lathe(T, c, prof, mat, n=12, tint=(1, 1, 1), glow=0.0, cap=True):
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        for i in range(n):
            a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n; f = lambda r, t, z: T(c[0] + r * math.cos(t), c[1] + r * math.sin(t), c[2] + z); m = (a + b) / 2; nz = r0 - r1; nr = z1 - z0; quad(f(r0, a, z0), f(r0, b, z0), f(r1, b, z1), f(r1, a, z1), T.d(math.cos(m) * nr, math.sin(m) * nr, nz), mat, tint, glow, 9, T.d(0, 0, 1), shift=(0.2, i * 0.09), round_=[T.d(math.cos(q) * abs(nr) + 1e-6, math.sin(q) * abs(nr), nz).normalized() for q in (a, b, b, a)])
    if cap: r, z = prof[-1]; [quad(T(*c[:2], c[2] + z), T(c[0] + r * math.cos(2 * pi * i / n), c[1] + r * math.sin(2 * pi * i / n), c[2] + z), T(c[0] + r * math.cos(2 * pi * (i + .5) / n), c[1] + r * math.sin(2 * pi * (i + .5) / n), c[2] + z), T(c[0] + r * math.cos(2 * pi * (i + 1) / n), c[1] + r * math.sin(2 * pi * (i + 1) / n), c[2] + z), T.d(0, 0, 1), mat, tint, glow, 9) for i in range(n)]
FAR = False; WARM = (1.0, 0.58, 0.20); DARK = (0.30, 0.27, 0.36)
def lamp(p, power, col=(1.0, 0.52, 0.17), size=0.12): LAMPS.append((tuple(p), power, col, size))
def lantern(T, c, s=1.0, power=60): # four panes in a dark frame, with a hat
    u, v, w = c; box(T, (u, v, w), (0.20 * s, 0.20 * s, 0.30 * s), 'plain', WARM, 2.4, faces='lrfb'); [box(T, (u + a * 0.11 * s, v + b * 0.11 * s, w), (0.035 * s, 0.035 * s, 0.34 * s), 'plain', (0.16, 0.14, 0.20)) for a in (-1, 1) for b in (-1, 1)]; box(T, (u, v, w - 0.18 * s), (0.27 * s, 0.27 * s, 0.05 * s), 'plain', (0.16, 0.14, 0.20)); lathe(T, (u, v, w + 0.165 * s), [(0.20 * s, 0), (0.05 * s, 0.13 * s), (0.02 * s, 0.17 * s)], 'plain', 4, (0.18, 0.15, 0.22))
    if power: lamp(T(u, v + 0.02, w), power)
def jar(T, c, s=1.0): lathe(T, c, [(0.055 * s, 0), (0.075 * s, 0.03 * s), (0.075 * s, 0.13 * s), (0.05 * s, 0.17 * s)], 'plain', 7, (1.0, 0.66, 0.26), 2.0, False); lathe(T, (c[0], c[1], c[2] + 0.17 * s), [(0.056 * s, 0), (0.056 * s, 0.035 * s)], 'plain', 7, (0.35, 0.26, 0.20))
def window(T, u, w, wd, ht, v, lit, col, shutters=True, bars=2):
    if FAR: # seen from far away: one pane, with a dark cross and sill
        if not lit: return
        box(T, (u, v + 0.05, w), (wd, 0.02, ht), 'plain', WARM, 1.1 if lit > 1 else 0.8, faces='f', step=9); box(T, (u, v + 0.08, w), (0.07, 0.02, ht), 'plain', DARK, faces='f', step=9); box(T, (u, v + 0.08, w + ht * 0.08), (wd, 0.02, 0.07), 'plain', DARK, faces='f', step=9); return
    box(T, (u, v + 0.02, w), (wd, 0.03, ht), 'plain', WARM if lit else (0.16, 0.20, 0.36), (1.25 if lit > 1 else 0.85) if lit else 0.10, faces='f', step=9); f = 0.09
    for a, b, c, d in ((-wd / 2 - f / 2, 0, f, ht + 2 * f), (wd / 2 + f / 2, 0, f, ht + 2 * f), (0, ht / 2 + f / 2, wd + 2 * f, f), (0, -ht / 2 - f / 2, wd + 4 * f, f * 1.2)): box(T, (u + a, v + 0.07, w + b), (c, 0.14, d), 'beam', (1.1, 1.0, 1.0), faces='udlrf', step=9)
    for i in range(1, bars): box(T, (u - wd / 2 + wd * i / bars, v + 0.05, w), (0.045, 0.05, ht), 'beam', faces='lrf', step=9)
    box(T, (u, v + 0.05, w + ht * 0.08), (wd, 0.05, 0.045), 'beam', faces='udf', step=9)
    if shutters: [box(T, (u + s * (wd / 2 + f + wd * 0.24), v + 0.06, w), (wd * 0.46, 0.05, ht + 0.06), 'planks', col, faces='udlrf', step=9, long=2) for s in (-1, 1)]
COLS = [(0.55, 1.35, 1.65), (1.55, 0.62, 0.62), (0.85, 1.25, 0.72), (1.55, 1.10, 0.45), (0.85, 0.75, 1.75), (0.6, 0.95, 1.75)]; WALLS = [(1, 1, 1), (1.05, 0.88, 0.78), (0.86, 0.92, 1.02), (1.08, 1.02, 0.84), (0.98, 0.80, 0.78)]; ROOFS = [(1, 1, 1), (0.72, 0.86, 1.35), (1.2, 0.92, 0.72), (0.8, 1.05, 1.1), (1.05, 0.75, 1.0)]
def house(o, a, w, d, floors, seed, lights=0.7, detail=True, lean=0.0, lantern_on=True):
    global R, FAR; keep, R = R, random.Random(seed); FAR = not detail; T = At(o, a, (lean, 0)); col, wall, rf = R.choice(COLS), R.choice(WALLS), R.choice(ROOFS); z = 0; g = 2.9; st = 1.05 if detail else 2.6
    box(T, (0, -d / 2, g / 2), (w, d, g), 'blocks', (0.95, 0.92, 0.98), faces='lrfb' if detail else 'lrf', step=st, long=0)
    if detail: # the ground floor: a door, a shop window, a step
        s = R.choice((-1, 1)); du = s * w * 0.27; box(T, (du, 0.03, 1.12), (1.06, 0.10, 2.2), 'planks', col, faces='udlrf', long=2, step=1.2); [box(T, (du + q * 0.62, 0.07, 1.18), (0.16, 0.22, 2.36), 'beam', faces='udlrf') for q in (-1, 1)]; box(T, (du, 0.09, 2.42), (1.6, 0.28, 0.2), 'beam'); box(T, (du, 0.30, 0.09), (1.5, 0.6, 0.18), 'blocks'); lathe(T, (du + 0.36, 0.10, 1.05), [(0.05, 0), (0.05, 0.08)], 'plain', 6, (1.3, 0.9, 0.4))
        window(T, -s * w * 0.20, 1.55, 1.5, 1.15, 0, 2 if R.random() < lights else 0, col, False, 3)
        if lantern_on: box(T, (du - s * 0.95, 0.24, 2.45), (0.06, 0.5, 0.06), 'plain', DARK); lantern(T, (du - s * 0.95, 0.44, 2.16), 1.0, 55)
    z = g; out = 0
    for f in range(floors): # upper floors reach a little further out each time
        h = 2.55; out += 0.34; dd = d + out; ww = w + 0.10 * (f + 1); box(T, (0, out - dd / 2, z + h / 2), (ww, dd, h), 'plaster', wall, faces='lrfb' if detail else 'lrf', step=st); 
        if detail:
            [box(T, (-ww / 2 + 0.35 + (ww - 0.7) * i / 4, out - 0.14, z - 0.08), (0.17, 0.5, 0.17), 'beam', faces='udlrf') for i in range(5)] # beam ends that carry the floor
        v = out + 0.03; [box(T, (0, v, z + q), (ww + 0.12, 0.12, 0.20), 'beam', faces='udlrf', step=st) for q in (0.08, h - 0.08)]; n = max(2, round(ww / 1.55)); xs = [-ww / 2 + ww * i / n for i in range(n + 1)]
        for i, x in enumerate(xs if detail else ()): box(T, (x + (0.06 if i == 0 else -0.06 if i == n else 0), v, z + h / 2), (0.17, 0.12, h - 0.3), 'beam', faces='lrf', step=st)
        for s in (-1, 1) if detail else (): [box(T, (s * (ww / 2 + 0.03), out - dd * q, z + h / 2), (0.12, 0.17, h), 'beam', faces='lrfb', step=st) for q in ((0.02, 0.33, 0.66) if detail else (0.02,))]; box(T, (s * (ww / 2 + 0.03), out - dd / 2, z + 0.08), (0.12, dd, 0.2), 'beam', faces='udlr', step=st)
        for i in range(n):
            m = (xs[i] + xs[i + 1]) / 2; q = R.random()
            if q < 0.66: window(T, m, z + h * 0.52, 0.72, 1.06, v - 0.03, (2 if R.random() < 0.6 else 1) if R.random() < lights else 0, col, detail, 2)
            elif detail: ln = math.hypot(xs[i + 1] - xs[i], h - 0.4); [box(T, (m, v - 0.02, z + h / 2), (0.13, 0.10, ln * 0.93), 'beam', faces='lrf', tilt=t, step=st) for t in ((math.atan2(xs[i + 1] - xs[i], h - 0.4),) if q < 0.86 else (math.atan2(xs[i + 1] - xs[i], h - 0.4), -math.atan2(xs[i + 1] - xs[i], h - 0.4)))]
        z += h
    dd = d + out; ww = w + 0.1 * floors; gable = R.random() < 0.6; ov = 0.42
    if gable: # the pointed side looks at the square
        hh = ww * R.uniform(0.52, 0.66); a_, b_, c_ = T(-ww / 2, out, z), T(ww / 2, out, z), T(0, out, z + hh); mid = T(0, out, z); quad(a_, b_, c_, c_, T.d(0, 1, 0), 'plaster', wall, step=0.6 if detail else 1.6); quad(T(-ww / 2, out - dd, z), T(ww / 2, out - dd, z), T(0, out - dd, z + hh), T(0, out - dd, z + hh), T.d(0, -1, 0), 'plaster', wall, step=0.6 if detail else 1.6)
        for s in (-1, 1):
            e = ov * hh / (ww / 2); p = [T(s * (ww / 2 + ov), out + ov, z - e), T(s * (ww / 2 + ov), out - dd - ov, z - e), T(0, out - dd - ov, z + hh), T(0, out + ov, z + hh)]; up = T.d(s * hh, 0, ww / 2).normalized(); quad(*p, up, 'roof', rf, step=st, along=T.d(0, s, 0)); th = up * 0.14; quad(*[q - th for q in p], -up, 'planks', (0.7, 0.7, 0.8), step=st); quad(p[0], p[3], p[3] - th * 1.6, p[0] - th * 1.6, T.d(0, 1, 0), 'beam', (1.2, 1.1, 1.0), step=st); quad(p[0], p[1], p[1] - th, p[0] - th, T.d(s, 0, 0), 'beam', step=st)
            if detail: ln = math.hypot(ww / 2, hh); box(T, (s * ww / 4, out + 0.04, z + hh / 2 - 0.12), (0.17, 0.12, ln), 'beam', faces='lrf', tilt=s * math.atan2(ww / 2, hh) * -1 * -1)
        window(T, 0, z + hh * 0.36, 0.62, 0.8, out, 1 if R.random() < lights else 0, col, False)
        if detail: box(T, (0, out + 0.03, z + hh * 0.74), (0.16, 0.12, hh * 0.42), 'beam', faces='lrf')
    else: # the long side of the roof looks at the square
        hh = dd * R.uniform(0.42, 0.52)
        for s in (-1, 1):
            e = ov * hh / (dd / 2); mid = out - dd / 2; p = [T(-ww / 2 - ov, mid + s * (dd / 2 + ov), z - e), T(ww / 2 + ov, mid + s * (dd / 2 + ov), z - e), T(ww / 2 + ov, mid, z + hh), T(-ww / 2 - ov, mid, z + hh)]; up = T.d(0, s * hh, dd / 2).normalized(); quad(*p, up, 'roof', rf, step=st, along=T.d(-s, 0, 0)); th = up * 0.14; quad(*[q - th for q in p], -up, 'planks', (0.7, 0.7, 0.8), step=st); quad(p[0], p[1], p[1] - th * 1.5, p[0] - th * 1.5, T.d(0, s, 0), 'beam', (1.1, 1, 1), step=st)
        [quad(T(s * ww / 2, out, z), T(s * ww / 2, out - dd, z), T(s * ww / 2, out - dd / 2, z + hh), T(s * ww / 2, out - dd / 2, z + hh), T.d(s, 0, 0), 'plaster', wall, step=0.6 if detail else 1.6) for s in (-1, 1)]
        if detail: # a small window in the roof
            q = R.uniform(-0.2, 0.2) * ww; b = out + 0.05; box(T, (q, b - 0.75, z + 0.62), (1.25, 1.5, 1.25), 'plaster', wall, faces='lrf'); window(T, q, z + 0.62, 0.62, 0.72, b, 2 if R.random() < lights else 0, col, False); [quad(T(q + s * 0.86, b + 0.25, z + 1.08), T(q + s * 0.86, b - 1.9, z + 1.08), T(q, b - 1.9, z + 1.86), T(q, b + 0.25, z + 1.86), T.d(s * 0.8, 0, 0.9), 'roof', rf, step=2, along=T.d(0, s, 0)) for s in (-1, 1)]; quad(T(q - 0.62, b, z + 1.2), T(q + 0.62, b, z + 1.2), T(q, b, z + 1.8), T(q, b, z + 1.8), T.d(0, 1, 0), 'plaster', wall, step=0.6 if detail else 1.6)
    cu = R.uniform(-0.3, 0.3) * ww; box(T, (cu, out - dd * 0.62, z + hh * 0.75), (0.7, 0.7, hh * 0.9 + 1.2), 'blocks', (0.9, 0.82, 0.86), faces='ulrfb', step=st); box(T, (cu, out - dd * 0.62, z + hh * 1.2 + 0.62), (0.86, 0.86, 0.16), 'blocks', (0.8, 0.75, 0.8), step=st)
    if detail and R.random() < 0.6: # a sign that hangs out over the street
        s = R.choice((-1, 1)); box(T, (s * w * 0.42, 0.75, g - 0.10), (0.06, 1.1, 0.06), 'plain', DARK); box(T, (s * w * 0.42, 0.85, g - 0.55), (0.06, 0.8, 0.62), 'planks', col, long=1)
    R = keep; FAR = False; return z + hh
def crate(T, c, s, rot=0): u, v, w = c; box(T, (u, v, w + s / 2), (s, s, s), 'planks', (1.35, 1.2, 1.0), rot=rot, step=s / 3.5); [box(T, (u + math.cos(rot) * a * s / 2 - math.sin(rot) * b * s / 2, v + math.sin(rot) * a * s / 2 + math.cos(rot) * b * s / 2, w + s / 2), (0.08, 0.08, s + 0.03), 'beam', (1.4, 1.2, 1.0), rot=rot) for a in (-1, 1) for b in (-1, 1)]
def barrel(T, c, s=1.0): lathe(T, c, [(0.27 * s, 0), (0.34 * s, 0.22 * s), (0.36 * s, 0.45 * s), (0.34 * s, 0.68 * s), (0.27 * s, 0.9 * s)], 'planks', 12, (1.25, 1.05, 0.9)); [lathe(T, (c[0], c[1], c[2] + z * s), [(r * s, 0), (r * s, 0.06 * s)], 'plain', 12, (0.30, 0.26, 0.34), 0, False) for z, r in ((0.12, 0.325), (0.72, 0.345))]
def sack(T, c, s=1.0): lathe(T, c, [(0.24 * s, 0), (0.33 * s, 0.14 * s), (0.28 * s, 0.38 * s), (0.10 * s, 0.52 * s), (0.15 * s, 0.62 * s)], 'cloth', 9, (0.95, 0.74, 0.48))
def fruit(T, c, w, d, col): [lathe(T, (c[0] + R.uniform(-w, w) / 2, c[1] + R.uniform(-d, d) / 2, c[2] + R.uniform(0, 0.05)), [(0.03, 0), (0.075, 0.04), (0.06, 0.10), (0.01, 0.125)], 'plain', 6, col, 0, False) for _ in range(12)]
def slope(T, t, u): return T.d(0.10 * math.sin(2 * pi * t * 4.5), 0.62 + 0.16 * pi * math.cos(pi * u), 2.05).normalized()
def stall(o, a, col, seed): # a market stall that looks at the square
    global R; keep, R = R, random.Random(seed); T = At(o, a); w, d = 2.7, 1.5; [box(T, (s * w / 2, v, h / 2), (0.11, 0.11, h), 'beam', (1.5, 1.3, 1.1)) for s in (-1, 1) for v, h in ((0.55, 2.25), (-0.8, 2.75))]; box(T, (0, 0.35, 0.86), (w, 0.85, 0.09), 'planks', (1.35, 1.2, 1.0)); box(T, (0, 0.74, 0.42), (w - 0.1, 0.06, 0.8), 'planks', (1.1, 1.0, 0.95), long=0); n = 9
    f = lambda t, u: T(-w / 2 - 0.2 + (w + 0.4) * t, -0.95 + 2.05 * u, 2.86 - 0.62 * u - 0.16 * math.sin(pi * u) + 0.03 * math.cos(2 * pi * t * n / 2))
    for i in range(n):
        for j in range(4): quad(f(i / n, j / 4), f((i + 1) / n, j / 4), f((i + 1) / n, (j + 1) / 4), f(i / n, (j + 1) / 4), T.d(0, 0.3, 1), 'cloth', col, step=9, along=T.d(0, 1, 0), shift=(0, 0), round_=[slope(T, p, q) for p, q in ((i / n, j / 4), ((i + 1) / n, j / 4), ((i + 1) / n, (j + 1) / 4), (i / n, (j + 1) / 4))])
        a_, b_ = f(i / n, 1), f((i + 1) / n, 1); m = (a_ + b_) / 2; dn = Vector((0, 0, -1)); quad(a_, b_, b_ + dn * 0.15, a_ + dn * 0.15, T.d(0, 1, 0), 'cloth', [q * 0.86 for q in col], step=9, along=(0, 0, 1)); quad(a_ + dn * 0.15, b_ + dn * 0.15, m + dn * 0.30, m + dn * 0.30, T.d(0, 1, 0), 'cloth', [q * 0.86 for q in col], step=9, along=(0, 0, 1))
    for u in (-0.85, 0, 0.85): box(T, (u, 0.42, 0.97), (0.7, 0.55, 0.14), 'planks', (1.5, 1.3, 1.0)); fruit(T, (u, 0.42, 1.02), 0.5, 0.36, R.choice([(1.5, 0.38, 0.28), (1.5, 0.85, 0.25), (0.65, 1.0, 0.38), (0.95, 0.42, 1.1), (1.4, 1.2, 0.7)]))
    lantern(T, (R.choice((-0.9, 0.9)), 0.72, 1.86), 0.9, 42); [jar(T, (u, 0.70, 1.02), 1.1) for u in (-1.24, 1.24)]; crate(T, (-w / 2 - 0.5, 0.1, 0), 0.62, 0.2); R = keep
def post(o, h=3.6, a=0, power=130): T = At(o, a); lathe(T, (0, 0, 0), [(0.24, 0), (0.24, 0.25), (0.13, 0.42)], 'blocks', 8); box(T, (0, 0, h / 2 + 0.2), (0.13, 0.13, h), 'beam', (1.3, 1.1, 1.0)); box(T, (0.30, 0, h - 0.05), (0.75, 0.08, 0.08), 'beam', (1.3, 1.1, 1.0)); box(T, (0.17, 0, h - 0.28), (0.06, 0.06, 0.55), 'beam', tilt=-0.8); lantern(T, (0.60, 0, h - 0.40), 1.35, power); return T(0, 0, h + 0.05)
def string(a, b, sag, n, power=9): # jars of fireflies on a rope
    a, b = Vector(a), Vector(b); f = lambda t: a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))); k = 18; e = (b - a).normalized(); s = e.cross(Vector((0, 0, 1))).normalized() * 0.014; up = Vector((0, 0, 0.014))
    for i in range(k): p, q = f(i / k), f((i + 1) / k); quad(p - s, q - s, q + s, p + s, (0, 0, 1), 'plain', (0.20, 0.16, 0.22), step=9); quad(p - up, q - up, q + up, p + up, s, 'plain', (0.20, 0.16, 0.22), step=9)
    for i in range(n): p = f((i + 0.5) / n); jar(At(p), (0, 0, -0.30), 1.35); lamp(p - Vector((0, 0, 0.2)), power, (1.0, 0.56, 0.2), 0.08)
def tower(o, a): # the clock tower, a little crooked
    T = At(o, a, (0.034, 0.0)); w = 6.0; z = 12.7; box(T, (0, -w / 2, z / 2), (w, w, z), 'blocks', (0.92, 0.88, 1.0), step=1.8, long=0, scale=1.5, faces='lrfb'); [box(T, (0, -w / 2, q), (w + 0.7, w + 0.7, 0.55), 'blocks', (1.1, 1.05, 1.1), step=2) for q in (3.6, 6.6, 12.7)]; [box(T, (s * w / 2, 0 if v else -w, z / 2), (0.9, 0.9, z), 'blocks', (1.05, 1.0, 1.1), step=2, faces='lrfb', long=0) for s in (-1, 1) for v in (0, 1)]
    for zz in (2.0, 5.2): window(T, 0, zz, 0.95, 1.5, 0, 2, COLS[3], False)
    c = 9.65; n = 28; [quad(T(0, 0.22, c), T(2.25 * math.cos(2 * pi * i / n), 0.22, c + 2.25 * math.sin(2 * pi * i / n)), T(2.25 * math.cos(2 * pi * (i + .5) / n), 0.22, c + 2.25 * math.sin(2 * pi * (i + .5) / n)), T(2.25 * math.cos(2 * pi * (i + 1) / n), 0.22, c + 2.25 * math.sin(2 * pi * (i + 1) / n)), T.d(0, 1, 0), 'plain', (1.0, 0.74, 0.40), 1.0, step=9, along=T.d(1, 0, 0), shift=(0, 0)) for i in range(n)]
    for i in range(n): t0, t1 = 2 * pi * i / n, 2 * pi * (i + 1) / n; quad(*[T(r * math.cos(t), 0.5, c + r * math.sin(t)) for r, t in ((2.25, t0), (2.25, t1), (2.65, t1), (2.65, t0))], T.d(0, 1, 0), 'beam', (1.7, 1.4, 1.1), step=9); quad(T(2.25 * math.cos(t0), 0.2, c + 2.25 * math.sin(t0)), T(2.25 * math.cos(t1), 0.2, c + 2.25 * math.sin(t1)), T(2.25 * math.cos(t1), 0.5, c + 2.25 * math.sin(t1)), T(2.25 * math.cos(t0), 0.5, c + 2.25 * math.sin(t0)), T.d(-math.cos(t0), 0, -math.sin(t0)), 'beam', (1.5, 1.2, 1.0), step=9)
    for i in range(12): t = 2 * pi * i / 12; box(T, (1.9 * math.sin(t), 0.27, c + 1.9 * math.cos(t)), (0.12, 0.05, 0.42), 'plain', (0.10, 0.08, 0.14), tilt=-t, step=9)
    for ln, t, q in ((1.65, 0.25, 0.13), (1.15, -1.0, 0.18)): box(T, (ln / 2 * math.sin(t), 0.32, c + ln / 2 * math.cos(t)), (q, 0.05, ln), 'plain', (0.08, 0.06, 0.12), tilt=-t, step=9)
    lamp(T(0, 2.2, c), 420, (1.0, 0.62, 0.28), 1.2); [box(T, (s * 2.4, v, 14.6), (0.8, 0.8, 3.4), 'blocks', step=2) for s in (-1, 1) for v in (-0.6, -w + 0.6)]; box(T, (0, -w / 2, 14.3), (2.2, 2.2, 1.6), 'plain', (1.0, 0.6, 0.24), 1.3, faces='lrfb'); lamp(T(0, -w / 2, 14.7), 500, (1.0, 0.55, 0.2), 0.8); box(T, (0, -w / 2, 16.4), (w + 0.9, w + 0.9, 0.5), 'blocks', step=2); h = 8.6; e = w / 2 + 0.75
    C = [(-e, 0.75), (e, 0.75), (e, -w - 0.75), (-e, -w - 0.75)]; [quad(T(*C[i], 16.6), T(*C[(i + 1) % 4], 16.6), T(0.4, -w / 2, 16.6 + h), T(0.4, -w / 2, 16.6 + h), T.d(C[i][0] + C[(i + 1) % 4][0], C[i][1] + C[(i + 1) % 4][1] + w, 3), 'roof', (0.75, 0.85, 1.3), step=2, scale=1.4) for i in range(4)]
def ground(): # its pattern is laid by the floor of each place, in js/arena.js: here is only where it is, and how the light falls on it
    lo = 0.5; n = 68; o = len(P); GRIDS.append((o, n + 1, n + 1))
    for j in range(n + 1):
        for i in range(n + 1): x, y = -17 + i * lo, -17 + j * lo; P.append((x, y, 0)); UV.append((x / 3.0, y / 3.0)); MAT.append(0); TINT.append((1, 1, 1)); GLOW.append(0); NRM.append((0, 0, 1))
    for j in range(n):
        for i in range(n): q = o + j * (n + 1) + i; TRI.extend((q, q + 1, q + n + 2, q, q + n + 2, q + n + 1))
    e = 17; [quad(a, b, c, d, (0, 0, 1), 'cobble', step=s, along=(1, 0, 0), shift=(0, 0)) for s, a, b, c, d in ((1.6, (-9, e, 0), (9, e, 0), (9, 45, 0), (-9, 45, 0)), (6, (-60, e, -.02), (-9, e, -.02), (-9, 70, -.02), (-60, 70, -.02)), (6, (9, e, -.02), (60, e, -.02), (60, 70, -.02), (9, 70, -.02)), (6, (-9, 45, -.02), (9, 45, -.02), (9, 90, -.02), (-9, 90, -.02)), (6, (-60, -60, -.02), (60, -60, -.02), (60, -e, -.02), (-60, -e, -.02)), (6, (-60, -e, -.02), (-e, -e, -.02), (-e, e, -.02), (-60, e, -.02)), (6, (e, -e, -.02), (60, -e, -.02), (60, e, -.02), (e, e, -.02)))]
def market():
    ground(); face = lambda t: t + pi / 2 # a thing at angle t (from the x axis) that looks at the middle
    at = lambda t, r: (r * math.cos(t), r * math.sin(t), 0)
    # the houses round the square: gaps for streets to the north, the west and the south-east
    H = [(62, 5.0, 2), (40, 5.6, 3), (17, 5.2, 2), (-6, 5.6, 2), (-52, 5.6, 3), (-75, 5.0, 2), (-97, 5.4, 3), (-120, 5.0, 2), (-143, 5.4, 2), (157, 5.6, 2), (133, 5.2, 3), (111, 5.0, 2)]
    for i, (t, w, f) in enumerate(H): t = math.radians(t); r = 17.0 + (i % 3) * 0.7; house(at(t, r), t - pi / 2, w, 6.0, f, 100 + i, 0.8, True, (R.random() - 0.5) * 0.03)
    # down the streets, and up the hill behind: simpler houses, further and further away
    for x in (-1, 1): [house((x * 5.1 + (0.6 if x > 0 else -0.6) * k, 23.5 + k * 6.6, 0), -x * pi / 2 + (pi if False else 0), 6.0, 5.0, 2 + (k + (x > 0)) % 2, 200 + k * 2 + (x > 0), 0.75, k == 0, 0) for k in range(3)]
    tower((2.7, 42, 0), 0.0)
    for ring, (r, n, base) in enumerate(((31, 22, 0.5), (41, 28, 3.6), (53, 34, 8.0), (68, 40, 13.5))):
        for i in range(n):
            t = 2 * pi * (i + 0.5 * (ring % 2) + R.uniform(-0.2, 0.2)) / n; x, y, _ = at(t, r + R.uniform(-1.5, 1.5))
            if (abs(x) < 9 and 20 < y < 62) or (ring and abs(math.degrees(t) - 90) < 15): continue
            house((x, y, base + R.uniform(-0.8, 0.8) - 1.5), t - pi / 2, R.uniform(5, 7.5), 6, R.choice((1, 2, 2, 3)), 400 + ring * 60 + i, 0.55, False, 0)
        [quad(at(2 * pi * i / 24, r - 4)[:2] + (base - 1.6,), at(2 * pi * (i + 1) / 24, r - 4)[:2] + (base - 1.6,), at(2 * pi * (i + 1) / 24, r + 9)[:2] + (base + 3.2,), at(2 * pi * i / 24, r + 9)[:2] + (base + 3.2,), (0, 0, 1), 'plaster', (0.34, 0.40, 0.42), step=20) for i in range(24) if ring and not (abs(math.degrees(2 * pi * (i + .5) / 24) - 90) < 14)]
    # the ring of things round the fighting ground
    S = [(74, 0), (50, 3), (27, 1), (4, 4), (-20, 2), (-62, 5), (-86, 0), (-110, 3), (-134, 1), (-158, 4), (152, 5), (128, 0), (106, 2)]; K = [(1.35, 0.30, 0.26), (1.35, 0.85, 0.22), (0.24, 0.62, 0.72), (0.52, 0.30, 0.80), (0.30, 0.62, 0.34), (1.20, 0.52, 0.22)]
    for i, (t, c) in enumerate(S): t = math.radians(t); stall(at(t, 12.6 + 0.5 * (i % 2)), t - pi / 2 + R.uniform(-0.12, 0.12), K[c], 700 + i)
    tops = []
    for i, t in enumerate((62, 38, 14, -10, -41, -74, -98, -122, -146, 164, 140, 118)): t = math.radians(t); tops.append(post(at(t, 11.0), 3.7, t + pi / 2 + (pi if i % 2 else 0)))
    for i in (0, 2, 4, 6, 8, 10): string(tops[i], tops[i + 1], 0.75, 5)
    string(tops[0] + Vector((0, 0, 0.2)), tops[11] + Vector((0, 0, 0.2)), 1.0, 9); string(Vector(at(math.radians(62), 16.4)) + Vector((0, 0, 6.6)), Vector(at(math.radians(111), 16.4)) + Vector((0, 0, 7.4)), 1.6, 11, 12); string(Vector((-4.4, 24, 6.4)), Vector((4.6, 24, 6.8)), 1.0, 6, 14); string(Vector((-5, 31, 6.4)), Vector((5.2, 31, 6.8)), 1.0, 6, 14)
    for t, r, k in ((67, 11.6, 'b'), (64, 12.4, 'c'), (44, 11.4, 'b'), (33, 12.0, 's'), (20, 11.8, 'c'), (9, 11.6, 'b'), (-14, 11.9, 's'), (-28, 12.4, 'c'), (-48, 11.8, 'b'), (-70, 11.9, 'c'), (-92, 11.9, 'b'), (-103, 11.8, 's'), (-127, 11.8, 'c'), (-150, 11.8, 'b'), (170, 11.7, 'c'), (145, 11.7, 'b'), (134, 11.9, 's'), (113, 11.6, 'c'), (115.5, 12.3, 'b'), (98, 12.2, 'b'), (82, 12.3, 's')):
        x, y, _ = at(math.radians(t), r); T = At((x, y, 0), R.uniform(0, 6)); [barrel(T, (0, 0, 0)), barrel(T, (0.72, 0.18, 0), 0.9)] if k == 'b' else [crate(T, (0, 0, 0), 0.8), crate(T, (0.1, 0.05, 0.8), 0.55, 0.5), crate(T, (0.85, 0.1, 0), 0.6, 0.3)] if k == 'c' else [sack(T, (0, 0, 0), 1.1), sack(T, (0.6, 0.1, 0)), sack(T, (0.3, 0.5, 0), 0.9)]
NAME = A[2] if len(A) > 2 else 'market'; globals()[NAME](); V = len(P); print('corners', V, 'triangles', len(TRI) // 3, 'lamps', len(LAMPS))
# ---------- light, by Blender
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; me = bpy.data.meshes.new('all'); T3 = np.array(TRI, np.int32).reshape(-1, 3); PP = np.array(P, np.float32); me.vertices.add(V); me.vertices.foreach_set('co', PP.ravel()); me.loops.add(len(TRI)); me.loops.foreach_set('vertex_index', T3.ravel()); me.polygons.add(len(T3)); me.polygons.foreach_set('loop_start', np.arange(0, len(TRI), 3)); me.polygons.foreach_set('loop_total', np.full(len(T3), 3)); me.update(calc_edges=True)
at_ = me.color_attributes.new('light', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = at_; ob = bpy.data.objects.new('all', me); sc.collection.objects.link(ob); m = bpy.data.materials.new('w'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.42, 0.36, 0.36, 1); m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0; me.materials.append(m)
for p, w, c, s in LAMPS: l = bpy.data.lights.new('l', 'POINT'); l.energy = w * 2.3; l.color = c; l.shadow_soft_size = s; o = bpy.data.objects.new('l', l); o.location = p; sc.collection.objects.link(o)
for i in range(8): # a soft warm light on the house fronts, as if from all the lamps together
    t = 2 * pi * i / 8 + 0.2; l = bpy.data.lights.new('f', 'AREA'); l.energy = 330; l.color = (1.0, 0.56, 0.30); l.size = 3; o = bpy.data.objects.new('f', l); o.location = (7 * math.cos(t), 7 * math.sin(t), 5.2); o.rotation_euler = Vector((math.cos(t), math.sin(t), 0.16)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
l = bpy.data.lights.new('moon', 'SUN'); l.energy = 1.15; l.color = (0.46, 0.60, 1.0); l.angle = 0.03; o = bpy.data.objects.new('moon', l); o.rotation_euler = Vector((0.45, -0.95, -0.80)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.20, 0.24, 0.52, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.62; sc.world = w
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SPP; sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 3; sc.cycles.sample_clamp_indirect = 3; bpy.context.view_layer.objects.active = ob; ob.select_set(True); import time; t0 = time.time()
bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS'); C = np.zeros(V * 4, np.float32); me.color_attributes['light'].data.foreach_get('color', C); C = C.reshape(-1, 4)[:, :3]; print('light in %.0f s' % (time.time() - t0), C.mean(0), np.percentile(C, 99))
N3 = np.array(NRM, np.float32); key = np.round(np.concatenate([PP * 50, N3 * 8], 1)).astype(np.int32); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); cnt = np.bincount(inv); C = np.stack([np.bincount(inv, C[:, i]) / cnt for i in range(3)], 1)[inv] # corners at the same spot that look the same way get the same light
lum = C.sum(1)
for o, a, b in GRIDS: # a corner that is buried in a beam gets no light: it takes it from the corners beside it
    G = C[o:o + a * b].reshape(b, a, 3); q = lum[o:o + a * b].reshape(b, a); Q = np.pad(q, 1, constant_values=-1); GG = np.pad(G, ((1, 1), (1, 1), (0, 0))); n_ = [(Q[1 + y:b + 1 + y, 1 + x:a + 1 + x], GG[1 + y:b + 1 + y, 1 + x:a + 1 + x]) for y, x in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1))]; best = np.max([z for z, _ in n_], 0); low = q < best * 0.45
    if low.any(): pick = np.argmax([z for z, _ in n_], 0); src = np.take_along_axis(np.stack([c for _, c in n_]), pick[None, ..., None].repeat(3, -1), 0)[0]; G[low] = (src * 0.62)[low]
import zlib
uv = np.array(UV, np.float64); tints = {}; TI = np.array([tints.setdefault(tuple(int(np.clip(round(c / 2 * 255), 0, 255)) for c in t) + (int(np.clip(round(g / 4 * 255), 0, 255)),), len(tints)) for t, g in zip(TINT, GLOW)]); assert len(tints) < 65536 # a list of tints, and a number for each corner
for o, a, b in GRIDS: uv[o:o + a * b] -= np.floor(uv[o:o + a * b].min(0)) # a surface may start anywhere: whole repeats are taken off
uv = np.where(np.array(MAT)[:, None] == 0, PP[:, :2] / 3.0 + 32, uv); assert uv.max() < 64 and uv.min() >= 0, (uv.min(), uv.max())
Q = np.column_stack([np.round((PP + (100, 100, 10)) * (320, 320, 640)), np.round(uv * 1024).clip(0, 65535)]).astype(np.uint16); by = np.column_stack([np.round(N3 * 127).astype(np.int8).view(np.uint8), np.array(MAT, np.uint8), np.clip(np.sqrt(np.clip(C, 0, 8) / 8) * 255, 0, 255).round().astype(np.uint8)])
def planes(a): d = np.diff(a.astype(np.int64), axis=0, prepend=0) % (1 << (8 * a.itemsize)); d = d.astype(a.dtype).T; return b''.join((c & 255).astype(np.uint8).tobytes() + (c >> 8).astype(np.uint8).tobytes() for c in d) if a.itemsize == 2 else d.tobytes()
raw = planes(Q) + planes(TI.astype(np.uint16)[:, None]) + planes(by) + np.array([(a, b) for _, a, b in GRIDS], np.uint8).T.tobytes(); z = zlib.compress(raw, 9); open(OUT + NAME + '.bin', 'wb').write(z)
json.dump(dict(corners=V, grids=len(GRIDS), triangles=sum((a - 1) * (b - 1) * 2 for _, a, b in GRIDS), layers=list(L), tints=[c for t in tints for c in t], lamps=[[round(q, 2) for q in p] + [w] + list(c) for p, w, c, s in LAMPS]), open(OUT + NAME + '.json', 'w')); print('written', len(raw) // 1024, 'KB, squeezed', len(z) // 1024, 'KB')
