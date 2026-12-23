"""Builds, measures and renders the two how-to scenes.
blender -b -t 3 --factory-startup --python-exit-code 1 -P tools/howto.py -- fence|crowd|stairs|walk OUT [check]   (needs ../../products/scale-people and silhouette-people)"""
import bpy, sys, os, math
from mathutils import Vector, noise
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(here, '..', '..', 'products', n) for n in ('scale-people', 'silhouette-people')]
from scale_people import figure as F
a = sys.argv[sys.argv.index('--') + 1:]; shot, out = a[0], os.path.abspath(a[1]); check = 'check' in a
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
C = bpy.context; sc = C.scene; OR, WH, GR = (.90, .20, .03, 1), (.86, .86, .86, 1), (.05, .07, .09, 1)

def mat(n, c, r=.8):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; return m
def cam(loc, at, lens):
    c = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera')); sc.collection.objects.link(c); sc.camera = c; c.location = loc; c.data.lens = lens
    c.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
def sky(x, z, e, c, s):
    l = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); l.data.energy = e; l.data.angle = .03; l.rotation_euler = (math.radians(x), 0, math.radians(z)); sc.collection.objects.link(l)
    sc.world.use_nodes = True; b = sc.world.node_tree.nodes['Background']; b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = s

class Tree:
    """Small helper: nodes in columns, links by socket name."""
    def __init__(s, obj, name):
        s.t = bpy.data.node_groups.new(name, 'GeometryNodeTree'); s.t.is_modifier = True; s.obj = obj
        s.t.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); s.t.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    def option(s, name, kind, value, lo=None):
        i = s.t.interface.new_socket(name, in_out='INPUT', socket_type=kind); i.default_value = value
        if lo is not None: i.min_value = lo
        return i
    def add(s, kind, col, row, inputs=(), **props):
        n = s.t.nodes.new(kind); n.location = (col * 220, -row * 230)
        for k, v in props.items(): setattr(n, k, v)
        for k, v in dict(inputs).items():
            q = n.inputs[k] if not isinstance(k, str) else next(i for i in n.inputs if i.name == k and i.enabled)
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, q)
            else: q.default_value = v
        return n
    def attach(s, **values):
        m = s.obj.modifiers.new(s.t.name, 'NODES'); m.node_group = s.t
        for i in s.t.interface.items_tree:
            if i.in_out != 'INPUT' or i.name not in values: continue
            if hasattr(m, 'properties'): getattr(m.properties.inputs, i.identifier).value = values[i.name]      # Blender 5.2
            else: m[i.identifier] = values[i.name]
        s.obj.update_tag()
    def out(s, n, name=None): return next(o for o in n.outputs if o.enabled and (name is None or o.name == name))

