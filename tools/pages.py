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
TOOLCSS = '''<style>
.tool{display:flex;flex-wrap:wrap;gap:.7rem 1rem;margin:1.4rem 0 .9rem}.tool label{display:grid;gap:.2rem;font-size:.85rem;color:#566070}.tool label[hidden]{display:none}
.tool select,.tool input,.acts button{font:inherit;font-size:1rem;color:#14181f;background:#fff;border:1px solid #d3d8e0;border-radius:6px;height:2.5rem;padding:0 .7rem}.tool input{width:6rem}
.acts{display:flex;flex-wrap:wrap;gap:.5rem;margin:0}.acts button{font-weight:600;cursor:pointer}.acts .red{background:#c8321f;border-color:#c8321f;color:#fff}
#info{color:#566070;min-height:1.6em;margin:.6rem 0}#sheet{background:#fff;border:1px solid #d3d8e0}#sheet svg,#sheet img{display:block;width:100%;height:auto;margin:0;border-radius:0}
table{border-collapse:collapse}td,th{padding:.3rem 1.4rem .3rem 0;text-align:left;border-bottom:1px solid #d3d8e0}
</style>'''
# Proves to Printables that the page is ours. It is checked every day: do not remove.
APPS = {'scale-people-3d-print.html': 'w71Am7g', 'scale-fences-3d-print.html': 'qRyp67P', 'scale-walls-3d-print.html': 'AR492Zx'}
SLICERS = '<button id="easy" type="button">Open in EasyPrint</button> <button id="desk" type="button">Open in PrusaSlicer</button>'
def page(file, title, desc, img, alt, body, day='2026-12-24'):
    made = 'This page and the script were made with the help of AI, and the script was tested in Roblox Studio in December 2026. Not made or approved by Roblox.' if 'roblox' in file else 'This page and its files were made with the help of AI. The DXF files were checked in AutoCAD 2027.' if 'cad' in file else f'This page and the maker were made with the help of AI. {"Nothing leaves your computer unless you press one of the two slicer buttons: they send the finished file to Prusa, which keeps it for 30 minutes." if file in APPS else "Nothing you choose leaves your computer."}' if 'print' in file else 'This page and the add-on were made with the help of AI, and the add-on was tested in Blender 4.2 and 5.2.' if file == 'pigeons.html' else 'This page and the .blend file were made with the help of AI, and the file was tested in Blender 4.2 and 5.2.' if file in ('gable-and-hip-roof.html', 'windows-in-a-wall.html') else 'This page and the node setup were made with the help of AI, and the file was tested in Blender 4.2 and 5.2.'
    ld = json.dumps({"@context": "https://schema.org", "@type": "TechArticle", "headline": title, "description": desc, "image": B + img, "datePublished": day})
    app = f'<meta name="printables:app" content="https://www.printables.com/app/{APPS[file]}">\n' if file in APPS else ''
    open(file, 'w', encoding='utf8', newline='\n').write(f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{B}{file}">
{app}<meta property="og:title" content="{title}">
<meta property="og:image" content="{B}{img}">
<script type="application/ld+json">{ld}</script>
<style>
{CSS}
</style>
</head>
<body><main>
<h1>{title}</h1>
{body.strip()}
<p>More free things: <a href="./">silhouettes</a>, <a href="people-cad-blocks.html">CAD blocks</a>, <a href="scale-people-to-print.html">people to print for models</a>, <a href="scale-people-3d-print.html">people to 3D print</a>, <a href="scale-fences-3d-print.html">fences to 3D print</a>, <a href="scale-walls-3d-print.html">walls and roofs to 3D print</a>, <a href="blender.html">Blender add-ons</a>, <a href="roblox-fence-on-terrain.html">Roblox fences</a> and <a href="roblox-triangle-roof.html">roofs</a>. Something unclear or wrong? <a href="https://github.com/magfg2020-sudo/people-silhouettes/issues">Tell us on GitHub</a>. {made}</p>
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

page('scale-people-to-print.html', 'Scale people to print or laser-cut: 1:20, 1:50, 1:100', 'Make a sheet of people for your architecture model. Choose the scale and paper, then save a PDF to print or an SVG for the laser cutter. Free, no account.', 'img/scale-sheet.png', '', """
<p>People for architecture models. Choose a scale and get a full sheet at the right size: black figures to print and cut out, or outlines for a laser cutter. Each one has a tab under the feet to glue or push into the base. Free for any use, without an account.</p>
<form id="f" class="tool">
<label>Scale<select id="scale"><option value="10">1:10</option><option value="20">1:20</option><option value="25">1:25</option><option value="33.333">1:33</option><option value="50" selected>1:50</option><option value="75">1:75</option><option value="87">1:87 (H0)</option><option value="100">1:100</option><option value="200">1:200</option><option value="own">Other</option></select></label>
<label id="ownbox" hidden>1 to<input id="own" type="number" min="5" max="500" step="any" value="30"></label>
<label>Paper<select id="paper"></select></label>
<label>People<select id="group"></select></label>
<label>Tab<select id="tab"><option value="0">None</option><option value="3">3 mm</option><option value="5" selected>5 mm</option><option value="8">8 mm</option><option value="12">12 mm</option></select></label>
<label>For<select id="style"><option value="fill">Printing (black)</option><option value="cut">Laser cutter (red lines)</option></select></label>
</form>
<p class="acts"><button id="pdf" class="red" type="button">Save PDF</button> <button id="svg" type="button">Save SVG</button> <button id="more" type="button">Other people</button></p>
<p id="info" role="status"></p>
<div id="sheet"><img src="img/scale-sheet.png" width="1782" height="1260" alt="A sheet of standing, walking and sitting people at 1:50, each with a tab under the feet"></div>
<noscript><p>The sheet maker needs JavaScript. The finished sheets below work without it.</p></noscript>
<h2>Finished A4 sheets</h2>
<ul>
<li><a href="files/scale-people-1-20-a4.pdf">1:20</a>, 9 people, 90 mm high</li>
<li><a href="files/scale-people-1-25-a4.pdf">1:25</a>, 18 people, 72 mm high</li>
<li><a href="files/scale-people-1-50-a4.pdf">1:50</a>, 57 people, 36 mm high</li>
<li><a href="files/scale-people-1-100-a4.pdf">1:100</a>, 175 people, 18 mm high</li>
</ul>
<h2>Print at the right size</h2>
<ul>
<li>In the print window choose <b>100 %</b> or <b>Actual size</b>, never <i>Fit to page</i>.</li>
<li>Measure the line at the bottom of the sheet. It must be 50 mm long.</li>
<li>Use card of about 200 to 300 g. The back of the figures stays white. If both sides are seen, colour the back with a black pen.</li>
</ul>
<h2>Laser cutting</h2>
<ul>
<li>Take the SVG. Its size is real, in millimetres. Every figure is one closed line, tab included, so nothing falls apart.</li>
<li>Lines are red and 0.1 mm wide. Change colour and width if your cutter wants something else.</li>
<li>Wrists get thin: about 1 mm at 1:50 and half of that at 1:100. Cut one test figure first. For 1:100 and smaller, card works better than wood.</li>
</ul>
<h2>3D printing</h2>
<p><a href="scale-people-3d-print.html">Make an STL of the same people</a>, flat and with small stands, at any scale from 1:8 to 1:120.</p>
<h2>How high is a person at my scale?</h2>
<table><tr><th>Scale</th><th>Man, 1.80 m</th><th>Woman, 1.68 m</th></tr>
<tr><td>1:10</td><td>180 mm</td><td>168 mm</td></tr><tr><td>1:20</td><td>90 mm</td><td>84 mm</td></tr><tr><td>1:25</td><td>72 mm</td><td>67 mm</td></tr><tr><td>1:33</td><td>54 mm</td><td>50 mm</td></tr><tr><td>1:50</td><td>36 mm</td><td>34 mm</td></tr><tr><td>1:75</td><td>24 mm</td><td>22 mm</td></tr><tr><td>1:87</td><td>21 mm</td><td>19 mm</td></tr><tr><td>1:100</td><td>18 mm</td><td>17 mm</td></tr><tr><td>1:200</td><td>9 mm</td><td>8 mm</td></tr></table>
<div class="box"><h2>For the drawings too</h2>
<p>The same people are free as <a href="people-cad-blocks.html">CAD blocks in DXF</a>, and as <a href="./">SVG and PNG in any colour</a>. The paid pack <a href="https://verumcog.gumroad.com/l/scale-people-pack">340 Scale People</a> ($7) adds a heavy man and a child, more views of each pose, and people seen from above for floor plans. It has no tabs.</p></div>
""" + TOOLCSS + """
<script type="module">
import { CUTOUTS } from './cutouts.js'; import { layout, toSvg, toPdf, PAPERS, GROUPS } from './sheet.js';
const $ = (id) => document.getElementById(id); let start = 0, sheet;
for (const [id, list] of [['paper', PAPERS], ['group', GROUPS]]) for (const [k, v] of Object.entries(list)) $(id).append(new Option(v[0], k));
const want = new URLSearchParams(location.search).get('scale');
if (want) { const o = [...$('scale').options].find((x) => x.text.split(' ')[0] === '1:' + want); if (o) $('scale').value = o.value; else if (+want >= 5 && +want <= 500) { $('scale').value = 'own'; $('own').value = +want; } }
if (/^(en-US|en-CA)$/.test(navigator.language)) $('paper').value = 'letter';
function draw() {
  $('ownbox').hidden = $('scale').value !== 'own'; const scale = +($('scale').value === 'own' ? $('own').value : $('scale').value);
  try {
    sheet = layout(CUTOUTS, { scale, paper: $('paper').value, group: $('group').value, tab: +$('tab').value, start }); const n = sheet.items.length;
    $('sheet').innerHTML = n ? toSvg(sheet, $('style').value).replace(/(<svg[^>]*?) width="[^"]*" height="[^"]*"/, '$1 role="img" aria-label="Preview of the sheet"') : '';
    $('info').textContent = n ? `${n} ${n === 1 ? 'person' : 'people'} on this sheet. A man of 1.80 m is ${+(1800 / scale).toFixed(1)} mm high.` : 'Nobody fits on this paper. Choose larger paper or a smaller scale.';
  } catch (e) { sheet = null; $('sheet').replaceChildren(); $('info').textContent = e.message; }
  $('pdf').disabled = $('svg').disabled = $('more').disabled = !(sheet && sheet.items.length);
}
const save = (data, type, ext) => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([data], { type })); a.download = `scale-people-1-${Math.round(sheet.scale)}-${$('paper').value}.${ext}`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 10000); };
$('pdf').onclick = () => save(toPdf(sheet, $('style').value), 'application/pdf', 'pdf'); $('svg').onclick = () => save(toSvg(sheet, $('style').value), 'image/svg+xml', 'svg');
$('more').onclick = () => { start = sheet.next || start + 1; draw(); };
$('f').onsubmit = (e) => e.preventDefault(); $('f').oninput = (e) => { if (e.target.id === 'group') start = 0; draw(); }; draw();
</script>
""", '2026-12-25')

page('scale-people-3d-print.html', 'Flat scale people to 3D print: STL at any scale, no supports', 'Make an STL of flat people with stands for your architecture model. Choose the scale, the number of people and your printer bed. No supports. Free, no account.', 'img/flat-people.png', '', """
<p>People for architecture models from your own 3D printer. They are printed lying flat and then stand in a small slotted base. That way they need no supports, and arms and legs come out strong. Choose a scale and save one STL with everything on it. Free for any use.</p>
<form id="f" class="tool">
<label>Scale<select id="scale"><option value="10">1:10</option><option value="20">1:20</option><option value="25">1:25</option><option value="33.333">1:33</option><option value="50" selected>1:50</option><option value="75">1:75</option><option value="87">1:87 (H0)</option><option value="100">1:100</option><option value="own">Other</option></select></label>
<label id="ownbox" hidden>1 to<input id="own" type="number" min="8" max="120" step="any" value="30"></label>
<label>How many<input id="count" type="number" min="1" max="60" value="12"></label>
<label>People<select id="group"></select></label>
<label>Thickness<select id="thick"><option>1.2</option><option selected>1.6</option><option>2</option></select></label>
<label>Printer bed<select id="size"><option value="105">120 mm</option><option value="165" selected>180 mm</option><option value="200">220 mm</option><option value="235">256 mm</option></select></label>
</form>
<p class="acts"><button id="stl" class="red" type="button">Save STL</button> """ + SLICERS + """ <button id="more" type="button">Other people</button></p>
<p id="info" role="status"></p>
<div id="sheet"><img src="img/flat-people.png" width="1100" height="1100" alt="Printer bed seen from above: black flat people and red stands with a slot"></div>
<noscript><p>The maker needs JavaScript. These finished files work without it.</p></noscript>
<h2>Finished files</h2>
<ul>
<li><a href="files/flat-people-1-25.stl" download>1:25</a>, 7 people, 72 mm high</li>
<li><a href="files/flat-people-1-50.stl" download>1:50</a>, 24 people, 36 mm high</li>
<li><a href="files/flat-people-1-100.stl" download>1:100</a>, 30 people, 18 mm high</li>
</ul>
<h2>Print them</h2>
<ul>
<li><b>Supports:</b> off. Everything lies flat on the bed.</li>
<li><b>Layers:</b> 0.2 mm with a normal 0.4 mm nozzle. At 1:87 and 1:100 the slicer's thin wall setting (Arachne) helps with the wrists.</li>
<li><b>Two colours:</b> split the file into its parts in the slicer and print the stands on their own.</li>
<li><b>Stands:</b> the slot is 0.2 mm wider than the figure. Printers differ, so print one person first. Too loose: a drop of glue. Too tight: sand the tab a little.</li>
</ul>
<h2>What to know</h2>
<ul>
<li>A stand is 3 mm high, so the feet are 3 mm above the ground of your model. Leave the stand away and glue the tab into a slot if that matters.</li>
<li>Limbs are a little thicker than in reality, 4 mm on every side for large figures and 20 mm from 1:60 down. Without that they would break.</li>
<li>The files are checked by computer: every part is closed and no line is missing. In Prusa's EasyPrint, 12 people at 1:50 with stands come to 39 minutes and 12 g on a CORE One. We have not printed them ourselves yet. <a href="https://github.com/magfg2020-sudo/people-silhouettes/issues">Tell us how it went.</a></li>
</ul>
<div class="box"><h2>No 3D printer?</h2>
<p><a href="scale-people-to-print.html">Make a paper sheet or a laser file</a> of the same people. For the drawings there are <a href="people-cad-blocks.html">free CAD blocks</a> and the larger pack <a href="https://verumcog.gumroad.com/l/scale-people-pack">340 Scale People</a> ($7), as DXF, SVG and PNG.</p></div>
""" + TOOLCSS + """
<script type="module">
import { PRINTOUTS } from './printouts.js'; import { GROUPS } from './sheet.js'; import { bed, toStl, bedSvg } from './stl.js'; import { slicerButtons } from './slicer.js';
const $ = (id) => document.getElementById(id); let start = 0, b;
for (const [k, v] of Object.entries(GROUPS)) $('group').append(new Option(k === 'all' ? 'All poses' : v[0], k));
const want = new URLSearchParams(location.search).get('scale');
if (want) { const o = [...$('scale').options].find((x) => x.text.split(' ')[0] === '1:' + want); if (o) $('scale').value = o.value; else if (+want >= 8 && +want <= 120) { $('scale').value = 'own'; $('own').value = +want; } }
function draw() {
  $('ownbox').hidden = $('scale').value !== 'own'; const scale = +($('scale').value === 'own' ? $('own').value : $('scale').value), count = Math.min(60, Math.max(1, Math.round(+$('count').value) || 1));
  try {
    b = bed(PRINTOUTS, { scale, count, group: $('group').value, thick: +$('thick').value, size: +$('size').value, start });
    if (b.people) $('sheet').innerHTML = bedSvg(b).replace('<svg ', '<svg role="img" aria-label="Printer bed seen from above" '); else $('sheet').replaceChildren();
    $('info').textContent = b.people ? `${b.people} ${b.people === 1 ? 'person' : 'people'} with stands${b.people < count ? ', more do not fit on this bed' : ''}. A man of 1.80 m is ${+(1800 / scale).toFixed(1)} mm high.` : 'Nobody fits on this bed. Choose a larger bed or a smaller scale.';
  } catch (e) { b = null; $('sheet').replaceChildren(); $('info').textContent = e.message; }
  $('stl').disabled = $('easy').disabled = $('desk').disabled = $('more').disabled = !(b && b.people);
}
const name = () => `flat-people-1-${Math.round(b.scale)}.stl`;
slicerButtons({ easy: $('easy'), desk: $('desk'), make: () => ({ bytes: toStl(b), name: name() }), say: (t) => { $('info').textContent = t; }, sourceName: 'Flat scale people maker' });
$('stl').onclick = () => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([toStl(b)], { type: 'model/stl' })); a.download = name(); a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 10000); };
$('more').onclick = () => { start = b.next; draw(); };
$('f').onsubmit = (e) => e.preventDefault(); $('f').oninput = (e) => { if (e.target.id === 'group') start = 0; draw(); }; draw();
</script>
""", '2026-12-25')

page('scale-fences-3d-print.html', 'Scale fence and railing maker: STL to 3D print at any length', 'Make fences and railings for model railways, dioramas and architecture models. Set scale, length, height and slope, save an STL. H0, N, 1:50 and more. Free.', 'img/scale-fences.jpg', '', """
<p>Fences and railings for model railways, dioramas and architecture models, as long as you need them. Give the real length in metres and the slope of the ground or stairs. Long fences are split into panels that fit your printer. Everything prints lying flat, without supports. Free for any use.</p>
<form id="f" class="tool">
<label>Kind<select id="style"></select></label>
<label>Scale<select id="scale"><option value="160">1:160 (N)</option><option value="120">1:120 (TT)</option><option value="100">1:100</option><option value="87" selected>1:87 (H0)</option><option value="76">1:76 (00)</option><option value="72">1:72</option><option value="50">1:50</option><option value="43.5">1:43.5 (0)</option><option value="35">1:35</option><option value="25">1:25</option><option value="12">1:12</option></select></label>
<label>Real length, m<input id="length" type="number" min="0.5" max="500" step="any" value="20"></label>
<label>Real height, m<input id="height" type="number" min="0.4" max="4" step="any"></label>
<label>Slope, degrees<input id="slope" type="number" min="0" max="45" step="any" value="0"></label>
<label>Pegs under posts<select id="peg"><option value="0">none</option><option value="3" selected>3 mm</option><option value="6">6 mm</option></select></label>
<label>Thickness<select id="thick"><option>0.8</option><option selected>1.2</option><option>1.6</option><option>2</option></select></label>
<label>Nozzle<select id="line"><option value="0.45">0.4 mm</option><option value="0.28">0.25 mm or resin</option></select></label>
<label>Printer bed<select id="size"><option value="105">120 mm</option><option value="165" selected>180 mm</option><option value="200">220 mm</option><option value="235">256 mm</option></select></label>
</form>
<p class="acts"><button id="stl" class="red" type="button">Save STL</button> """ + SLICERS + """</p>
<p id="info" role="status"></p>
<div id="sheet"></div>
<noscript><p>The maker needs JavaScript. The finished files below work without it.</p></noscript>
<h2>Finished files, 20 m of fence each</h2>
<ul>
<li>H0, 1:87: <a href="files/fence-garden-1-87.stl" download>garden fence</a>, <a href="files/fence-railing-1-87.stl" download>railing</a>, <a href="files/fence-iron-1-87.stl" download>iron fence</a>, <a href="files/fence-post-and-rail-1-87.stl" download>post and rail</a></li>
<li>1:50: <a href="files/fence-garden-1-50.stl" download>garden fence</a>, <a href="files/fence-railing-1-50.stl" download>railing</a>, <a href="files/fence-iron-1-50.stl" download>iron fence</a>, <a href="files/fence-post-and-rail-1-50.stl" download>post and rail</a></li>
</ul>
<h2>Stairs and slopes</h2>
<p><img src="img/scale-fences.jpg" width="1200" height="675" loading="lazy" style="max-width:100%;height:auto" alt="Four kinds of model fence set up: post and rail, garden fence, iron fence, and a red railing up a stair"></p>
<p class="small">Computer picture of files from this maker at 1:50.</p>
<p>Set the slope and the panel leans with the ground, while posts and bars stay upright, as on real stairs. Ordinary stairs are at 30 to 38 degrees. The length is measured level, not along the slope. For the other side, turn the panel around.</p>
<h2>Print them</h2>
<ul>
<li><b>Supports:</b> off. 0.2 mm layers or thinner.</li>
<li><b>Thin bars:</b> turn on the slicer's thin wall setting (Arachne). A brim helps small panels to stick. Let the bed cool before you take them off.</li>
<li><b>Joints:</b> each panel has a post at both ends. Glue post to post. The length you set includes this.</li>
<li><b>Pegs:</b> drill small holes for them, or choose none and glue the posts on.</li>
</ul>
<h2>What to know</h2>
<ul>
<li>A printer cannot make bars as thin as real ones at small scales. No part is thinner than 0.45 mm (0.28 mm for a fine nozzle), so small fences have thicker and fewer bars than real ones.</li>
<li>The files are checked by computer: every part is closed. In Prusa's EasyPrint, 20 m of iron fence at 1:87 comes to 9 minutes and 2 g on a CORE One, with every bar there. We have not printed them ourselves yet. <a href="https://github.com/magfg2020-sudo/people-silhouettes/issues">Tell us how it went.</a></li>
</ul>
<div class="box"><h2>Also for your model</h2>
<p><a href="scale-walls-3d-print.html">House walls and roofs</a> and <a href="scale-people-3d-print.html">flat people</a> at the same scale, free as well. For drawings there is the larger pack <a href="https://verumcog.gumroad.com/l/scale-people-pack">340 Scale People</a> ($7), as DXF, SVG and PNG.</p></div>
""" + TOOLCSS + """
<script type="module">
import { STYLES, fence } from './fence.js'; import { toStl, bedSvg } from './stl.js'; import { slicerButtons } from './slicer.js';
const $ = (id) => document.getElementById(id); let b;
for (const [k, v] of Object.entries(STYLES)) $('style').append(new Option(v.name, k));
const setHeight = () => { $('height').value = STYLES[$('style').value].height / 1000; }; setHeight();
const want = new URLSearchParams(location.search); if (STYLES[want.get('style')]) { $('style').value = want.get('style'); setHeight(); } for (const id of ['length', 'slope']) if (+want.get(id)) $(id).value = +want.get(id); if ([...$('scale').options].some((o) => o.value === want.get('scale'))) $('scale').value = want.get('scale');
function draw() {
  const v = (id) => +$(id).value;
  try {
    b = fence({ style: $('style').value, scale: v('scale'), length: v('length'), height: v('height') * 1000 || -1, slope: v('slope'), thick: v('thick'), peg: v('peg'), line: v('line'), size: v('size') });
    $('sheet').innerHTML = bedSvg(b).replace('<svg ', '<svg role="img" aria-label="Fence panels on the printer bed, seen from above" ');
    $('info').textContent = `${b.panels} ${b.panels === 1 ? 'panel' : 'panels'}, together ${b.mm.toFixed(0)} mm long and ${(v('height') * 1000 / b.scale).toFixed(1)} mm high${v('peg') ? ' plus pegs' : ''}.`;
  } catch (e) { b = null; $('sheet').replaceChildren(); $('info').textContent = e.message; }
  $('stl').disabled = $('easy').disabled = $('desk').disabled = !b;
}
const name = () => `fence-${$('style').value}-1-${Math.round(b.scale)}.stl`;
slicerButtons({ easy: $('easy'), desk: $('desk'), make: () => ({ bytes: toStl(b), name: name() }), say: (t) => { $('info').textContent = t; }, sourceName: 'Scale fence and railing maker' });
$('stl').onclick = () => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([toStl(b)], { type: 'model/stl' })); a.download = name(); a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 10000); };
$('f').onsubmit = (e) => e.preventDefault(); $('f').oninput = (e) => { if (e.target.id === 'style') setHeight(); draw(); }; draw();
</script>
""", '2026-12-25')

page('scale-walls-3d-print.html', 'Scale wall and roof maker: brick, stone and tiles to 3D print', 'Make house walls with windows, doors and gables, and roof sheets, for model railways, dioramas and architecture models. Real sizes in, STL out. Free.', 'img/scale-walls.jpg', '', """
<p>Walls and roofs for model railways, dioramas and architecture models. Give the real size of the house, the windows and the doors, and choose brick, stone, wood or roof tiles. Everything prints lying flat with the pattern on top, without supports. Free for any use.</p>
<form id="f" class="tool">
<label>Pattern<select id="pattern"></select></label>
<label data-for="brick">Brick size<select id="brick"></select></label>
<label>Scale<select id="scale"><option value="160">1:160 (N)</option><option value="120">1:120 (TT)</option><option value="100">1:100</option><option value="87" selected>1:87 (H0)</option><option value="76">1:76 (00)</option><option value="72">1:72</option><option value="50">1:50</option><option value="43.5">1:43.5 (0)</option><option value="35">1:35</option><option value="25">1:25</option><option value="12">1:12</option></select></label>
<label>Real length, m<input id="length" type="number" min="0.3" max="100" step="any" value="8"></label>
<label><span id="hname">Real height, m</span><input id="height" type="number" min="0.3" max="60" step="any" value="5.6"></label>
<label data-for="wall">Gable, degrees<input id="gable" type="number" min="0" max="65" step="any" value="40"></label>
<label data-for="wall">Storeys<input id="storeys" type="number" min="1" max="12" value="2"></label>
<label data-for="wall">Windows a storey<input id="windows" type="number" min="0" max="20" value="2"></label>
<label data-for="win">Window width, m<input id="winW" type="number" min="0.2" max="10" step="any" value="1"></label>
<label data-for="win">Window height, m<input id="winH" type="number" min="0.2" max="10" step="any" value="1.3"></label>
<label data-for="win">Sill height, m<input id="sill" type="number" min="0.1" max="5" step="any" value="0.9"></label>
<label data-for="wall">Doors<input id="doors" type="number" min="0" max="10" value="1"></label>
<label data-for="door">Door width, m<input id="doorW" type="number" min="0.3" max="10" step="any" value="1"></label>
<label data-for="door">Door height, m<input id="doorH" type="number" min="0.5" max="10" step="any" value="2.1"></label>
<label>Thickness<select id="base"><option>0.8</option><option selected>1.2</option><option>1.6</option><option>2</option><option>3</option></select></label>
<label>Relief<select id="relief"><option value="0.2">0.2 mm</option><option value="0.4" selected>0.4 mm</option><option value="0.6">0.6 mm</option><option value="0.8">0.8 mm</option></select></label>
<label>Nozzle<select id="line"><option value="0.45">0.4 mm</option><option value="0.28">0.25 mm or resin</option></select></label>
<label>Printer bed<select id="size"><option value="105">120 mm</option><option value="165" selected>180 mm</option><option value="200">220 mm</option><option value="235">256 mm</option></select></label>
<label>Copies<input id="copies" type="number" min="1" max="20" value="1"></label>
</form>
<p class="acts"><button id="stl" class="red" type="button">Save STL</button> """ + SLICERS + """</p>
<p id="info" role="status"></p>
<div id="sheet"><canvas id="c" width="1300" height="1300" role="img" aria-label="The wall on the printer bed, seen from above" style="display:block;width:100%"></canvas></div>
<noscript><p>The maker needs JavaScript. The finished files below work without it.</p></noscript>
<h2>A whole house</h2>
<p><img src="img/scale-walls.jpg" width="1200" height="675" loading="lazy" style="max-width:100%;height:auto" alt="Small brick house put together from printed parts: two gable walls, two long walls and a tiled roof"></p>
<p class="small">Computer picture of files from this maker at 1:87: a house of 6 x 8 m.</p>
<ul>
<li><b>Gable end:</b> <a href="files/house-1-87-gable.stl" download>H0</a>, <a href="files/house-1-50-gable.stl" download>1:50</a>. Print two.</li>
<li><b>Long wall:</b> <a href="files/house-1-87-long.stl" download>H0</a>, <a href="files/house-1-50-long.stl" download>1:50</a>. Print two.</li>
<li><b>Roof:</b> <a href="files/house-1-87-roof.stl" download>H0</a>, <a href="files/house-1-50-roof.stl" download>1:50</a>. Print two.</li>
</ul>
<p>Put the long walls between the gable ends. Make the long walls shorter by twice the full thickness (plate and relief) of a gable wall, or the house gets longer by that much. In the files above this is done.</p>
<p>For a roof choose one of the roof patterns. Its height is the length along the slope: half the width of the house divided by the cosine of the roof angle, plus the overhang. For 6 m and 40 degrees that is 3.92 m plus overhang.</p>
<h2>Print it</h2>
<ul>
<li><b>Supports:</b> off. 0.2 mm layers, or 0.1 mm for finer roof tiles.</li>
<li><b>Time:</b> about 16 minutes and 5 g of PLA for one gable end of the H0 house, as worked out by EasyPrint for a Prusa CORE One.</li>
<li><b>Thin joints:</b> turn on the slicer's thin wall setting (Arachne).</li>
<li><b>Joints in another colour:</b> change the filament at the layer where the plate ends, after the thickness you chose.</li>
</ul>
<h2>What to know</h2>
<ul>
<li>Bricks have their real size as long as the nozzle can make them. In N scale with a 0.4 mm nozzle it cannot, so they get larger, and the line above the picture says by how much.</li>
<li>Joints are a little wider than real ones at small scales, or they would close up.</li>
<li>The bed limits one part: about 14 m at 1:87 and 8 m at 1:50 on a 180 mm bed. Longer walls have to be made in parts.</li>
<li>The corners have no brick pattern on the cut edge. Sand or paint them.</li>
<li>The files are checked by computer: every part is closed. We have not printed them ourselves yet. <a href="https://github.com/magfg2020-sudo/people-silhouettes/issues">Tell us how it went.</a></li>
</ul>
<div class="box"><h2>Also for your model</h2>
<p><a href="scale-fences-3d-print.html">Fences and railings</a> and <a href="scale-people-3d-print.html">flat people</a> at the same scale, free as well. For drawings there is the larger pack <a href="https://verumcog.gumroad.com/l/scale-people-pack">340 Scale People</a> ($7), as DXF, SVG and PNG.</p></div>
""" + TOOLCSS + """
<script type="module">
import { PATTERNS, BRICKS, wall, wallBed, paint } from './walls.js'; import { toStl } from './stl.js'; import { slicerButtons } from './slicer.js';
const $ = (id) => document.getElementById(id), nums = ['scale', 'length', 'height', 'gable', 'storeys', 'windows', 'winW', 'winH', 'sill', 'doors', 'doorW', 'doorH', 'base', 'relief', 'line', 'size', 'copies']; let w, timer;
for (const [k, v] of Object.entries(PATTERNS)) $('pattern').append(new Option(v.name, k)); for (const [k, v] of Object.entries(BRICKS)) $('brick').append(new Option(v[0], k));
const want = new URLSearchParams(location.search); if (PATTERNS[want.get('pattern')]) $('pattern').value = want.get('pattern'); for (const id of nums) { const v = want.get(id), e = $(id); if (v !== null && v !== '' && isFinite(v) && (!e.options || [...e.options].some((o) => o.value === v))) e.value = v; }
function draw() {
  const o = { pattern: $('pattern').value, brick: $('brick').value }, p = PATTERNS[o.pattern]; for (const id of nums) o[id] = +$(id).value;
  const show = { brick: p.kind === 'brick', wall: !p.roof, win: !p.roof && o.windows > 0, door: !p.roof && o.doors > 0 }; for (const l of document.querySelectorAll('[data-for]')) l.hidden = !show[l.dataset.for]; $('hname').textContent = p.roof ? 'Length along the slope, m' : o.gable > 0 ? 'Height to the eaves, m' : 'Real height, m';
  try { w = wall(o); paint($('c'), w); $('sheet').hidden = false;
    $('info').textContent = `${w.W.toFixed(1)} x ${w.H.toFixed(1)} mm, ${(w.base + w.relief).toFixed(1)} mm thick${w.parts.some((q) => q.trim) ? ` (${(w.base + w.relief + Math.min(0.2, w.relief / 2)).toFixed(1)} mm at lintels and sills)` : ''}${w.copies > 1 ? `, ${w.copies} copies` : ''}${o.copies > w.copies ? ` (more do not fit on this bed)` : ''}.${w.grow > 1.02 ? ` The pattern is ${w.grow.toFixed(1)} times its real size, because this nozzle cannot print it smaller.` : ''}`;
  } catch (e) { w = null; $('sheet').hidden = true; $('info').textContent = e.message; }
  $('stl').disabled = $('easy').disabled = $('desk').disabled = !w;
}
const name = () => `${w.roof ? 'roof' : 'wall'}-${$('pattern').value}-1-${Math.round(w.scale)}.stl`;
slicerButtons({ easy: $('easy'), desk: $('desk'), make: () => ({ bytes: toStl(wallBed(w)), name: name() }), say: (t) => { $('info').textContent = t; }, sourceName: 'Scale wall and roof maker' });
$('stl').onclick = () => { const a = document.createElement('a'); try { a.href = URL.createObjectURL(new Blob([toStl(wallBed(w))], { type: 'model/stl' })); } catch (e) { $('info').textContent = e.message; return; } a.download = name(); a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 10000); };
$('f').onsubmit = (e) => e.preventDefault(); $('f').oninput = () => { clearTimeout(timer); timer = setTimeout(draw, 120); }; draw();
</script>
""", '2026-12-25')

page('pigeons.html', 'Blender: pigeons on a roof, a sign or a wire', 'Free Blender add-on that puts pigeons on roof ridges, railings, signs and cables with one button. They look around and peck. Blender 4.2 or newer.', 'img/pl-hero.jpg', '', '''
<p>Perch Lite is a free add-on. Select a roof, a railing, a sign or a cable, press one button, and pigeons sit on its top edges. They look around, peck and rest without keyframes.</p>
<img src="img/pl-hero.jpg" width="1280" height="720" alt="Pigeons on a roof ridge, on a chimney and on a cable">
<p><a href="files/perch_lite-1.0.0.zip" download>Download Perch Lite</a> (30 kB, Blender 4.2 or newer). Drag the zip into an open Blender window and confirm. Do not unpack it.</p>
<h2>Put pigeons on something</h2>
<ol>
<li>Press N in the 3D view and open the tab <b>Pigeons</b>.</li>
<li>Set how many birds you want.</li>
<li>Select one or more objects and press <b>On Edges and Wires</b>. Meshes, text and curves work.</li>
</ol>
<img src="img/pl-sign.jpg" width="1280" height="720" loading="lazy" alt="Pigeons on the red letters of a hotel sign">
<p>Pigeons sit on edges that are nearly level and from which no side goes up. Edges with something right above them stay empty.</p>
<h2>One by one</h2>
<p>Press <b>Place with Clicks</b>. Every click puts one pigeon under the mouse. Backspace removes the last one, Enter ends, Esc cancels.</p>
<h2>A cable that hangs</h2>
<ol>
<li>Add a Bezier curve and put its two ends where the cable is fixed.</li>
<li>Turn both handles down a little, by the same angle. The curve now sags in the middle.</li>
<li>Give it thickness under Data, Geometry, Bevel, Depth, about 0.01 m.</li>
<li>Select it and press <b>On Edges and Wires</b>.</li>
</ol>
<h2>Change it later</h2>
<ul>
<li>Select the pigeons. All settings stay in the tab.</li>
<li><b>Gather</b>: spread out or in groups. <b>Distance</b>: the smallest gap between two birds.</li>
<li><b>Movement</b> 0 keeps them still. <b>Pecking</b> and <b>Sitting down</b> set how many do that.</li>
<li>After you move the building, press <b>Find Places Again</b>.</li>
</ul>
<h2>If it goes wrong</h2>
<ul>
<li><b>No level top edge found:</b> the edges slope too much, or something is right above them.</li>
<li><b>Fewer birds than you asked for:</b> there is no more room. Make <b>Distance</b> smaller.</li>
<li><b>Tiny or huge birds:</b> they are 33 cm long when 1 unit is 1 m. Change <b>Size</b> if your scene has another scale.</li>
</ul>
<h2>What it does not do</h2>
<p>The pigeons are for the background and middle distance, not for close-ups. They do not take off, land or walk around. They add about 9 MB to the file, much less if you save with compression.</p>
<p>The add-on is free software under the GNU GPL 3 or later and does not use the internet. What you make with it is yours, also for paid work.</p>
<div class="box"><h2>Other birds</h2>
<p><a href="birds.html">Perch</a> ($12) is the full version. It also has seagulls, crows and sparrows, birds on the ground, and flocks that fly along a curve.</p></div>
''', '2026-12-25')

page('string-lights.html', 'Blender: string lights and hanging cables', 'Hang string lights or cables in Blender with a real sag between the points: a small Geometry Nodes setup for the bulbs, colours and slack. Free .blend file.', 'img/howto-lights.jpg', '', '''
<p>Draw a curve with one point where the cable is fixed. Geometry Nodes lets the cable sag between the points and hangs a bulb on it every few centimetres. Move a point later and everything follows.</p>
<img src="img/howto-lights.jpg" width="1200" height="675" alt="Coloured bulbs on a dark cable that sags between three wooden posts">
<p><a href="files/string-lights.blend" download>Download the .blend file</a> (0.1 MB, Blender 4.2 or newer, free for any use). Slack, distance, bulb size and cable thickness are fields in the modifier.</p>
<h2>1. The curve</h2>
<p>Add a curve, set its spline type to Poly, and put one point at every hook or post. Then add a Geometry Nodes modifier.</p>
<h2>2. Let it sag</h2>
<ol>
<li><b>Subdivide Curve</b> with 15 cuts. Each piece between two hooks now has 16 parts.</li>
<li><b>How far along is each point?</b> Index, divided by 16, then Math set to Fraction. This gives t, which runs from 0 to 1 between two hooks.</li>
<li><b>How deep?</b> Multiply: &minus;4 &times; slack &times; t &times; (1 &minus; t). That is 0 at the hooks and exactly the slack in the middle.</li>
<li><b>Set Position</b>, with that number as Z of the Offset (Combine XYZ).</li>
</ol>
<p>This is a parabola. A real cable hangs in a catenary, but at the small sag of string lights you cannot see the difference.</p>
<h2>3. Hang the bulbs</h2>
<ol>
<li><b>Resample Curve</b>, mode Length, for example 0.35 m.</li>
<li><b>Instance on Points</b> with an Ico Sphere. Move the sphere down a little with Transform Geometry first, so that it hangs under the cable.</li>
<li><b>The cable:</b> Curve to Mesh from the curve before Resample Curve, so that it stays smooth, with a small Curve Circle as the profile.</li>
<li><b>Finish</b> with Join Geometry.</li>
</ol>
<h2>4. Different colours</h2>
<ol>
<li>Random Value (0 to 1) into a Color Ramp set to Constant, with one step for each colour.</li>
<li>Store Named Attribute, type Color, domain Instance, with the name <i>tint</i>, right after Instance on Points.</li>
<li>In the bulb material, add an Attribute node. Set it to Instancer, type <i>tint</i>, and connect it to Base Color and Emission Color.</li>
</ol>
<h2>If it goes wrong</h2>
<ul>
<li><b>The cable sags in the wrong places:</b> the number you divide by has to be the cuts plus 1.</li>
<li><b>The bulbs are white:</b> the emission is too strong for the view. Use about 1 to 2.</li>
<li><b>The attribute gives black:</b> it is set to Geometry instead of Instancer, or the name is different.</li>
<li><b>The bulbs hardly light the wall:</b> in Eevee, add a few point lights near them.</li>
</ul>
<div class="box"><h2>Without nodes</h2>
<p><a href="https://github.com/magfg2020-sudo/string-lights">String Lights and Garlands</a> is our free add-on. Click from wall to wall and the lights hang: bulbs, fairy lights, paper lanterns, icicle lights, bunting and fir garlands. It also winds them around trees, and they can twinkle.</p></div>
''', '2026-12-27')

page('books-on-a-shelf.html', 'Blender: fill a bookshelf with books', 'Fill a bookshelf in Blender with books of random width, height and colour, side by side with no gaps. A small Geometry Nodes setup and a free .blend file.', 'img/howto-books.jpg', '', '''
<p>The hard part of a procedural bookshelf is that every book has another width, and still they must stand side by side. One node solves it: Accumulate Field adds up the widths, so each book knows where the one before it ends.</p>
<img src="img/howto-books.jpg" width="1200" height="675" alt="A wooden bookcase in Blender with three full rows of coloured books">
<p><a href="files/books-on-a-shelf.blend" download>Download the .blend file</a> (0.1 MB, Blender 4.2 or newer, free for any use). Length, thickness, height, depth and seed are fields in the modifier. Each shelf uses another seed.</p>
<h2>The nodes</h2>
<ol>
<li><b>Enough points.</b> The Points node. For the count, divide the length of the shelf by the thinnest book and round up.</li>
<li><b>A width for each book.</b> Random Value, for example 0.015 to 0.05 m.</li>
<li><b>Where it stands.</b> Accumulate Field with that width as the value. <i>Trailing</i> is where the book starts and <i>Leading</i> is where it ends.</li>
<li><b>A height.</b> A second Random Value with another seed, for example 0.18 to 0.29 m.</li>
<li><b>Set Position.</b> X is Trailing plus half the width. Z is half the height. Y is half the depth.</li>
<li><b>Remove what does not fit.</b> Delete Geometry, for all points where Leading is greater than the length of the shelf.</li>
<li><b>Instance on Points</b> with a 1 m Cube. The scale is width, depth and height. Take 96 % of the width, and you see a thin line between the books.</li>
</ol>
<h2>Different colours</h2>
<ol>
<li>Random Value (0 to 1) into a Color Ramp set to Constant, with one step for each colour.</li>
<li>Store Named Attribute, type Color, domain Instance, with the name <i>tint</i>.</li>
<li>In the material, an Attribute node set to Instancer with the same name goes into Base Color.</li>
</ol>
<h2>If it goes wrong</h2>
<ul>
<li><b>Books stand inside each other:</b> the position and the scale use two different Random Value nodes. Take the width from the same one.</li>
<li><b>Tall books are always thick:</b> both Random Value nodes have the same seed. Change one.</li>
<li><b>A gap at the end of the row:</b> the next book did not fit. Try another seed.</li>
<li><b>All shelves look the same:</b> give each one its own seed in the modifier.</li>
</ul>
<div class="box"><h2>Without nodes</h2>
<p><a href="https://github.com/magfg2020-sudo/books-on-shelves">Books on Shelves</a> is our free add-on. Select a bookcase, press one button, and it finds the boards and fills them. The books have covers and pages, and some lean or lie in piles.</p></div>
''', '2026-12-27')

page('gable-and-hip-roof.html', 'Blender: a gable roof and a hip roof with the right slope', 'Model a gable or hip roof in Blender in about a minute: extrude, scale to a ridge, merge. With the numbers for any roof slope and a free .blend file.', 'img/howto-roof.jpg', '', '''
<p>Both roofs start from the top face of the house. Extrude it up, flatten it to a line, and merge the double points. Two small sums give you the slope you want.</p>
<img src="img/howto-roof.jpg" width="1200" height="675" alt="Two simple houses in Blender, one with a gable roof and one with a hip roof">
<p><a href="files/gable-and-hip-roof.blend" download>Download the .blend file</a> (0.1 MB, Blender 4.2 or newer, free for any use) with both houses: 8 by 5 m, slope 38 degrees.</p>
<h2>Gable roof</h2>
<p>The house is a box with its long side along X. Apply the scale first (Ctrl + A, Scale).</p>
<ol>
<li>In Edit Mode, select the top face.</li>
<li>Press E and type the height of the roof. For a house 5 m wide with a slope of 38&deg; that is 1.953. The sum is below.</li>
<li>Press S, Y, 0 and Enter. The face is now a line, the ridge.</li>
<li>Press M and choose By Distance. This step matters: without it the ridge has double points and faces with no area.</li>
</ol>
<h2>Hip roof</h2>
<p>Do the same, but make the ridge shorter before you merge. Press S, X and type (length &minus; width) / length. For 8 by 5 m that is 0.375. All four sides now have the same slope.</p>
<p>If the house is square, the number is 0 and you get a pyramid.</p>
<h2>The height for your slope</h2>
<p>Height = half the width &times; tan(slope). You can type it into Blender while you extrude: press E, then =, then <code>tan(radians(38))*2.5</code>.</p>
<ul>
<li>15&deg;: 0.268 &times; half the width</li>
<li>30&deg;: 0.577 &times; half the width</li>
<li>38&deg;: 0.781 &times; half the width</li>
<li>45&deg;: 1 &times; half the width</li>
</ul>
<h2>An overhang</h2>
<p>Select only the roof faces, press P and choose Selection to make them an object of their own. Then scale that object up a little and give it a Solidify modifier for its thickness. Scaled by the same amount in all directions, the slope stays the same.</p>
<h2>If it goes wrong</h2>
<ul>
<li><b>The ridge is not in the middle:</b> the pivot point is not Median Point, or more than the top face was selected.</li>
<li><b>The ridge runs the short way:</b> use X and Y the other way round.</li>
<li><b>Dark spots along the ridge:</b> double points. Select all, then M, By Distance.</li>
</ul>
<div class="box"><h2>For houses that are not a box</h2>
<p><a href="https://github.com/magfg2020-sudo/roofs">Roofs</a> is our free add-on. Select the walls, also L-shaped ones, press a button and change slope, overhang and tiles whenever you like.</p></div>
''', '2026-12-27')

page('windows-in-a-wall.html', 'Blender: cut windows and doors into a wall', 'Cut windows and doors into a wall in Blender with a Boolean modifier and one cutter for a whole row of windows. What to do when it fails. Free .blend file.', 'img/howto-window.jpg', '', '''
<p>Use a box as a cutter and a Boolean modifier on the wall. The hole stays editable: move the box and the window moves. One box with an Array cuts a whole row.</p>
<img src="img/howto-window.jpg" width="1200" height="675" alt="A plain wall in Blender with three equal windows and a door opening">
<p><a href="files/windows-in-a-wall.blend" download>Download the .blend file</a> (0.1 MB, Blender 4.2 or newer, free for any use). The wall is 8 m long, 3 m high and 0.3 m thick.</p>
<h2>One window</h2>
<ol>
<li>Add a cube and give it the size of the window, for example 1.2 m wide and 1.3 m high.</li>
<li>Make it <b>thicker than the wall</b>, so that it sticks out on both sides.</li>
<li>Select the wall and add a Boolean modifier. Choose Difference, and pick the cube as the object. Set the solver to Exact.</li>
<li>For the cube: Object Properties, Viewport Display, Display As: Wire. Switch it off for renders as well, with the camera icon in the Outliner.</li>
</ol>
<h2>A row of windows</h2>
<p>Give the cube an Array modifier with a constant offset, here 1.9 m along X and a count of 3. The Boolean on the wall cuts all of them.</p>
<h2>A door</h2>
<p>A second cube with its own Boolean modifier. Let it reach a little <b>below the floor</b>. If its bottom is at the same height as the bottom of the wall, a thin sheet can stay behind.</p>
<h2>If it goes wrong</h2>
<ul>
<li><b>Nothing is cut:</b> the cube does not reach through the wall, or the Boolean has no object chosen.</li>
<li><b>The wall disappears and the window stays:</b> the operation is Intersect, or the normals point inwards. In Edit Mode select all and press Shift + N, for both objects.</li>
<li><b>Flickering or leftover faces:</b> a side of the cube lies exactly in a side of the wall. Make the cube a little bigger.</li>
<li><b>Strange shadows on the wall:</b> smooth shading. Set the wall to flat with Shade Flat.</li>
</ul>
<h2>Apply it or keep it?</h2>
<p>Keep the modifiers as long as the design can change. Apply them before you unwrap the wall by hand or export it to a program that does not read modifiers.</p>
<div class="box"><h2>With frame, glass and handle</h2>
<p><a href="https://github.com/magfg2020-sudo/doors-windows">Doors and Windows</a> is our free add-on. Click on a wall, and it cuts the hole and puts in the window or door. Change the size later and the hole follows.</p></div>
''', '2026-12-27')

# ---------- Roblox. The plugin links go in when the plugins are public on the Creator Store. ----------
import html
ROOF_PLUGIN = "https://create.roblox.com/store/asset/119918557742725"
FENCE_PLUGIN = "https://create.roblox.com/store/asset/91726618891694"
def script(name):
    return f'''<div class="code"><button type="button" onclick="navigator.clipboard.writeText(this.nextElementSibling.textContent).then(()=>this.textContent='Copied')">Copy the script</button><pre>{html.escape(open(f'tools/roblox/{name}.luau', encoding='utf8').read().strip())}</pre></div>
<style>.code{{position:relative;margin:1rem 0}}.code button{{font:600 .95rem system-ui,sans-serif;color:#fff;background:#a92817;border:0;border-radius:6px;padding:.6rem 1rem;margin:0 0 .6rem;cursor:pointer}}pre{{background:#14181f;color:#e8ebf0;border-radius:8px;padding:1rem;overflow:auto;max-height:24rem;font:.82rem/1.5 ui-monospace,Consolas,monospace;margin:0;tab-size:4}}</style>'''
RUN = '<li>Open the Command Bar. If you do not see it, look for "Command Bar" in the View or Window menu.</li><li>Paste the script and press Ctrl + Enter.</li>'
page('roblox-fence-on-terrain.html', 'Roblox Studio: make a fence that follows the terrain', 'Put a fence over hills in Roblox Studio: every post stands upright on the ground and the rails run from post to post. A free script to paste, explained.', 'img/howto-roblox-fence.jpg', '', f'''
<p>Copying a fence piece over a hill leaves gaps under it, or tilts the posts. The way around it: find the ground under every post with a ray, stand the post there upright, then run the rails from post to post. This script does it for you.</p>
<img src="img/howto-roblox-fence.jpg" width="1200" height="675" alt="A wooden fence running over two green hills in Roblox Studio, with two red marker parts along the line">
<h2>Use the script</h2>
<ol>
<li>Place a part where the fence starts, one at every corner, and one where it ends. They are only markers, like the red ones in the picture. Their height above or below the ground does not matter much: the ray starts 200 studs above them.</li>
<li>Select the markers in the order the fence should run: click the first, then hold Ctrl and click the others.</li>
{RUN}
<li>Delete the markers.</li>
</ol>
{script('fence')}
<h2>Change the look</h2>
<ul>
<li><b>EVERY</b> is the biggest distance between two posts. The real distance is a little smaller, so that every stretch between two markers divides evenly.</li>
<li><b>HEIGHT</b> is the height above the ground. Each post also goes 1 stud into the ground, so no gap shows on steep slopes.</li>
<li><b>0.3, 0.6, 0.9</b> are the heights of the three rails. Take one out for a two-rail fence.</li>
<li><b>COLOR</b> and <b>MATERIAL</b> are at the top. <code>Enum.Material.Metal</code> with a dark grey makes an iron fence.</li>
</ul>
<h2>How it works</h2>
<p><code>workspace:Raycast</code> shoots straight down and gives back the point where it hits the ground. The post is turned only around the vertical axis, towards the next marker: that is what keeps it upright on a slope. A rail is one part, as long as the distance between two points, and <code>CFrame.lookAt</code> turns it from one to the other.</p>
<h2>If it goes wrong</h2>
<ul>
<li><b>The fence stands on a roof or in a tree:</b> the ray takes the first thing it meets. Add those models to the list: <code>params.FilterDescendantsInstances = {{ marks[1], marks[2], workspace.Trees }}</code>. All your markers must stay in it.</li>
<li><b>The fence zigzags:</b> the markers were selected in another order. Undo or delete the fence, and select them one by one again. A box selection does not keep your order.</li>
<li><b>The rails cut through a hilltop:</b> the posts are too far apart. Make EVERY smaller.</li>
<li><b>"Select two or more marker parts":</b> the selection was lost before the script ran.</li>
</ul>
''' + (f'''<div class="box"><h2>Without the script</h2>
<p><a href="{FENCE_PLUGIN}">Railing and Fence Generator</a> is our free Studio plugin. Click from corner to corner and the fence is there, in six styles, on floors, stairs and hills. Click a section to open a gate, and change the height or the posts later.</p></div>''' if FENCE_PLUGIN else ''), '2026-12-27')

page('roblox-triangle-roof.html', 'How to make a triangle roof in Roblox Studio', 'A gable roof in Roblox Studio with an exact fit: the sizes and angles for two slabs and the wedges under them, and a free script that builds it on your house.', 'img/howto-roblox-roof.jpg', '', f'''
<p>A triangle roof, also called a gable roof, is two flat slabs that lean on each other, with a triangle of wall under each end. Turning the slabs by eye leaves gaps at the top. With three small sums it fits the first time, or let the script below do them.</p>
<img src="img/howto-roblox-roof.jpg" width="1200" height="675" alt="Two houses in Roblox Studio with red triangle roofs, one with plaster walls and one with white planks">
<h2>Build it by hand</h2>
<p>Example: a house 18 studs wide, a roof angle of 35 degrees, slabs 0.6 thick that stick out 1.5 studs past the wall. Half the width is 9.</p>
<ol>
<li><b>How high is the roof?</b> Half width x tan(angle) = 9 x 0.700 = <b>6.3</b> studs above the walls.</li>
<li><b>The triangles.</b> A triangle is two wedges, back to back. Insert a Wedge, size <b>1 x 6.3 x 9</b>: wall thickness, roof height, half width. Put it on top of the end wall with the high side in the middle, copy it, and turn the copy by 180 degrees. Do the same at the other end.</li>
<li><b>How long is a slab?</b> (Half width + how far it sticks out) / cos(angle) = 10.5 / 0.819 = 12.8. Add thickness x tan(angle) = 0.4, so that the two slabs meet at the top without a gap: <b>13.2</b>.</li>
<li><b>The slabs.</b> A part of <b>13.2 x 0.6 x the length of the house + 3</b>. Turn it by 35 degrees and lay it on the wedges. Copy it, and turn the copy by 180 degrees around the vertical axis for the other side.</li>
</ol>
<h2>Or use the script</h2>
<p>It works on a house made of one block, turned any way. The ridge runs along the longer side, and the triangles take the colour and material of the house.</p>
<ol>
<li>Select the block.</li>
{RUN}
</ol>
{script('roof')}
<p>If your house is made of four separate walls, put a temporary block over them, as wide and long as the house and with its top level with the walls. Run the script on it, then delete the block.</p>
<h2>Which angle?</h2>
<ul>
<li><b>15 to 25 degrees</b> looks modern or southern.</li>
<li><b>30 to 45 degrees</b> is the ordinary house.</li>
<li><b>Above 45 degrees</b> the end of one slab would show through the other with this script, so it is made for 45 at most.</li>
</ul>
<h2>If it goes wrong</h2>
<ul>
<li><b>Flickering at the walls:</b> the triangle and the wall overlap. The wedge has to stand on the wall, not inside it.</li>
<li><b>The slab moves when you turn it:</b> it turns around its middle. Turn it first and move it after.</li>
<li><b>Snapping makes it jump:</b> set the move snap to a small number such as 0.1, or type the values into the Properties window.</li>
</ul>
''' + (f'''<div class="box"><h2>L-shaped house?</h2>
<p>There the slabs have to be cut where the two roofs meet. <a href="{ROOF_PLUGIN}">Roof Generator</a> is our free Studio plugin for that. Select the walls, press one button, and an L, T or U shaped house gets its roof, gable or hip.</p></div>''' if ROOF_PLUGIN else ''), '2026-12-27')
