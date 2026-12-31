"""Actor authoring/reopen verification only. No renderer, no episode poses, no role swap or set import."""
from pathlib import Path
import bpy as b, ast, sys, runpy, hashlib,json, numpy as np
ROOT=Path.cwd(); output=ROOT/'Family-Redhead-Actor-Only.blend'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def h(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def fingerprint(r):
 f={}
 for o in [r,*r.children_recursive]:
  row=dict(parent=o.parent.name if o.parent else None,type=o.type,mode=o.rotation_mode,rest=[list(v) for v in o.matrix_basis])
  if o.type=='MESH':
   row['geometry']=h([[list(v.co) for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons]])
  f[o.name]=row
 return f
def actor():return next(o for o in b.context.scene.objects if o.get('cast_id')=='TCH-REDHEAD')
def headtex():
 m=b.data.objects['Redhead | Head'].active_material
 return next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and 'Misc' in n.image.name)
S=b.context.scene
r=actor()
if '--verify' in sys.argv:
 proof=json.loads((ROOT/'proof/actor-created.json').read_text())
 assert fingerprint(r)==proof['rig_geometry'], 'actor hierarchy/mode/transform/topology drift'
 assert len(S.objects)==15 and S.camera is None, 'unexpected set/actor in actor-only file'
 matchecks=[]
 for o in [r,*r.children_recursive]:
  if o.type=='MESH':
   for sl in o.material_slots:
    m=sl.material
    for n in (m.node_tree.nodes if m and m.use_nodes else []):
     if n.type=='TEX_IMAGE' and n.image:
      assert n.image.packed_file and n.image.size[0]>0, n.image.name
      matchecks.append([o.name,n.image.name])
 face=headtex()
 start=face.image.name
 states=proof['face_states']
 for s in states:
  im=b.data.images[s['name']]; assert im.packed_file and im.size[0]>0
  face.image=im; assert face.image==im
 face.image=b.data.images[start]
 outfit={n.image.name for o in [b.data.objects['Redhead | '+x] for x in ('Torso','Left Arm','Right Arm','Left Leg','Right Leg')] for sl in o.material_slots for n in sl.material.node_tree.nodes if n.type=='TEX_IMAGE' and n.image}
 assert set(proof['wardrobe_files'])<=outfit, 'missing patterned outfit'
 results=dict(status='actual clean reopen verified; NOT rendered or visually approved',file_bytes=output.stat().st_size,sha256=sha(output),rig_geometry_hash=h(proof['rig_geometry']),clean_objects=len(S.objects),actual_active_face=start,restored_face=start,checked_switched_faces=[s['id'] for s in states],material_bindings=matchecks,wardrobe=proof['wardrobe_files'],renderer_called=False,workflow_dispatched=False)
 (ROOT/'proof/actor-clean-reopen.json').write_text(json.dumps(results,indent=2));assert results['rig_geometry_hash']=='c8b27a1e0fff8d1f73601c81eaa155b797e46d8a42d16fc3b758280ec2454c78', 'rig fingerprint drift';print('verified actor anatomy/wardrobe/face states');sys.exit()
basefp=fingerprint(r); keep=set([r,*r.children_recursive])
head_src=headtex().image
matte=list(head_src['base_matte_rgb']); w,hh=head_src.size[:];orig_face=int(head_src['authorized_misc_id']); color=head_src.colorspace_settings.name
srcs=ROOT/'donor/Misc'
permit={int(i['authorized_misc_id']):i['authorized_source_sha256'] for i in b.data.images if i.get('face_slots_need_relink')}
for o in list(b.data.objects):
 if o not in keep:b.data.objects.remove(o,do_unlink=True)
b.data.orphans_purge(do_recursive=True)
assert len(S.objects)==15
runpy.run_path(str(ROOT/'sources/relink_project_misc.py'))['restore'](srcs)
assert headtex().image.name=='Redhead Misc 18'
all_faces=[dict(id=orig_face,name=headtex().image.name,canonical_src_sha256=permit[orig_face])]
for mid,expected in sorted(permit.items()):
 if mid==orig_face:continue
 raw=srcs/f'texture.{mid:04d}.png';assert sha(raw)==expected
 src=b.data.images.load(str(raw),check_existing=False);src.scale(w,hh)
 rgba=np.empty(w*hh*4,np.float32);src.pixels.foreach_get(rgba);b.data.images.remove(src)
 pixels=rgba.reshape((-1,4));a=pixels[:,3:4].copy();pixels[:,:3]=pixels[:,:3]*a+np.asarray(matte,dtype=np.float32)*(1-a);pixels[:,3]=1
 name=f'Redhead Misc {mid}'; im=b.data.images.new(name,w,hh,float_buffer=True,alpha=True);im.colorspace_settings.name=color;im.pixels.foreach_set(pixels.ravel());im.update();im.pack();im.use_fake_user=True;all_faces.append(dict(id=mid,name=name,canonical_src_sha256=expected))
# Use only named appearance functions. Exclude historical recast(), books(), stage_key(), runner side-effects and render.
stage=(ROOT/'sources/stage.py').read_text();tree=ast.parse(stage)
ns=dict(b=b,S=S,work=ROOT/'donor/fabric',order='Lead Orange Brunette LeftStudent Sport BlondDark BlondWhite Nerd CatBlack AuburnPlaid SkyBlue Redhead Davis Principal'.split())
keep_fn={'hide_group','dress','interior'}
exec(compile(ast.Module([n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in keep_fn],[]),'pinned-actor-functions','exec'),ns)
ns['dress']();ns['interior']()
# Canonical C6 source look metadata retained; extension identifies separate Family recipe.
r['family_wardrobe']='astra/pa10/fabric.py index 11 and stage.py dress/interior @ b4cb036';r['family_role']='older brother; no recast';r['family_face_states']=json.dumps(all_faces)
for im in b.data.images:
 if im.source=='FILE' and not im.packed_file:im.pack()
b.data.orphans_purge(do_recursive=True)
assert fingerprint(r)==basefp
S.name='Family Redhead - private actor only';S.camera=None
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
proof=dict(actor='Redhead',cast_id=r['cast_id'],technical_provenance=r['base_donor_sha256'],historical_immutable_base=r['immutable_look_sha256'],original_cast_sha256=sha(ROOT/'donor/Teacher_C6_EDITABLE.blend'),family_reference=sha(ROOT/'sources/approved-reference.jpg'),face_states=all_faces,wardrobe_files={p.name:sha(p) for p in (ROOT/'donor/fabric').glob('11-*.png')},stage_sha=sha(ROOT/'sources/stage.py'),fabric_sha=sha(ROOT/'sources/fabric.py'),rig_geometry=basefp,actor_output_sha256=sha(output),not_a_visual_pass=True)
(ROOT/'proof/actor-created.json').write_text(json.dumps(proof,indent=2))