if shot == 'fence':
    grass, wood = mat('Grass', (.20, .27, .08), .95), mat('Wood', (.23, .10, .045), .7)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=200, y_subdivisions=200, size=90, location=(0, 30, 0)); g = C.object; g.name = 'Ground'; g.data.materials.append(grass)
    for v in g.data.vertices: v.co.z = 4.2 * noise.noise(Vector((v.co.x * .055, v.co.y * .055, 3))) + .5 * noise.noise(Vector((v.co.x * .17, v.co.y * .17, 9)))
    g.data.polygons.foreach_set('use_smooth', [True] * len(g.data.polygons))
    cu = bpy.data.curves.new('Fence line', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); P = [(-9 + 22 * t + 3.5 * math.sin(t * 7), 1 + 46 * t, 0) for t in [i / 40 for i in range(41)]]
    sp.points.add(len(P) - 1)
    for p, q in zip(sp.points, P): p.co = (*q, 1)
    f = bpy.data.objects.new('Fence line', cu); sc.collection.objects.link(f); cu.materials.append(wood)
    T = Tree(f, 'Fence on ground'); T.option('Ground', 'NodeSocketObject', g) ; T.option('Distance', 'NodeSocketFloat', 2.0, .1); T.option('Height', 'NodeSocketFloat', 1.2, .1); T.option('Material', 'NodeSocketMaterial', wood)
    i = T.add('NodeGroupInput', 0, 0); o = i.outputs
    rs = T.add('GeometryNodeResampleCurve', 1, 0); 
    if hasattr(rs, 'mode'): rs.mode = 'LENGTH'
    else: rs.inputs['Mode'].default_value = 'Length'
    T.t.links.new(o['Geometry'], rs.inputs['Curve']); T.t.links.new(o['Distance'], next(q for q in rs.inputs if q.name == 'Length'))
    pos = T.add('GeometryNodeInputPosition', 0, 2); up = T.add('ShaderNodeVectorMath', 1, 2, {0: T.out(pos), 1: (0, 0, 100)})
    oi = T.add('GeometryNodeObjectInfo', 1, 1, {'Object': o['Ground']}, transform_space='RELATIVE')
    rc = T.add('GeometryNodeRaycast', 2, 1, {'Target Geometry': oi.outputs['Geometry'], 'Source Position': T.out(up), 'Ray Direction': (0, 0, -1), 'Ray Length': 1000})
    st = T.add('GeometryNodeSetPosition', 3, 0, {'Geometry': rs.outputs[0], 'Selection': rc.outputs['Is Hit'], 'Position': rc.outputs['Hit Position']})
    # posts: only turned around Z, so they stay upright
    ta = T.add('GeometryNodeInputTangent', 3, 2); al = T.add('FunctionNodeAlignRotationToVector', 4, 2, {'Vector': T.out(ta)}, axis='X', pivot_axis='Z')
    sz = T.add('ShaderNodeCombineXYZ', 3, 3, {'X': .12, 'Y': .12, 'Z': o['Height']}); cb = T.add('GeometryNodeMeshCube', 4, 3, {'Size': T.out(sz)})
    hf = T.add('ShaderNodeMath', 4, 4, {0: o['Height'], 1: .5}, operation='MULTIPLY'); hv = T.add('ShaderNodeCombineXYZ', 5, 4, {'Z': T.out(hf)})
    lift = T.add('GeometryNodeTransform', 5, 3, {'Geometry': cb.outputs['Mesh'], 'Translation': T.out(hv)})
    ip = T.add('GeometryNodeInstanceOnPoints', 6, 1, {'Points': st.outputs[0], 'Instance': lift.outputs[0], 'Rotation': T.out(al)})
    parts = [ip.outputs[0]]
    cn = T.add('GeometryNodeSetCurveNormal', 5, 0, {'Curve': st.outputs[0]})
    if hasattr(cn, 'mode'): cn.mode = 'Z_UP'
    else: cn.inputs['Mode'].default_value = 'Z Up'
    qd = T.add('GeometryNodeCurvePrimitiveQuadrilateral', 5, 5, {'Width': .04, 'Height': .13}); cm = T.add('GeometryNodeCurveToMesh', 6, 0, {'Curve': cn.outputs[0], 'Profile Curve': qd.outputs[0], 'Fill Caps': True})
    for k, part in enumerate((.9, .55, .2)):
        m = T.add('ShaderNodeMath', 6, 3 + k, {0: o['Height'], 1: part}, operation='MULTIPLY'); v = T.add('ShaderNodeCombineXYZ', 7, 3 + k, {'Z': T.out(m)})
        parts.append(T.add('GeometryNodeTransform', 8, k, {'Geometry': cm.outputs[0], 'Translation': T.out(v)}).outputs[0])
    jo = T.add('GeometryNodeJoinGeometry', 9, 0)
    for p in parts: T.t.links.new(p, jo.inputs[0])
    sm = T.add('GeometryNodeSetMaterial', 10, 0, {'Geometry': jo.outputs[0], 'Material': o['Material']}); T.add('NodeGroupOutput', 11, 0, {'Geometry': sm.outputs[0]})
    T.attach(Ground=g, Material=wood)
    man = F.add(C, location=(-6.4, 6, 0), turn=math.radians(-60), color=OR)
    dg = C.evaluated_depsgraph_get(); man.location.z = g.ray_cast(Vector((-6.4, 6 - 30, 50)), Vector((0, 0, -1)))[1].z
    sky(62, 60, 4.6, (.50, .68, .92), .45); z = g.ray_cast(Vector((-14, -38, 50)), Vector((0, 0, -1)))[1].z; cam((-15.5, -5, z + 3.2), (-1, 14, z + 1.3), 40)
