"""Neutral evidence scene rebuilt from authorized donors and same authentic Misc adapter,
not from a target episode output. Executes no timeline posing, prop or render code.
"""
import ast,bpy as b,sys,json
from pathlib import Path
from mathutils import Vector
script=Path(__file__).resolve().parent.parent/'stage_native.py';s=script.read_text()
tree=ast.parse(s)
prefix=s.split('def scene_pos(a,coords):',1)[0]  # Approved append + unchanged cast hierarchy; no production pose/motion.
subset=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id in ('A','track','imgcache') for x in n.targets)]
assert len(subset)==3
for n in tree.body:
 if isinstance(n,ast.For) and 'Authorized Misc source' in (ast.get_source_segment(s,n) or ''):
  subset.append(n);break
assert len(subset)==4
# same source-pinned cast bind and authentic facial switch graph; only neutral f0 is captured.
exec(compile(prefix,str(script),'exec'))
exec(compile(ast.Module(body=subset,type_ignores=[]),str(script),'exec'))
keep={O for x in A.values() for O in (x,*x.children_recursive)}
keep.add(world_dad)
c=S.camera;keep.add(c)
for o in list(S.objects):
 if o not in keep:b.data.objects.remove(o,do_unlink=True)
for m in list(S.timeline_markers):
 if m.camera!=c:S.timeline_markers.remove(m)
S.frame_end=0;S.frame_start=0
S.frame_set(0)
# World positions are neutral layout only; canonical rest bones, hair, skin and all vertex/UV maps are untouched.
for j,(n,a) in enumerate(A.items()):
 if a is D:world_dad.location=(j*6.9,0,0)
 else:a.location=(j*6.9,0,3*a.scale.z+.016);a.rotation_euler=(0,0,0)
 # Revive canonical body/hair from archived pose visibility; omit irrelevant old optional Mom sunglasses.
 for o in (a,*a.children_recursive):
  if o==b.data.objects.get('Mom | blue sunglasses plot variation') or (o.parent and o.parent.name=='Mom | blue sunglasses plot variation'):
   continue
  o.hide_viewport=False
  if o.name in b.context.view_layer.objects:o.hide_set(False)
  o.hide_render=False
b.context.view_layer.update()
S['ep03_native_scope']='Neutral identity donor evidence rebuilt from the pinned original cast files; not from any target native scene or render.'
b.context.preferences.filepaths.save_version=0
b.ops.file.pack_all();b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
