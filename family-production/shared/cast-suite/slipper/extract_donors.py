from pathlib import Path
import bpy as b,json,hashlib,sys
args=sys.argv[sys.argv.index('--')+1:];repo,P=map(Path,args[:2]);who,mode=args[2:];src=P/'slipper-hydrated.blend';sl=repo/'production-assets/source/slipper'
def fileh(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def hs(obj):return hashlib.sha256(json.dumps(obj,separators=(',',':')).encode()).hexdigest()
def geom(o):return hs([o.name,o.parent.name if o.parent else '',o.parent_bone,[list(v.co) for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons],list(o.location),list(o.scale)])
assert fileh(P/'slipper-portable.blend')=='a504aaaf6cab73ec20d24e2098957a73d7c6530f6267594f62f31a4a08f3b666'
nam,sig=json.loads((sl/'audit/approved_all_role_names.json').read_text()),json.loads((sl/'render/cast-pack-E/cast_signature.json').read_text())['verified_models']
C=sig[who];R=nam[C['actor_id']];out=P/f'Family-{who}-Actor-Only.blend';expected=set(R['all_objects'])
if mode=='make':
 b.ops.wm.read_factory_settings(use_empty=True)
 with b.data.libraries.load(str(src),link=False) as (a,d):d.objects=R['all_objects']
 for o in d.objects:b.context.scene.collection.objects.link(o)
else:
 assert Path(b.data.filepath).name==out.name
root=b.data.objects[who];assert set(o.name for o in b.context.scene.objects)==expected
assert root.get('SL_actor_id')==C['actor_id'] and root.get('immutable_rig_mesh_signature')==C['signature']
assert list(root.scale)==C['scale']
for part,h in C['body_objects'].items():assert geom(b.data.objects[who+' | '+part])==h,(who,part)
hidden=set()
if who=='Mom':
 handle=b.data.objects['Mom | blue sunglasses plot variation'];hidden=set([handle,*handle.children_recursive])
 # matches actual opening_retake_r.py role-specific visibility rule, plus explicit exclusion of any visual descendent rather than generic unhide
 assert len(hidden)==8,len(hidden)
for o in [root,*root.children_recursive]:
 if mode=='make':
  assert not o.animation_data or not o.animation_data.action,'unexpected source action on '+o.name
  vis=o not in hidden;o.hide_render=not vis;o.hide_viewport=not vis;o.hide_set(not vis)
 expect=o not in hidden;assert (not o.hide_render)==expect
b.context.view_layer.update()
materials={}
for o in b.context.scene.objects:
 if o.type!='MESH':continue
 binds=[]
 for slot in o.material_slots:
  m=slot.material
  if m and m.use_nodes:
   for n in m.node_tree.nodes:
    if n.type=='TEX_IMAGE':
     im=n.image; assert im and im.packed_file and min(im.size)>0,(who,o.name,n.name,im and im.name)
     binds.append([im.name,list(im.size),hashlib.sha256(im.packed_file.data).hexdigest()])
 materials[o.name]=binds
head=b.data.objects[who+' | Head'];face=[m[0] for m in materials[head.name]];assert C['face_asset'] in face,(C['face_asset'],face)
if mode=='make':
 for im in b.data.images:
  if im.packed_file:im.use_fake_user=True
 b.context.scene.name='Family '+who+' isolated donor; native provenance, not episode approval';b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
else:
 assert b.context.scene.camera is None
 receipt={'actor':C['actor_id'],'root':who,'source_hydrated':fileh(src),'approved_cast_source_sha256':'a504aaaf6cab73ec20d24e2098957a73d7c6530f6267594f62f31a4a08f3b666','verified_rig_sha256':C['signature'],'verified_exact_six_body_geometry_signatures':C['body_objects'],'actor_output_sha256':fileh(out),'object_count':len(expected),'visible_meshes':sorted(o.name for o in b.context.scene.objects if o.type=='MESH' and not o.hide_render and o.visible_get()),'hidden':sorted(q.name for q in hidden),'face':face,'actual_packed_materials':materials,'current_role':'Source-specific casting/wardrobe still to be compared with the supplied movie: a verified native candidate, not a universal visual PASS.','no_render':True}
 (P/f'{who}-clean-reopen.json').write_text(json.dumps(receipt,indent=2));print('REOPENED',who,receipt['actor_output_sha256'],len(expected),len(receipt['visible_meshes']),len(hidden),face)