elif shot == 'crowd':
    con, dark = mat('Concrete', (.62, .61, .58)), mat('Floor', (.36, .37, .39))
    V, Q = [], []; n, w, d, h = 9, 7, .9, .42          # nine wide steps, one mesh
    pr = [(0, 0)]
    for k in range(n): pr += [(k * d, (k + 1) * h), ((k + 1) * d, (k + 1) * h)]
    pr += [(n * d, 0)]
    for x in (-w, w): V += [(x, y, z) for y, z in pr]
    L = len(pr); Q = [(k, (k + 1) % L, L + (k + 1) % L, L + k) for k in range(L)] + [tuple(range(L))[::-1], tuple(range(L, 2 * L))]
    me = bpy.data.meshes.new('Steps'); me.from_pydata(V, [], Q); s = bpy.data.objects.new('Steps', me); sc.collection.objects.link(s); me.materials.append(con)
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    bpy.ops.mesh.primitive_plane_add(size=120); C.object.name = 'Floor'; C.object.data.materials.append(dark)
    col = bpy.data.collections.new('People'); sc.collection.children.link(col)
    for k, kw in enumerate((dict(pose='RELAXED', color=GR), dict(kind='WOMAN', pose='ARMS_CROSSED', color=WH), dict(pose='TALK', color=OR), dict(kind='WOMAN', outfit='COAT', headwear='BUN', pose='PHONE', color=GR), dict(kind='CHILD', pose='RELAXED', color=WH))):
        p = F.add(C, location=(k * 1.2, -30, 0), turn=0, **kw)
        for c in list(p.users_collection): c.objects.unlink(p)
        col.objects.link(p)
    e = bpy.data.objects.new('Crowd', bpy.data.meshes.new('Crowd')); sc.collection.objects.link(e)
    T = Tree(e, 'Crowd on steps'); T.option('Stand on', 'NodeSocketObject', s); T.option('People', 'NodeSocketCollection', col); T.option('Distance', 'NodeSocketFloat', .75, .1); T.option('Turn at random', 'NodeSocketFloat', .5, 0); T.option('Seed', 'NodeSocketInt', 3)
    i = T.add('NodeGroupInput', 0, 1); o = i.outputs
    oi = T.add('GeometryNodeObjectInfo', 1, 0, {'Object': o['Stand on']}, transform_space='RELATIVE')
    nm = T.add('GeometryNodeInputNormal', 0, 3); sx = T.add('ShaderNodeSeparateXYZ', 1, 3, {0: nm.outputs[0]})
    cp = T.add('FunctionNodeCompare', 2, 3, data_type='FLOAT', operation='GREATER_THAN'); T.t.links.new(sx.outputs['Z'], cp.inputs[0]); cp.inputs[1].default_value = .9
    dp = T.add('GeometryNodeDistributePointsOnFaces', 3, 0, distribute_method='POISSON')
    for k, v in {'Mesh': oi.outputs['Geometry'], 'Selection': cp.outputs[0], 'Distance Min': o['Distance'], 'Seed': o['Seed']}.items(): T.t.links.new(v, next(q for q in dp.inputs if q.name == k and q.enabled))
    next(q for q in dp.inputs if q.name == 'Density Max' and q.enabled).default_value = 100
    ci = T.add('GeometryNodeCollectionInfo', 3, 2, {'Collection': o['People'], 'Separate Children': True, 'Reset Children': True})
    ng = T.add('ShaderNodeMath', 2, 4, {0: o['Turn at random'], 1: -1}, operation='MULTIPLY'); rv = T.add('FunctionNodeRandomValue', 3, 4, data_type='FLOAT')
    mm = [q for q in rv.inputs if q.enabled]; T.t.links.new(T.out(ng), mm[0]); T.t.links.new(o['Turn at random'], mm[1])
    rz = T.add('ShaderNodeCombineXYZ', 4, 4, {'Z': next(q for q in rv.outputs if q.enabled)})
    ip = T.add('GeometryNodeInstanceOnPoints', 5, 0, {'Points': dp.outputs['Points'], 'Instance': ci.outputs[0], 'Pick Instance': True}); T.t.links.new(T.out(rz), ip.inputs['Rotation'])
    T.add('NodeGroupOutput', 6, 0, {'Geometry': ip.outputs[0]})
    T.attach(**{'Stand on': s, 'People': col})
    sky(50, 40, 4.6, (.50, .68, .92), .40); cam((-9.5, -11, 4.2), (.2, 3.4, 1.9), 32)

