"""The ready house put together. blender -b --factory-startup -P house_picture.py -- files fence.stl out.png"""
import bpy, sys, math
from mathutils import Matrix, Vector
d, fence, out = sys.argv[sys.argv.index('--') + 1:]
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene
def mat(n, c):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .65; return m
brick, joint, tile, green, white = mat('b', (.42, .09, .045)), mat('j', (.62, .57, .5)), mat('t', (.16, .06, .045)), mat('g', (.2, .3, .1)), mat('w', (.8, .8, .78))
def put(path, m, col, plate=None):
    bpy.ops.wm.stl_import(filepath=path); o = bpy.context.object; o.data.materials.clear(); o.data.materials.append(col)
    if plate:  # joints in another colour: a filament change where the plate ends
        o.data.materials.append(plate)
        for f in o.data.polygons:
            if max(o.data.vertices[v].co.z for v in f.vertices) <= 1.2001 : f.material_index = 1
    lo = min(v.co.x for v in o.data.vertices); o.data.transform(Matrix.Translation((-lo, 0, 0))); o.data.transform(m); return o
T, R = Matrix.Translation, Matrix.Rotation; t = 1.6; W, D, E = 6000 / 87, 8000 / 87, 3000 / 87; L = D - 2 * t; up = R(math.pi / 2, 4, 'X'); a = math.radians(40); over = 300 / 87; long = (3000 / math.cos(a) + 400) / 87
f = f'{d}/house-1-87-'
put(f + 'gable.stl', T((0, t, 0)) @ up, brick, joint); put(f + 'gable.stl', T((W, D - t, 0)) @ R(math.pi, 4, 'Z') @ up, brick, joint)
put(f + 'long.stl', T((t, t + L, 0)) @ R(-math.pi / 2, 4, 'Z') @ up, brick, joint); put(f + 'long.stl', T((W - t, t, 0)) @ R(math.pi / 2, 4, 'Z') @ up, brick, joint)
top = Vector((W / 2, 0, E + W / 2 * math.tan(a)))
for side in (1, -1):
    x, y = Vector((0, -side, 0)), Vector((side * math.cos(a), 0, math.sin(a))); z = x.cross(y); o = top - y * long + Vector((0, D + over if side == 1 else -over, 0))
    put(f + 'roof.stl', Matrix(((x.x, y.x, z.x, o.x), (x.y, y.y, z.y, o.y), (x.z, y.z, z.z, o.z), (0, 0, 0, 1))), tile)
put(fence, T((W + 1, 6, 0)) @ up, white)
bpy.ops.mesh.primitive_plane_add(size=9000, location=(0, 0, -.01)); bpy.context.object.data.materials.append(green)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.8, .88, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); l.data.energy = 3.5; l.data.angle = .05; l.rotation_euler = (.85, -.35, .1); sc.collection.objects.link(l)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 55; cam.data.clip_end = 9999
cam.location = Vector((-150, -210, 95)); cam.rotation_euler = (Vector((28, 25, 25)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 3
sc.render.resolution_x, sc.render.resolution_y = 1600, 900; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
