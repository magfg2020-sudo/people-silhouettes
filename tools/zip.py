"""Packs all SVG files. python tools/zip.py (needs node)"""
import subprocess, json, zipfile, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
js = "import {SHAPES} from './shapes.js';import {toSvg} from './svg.js';console.log(JSON.stringify(SHAPES.map(s=>[s.id,toSvg(s,'#000000')])))"
data = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', js], cwd=root))
with zipfile.ZipFile(root / 'people-silhouettes-svg.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for n, s in data: z.writestr(n + '.svg', s)
    z.writestr('LICENCE.txt', 'CC0 1.0. Use these silhouettes for anything, also commercially. No credit needed.\nhttps://creativecommons.org/publicdomain/zero/1.0/\n')
