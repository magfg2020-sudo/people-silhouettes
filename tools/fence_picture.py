"""Picture of real print files set up as a model. blender -b --factory-startup -P fence_picture.py -- folder out.png"""
import bpy, sys, math
from mathutils import Matrix, Vector
d, out = sys.argv[sys.argv.index('--') + 1:]
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene
def mat(n, c):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .6; return m
def put(name, x, y, col):
    bpy.ops.wm.stl_import(filepath=f'{d}/s-{name}.stl'); o = bpy.context.object; vs = [v.co for v in o.data.vertices]; lo = [min(v[i] for v in vs) for i in range(3)]
    o.data.transform(Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Translation((-lo[0], -lo[1], 0))); o.data.materials.clear(); o.data.materials.append(col); return o
put('iron', 0, 110, mat('a', (.03, .035, .045))); put('picket', 0, 55, mat('b', (.8, .8, .78))); put('rails', 0, 0, mat('c', (.3, .13, .05))); put('bars', 175, 40, mat('d', (.6, .035, .015)))
steps = mat('s', (.5, .52, .55)); n = 15; run = 100 / n; rise = run * math.tan(math.radians(33))
for i in range(n):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(175 + (i + .5) * run, 53, (i + 1) * rise / 2 - rise)); q = bpy.context.object; q.scale = (run, 26, (i + 1) * rise); q.data.materials.append(steps)
bpy.ops.mesh.primitive_plane_add(size=9000, location=(0, 0, -.01)); bpy.context.object.data.materials.append(mat('g', (.72, .75, .78)))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.9, .93, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6
l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); l.data.energy = 3; l.data.angle = .1; l.rotation_euler = (.75, .25, .5); sc.collection.objects.link(l)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50; cam.data.clip_end = 9999
cam.location = Vector((60, -330, 210)); cam.rotation_euler = (Vector((136, 40, 22)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 3
sc.render.resolution_x, sc.render.resolution_y = 1600, 900; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
