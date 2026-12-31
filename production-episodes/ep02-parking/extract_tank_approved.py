"""Extract exact owner-approved Slipper-E auburn Dad model; no render.
blender -b --python-exit-code 1 --python extract_tank_approved.py -- APPROVED.blend MISC_DIR ASSET_REPO APPROVED_RELINK.py OUTPUT.blend
"""
import bpy as b, sys, hashlib, json, importlib.util, tempfile, shutil
import numpy as np
from pathlib import Path
from mathutils import Quaternion, Vector
src,misc,repository,relink,out=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(src)=='a504aaaf6cab73ec20d24e2098957a73d7c6530f6267594f62f31a4a08f3b666'
b.ops.wm.open_mainfile(filepath=str(src),use_scripts=False)
dad=b.data.objects['DAD | R6'];assert dad['SL_actor_id']=='SL.CH.DAD_TANK'
keep={dad,*[o for o in dad.children_recursive if o.name.endswith('| sculpt') or o.name in {'Pal Hair | 63690008','R6 | Head'}]}
keep_image={'Pal Hair authorized 63690008, copper color trim','Dad Misc 5'}
def rest():return [[x.name,x.parent and x.parent.name,[list(q) for q in x.matrix_local]] for x in dad.data.bones]
before=rest()
def geom(o):return hashlib.sha256(repr(([(v.index,tuple(v.co)) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],[[tuple(x.uv) for x in u.data] for u in o.data.uv_layers])).encode()).hexdigest()
meshes={o.name:geom(o) for o in keep if o.type=='MESH'}
protected={}
for o in keep:
 if o.type!='MESH':continue
 protected[o.name]=[[x.name,list(x.diffuse_color)] for x in o.data.materials]
for o in tuple(b.data.objects):
 if o not in keep:b.data.objects.remove(o,do_unlink=True)
for i in tuple(b.data.images):
 if i.name not in keep_image and 'canonical_texture_key' in i:
  b.data.images.remove(i,do_unlink=True)
for id in tuple(b.data.images)+tuple(b.data.materials)+tuple(b.data.meshes):
 if id.use_fake_user and id.users<=1:id.use_fake_user=False
b.data.orphans_purge(do_recursive=True)
for o in keep:
 o.animation_data_clear();o.hide_render=False;o.hide_viewport=False;o.hide_set(False)
 for collection in list(o.users_collection):
  if collection!=b.context.scene.collection:collection.objects.unlink(o)
 if o.name not in b.context.scene.collection.objects:b.context.scene.collection.objects.link(o)
for pb in dad.pose.bones:
 pb.rotation_mode='QUATERNION';pb.rotation_quaternion=Quaternion();pb.location=(0,0,0);pb.scale=(1,1,1)
dad.rotation_mode='XYZ';dad.rotation_euler=(0,0,0);dad.location=(0,0,0)
spec=importlib.util.spec_from_file_location('approved_project_texture_restore',relink)
restore=importlib.util.module_from_spec(spec);spec.loader.exec_module(restore)
with tempfile.TemporaryDirectory(prefix='exact-misc-baseline-') as t:
 sub=Path(t)/'RbxRig'/'RbxRig'/'textures'/'Misc';sub.mkdir(parents=True)
 shutil.copyfile(misc/'texture.0005.png',sub/'texture.0005.png')
 done=restore.hydrate(repository,Path(t))
assert set(done)==keep_image,done
hair=b.data.images['Pal Hair authorized 63690008, copper color trim'];assert hair.packed_file
def pixels(im):
 ar=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(ar);return hashlib.sha256(ar.tobytes()).hexdigest()
hair_sha=pixels(hair)
# Existing original face slot is restored byte-proven by the approved script above.
# Add other permitted authentic states as private reusable data only; do not change prior outfit or hair.
neutral=b.data.images['Dad Misc 5']; head=b.data.objects['R6 | Head']
ma=head.data.materials[0];node=next(n for n in ma.node_tree.nodes if getattr(n,'image',None) and n.image==neutral)
node.name='Canonical Dad Misc';ma.node_tree.nodes.active=node
bs=next(n for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
skin=tuple(bs.inputs['Base Color'].default_value[:3])
for num in (5,18,24,31,32,102,135):
 if num==5: continue
 p=misc/('texture.%04d.png'%num);assert p.is_file(),p
 srcim=b.data.images.load(str(p),check_existing=False);srcim.scale(384,384)
 arr=np.empty(384*384*4,dtype=np.float32);srcim.pixels.foreach_get(arr)
 pix=arr.reshape(-1,4);alpha=pix[:,3:4].copy();pix[:,:3]=pix[:,:3]*alpha+np.array(skin,dtype='f')*(1-alpha);pix[:,3]=1
 im=b.data.images.new(f'Dad Authentic Misc {num}',384,384,float_buffer=True);im.pixels.foreach_set(pix.ravel());im.update();im.pack();im['authorized_misc_id']=num;im.use_fake_user=True
 b.data.images.remove(srcim)
assert before==rest()
assert meshes=={o.name:geom(o) for o in keep if o.type=='MESH'}
assert protected=={o.name:[[x.name,list(x.diffuse_color)] for x in o.data.materials] for o in keep if o.type=='MESH'}
assert hair_sha==pixels(hair)
b.context.view_layer.update();ev=b.context.evaluated_depsgraph_get()
minz=min((o.evaluated_get(ev).matrix_world@Vector(c)).z for o in keep if o.type=='MESH' for c in o.evaluated_get(ev).bound_box)
dad.location.z=-minz
dad['family_actor_id']='DadTank';dad['family_source_sha256']=sha(src);dad['outfit_intent']='preserved owner-approved Slipper-E rust red sculpt garment; authentic wrapped auburn Pal restored from pinned original texture with owner-approved revision code'
b.context.scene.name='Jax Family | Dad Tank exact approved Slipper E: cast only'
b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
d={'canonical_pin':'80a4d152e7f34c38513b5b0d8279552b41dc468f','upstream_approved_sha256':sha(src),'out_sha256':sha(out),'actor':'DadTank','family_role':'muscular_father','source_match':'Original previously owner-approved native Slipper E with restored original auburn Pal texture; preserved rust-red sculpt torso and black legs, no invented geometry/color','sole_floor_adjustment':-minz,'objects':sorted(o.name for o in keep),'rig_rest':before,'mesh_sha256':meshes,'preserved_materials':protected,'hair_pixels_sha256':hair_sha,'misc_ids':[5,18,24,31,32,102,135],'privacy':'Cast only and private; no family scene or pixels rendered.'}
out.with_suffix('.inventory.json').write_text(json.dumps(d,indent=2)+'\n')
print('DAD APPROVED EXACT NATIVE | no render |',d['out_sha256'],hair_sha,flush=True)
