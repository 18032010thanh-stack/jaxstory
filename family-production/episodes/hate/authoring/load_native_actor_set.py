from pathlib import Path
import bpy as b, json, hashlib, math
from mathutils import Vector as V,Matrix, Quaternion as Q
import os
P=Path(os.environ['FAMILY_EPISODE_WORK']).resolve(); R=Path(os.environ['FAMILY_JAX_REPOSITORY']).resolve(); b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
def append(path,names=None):
 with b.data.libraries.load(str(path),link=False) as (a,d):d.objects=names if names else list(a.objects)
 for o in d.objects:
  if o is not None and o.name not in S.collection.objects:S.collection.objects.link(o)
 return [o for o in d.objects if o is not None]
RNAME=R/'production-assets/source/slipper/audit/approved_all_role_names.json'
nms=json.loads(RNAME.read_text())['SL.CH.DAD_TANK']['all_objects']; dob=append(P/'S01/deps/Family-Dad-Actor-Only.blend',nms)
fh=P/'S01/deps/Family-Redhead-Actor-Only.blend'; job=append(fh)
assert len(job)==15 and b.data.objects['Redhead | Head'].active_material.node_tree.nodes.active.image.name=='Redhead Misc 18'
required={'11-body.png':'a31b0275f370f6fed4d1c365809fc992a3dfe66636d890c7e99133f93be5ba6a','11-R.png':'e1e57ee37d80cea6419d193c8c0fe8be0166841f43aaf851d63f5ee00a05d2dd','11-arm.png':'80f6b47fccf733e19939b10628f3e41ed70bcf53b8f447c5be9828e4484c8625','11-L.png':'e79d508720398fc2cc337103f2d60f28b98f1f9f85d0f3d0e248ea5e86f7fafb'}
for n,h in required.items():
 im=b.data.images[n];assert im.packed_file and hashlib.sha256(bytes(im.packed_file.data)).hexdigest()==h,n
dad=b.data.objects['DAD | R6']; child=b.data.objects['Redhead']; assert dad['immutable_rig_mesh_signature']=='5b1f2055bacfd8128b725e858363a4efaaf0c89bb7032d226ee884ce73771a4a'
for o in dob:
 if o.animation_data:o.animation_data_clear()
 vis=(o==dad or o.name.endswith('| sculpt') or o.name in ('Pal Hair | 63690008','R6 | Head'))
 o.hide_render=not vis;o.hide_viewport=not vis;o.hide_set(not vis)
for o in job:
 if o.animation_data:o.animation_data_clear()
for z in dad.pose.bones:
 z.matrix_basis=Matrix.Identity(4);z.rotation_mode='QUATERNION'
dad.rotation_mode='XYZ';dad.rotation_euler=(0,0,0);dad.location=(.7,1.6,.7228)
child.location=(-3.8,.65,2.61);child.rotation_euler.z=math.radians(15)
b.context.view_layer.update()
def bbox(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get());v=[e.matrix_world@V(i) for i in e.bound_box];return [[round(fn(p[i] for p in v),5) for i in range(3)] for fn in [min,max]]
def stat():
 return {o.name:{'draw':not o.hide_render and o.visible_get(),'box':bbox(o),'images':[[n.image.name if n.image else None, list(n.image.size) if n.image else [], bool(n.image.packed_file) if n.image else False] for m in o.material_slots if m.material and m.material.use_nodes for n in m.material.node_tree.nodes if n.type=='TEX_IMAGE']} for o in dob+job if o.type=='MESH'}
j=stat();print('actor stats:',[(k,i['box']) for k,i in j.items() if i['draw'] and ('Head' in k or 'Leg |' in k or 'Hand |' in k)])
rootZ=min(r['box'][0][2] for k,r in j.items() if r['draw'] and 'Leg | sculpt' in k);dad.location.z-=rootZ;b.context.view_layer.update()
def top_hash(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
S.render.fps=30;S.render.fps_base=1;S.render.resolution_percentage=100;S.render.resolution_x=1080;S.render.resolution_y=1920;S.frame_start=1;S.frame_end=191
(P/'S01/actors-before-dressing.json').write_text(json.dumps(dict(active=stat(),signatures={'actor-file-redhead':top_hash(fh),'hydrated-donor':top_hash(P/'S01/deps/Family-Dad-Actor-Only.blend')},no_render=True),indent=1));b.context.preferences.filepaths.save_version=0
# Retain active and inactive native images; never publish.
for i in b.data.images:
 if i.packed_file:i.use_fake_user=True
# Actorbank is intentionally pre-staging and contains no scenery.
b.ops.wm.save_as_mainfile(filepath=str(P/'S01/actorbank.blend'),compress=True)
