"""Builds, measures and renders four more how-to scenes: lights, books, roof, window. Same use as howto.py:
blender -b -t 3 --factory-startup --python-exit-code 1 -P tools/howto2.py -- lights|books|roof|window OUT [check]"""
import os, bpy
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'howto.py'); src = open(p, encoding='utf8').read(); top, rest = src.split("\nif shot == 'fence':", 1)
exec(compile(top, p, 'exec'))
import bmesh
NAME = {'lights': 'string-lights', 'books': 'books-on-a-shelf', 'roof': 'gable-and-hip-roof', 'window': 'windows-in-a-wall'}[shot]
def box(x0, x1, y0, y1, z0, z1, m, n='Box'):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)); o = C.object; o.name = n; o.scale = (x1-x0, y1-y0, z1-z0); bpy.ops.object.transform_apply(location=False, scale=True); o.data.materials.append(m); return o
def tinted(n, rough, glow=0):
    """Material that takes its colour from an attribute of the instance."""
    m = mat(n, (1, 1, 1), rough); N, L = m.node_tree.nodes, m.node_tree.links; a_ = N.new('ShaderNodeAttribute'); a_.attribute_type = 'INSTANCER'; a_.attribute_name = 'tint'; b = N['Principled BSDF']; L.new(a_.outputs['Color'], b.inputs['Base Color'])
    if glow: L.new(a_.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow
    return m
def sock(n, name, kind=None): return next(q for q in n.inputs if q.name == name and q.enabled and (kind is None or q.type == kind))
def rnd(T, col, row, lo, hi, seed):
    n = T.add('FunctionNodeRandomValue', col, row, data_type='FLOAT'); sock(n, 'Min').default_value = lo; sock(n, 'Max').default_value = hi; sock(n, 'Seed').default_value = seed; return next(o for o in n.outputs if o.enabled)
def ramp(T, fac, col, row, cols, linear=False):
    """Random colours out of a list: a colour ramp with hard steps."""
    r = T.add('ShaderNodeValToRGB', col, row, {'Fac' if 'Fac' in [i.name for i in T.t.nodes.new('ShaderNodeValToRGB').inputs] else 'Factor': fac}); e = r.color_ramp; e.interpolation = 'CONSTANT'
    T.t.nodes.remove(next(n for n in T.t.nodes if n.bl_idname == 'ShaderNodeValToRGB' and n != r))
    e.elements[0].color = (*cols[0], 1); e.elements[1].position = 1 / len(cols); e.elements[1].color = (*cols[1], 1)
    for i, c in enumerate(cols[2:], 2): q = e.elements.new(i / len(cols)); q.color = (*c, 1)
    return r.outputs[0]
def store(T, geo, value, col, row):
    n = T.add('GeometryNodeStoreNamedAttribute', col, row, data_type='FLOAT_COLOR', domain='INSTANCE'); T.t.links.new(geo, n.inputs[0]); sock(n, 'Name').default_value = 'tint'; T.t.links.new(value, sock(n, 'Value')); return n.outputs[0]
def material(T, geo, m, col, row):
    n = T.add('GeometryNodeSetMaterial', col, row); T.t.links.new(geo, n.inputs[0]); sock(n, 'Material').default_value = m; return n.outputs[0]
M = lambda T, op, a_, b, col, row: T.out(T.add('ShaderNodeMath', col, row, {0: a_, 1: b}, operation=op))

if shot == 'lights':
    A = [(-3, 0, 2.6), (0, 0, 2.6), (3, 0, 2.6)]; cu = bpy.data.curves.new('Cable', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(2)
    for q, x in zip(sp.points, A): q.co = (*x, 1)
    f = bpy.data.objects.new('Cable', cu); sc.collection.objects.link(f)
    T = Tree(f, 'String lights'); T.option('Slack', 'NodeSocketFloat', .30, 0); T.option('Distance', 'NodeSocketFloat', .35, .02); T.option('Bulb', 'NodeSocketFloat', .035, .001); T.option('Cable', 'NodeSocketFloat', .004, .0005); T.option('Colours', 'NodeSocketFloat', 1.0, 0)
    i = T.add('NodeGroupInput', 0, 0).outputs
    # 15 cuts give 16 parts between two points; t runs 0..1 on each of them
    sub = T.add('GeometryNodeSubdivideCurve', 1, 0, {0: i['Geometry'], 1: 15}); ix = T.add('GeometryNodeInputIndex', 0, 2); t = M(T, 'FRACT', M(T, 'DIVIDE', T.out(ix), 16.0, 1, 2), 0.0, 2, 2)
    bow = M(T, 'MULTIPLY', M(T, 'MULTIPLY', t, M(T, 'SUBTRACT', 1.0, t, 3, 3), 4, 2), M(T, 'MULTIPLY', i['Slack'], -4.0, 4, 3), 5, 2); off = T.add('ShaderNodeCombineXYZ', 6, 2, {'Z': bow}); st = T.add('GeometryNodeSetPosition', 7, 0, {'Geometry': sub.outputs[0], 'Offset': T.out(off)})
    rs = T.add('GeometryNodeResampleCurve', 8, 0)
    if hasattr(rs, 'mode'): rs.mode = 'LENGTH'
    else: rs.inputs['Mode'].default_value = 'Length'
    T.t.links.new(st.outputs[0], rs.inputs['Curve']); T.t.links.new(i['Distance'], next(q for q in rs.inputs if q.name == 'Length'))
    ball = T.add('GeometryNodeMeshIcoSphere', 7, 2, {'Radius': i['Bulb'], 'Subdivisions': 3}); down = T.add('ShaderNodeCombineXYZ', 7, 3, {'Z': M(T, 'MULTIPLY', i['Bulb'], -1.2, 6, 3)}); mv = T.add('GeometryNodeTransform', 8, 2, {'Geometry': ball.outputs[0], 'Translation': T.out(down)})
    ins = T.add('GeometryNodeInstanceOnPoints', 9, 0, {'Points': rs.outputs[0], 'Instance': mv.outputs[0]})
    COL = [(1, .06, .03), (.05, .75, .12), (.06, .20, 1), (1, .50, .03), (.95, .08, .5)]; tint = ramp(T, rnd(T, 8, 3, 0.0, .999, 3), 9, 3, COL)
    lit = material(T, store(T, ins.outputs[0], tint, 10, 0), tinted('Bulb', .4, 1.6), 11, 0)
    ring = T.add('GeometryNodeCurvePrimitiveCircle', 8, 1, {'Radius': i['Cable'], 'Resolution': 6}); wire = T.add('GeometryNodeCurveToMesh', 9, 1, {0: st.outputs[0], 1: ring.outputs[0]}); dark = material(T, wire.outputs[0], mat('Cable', (.012, .014, .012), .5), 11, 1)
    j = T.add('GeometryNodeJoinGeometry', 12, 0); T.t.links.new(lit, j.inputs[0]); T.t.links.new(dark, j.inputs[0]); T.t.links.new(j.outputs[0], T.add('NodeGroupOutput', 13, 0).inputs[0])
    for n in [n for n in T.t.nodes if n.name.startswith('Input Index') is False and not n.inputs and not any(o.links for o in n.outputs)]: T.t.nodes.remove(n)
    # 'Colours' only once it has a job: remove it, one colour is set in the ramp
    T.t.interface.remove(next(q for q in T.t.interface.items_tree if q.name == 'Colours')); T.attach()
    wood = mat('Wood', (.16, .08, .04), .7)
    if not check: box(-8, 8, 1.2, 1.4, -1, 6, mat('Wall', (.12, .14, .19), .9)); [box(x - .04, x + .04, -.04, .04, 0, 2.66, wood) for x in (-3, 0, 3)]; box(-8, 8, -6, 1.2, -.1, 0, mat('Floor', (.12, .09, .07), .8))
    sky(40, 25, .12, (.35, .45, .75), .5); cam((0, -6.2, 1.9), (0, 0, 2.15), 36)
elif shot == 'books':
    me = bpy.data.meshes.new('Books'); f = bpy.data.objects.new('Books', me); sc.collection.objects.link(f)
    T = Tree(f, 'Books on a shelf'); T.option('Length', 'NodeSocketFloat', 1.94, .05); T.option('Thinnest', 'NodeSocketFloat', .015, .001); T.option('Thickest', 'NodeSocketFloat', .05, .001); T.option('Lowest', 'NodeSocketFloat', .18, .01); T.option('Highest', 'NodeSocketFloat', .29, .01); T.option('Depth', 'NodeSocketFloat', .17, .01); T.option('Seed', 'NodeSocketInt', 0)
    i = T.add('NodeGroupInput', 0, 0).outputs
    count = T.add('ShaderNodeMath', 1, 0, {0: i['Length'], 1: i['Thinnest']}, operation='DIVIDE'); up = T.add('ShaderNodeMath', 2, 0, {0: T.out(count)}, operation='CEIL'); line = T.add('GeometryNodePoints', 3, 0, {0: T.out(up)})
    w = T.add('FunctionNodeRandomValue', 1, 2, data_type='FLOAT'); T.t.links.new(i['Thinnest'], sock(w, 'Min')); T.t.links.new(i['Thickest'], sock(w, 'Max')); T.t.links.new(i['Seed'], sock(w, 'Seed')); wide = next(o for o in w.outputs if o.enabled)
    acc = T.add('GeometryNodeAccumulateField', 2, 2, {0: wide}); lead, trail = [o for o in acc.outputs if o.enabled][:2]
    x = M(T, 'ADD', trail, M(T, 'MULTIPLY', wide, .5, 3, 3), 4, 2)
    h = T.add('FunctionNodeRandomValue', 1, 4, data_type='FLOAT'); T.t.links.new(i['Lowest'], sock(h, 'Min')); T.t.links.new(i['Highest'], sock(h, 'Max')); T.t.links.new(M(T, 'ADD', i['Seed'], 1.0, 0, 5), sock(h, 'Seed')); tall = next(o for o in h.outputs if o.enabled)
    place = T.add('ShaderNodeCombineXYZ', 5, 2, {'X': x, 'Y': M(T, 'MULTIPLY', i['Depth'], .5, 4, 4), 'Z': M(T, 'MULTIPLY', tall, .5, 4, 3)}); st = T.add('GeometryNodeSetPosition', 6, 0, {'Geometry': line.outputs[0], 'Position': T.out(place)})
    gone = T.add('GeometryNodeDeleteGeometry', 7, 0, {'Geometry': st.outputs[0]}, domain='POINT'); cmp_ = T.add('FunctionNodeCompare', 6, 2, data_type='FLOAT', operation='GREATER_THAN'); T.t.links.new(lead, sock(cmp_, 'A')); T.t.links.new(i['Length'], sock(cmp_, 'B')); T.t.links.new(next(o for o in cmp_.outputs if o.enabled), gone.inputs['Selection'])
    cube = T.add('GeometryNodeMeshCube', 7, 2, {'Size': (1, 1, 1)}); size = T.add('ShaderNodeCombineXYZ', 7, 3, {'X': M(T, 'MULTIPLY', wide, .96, 6, 3), 'Y': i['Depth'], 'Z': tall})
    ins = T.add('GeometryNodeInstanceOnPoints', 8, 0, {'Points': gone.outputs[0], 'Instance': cube.outputs[0], 'Scale': T.out(size)})
    COL = [(.30, .03, .03), (.03, .10, .25), (.05, .18, .10), (.62, .53, .38), (.55, .22, .03), (.02, .03, .05), (.10, .30, .32), (.75, .72, .66)]; tint = ramp(T, rnd(T, 8, 3, 0.0, .999, 5), 9, 3, COL)
    lit = material(T, store(T, ins.outputs[0], tint, 10, 0), tinted('Book', .6), 11, 0); T.t.links.new(lit, T.add('NodeGroupOutput', 12, 0).inputs[0]); T.attach()
    f.location = (-.97, .02, .025); wood = mat('Wood', (.42, .25, .12), .5)
    if not check:
        for k in range(4):
            box(-1, 1, 0, .28, k * .36, k * .36 + .025, wood, 'Board')
            if 0 < k < 3: g_ = f.copy(); sc.collection.objects.link(g_); g_.location.z += k * .36; md = g_.modifiers[0]; q = next(q for q in T.t.interface.items_tree if q.name == 'Seed'); (setattr(getattr(md.properties.inputs, q.identifier), 'value', k * 7) if hasattr(md, 'properties') else md.__setitem__(q.identifier, k * 7)); g_.update_tag()
        [box(x, x + .025, 0, .28, 0, 1.105, wood, 'Side') for x in (-1.0, .975)]; box(-1, 1, .28, .29, 0, 1.105, wood, 'Back'); box(-6, 6, .3, .4, -1, 4, mat('Wall', (.55, .52, .46), .9)); box(-6, 6, -6, .3, -.1, 0, mat('Floor', (.25, .15, .09), .6))
    sky(48, 28, 2.6, (.7, .78, .9), .6); cam((.5, -3.3, 1.0), (0, .1, .55), 48)
elif shot == 'roof':
    # Exactly the steps of the page, with Blender's own commands
    cream, tile = mat('Wall', (.80, .70, .54)), mat('Roof', (.42, .11, .05), .7); LONG, WIDE, TALL, PITCH = 8, 5, 3, math.radians(38); res = {}
    for k, (kind, x) in enumerate((('Gable', -5.2), ('Hip', 5.2))):
        o = box(-LONG/2, LONG/2, -WIDE/2, WIDE/2, 0, TALL, cream, kind + ' house'); o.location.x = x; C.view_layer.update(); o.data.materials.append(tile); bpy.ops.object.mode_set(mode='EDIT'); b = bmesh.from_edit_mesh(o.data)
        for q in list(b.verts) + list(b.edges) + list(b.faces): q.select = False
        zt = max(v.co.z for v in b.verts); next(q for q in b.faces if q.normal.z > .9).select_set(True); bmesh.update_edit_mesh(o.data); bpy.ops.mesh.select_mode(type='FACE'); assert o.data.total_face_sel == 1
        bpy.ops.mesh.extrude_region_move(TRANSFORM_OT_translate={'value': (0, 0, math.tan(PITCH) * WIDE / 2)})
        bpy.ops.transform.resize(value=((LONG - WIDE) / LONG if kind == 'Hip' else 1, 0, 1), center_override=(x, 0, 0)); bpy.ops.mesh.remove_doubles(threshold=.0001)
        bpy.ops.object.mode_set(mode='OBJECT'); me = o.data; roof = [p for p in me.polygons if p.normal.z > .1]
        for p in roof: p.material_index = 1
        res[kind] = sorted(round(math.degrees(math.acos(p.normal.z)), 2) for p in roof); b = bmesh.new(); b.from_mesh(me); assert all(e.is_manifold for e in b.edges); b.free()
    print('RESULT roof slopes in degrees:', res); assert res == {'Gable': [38.0, 38.0], 'Hip': [38.0] * 4}
    box(-60, 60, -40, 60, -.2, 0, mat('Grass', (.20, .27, .08), .95), 'Ground'); sky(50, 35, 4.2, (.42, .62, .92), .5); cam((1.5, -23, 9), (0, 0, 2.0), 34)
else:
    paint = mat('Wall', (.72, .66, .56)); wall = box(-4, 4, 0, .3, 0, 3, paint, 'Wall'); cut = box(-3.2, -2.0, -.2, .5, .9, 2.2, paint, 'Cutter')
    ar = cut.modifiers.new('Array', 'ARRAY')
    if hasattr(ar, 'use_relative_offset'): ar.count = 3; ar.use_relative_offset = False; ar.use_constant_offset = True; ar.constant_offset_displace = (1.9, 0, 0)
    door = box(2.4, 3.4, -.2, .5, -.1, 2.1, paint, 'Door cutter')
    for q in (cut, door): bo = wall.modifiers.new('Boolean ' + q.name, 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'; bo.object = q; q.display_type = 'WIRE'; q.hide_render = True
    box(-60, 60, -40, 60, -.2, 0, mat('Ground', (.32, .30, .27), .95), 'Ground'); sky(48, 32, 3.8, (.42, .62, .92), .5); cam((-2.6, -9.6, 2.5), (0, .1, 1.45), 40)

C.view_layer.update(); dg = C.evaluated_depsgraph_get(); inst = [(x.matrix_world.copy(), x.object.name, x.parent.original.name if x.parent else '') for x in dg.object_instances if x.is_instance]
if shot == 'lights':
    P = [m.translation for m, _, p in inst if p == 'Cable' and m.translation.length > .001]; gap = [(a_ - b).length for a_, b in zip(P, P[1:])]; low = min(p.z for p in P); ends = min((p - Vector(A[0])).length for p in P)
    print(f'RESULT lights: {len(P)} bulbs, spacing {min(gap):.3f} to {max(gap):.3f} m, lowest {2.6 - low:.3f} m under the ends, first one {ends:.4f} m from its point'); assert len(P) > 12 and abs(2.6 - low - .30) < .02 and ends < 1e-3 and max(gap) < .4 and min(gap) > .28
elif shot == 'books':
    B_ = sorted((m.translation.x - m.to_scale().x / .96 / 2, m.translation.x + m.to_scale().x / .96 / 2, m.to_scale().z) for m, _, p in inst if p == 'Books' and abs(m.translation.z - .025 - m.to_scale().z / 2) < 1e-4); slip = max(abs(a_[1] - b[0]) for a_, b in zip(B_, B_[1:])); end = B_[-1][1] - f.location.x
    print(f'RESULT books: {len(B_)} books, largest gap or overlap {slip * 1000:.3f} mm, row ends at {end:.3f} of 1.940 m, heights {min(b[2] for b in B_):.2f} to {max(b[2] for b in B_):.2f}'); assert len(B_) > 30 and slip < 1e-4 and 1.88 < end <= 1.9401
elif shot == 'window':
    ev = wall.evaluated_get(dg); b = bmesh.new(); b.from_mesh(ev.data); vol = b.calc_volume(); b.free(); nw = 3 if hasattr(ar, 'use_relative_offset') else 1; want = (8 * 3 - nw * 1.2 * 1.3 - 1.0 * 2.1) * .3
    print(f'RESULT window: volume {vol:.4f}, expected {want:.4f} with {nw} windows'); assert abs(vol - want) < 1e-3 and nw == 3
tail = rest[rest.index('if check: sys.exit(0)'):]
tail = tail.replace("{'fence': 'fence-on-hills', 'crowd': 'crowd-on-stairs', 'stairs': 'railing-on-stairs', 'walk': 'walk-forward'}[shot]", 'NAME'); exec(compile(tail, 'tail', 'exec'))
