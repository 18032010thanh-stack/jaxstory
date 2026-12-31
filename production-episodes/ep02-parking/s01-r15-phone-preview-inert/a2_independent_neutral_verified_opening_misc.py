'''Set authorized neutral *before posing* to pinned source-intent Redhead Misc1. Never read posed target or digest.'''
from pathlib import Path
import hashlib,os,bpy as b
s=b.context.scene;p=Path(b.data.filepath)
assert p.name=='Authorized_Cast_Only.blend' and s.camera.name=='DONOR neutral collection camera'
if os.environ.get('GITHUB_ACTIONS')=='true':assert p.is_relative_to(Path(os.environ['RUNNER_TEMP']).resolve())
R=s.objects['Redhead'];assert R['canonical_actor_id']=='Redhead' and 'S01 physical small driver steering control' not in s.objects
N=s.objects['Redhead | Head'].material_slots[0].material.node_tree
nodes=[x for x in N.nodes if x.name.startswith('Misc ID ')and x.name.endswith(' selector')]
assert any(x.name.startswith('Misc ID 0001 ')for x in nodes) and any(x.name.startswith('Misc ID 0130 ')for x in nodes)
a='6da0747aacb433124e0efa680989f073ec288b865d944051059ca4f50e2368e0'
images=[x.image for x in N.nodes if getattr(x,'image',None) and x.image.packed_file and hashlib.sha256(bytes(x.image.packed_file.data)).hexdigest()==a]
assert images, 'Canonical Misc1 exact packed source bytes absent in separate authorized unposed caster'
for n in nodes:
 y=n.inputs[0];v=float(n.name.startswith('Misc ID 0001 '));y.default_value=v;y.keyframe_insert('default_value',frame=1)
ss=[x for x in N.nodes if x.type=='OUTPUT_MATERIAL' and x.is_active_output];assert len(ss)==1 and ss[0].inputs['Surface'].links[0].from_node.type=='EMISSION'
s.frame_set(1);b.context.view_layer.update();assert sum(n.inputs[0].default_value>.5 for n in nodes)==1
b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(p),compress=True,relative_remap=False)
print('Separate original neutral, authentic authorized active opening Misc1, unchanged pose and asset registry; no render.')
