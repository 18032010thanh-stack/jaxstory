"""Build an offline, searchable pose reader using only the supplied samples."""
import base64
import json
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parent
rows = json.loads((here/'ACTION_INDEX.json').read_text())
# The action index also contains original JAX rehearsals without source frames.
rows = [row for row in rows if row['source'] == 'Hv-AtzyrkmQ']
images = {}
for r in rows:
    if r.get('sample_fps') == 12:
        start,end = r['time']
        ids = [f for f in range(93) if start <= round(10+f/12,3) < end]
        r['poses'] = [f'handoff/source/dinner/{i:03}.png' for i in ids]
        r['pose'] = r['action']
        r['timing'] = r['cue']
        r['uncertain'] = r['status'] != 'reviewed'
    for f in r['poses']:
        if f not in images:
            images[f] = base64.b64encode((root/f).read_bytes()).decode()
template = (here/'study.html').read_text()
inline = json.dumps([rows,images],ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
Path(sys.argv[1]).write_text(template.replace('/*DATA*/null',inline))
