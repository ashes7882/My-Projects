# Prepares Blender's CC0 realistic female model: baked, scaled and turned to face +x, saved as arrays. Only the head, neck, shoulders and arms are kept as visible skin.
import bpy, numpy as np, sys
bpy.ops.wm.read_factory_settings(use_empty=True); p = '/tmp/claude-0/s/115788707264/scratchpad/human/pack/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend'
with bpy.data.libraries.load(p) as (a, b): b.objects = [n for n in a.objects if n.startswith('GEO-body_female_realistic')]
for o in b.objects: bpy.context.scene.collection.objects.link(o)
o = bpy.data.objects['GEO-body_female_realistic']; m = o.modifiers[0]; m.levels = m.render_levels = m.sculpt_levels = 3; bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(e); n = len(me.vertices); v = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); nr = np.empty(n * 3, np.float32); me.vertices.foreach_get('normal', nr); nr = nr.reshape(-1, 3)
f = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', f); ls = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', ls); print('verts', n, 'quads only', set(ls.tolist())); K = 1.72 / 1.639
turn = lambda a: np.stack([-a[:, 1], a[:, 0], a[:, 2]], -1); V = turn(v) * K; N = turn(nr); eyes = {}
for s in 'LR': q = bpy.data.objects['GEO-body_female_realistic.eye.' + s]; c = np.array([tuple(q.matrix_world @ x.co) for x in q.data.vertices]) - np.array(o.location); c = turn(c) * K; eyes[s] = (c.mean(0), np.linalg.norm(c - c.mean(0), axis=1).max())
np.savez('/tmp/claude-0/s/115788707264/scratchpad/b3d/hbase.npz', V=V, N=N, F=f.reshape(-1, 4), eL=eyes['L'][0], eR=eyes['R'][0], er=eyes['L'][1]); print('eyes', eyes); print('bounds', V.min(0), V.max(0))
for z in np.arange(0.9, 1.74, 0.06): w = V[np.abs(V[:, 2] - z) < 0.004]; c = w[np.abs(w[:, 1]) < 0.30]; print(round(z, 2), 'x', c[:, 0].min().round(3), c[:, 0].max().round(3), 'y', w[:, 1].min().round(3), w[:, 1].max().round(3))
