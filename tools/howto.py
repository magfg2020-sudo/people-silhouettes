"""Builds, measures and renders the two how-to scenes.
blender -b -t 3 --factory-startup --python-exit-code 1 -P tools/howto.py -- fence|crowd OUT [check]   (needs ../../products/scale-people)"""
import bpy, sys, os, math
from mathutils import Vector, noise
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(here, '..', '..', 'products', 'scale-people'))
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
else:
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

C.view_layer.update(); dg = C.evaluated_depsgraph_get(); inst = [(x.matrix_world.copy(), x.object.data.name) for x in dg.object_instances if x.is_instance]
if shot == 'fence':
    inst = [q for q in inst if q[0].translation.length > .001]      # the rails sit at the origin of the fence
    ge = g.evaluated_get(dg); inv = g.matrix_world.inverted(); err = tilt = 0
    for m, _ in inst:
        p = m.translation; hit = ge.ray_cast(inv @ Vector((p.x, p.y, 60)), Vector((0, 0, -1)))[1]; err = max(err, abs((g.matrix_world @ hit).z - p.z)); tilt = max(tilt, math.degrees((m.to_3x3() @ Vector((0, 0, 1))).angle(Vector((0, 0, 1)))))
    print(f'RESULT fence: {len(inst)} posts, largest distance to ground {err*1000:.2f} mm, largest tilt {tilt:.3f} deg'); assert len(inst) > 20 and err < .001 and tilt < .1
else:
    tops = {round((k + 1) * h, 3) for k in range(n)}; ps = [m.translation for m, _ in inst]; off = [p for p in ps if min(abs(p.z - q) for q in tops) > .001]
    near = min((a - b).length for k, a in enumerate(ps) for b in ps[:k]); print(f'RESULT crowd: {len(ps)} people, {len({round(p.z,2) for p in ps})} of {n} steps used, off a step: {len(off)}, closest pair {near:.3f} m, kinds {len({x for _, x in inst})}'); assert len(ps) > 50 and not off and near >= .749 and len({x for _, x in inst}) == 5
if check: sys.exit(0)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.resolution_x, sc.render.resolution_y = 1200, 675; sc.eevee.taa_render_samples = 48; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 86
try: sc.eevee.use_raytracing = True
except AttributeError: pass
for scr in bpy.data.screens:          # file browsers remember the user's own folder
    for ar in scr.areas:
        for sp in ar.spaces:
            if sp.type == 'FILE_BROWSER' and sp.params: sp.params.directory = b'//'
C.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'files', {'fence': 'fence-on-hills', 'crowd': 'crowd-on-stairs'}[shot] + '.blend'), compress=True)
sc.render.filepath = os.path.join(out, 'img', {'fence': 'howto-fence', 'crowd': 'howto-crowd'}[shot] + '.jpg'); bpy.ops.render.render(write_still=True)
