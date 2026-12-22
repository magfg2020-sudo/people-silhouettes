"""Black shapes on transparency. blender -b --factory-startup -P render.py -- <add-on folder> <out> """
import bpy, sys, os, json, math
addon, out = sys.argv[sys.argv.index('--') + 1:][:2]; sys.path.insert(0, addon)
from silhouette_people import figure as F
from silhouette_people.poses import POSES
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene; sc.render.film_transparent = True; sc.render.engine = 'BLENDER_WORKBENCH'
sc.render.resolution_x = sc.render.resolution_y = 1100; sc.render.image_settings.color_mode = 'RGBA'
sc.display.shading.light = 'FLAT'; sc.display.shading.color_type = 'SINGLE'; sc.display.shading.single_color = (0, 0, 0); sc.view_settings.view_transform = 'Standard'
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c
c.data.type = 'ORTHO'; c.data.ortho_scale = 2.6; c.location = (0, -10, 1.15); c.rotation_euler = (math.pi / 2, 0, 0)
names = []
for i, (p, v) in enumerate(POSES.items()):
    for k in ('MAN', 'WOMAN'):
        bent = v['seat'] or any(w in p for w in ('KNEEL', 'RUN', 'LIE', 'BEND', 'WALK', 'SIT'))
        w = k == 'WOMAN'
        ob = F.statue(kind=k, pose=p, detail='HIGH', outfit='COAT' if w and not bent else 'SUIT', headwear='BUN' if w and i % 2 else 'LONG_HAIR' if w else 'HAT' if i % 5 == 4 else 'NONE')
        ob.rotation_euler.z = math.radians(38 if i % 2 else -38)
        n = '%s-%s' % (k.lower(), v['label'].lower().replace(' ', '-').replace(',', '')); names.append(dict(id=n, who=k.lower(), pose=v['label']))
        sc.render.filepath = os.path.join(out, n + '.png'); bpy.ops.render.render(write_still=True); bpy.data.objects.remove(ob)
json.dump(names, open(os.path.join(out, 'names.json'), 'w'))