elif shot == 'stairs':
    con, floor, metal, wood = mat('Concrete', (.62, .61, .58)), mat('Floor', (.36, .37, .39)), mat('Metal', (.03, .035, .04), .4), mat('Handrail', (.30, .13, .05), .5)
    bpy.ops.mesh.primitive_plane_add(size=120); C.object.name = 'Floor'; C.object.data.materials.append(floor)
    N, RISE, RUN = 14, .17, .28
    def block(name, quads):          # every step is a block that reaches down to the floor
        V, Q = [], []
        for q, z in quads:
            b = len(V); V += [(x, y, 0) for x, y in q] + [(x, y, z) for x, y in q]; m = len(q); Q += [tuple(range(b, b + m))[::-1], tuple(range(b + m, b + 2 * m))] + [(b + k, b + (k + 1) % m, b + m + (k + 1) % m, b + m + k) for k in range(m)]
        me = bpy.data.meshes.new(name); me.from_pydata(V, [], Q); me.materials.append(con); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
    st1 = block('Straight stairs', [([(-4.6, k * RUN), (-3.1, k * RUN), (-3.1, (k + 1) * RUN), (-4.6, (k + 1) * RUN)], (k + 1) * RISE) for k in range(N)])
    R0, R1, TURN = 1.0, 2.6, math.radians(150); cx, cy = 1.6, 2.2; at = lambda r, t: (cx + r * math.cos(t), cy + r * math.sin(t)); T0 = math.radians(-120)
    st2 = block('Curved stairs', [([at(R0 + (R1 - R0) * u, T0 + TURN * (k + v) / N) for u, v in ((0, 0), (1, 0), (1, .25), (1, .5), (1, .75), (1, 1), (0, 1), (0, .75), (0, .5), (0, .25))], (k + 1) * RISE) for k in range(N)])
    # straight: one bar with an Array, moved by one step each time
    def bar(name, x, y, z, h):
        bpy.ops.mesh.primitive_cylinder_add(radius=.014, depth=h, vertices=16); o = C.object; o.name = name
        for v in o.data.vertices: v.co.z += h / 2
        o.location = (x, y, z); o.data.materials.append(metal); return o
    H = .9; bars = []
    for x in (-4.52, -3.18):
        b = bar('Bar', x, RUN / 2, RISE, H); a_ = b.modifiers.new('Array', 'ARRAY'); bars.append(b)
        if hasattr(a_, 'use_relative_offset'): a_.count = N; a_.use_relative_offset = False; a_.use_constant_offset = True; a_.constant_offset_displace = (0, RUN, RISE)
        cu = bpy.data.curves.new('Handrail', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .028; cu.use_fill_caps = True; sp = cu.splines.new('POLY'); sp.points.add(1); cu.materials.append(wood)
        sp.points[0].co = (x, RUN / 2, RISE + H, 1); sp.points[1].co = (x, RUN * (N - .5), RISE * N + H, 1); sc.collection.objects.link(bpy.data.objects.new('Handrail', cu))
    # curved: a line from the middle of the first step to the middle of the last one, and nodes
    lines = []
    for r in (R0 + .08, R1 - .08):
        cu = bpy.data.curves.new('Stair line', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); M = 13 * 8; sp.points.add(M)
        for k in range(M + 1): u = k / M * (N - 1); sp.points[k].co = (*at(r, T0 + TURN * (u + .5) / N), RISE * (u + 1), 1)
        o = bpy.data.objects.new('Stair line', cu); sc.collection.objects.link(o); lines.append(o)
    T = Tree(lines[0], 'Railing on stairs'); T.option('Steps', 'NodeSocketInt', N, 2); T.option('Height', 'NodeSocketFloat', H, .1); T.option('Bars', 'NodeSocketMaterial', metal); T.option('Handrail', 'NodeSocketMaterial', wood)
    i = T.add('NodeGroupInput', 0, 0); o = i.outputs
    rs = T.add('GeometryNodeResampleCurve', 1, 0, {'Curve': o['Geometry']})
    T.t.links.new(o['Steps'], next(q for q in rs.inputs if q.name == 'Count'))
    cy_ = T.add('GeometryNodeMeshCylinder', 1, 2, {'Vertices': 16, 'Radius': .014, 'Depth': o['Height']}); hf = T.add('ShaderNodeMath', 1, 4, {0: o['Height'], 1: .5}, operation='MULTIPLY'); hv = T.add('ShaderNodeCombineXYZ', 2, 4, {'Z': T.out(hf)})
    lift = T.add('GeometryNodeTransform', 2, 2, {'Geometry': cy_.outputs['Mesh'], 'Translation': T.out(hv)}); ip = T.add('GeometryNodeInstanceOnPoints', 3, 0, {'Points': rs.outputs[0], 'Instance': lift.outputs[0]}); m1 = T.add('GeometryNodeSetMaterial', 4, 0, {'Geometry': ip.outputs[0], 'Material': o['Bars']})
    cc = T.add('GeometryNodeCurvePrimitiveCircle', 2, 6, {'Resolution': 16, 'Radius': .028}); cm = T.add('GeometryNodeCurveToMesh', 3, 1, {'Curve': o['Geometry'], 'Profile Curve': cc.outputs[0], 'Fill Caps': True}); hz = T.add('ShaderNodeCombineXYZ', 3, 3, {'Z': o['Height']})
    up = T.add('GeometryNodeTransform', 4, 1, {'Geometry': cm.outputs[0], 'Translation': T.out(hz)}); m2 = T.add('GeometryNodeSetMaterial', 5, 1, {'Geometry': up.outputs[0], 'Material': o['Handrail']})
    jo = T.add('GeometryNodeJoinGeometry', 6, 0); T.t.links.new(m1.outputs[0], jo.inputs[0]); T.t.links.new(m2.outputs[0], jo.inputs[0]); T.add('NodeGroupOutput', 7, 0, {'Geometry': jo.outputs[0]})
    for l in lines: T.obj = l; T.attach(Bars=metal, Handrail=wood)
    F.add(C, location=(-3.85, RUN * 5.5, RISE * 6), turn=0, color=OR); F.add(C, location=(*at(1.8, T0 + TURN * 4.5 / N), RISE * 5), turn=math.radians(-20), kind='WOMAN', pose='WALK', color=OR)
    sky(50, 40, 4.4, (.50, .68, .92), .42); cam((-2.6, -7.6, 3.3), (-.55, 1.6, 1.35), 30)
elif shot == 'walk':
    from silhouette_people import figure as W
    grey = mat('Floor', (.30, .32, .35)); bpy.ops.mesh.primitive_plane_add(size=200); C.object.name = 'Floor'; C.object.data.materials.append(grey)
    FR = 28; w = W.posable(style='MATTE' if 'MATTE' in str(W.material.__code__.co_consts) else 'GLOW', color=OR, name='Walker'); w.rotation_euler.z = math.radians(90); dist = W.make_walk(w, FR); W.walk_forwards(w, dist, FR)
    sc.frame_start, sc.frame_end, sc.render.fps = 1, 10 * FR, 24
    # the other way: the movement inside the cycle itself
    t = bpy.data.objects.new('test', None); sc.collection.objects.link(t); got = {}
    for mode in ('REPEAT', 'REPEAT_OFFSET'):
        t.animation_data_clear(); t.location = (0, 0, 0); t.keyframe_insert('location', index=0, frame=1); t.location.x = dist; t.keyframe_insert('location', index=0, frame=1 + FR)
        for c in W.fcurves(t.animation_data.action): c.modifiers.new('CYCLES').mode_after = mode
        sc.frame_set(1 + 3 * FR + 7); got[mode] = t.matrix_world.translation.x
    bpy.data.objects.remove(t); 
    # how far a foot slides while it carries the weight
    pts = []
    for f in range(1, FR + 2):
        sc.frame_set(f); ev = W.body_of(w).evaluated_get(C.evaluated_depsgraph_get()); pts.append([ev.matrix_world @ v.co for v in ev.data.vertices])
    slide = [(c[i] - a[i]).length for a, c, la, lc in [(a, c, min(p.z for p in a) + .004, min(p.z for p in c) + .004) for a, c in zip(pts, pts[1:])] for i in range(len(a)) if a[i].z < la and c[i].z < lc]
    xs = []
    for n in range(4): sc.frame_set(1 + n * FR); xs.append(w.matrix_world.translation.x)
    print(f'RESULT walk: {dist:.3f} m a cycle of {FR} frames; position after 0-3 cycles {[round(x, 3) for x in xs]}; standing foot moves {1000 * sum(slide) / len(slide):.1f} mm a frame on average, {1000 * max(slide):.1f} at most (body {1000 * dist / FR:.1f}); Repeat Motion {got["REPEAT"]:.3f}, Repeat with Offset {got["REPEAT_OFFSET"]:.3f}, expected {dist * (3 + 7 / FR):.3f}')
    assert all(abs(abs(x) - n * dist) < 1e-3 for n, x in enumerate(xs)) and abs(got['REPEAT_OFFSET'] - dist * (3 + 7 / FR)) < .12 and got['REPEAT'] < dist
    if not check:          # still copies of the same walk, for the picture only
        ghosts = []
        for n in range(9):
            sc.frame_set(1 + n * FR // 2 + (3 if n % 2 else 0)); ev = W.body_of(w).evaluated_get(C.evaluated_depsgraph_get()); g_ = bpy.data.objects.new('ghost', bpy.data.meshes.new_from_object(ev)); g_.matrix_world = ev.matrix_world; ghosts.append(g_)
    d_ = math.copysign(1, xs[1]); mid = d_ * dist * 2; sky(50, 30 * d_, 4.4, (.50, .68, .92), .42); cam((mid - 1.5 * d_, -8.2, 2.1), (mid, 0, .85), 38)

C.view_layer.update(); dg = C.evaluated_depsgraph_get(); inst = [(x.matrix_world.copy(), x.object.data.name) for x in dg.object_instances if x.is_instance]
if shot == 'fence':
    inst = [q for q in inst if q[0].translation.length > .001]      # the rails sit at the origin of the fence
    ge = g.evaluated_get(dg); inv = g.matrix_world.inverted(); err = tilt = 0
    for m, _ in inst:
        p = m.translation; hit = ge.ray_cast(inv @ Vector((p.x, p.y, 60)), Vector((0, 0, -1)))[1]; err = max(err, abs((g.matrix_world @ hit).z - p.z)); tilt = max(tilt, math.degrees((m.to_3x3() @ Vector((0, 0, 1))).angle(Vector((0, 0, 1)))))
    print(f'RESULT fence: {len(inst)} posts, largest distance to ground {err*1000:.2f} mm, largest tilt {tilt:.3f} deg'); assert len(inst) > 20 and err < .001 and tilt < .1
elif shot == 'crowd':
    tops = {round((k + 1) * h, 3) for k in range(n)}; ps = [m.translation for m, _ in inst]; off = [p for p in ps if min(abs(p.z - q) for q in tops) > .001]
    near = min((a - b).length for k, a in enumerate(ps) for b in ps[:k]); print(f'RESULT crowd: {len(ps)} people, {len({round(p.z,2) for p in ps})} of {n} steps used, off a step: {len(off)}, closest pair {near:.3f} m, kinds {len({x for _, x in inst})}'); assert len(ps) > 50 and not off and near >= .749 and len({x for _, x in inst}) == 5
elif shot == 'stairs':
    def ground(ob, x, y): return ob.ray_cast(Vector((x, y, 20)), Vector((0, 0, -1)))[1].z
    low = [m.translation for m, _ in inst if m.translation.length > .001]; gap = max(abs(ground(st2, p.x, p.y) - p.z) for p in low); tilt = max(math.degrees((m.to_3x3() @ Vector((0, 0, 1))).angle(Vector((0, 0, 1)))) for m, _ in inst)
    vs = [b.matrix_world @ v.co for b in bars for v in b.evaluated_get(dg).data.vertices]; feet = {(round(p.x, 1), round(sum(1 for _ in ())), round(p.z, 3)) for p in vs}
    bz = sorted({round(p.z, 3) for p in vs}); want = sorted({round(RISE * (k + 1), 3) for k in range(N)} | {round(RISE * (k + 1) + H, 3) for k in range(N)})
    print(f'RESULT stairs: curved {len(low)} bars on {N} steps x 2 sides, largest gap to step {gap * 1000:.2f} mm, tilt {tilt:.3f}; straight bar heights as expected: {bz == want}'); assert len(low) == 2 * N and gap < .001 and tilt < .1 and bz == want
if check: sys.exit(0)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.resolution_x, sc.render.resolution_y = 1200, 675; sc.eevee.taa_render_samples = 48; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 86
try: sc.eevee.use_raytracing = True
except AttributeError: pass
for scr in bpy.data.screens:          # file browsers remember the user's own folder
    for ar in scr.areas:
        for sp in ar.spaces:
            if sp.type == 'FILE_BROWSER' and sp.params: sp.params.directory = b'x' * 1000; sp.params.directory = b'//'      # the long text first: a short one leaves the old path behind it
C.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'files', {'fence': 'fence-on-hills', 'crowd': 'crowd-on-stairs', 'stairs': 'railing-on-stairs', 'walk': 'walk-forward'}[shot] + '.blend'), compress=True)
import io, zstandard          # the file is packed, so look inside it
raw = zstandard.ZstdDecompressor().stream_reader(io.BytesIO(open(bpy.data.filepath, 'rb').read()), read_across_frames=True).read()
me = os.path.basename(os.path.expanduser('~')).encode()
if me in raw or b'Users' in raw: os.remove(bpy.data.filepath); raise SystemExit('personal path in the file')
print('RESULT no personal path in', len(raw), 'bytes')
if shot == 'walk':
    W.body_of(w).hide_render = True
    for g_ in ghosts: sc.collection.objects.link(g_)
sc.render.filepath = os.path.join(out, 'img', 'howto-' + shot + '.jpg'); bpy.ops.render.render(write_still=True)
