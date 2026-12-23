"""Writes the how-to pages. python tools/pages.py"""
import json, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B = 'https://magfg2020-sudo.github.io/people-silhouettes/'
CSS = '''body{margin:0;background:#f3f4f7;color:#14181f;font:1rem/1.6 system-ui,"Segoe UI",sans-serif}
main{max-width:44rem;margin:0 auto;padding:0 1.25rem 4rem}
h1{font-size:clamp(1.8rem,5vw,2.6rem);line-height:1.12;letter-spacing:-.03em;margin:2.4rem 0 .6rem}
h2{font-size:1.35rem;margin:2.2rem 0 .5rem}
img{width:100%;height:auto;border-radius:6px;margin:1rem 0}
li{margin:.4rem 0}a{color:#a92817}.box{background:#fff;border-radius:8px;padding:.2rem 1.2rem .6rem;margin:2rem 0}
:focus-visible{outline:3px solid #c8321f;outline-offset:2px}'''
def page(file, title, desc, img, alt, body):
    ld = json.dumps({"@context": "https://schema.org", "@type": "TechArticle", "headline": title, "description": desc, "image": B + img, "datePublished": "2026-12-23"})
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
''')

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
''')
