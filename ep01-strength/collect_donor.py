"""Prepare an actual neutral-cast evidence input for the same pinned v1 style collector."""
import hashlib,json,os,sys
from pathlib import Path
import bpy as b
argv=sys.argv[sys.argv.index('--')+1:]
e=Path(argv[0]).resolve()
ep=Path(b.data.filepath).resolve()
assert e==ep.parent and ep.name=='cast-neutral.blend'
source=json.loads((e/'spec.json').read_text())
index=json.loads((e/source['native_blend']).with_suffix('.index.json').read_text())
slots=index['actual_start_misc_selector_by_actor']
present={o['family_actor_id']:o for o in b.context.scene.objects if o.get('family_actor_id')}
assert set(slots)==set(present)
# The pinned system hashes active shader default selector as part of facial
# identity before inspecting motion. Set the neutral cast's SAME authorized
# selector as the act's measured first frame. Do not change mesh, skin, UV,
# image data, material graph/input types, or any actual authored motion.
for name,n in slots.items():
    o=present[name]
    assert isinstance(n,int) and n in o['canonical_misc_states'], (name,n)
    o['canonical_misc']=n
b.context.scene.frame_set(1)
b.context.view_layer.update()
bound=e/'cast-neutral-bound.blend'
assert not bound.exists()
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(bound),copy=True,compress=True)
(e/'neutral-selector-proof.json').write_text(json.dumps({
    'schema':1,'preanimation_base_sha256':hashlib.sha256(ep.read_bytes()).hexdigest(),
    'bound_neutral_sha256':hashlib.sha256(bound.read_bytes()).hexdigest(),
    'specific_act_native_sha256':hashlib.sha256((e/source['native_blend']).read_bytes()).hexdigest(),
    'measured_act_start_misc_ids':slots,'only_alignment':'actual native stage first approved state by actor; skin, hair, face UV geometry and expression library unchanged'
},indent=2)+'\n')
template=json.loads((e/'inventory.json').read_text())
doc={'schema':1,'actors':template['actors'],'art':{},'prop_anchors':{},'cameras':[o.name for o in b.context.scene.objects if o.type=='CAMERA']}
names={a['object'] for x in doc['actors'].values() for a in x['parts']}|set(doc['cameras'])
assert names==set(b.context.scene.objects.keys()), 'neutral cast differs structurally from episode roles'
d=e/'neutral-spec'
d.mkdir()
# Stage exact separate neutral witness input work root reachable via protected same runner.
# Externally referenced authorized assets remain inside the private parent stage directory.
spec=json.loads((e/'spec.json').read_text())
source['dependencies'].extend(['cast-neutral.blend','cast-neutral-bound.blend','neutral-selector-proof.json','neutral-inventory.json'])
(e/'spec.json').write_text(json.dumps(source,indent=2)+'\n')
spec.update(scene='neutral-cast-authoring',output_ordinals=[0,0],blender_first_frame=1,native_blend=bound.name,inventory='neutral-inventory.json')
for n,q in [('neutral-inventory.json',doc),('neutral-collection-spec.json',spec)]:
    (e/n).write_text(json.dumps(q,indent=2)+'\n')
(d/'README').write_text('For existing style-collect evidence only. Never render this file as an episode. Temporarily select neutral-collection-spec.json as spec.json in current exact locked private job *before init*, and restore original strictly; do not change a live initialized or working job.\n')
print('Protected neutral-cast specimen inventory prepared, source authoring not render')
