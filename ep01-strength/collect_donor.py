"""Prepare an actual neutral-cast evidence input for the same pinned v1 style collector."""
import hashlib,json,os,sys
from pathlib import Path
import bpy as b
argv=sys.argv[sys.argv.index('--')+1:]
e=Path(argv[0]).resolve()
ep=Path(b.data.filepath).resolve()
assert e==ep.parent and ep.name=='cast-neutral.blend'
template=json.loads((e/'inventory.json').read_text())
doc={'schema':1,'actors':template['actors'],'art':{},'prop_anchors':{},'cameras':[o.name for o in b.context.scene.objects if o.type=='CAMERA']}
names={a['object'] for x in doc['actors'].values() for a in x['parts']}|set(doc['cameras'])
assert names==set(b.context.scene.objects.keys()), 'neutral cast differs structurally from episode roles'
d=e/'neutral-spec'
d.mkdir()
# Stage exact separate neutral witness input work root reachable via protected same runner.
# Externally referenced authorized assets remain inside the private parent stage directory.
spec=json.loads((e/'spec.json').read_text())
spec.update(scene='neutral-cast-authoring',output_ordinals=[0,0],blender_first_frame=1,native_blend=ep.name,inventory='neutral-inventory.json')
for n,q in [('neutral-inventory.json',doc),('neutral-collection-spec.json',spec)]:
    (e/n).write_text(json.dumps(q,indent=2)+'\n')
(d/'README').write_text('For existing style-collect evidence only. Never render this file as an episode. Temporarily select neutral-collection-spec.json as spec.json in current exact locked private job *before init*, and restore original strictly; do not change a live initialized or working job.\n')
print('Protected neutral-cast specimen inventory prepared, source authoring not render')
