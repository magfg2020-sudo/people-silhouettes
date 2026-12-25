"""Writes the how-to pages. python tools/pages.py"""
import json, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B = 'https://magfg2020-sudo.github.io/people-silhouettes/'
CSS = '''body{margin:0;background:#f3f4f7;color:#14181f;font:1rem/1.6 system-ui,"Segoe UI",sans-serif}
main{max-width:44rem;margin:0 auto;padding:0 1.25rem 4rem}
h1{font-size:clamp(1.8rem,5vw,2.6rem);line-height:1.12;letter-spacing:-.03em;margin:2.4rem 0 .6rem}
h2{font-size:1.35rem;margin:2.2rem 0 .5rem}
img{width:100%;height:auto;border-radius:6px;margin:1rem 0}
li{margin:.4rem 0}.cols{columns:2 17rem}a{color:#a92817}.box{background:#fff;border-radius:8px;padding:.2rem 1.2rem .6rem;margin:2rem 0}
:focus-visible{outline:3px solid #c8321f;outline-offset:2px}'''
def page(file, title, desc, img, alt, body, day='2026-12-24'):
    ld = json.dumps({"@context": "https://schema.org", "@type": "TechArticle", "headline": title, "description": desc, "image": B + img, "datePublished": day})
    open(file, 'w', encoding='utf8', newline='\n').write(f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{B}{file}">
<meta property="og:title" content="{title}">
<meta property="og:image" content="{B}{img}">
<script type="application/ld+json">{ld}</script>
<style>
{CSS}
</style>
</head>
<body><main>
<h1>{title}</h1>
{body.strip()}
<p><a href="blender.html">All our Blender add-ons</a>. Something unclear or wrong? <a href="https://github.com/magfg2020-sudo/people-silhouettes/issues">Tell us on GitHub</a>. This page and the node setup were made with the help of AI, and the file was tested in Blender 4.2 and 5.2.</p>
</main></body>
</html>
''')

page('fence-on-hills.html', 'Blender: a fence that follows hills with upright posts', 'Put a fence on uneven terrain in Blender with Geometry Nodes: every post stands on the ground and stays upright. Steps and a free .blend file.', 'img/howto-fence.jpg', '', '''
<p>An Array with a Curve modifier bends the fence and tilts the posts on every slope. The way around it: drop points onto the ground, stand upright posts on them, and run the rails from point to point.</p>
<img src="img/howto-fence.jpg" width="1200" height="675" alt="A wooden fence with upright posts running over green hills in Blender">
<p><a href="files/fence-on-hills.blend" download>Download the .blend file</a> (1.5 MB, Blender 4.2 or newer, free for any use). Move the curve or change the ground, and the fence follows.</p>
<h2>Build it yourself</h2>
<p>Draw the line of the fence as a curve, roughly above or below the ground. Its height does not matter. Add a Geometry Nodes modifier to the curve.</p>
<ol>
<li><b>Divide the line.</b> Resample Curve, mode Length, 2 m. That is the distance between posts.</li>
<li><b>Drop it onto the ground.</b> Object Info with your terrain, set to <b>Relative</b>. Connect its geometry to a Raycast node. Source Position is Position plus (0, 0, 100), Ray Direction is (0, 0, -1), Ray Length is 1000.</li>
<li><b>Move the points.</b> Set Position after Resample Curve. Hit Position goes into Position, Is Hit goes into Selection.</li>
<li><b>Stand the posts.</b> Instance on Points with a Cube of 0.12 x 0.12 x 1.2 m, moved up by half its height with Transform Geometry. For Rotation use Curve Tangent into Align Rotation to Vector, with axis <b>X</b> and pivot <b>Z</b>. Turning only around Z is what keeps the posts upright.</li>
<li><b>Add the rails.</b> Set Curve Normal to Z Up, then Curve to Mesh with a small rectangle (0.04 x 0.13 m) as the profile. Make three copies with Transform Geometry at 20, 55 and 90 percent of the height.</li>
<li><b>Finish.</b> Join Geometry, then Set Material.</li>
</ol>
<h2>If it goes wrong</h2>
<ul>
<li><b>Posts lean:</b> the pivot is on Auto. Set it to Z.</li>
<li><b>Fence stands beside the ground:</b> Object Info is on Original instead of Relative.</li>
<li><b>Some posts stay in the air:</b> the ray found nothing there. The curve leaves the terrain, or the ground is higher than 100 m above the curve.</li>
<li><b>Rails cut through a hilltop:</b> they run straight between posts. Use a shorter distance.</li>
<li><b>Corners get cut off:</b> Resample Curve does not keep corner points. Use one curve for each straight side.</li>
</ul>
<div class="box"><h2>Without nodes</h2>
<p><a href="https://github.com/magfg2020-sudo/railings-fences">Railings and Fences</a> is our free add-on for this. Click from corner to corner, choose your terrain under <i>Stand on</i>, and pick one of six styles. It puts a post on every corner and keeps handrails right on stairs. No gates.</p></div>
''', '2026-12-23')

page('crowd-on-stairs.html', 'Blender: fill stairs or stands with a crowd', 'Put people on stairs, stands or a stadium in Blender with Geometry Nodes: only on the steps, never too close together. Steps and a free .blend file.', 'img/howto-crowd.jpg', '', '''
<p>Scatter people over stairs and some of them end up on the front of the steps. Two settings fix that and stop them from overlapping: use only faces that point up, and keep a smallest distance between people.</p>
<img src="img/howto-crowd.jpg" width="1200" height="675" alt="142 white figures standing on nine wide steps in Blender">
<p><a href="files/crowd-on-stairs.blend" download>Download the .blend file</a> (0.4 MB, Blender 4.2 or newer, free for any use). It holds five figures and 142 people on nine steps. Choose your own object under <i>Stand on</i>.</p>
<h2>Build it yourself</h2>
<p>Put a few standing people in one collection. Each needs its origin between the feet. Add any mesh object for the crowd and give it a Geometry Nodes modifier.</p>
<ol>
<li><b>Get the stairs.</b> Object Info with your stairs, set to <b>Relative</b>.</li>
<li><b>Keep only the steps.</b> Normal into Separate XYZ, then Compare: Z greater than 0.9. This is true only for faces that point up.</li>
<li><b>Scatter.</b> Distribute Points on Faces, mode <b>Poisson Disk</b>. The comparison goes into Selection. Distance Min is 0.75 m, Density Max is 100. The distance does the work, so the density only has to be high enough.</li>
<li><b>Place the people.</b> Collection Info with <b>Separate Children</b> and <b>Reset Children</b> switched on. Connect it to Instance on Points and switch on <b>Pick Instance</b>.</li>
<li><b>Turn them a little.</b> Random Value from -0.5 to 0.5 into the Z of a Combine XYZ, then into Rotation. That is about 30 degrees to each side.</li>
</ol>
<h2>If it goes wrong</h2>
<ul>
<li><b>Everybody is the same person:</b> Pick Instance or Separate Children is off.</li>
<li><b>People stand beside the stairs:</b> Reset Children is off, or Object Info is on Original.</li>
<li><b>People under the stairs instead of on the steps:</b> the normals of the stairs point inwards. Edit Mode, select all, Shift + N.</li>
<li><b>Feet over the edge:</b> points can land right at the front of a step. Make a second object with slightly smaller steps and scatter on that.</li>
<li><b>People inside a wall or under a low ceiling:</b> this setup does not check for that.</li>
</ul>
<div class="box"><h2>Without nodes, or with walking people</h2>
<p><a href="https://github.com/magfg2020-sudo/scale-people">Scale People</a> (free) places single people with clicks at true height. The five figures in the file come from it.</p>
<p><a href="https://verumcog.gumroad.com/l/silhouette-people">Silhouette People</a> ($9) fills stairs, stands and terrain in one step and leaves out places where the ceiling is too low. It has 24 poses, colours, bones and a walk. The figures have no faces. <a href="guide.html">Read the guide first.</a></p></div>
''', '2026-12-23')

page('railing-on-stairs.html', 'Blender: a railing on straight or curved stairs', 'Put a railing on stairs in Blender with one bar on every step, all upright. An Array for straight stairs, Geometry Nodes for curved ones. Free .blend file.', 'img/howto-stairs.jpg', '', '''
<p>Bend a railing up the stairs with a Curve modifier and the bars lean. Keep the bars and the handrail apart instead: stand one upright bar on every step, then run the handrail along their tops.</p>
<img src="img/howto-stairs.jpg" width="1200" height="675" alt="A straight and a curved staircase in Blender, each with upright black bars and a wooden handrail">
<p><a href="files/railing-on-stairs.blend" download>Download the .blend file</a> (0.3 MB, Blender 4.2 or newer, free for any use). It holds both staircases with 14 steps of 17 cm.</p>
<h2>Straight stairs: an Array</h2>
<ol>
<li>Model one bar, 0.9 m high, and stand it in the middle of the first step.</li>
<li>Add an Array modifier. Set the count to the number of steps. Switch Relative Offset off and Constant Offset on.</li>
<li>Type in the depth and the height of one step, here Y 0.28 m and Z 0.17 m. Every bar now stands on its own step.</li>
<li>For the handrail, draw a curve with two points: the top of the first bar and the top of the last one. Give it thickness under Data, Geometry, Bevel, Depth.</li>
</ol>
<h2>Curved stairs: Geometry Nodes</h2>
<p>Draw a curve that climbs the stairs. It starts in the middle of the first step, ends in the middle of the last one, and lies at the height of the steps there. Then add a Geometry Nodes modifier to it.</p>
<ol>
<li><b>One point for each step.</b> Resample Curve, mode Count, with the number of steps.</li>
<li><b>Stand the bars.</b> Instance on Points with a Cylinder, moved up by half its height with Transform Geometry. Leave Rotation empty. That is what keeps the bars upright.</li>
<li><b>Add the handrail.</b> Use the curve from before Resample Curve, so that the handrail stays smooth. Curve to Mesh with a small Curve Circle as the profile, then Transform Geometry to move it up by the height of the bars.</li>
<li><b>Finish.</b> Join Geometry, with Set Material on each part.</li>
</ol>
<h2>If it goes wrong</h2>
<ul>
<li><b>Bars float or sink more and more:</b> the ends of the curve are not in the middle of the first and last step, or the count is wrong.</li>
<li><b>Bars drift even though both ends are right:</b> Resample Curve divides the length evenly. The steps have to be equal, and the curve has to climb evenly.</li>
<li><b>The Array moves too far:</b> the object has a scale. Apply it with Ctrl + A, Scale.</li>
<li><b>Two bars for each step:</b> double the number, but then every second bar needs its own height. It is easier to copy the first bar on the same step and give the copy its own Array.</li>
</ul>
<div class="box"><h2>Without nodes</h2>
<p><a href="https://github.com/magfg2020-sudo/railings-fences">Railings and Fences</a> is our free add-on. Click from corner to corner and choose your stairs under <i>Stand on</i>. Handrails stay straight over the steps, and there are six styles.</p></div>
''')

page('walk-forward.html', 'Blender: a walk cycle that keeps going and does not slide', 'A looping walk in Blender that jumps back to the start or slides over the floor: how to move it forwards without end, at the right speed. Free .blend file.', 'img/howto-walk.jpg', '', '''
<p>Repeat a walk cycle and the character jumps back to the start each time. Move it by hand instead and the feet slide. Both go away when the steps and the movement are kept apart and share one number: how far the character gets in one cycle.</p>
<img src="img/howto-walk.jpg" width="1200" height="675" alt="Nine moments of one walk next to each other; the feet of neighbouring figures share the same place on the floor">
<p><a href="files/walk-forward.blend" download>Download the .blend file</a> (0.3 MB, Blender 4.2 or newer, free for any use). It holds a simple figure with bones that walks on without end. Press the space bar.</p>
<h2>Set it up</h2>
<ol>
<li><b>Let the character walk on the spot.</b> The bones only do the steps. In the last frame the pose is the same as in the first. In the file one cycle takes 28 frames, which is two steps.</li>
<li><b>Repeat the steps.</b> Select all bones. In the Graph Editor choose Channel, Extrapolation Mode, Make Cyclic.</li>
<li><b>Measure one cycle.</b> While a foot stands on the floor, see how far it moves back between two frames. Multiply that by the number of frames in the cycle. In the file it is 5 cm for each frame, so 1.40 m for 28 frames.</li>
<li><b>Move the whole character.</b> In Object Mode set a Location key at the start of the cycle. One cycle later, move the armature ahead by that distance and set the second key.</li>
<li><b>Let it go on.</b> Select these two keys in the Graph Editor. Press T and choose Linear, then Shift + E and choose Linear Extrapolation.</li>
</ol>
<h2>If the movement is already inside the cycle</h2>
<p>Downloaded animations often move the hips or a root bone forwards. Then you do not need the object keys. In the Graph Editor select only the curve that goes forwards and give it a Cycles modifier with After set to <b>Repeat with Offset</b>. All other curves stay on Repeat Motion. With Repeat Motion on the forward curve, the character jumps back.</p>
<h2>If it goes wrong</h2>
<ul>
<li><b>Feet slide backwards:</b> the character moves too slowly. Make the distance longer. If they slide forwards, make it shorter.</li>
<li><b>Feet slide only in some frames:</b> the standing foot does not move back evenly in the cycle itself. No distance can repair that. Correct the foot in the cycle.</li>
<li><b>It speeds up and slows down:</b> the Location keys are still Bezier. Set them to Linear.</li>
<li><b>It stops after one cycle:</b> the Extrapolation of the Location curves is Constant.</li>
<li><b>It walks into the wrong direction after turning:</b> the keys hold a place in the scene, not a direction. Parent the armature to an Empty and turn the Empty.</li>
</ul>
<div class="box"><h2>A whole crowd at once</h2>
<p>The figure in the file comes from <a href="https://verumcog.gumroad.com/l/silhouette-people">Silhouette People</a> ($9). Its button <i>Make Selected Walk</i> does all of this for up to 100 people at a time, each a little out of step with the others. They walk straight ahead on flat ground and have no faces. <a href="guide.html">Read the guide first.</a></p></div>
''')

def dxf_links():
    n = {}
    for f in sorted(os.listdir('dxf')):
        a = f[:-4]
        if a == 'all-people': continue
        who, pose = a.split('-', 1); key = pose[:-5].replace('-', ' ').capitalize() + ', from above' if pose.endswith('-plan') else pose.replace('-', ' ').capitalize()
        n.setdefault(key, []).append(f'<a href="dxf/{f}" download aria-label="{key}, {who}, DXF">{who}</a>')
    return '\n'.join(f'<li>{k}: {", ".join(v)}</li>' for k, v in sorted(n.items()))

page('people-cad-blocks.html', 'Free people CAD blocks: 54 figures in DXF at true size', '54 free people for sections, elevations and floor plans. DXF in millimetres with outline and fill on separate layers. CC0, no account.', 'img/cad-people.png', '', f"""
<p>A man and a woman in 24 poses for sections and elevations, and six figures seen from above for floor plans. Drawn at true size in millimetres. Free for any use, paid work included, without credit or an account.</p>
<img src="img/cad-people.png" width="1800" height="1302" alt="46 standing, walking and sitting people in black, and six people seen from above in red">
<p><a href="people-silhouettes-dxf.zip" download><b>Download all as DXF</b></a> (zip, 0.7 MB). Inside: one file for each figure, and <i>all-people.dxf</i> with every figure as a named block.</p>
<h2>Put them into your drawing</h2>
<ul>
<li><b>AutoCAD:</b> type INSERT, choose Browse, set the file type to DXF and pick a figure. Or open <i>all-people.dxf</i> and copy what you need with Ctrl + C.</li>
<li><b>Other CAD programs:</b> open or import the DXF. The format is AutoCAD 2000 DXF, an old version on purpose, so that most programs can read it.</li>
<li><b>Laser cutter:</b> use only the layer PEOPLE-OUTLINE. Every line is closed. For a 1:50 model scale to 0.02, for 1:100 to 0.01.</li>
</ul>
<h2>What to know</h2>
<ul>
<li><b>Size:</b> the man is 1.80 m, the woman 1.68 m. Sitting people sit at the height of a normal chair, about 45 cm.</li>
<li><b>Insertion point:</b> on the floor, in the middle of the figure. In plan, the middle of the figure.</li>
<li><b>Layers:</b> PEOPLE-OUTLINE holds the line, PEOPLE-FILL the solid fill. Freeze one to keep only the other.</li>
<li><b>A figure is 1000 times too big:</b> your drawing is in metres and the program ignored the unit. Scale by 0.001.</li>
<li><b>You need DWG:</b> open the DXF in AutoCAD and save it as DWG.</li>
</ul>
<h2>Single figures</h2>
<ul class="cols">
{dxf_links()}
</ul>
<p>Need PNG or SVG in a colour? Take them from the <a href="./">silhouettes page</a>.</p>
<div class="box"><h2>Need more people?</h2>
<img src="img/scale-pack.png" width="1920" height="1080" loading="lazy" alt="Section through a two-storey building with people of the pack on stairs, a gallery and a bench">
<p><a href="https://verumcog.gumroad.com/l/scale-people-pack">340 Scale People</a> is our paid pack ($7): also a heavy man and a child, each pose from up to five sides, and 44 figures for plans. As DXF, SVG and PNG. The same simple style, without faces.</p></div>
""", '2026-12-25')
