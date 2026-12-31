"""Extract verified canonical roles after authorization: no furniture or prior scene carried over."""
import bpy as b,hashlib,json,sys
from pathlib import Path
import numpy as np
assert hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest()=='a504aaaf6cab73ec20d24e2098957a73d7c6530f6267594f62f31a4a08f3b666'
d,out=map(Path,sys.argv[sys.argv.index('--')+1:])
S=b.context.scene
roots=[b.data.objects['Mom'],b.data.objects['Brother']]
assert [o['SL_actor_id'] for o in roots]==['SL.CH.MOM_REAL','SL.CH.BROTHER']
keep={a for o in roots for a in [o,*o.children_recursive]}
for o in list(b.data.objects):
 if o not in keep:b.data.objects.remove(o,do_unlink=True)
b.data.orphans_purge(do_recursive=True)
for old in list(b.data.images):
 k=old.get('canonical_texture_key','')
 if not k:continue
 assert k.startswith('misc:'),(old.name,k)
 groups=[m for m in b.data.materials if m.node_tree and any(getattr(n,'image',None)==old for n in m.node_tree.nodes)]
 skin,={tuple(m.diffuse_color[:3]) for m in groups}
 p=d/f'texture.{int(k.split(":")[1]):04d}.png'
 im=b.data.images.load(str(p),check_existing=False);im.scale(384,384)
 rgba=np.empty(384*384*4,np.float32);im.pixels.foreach_get(rgba);b.data.images.remove(im)
 pa=rgba.reshape((-1,4));pa[:,:3]=pa[:,:3]*pa[:,3:4]+np.asarray(skin)*(1-pa[:,3:4]);pa[:,3]=1
 im=b.data.images.new(old.name+'_authorized',384,384,float_buffer=True,alpha=True);im.pixels.foreach_set(rgba);im.update();im.pack()
 old.user_remap(im);b.data.images.remove(old)
for o in keep:
 if o.animation_data:o.animation_data_clear()
 if o.type=='MESH':assert len(o.data.vertices)>0
for root in roots:
 assert len(root.children_recursive) in {24,39}
 root['ep03_verified_private_identity']=root['immutable_rig_mesh_signature']
b.ops.file.pack_all()
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print('Restored exact source roles',[(o.name,o['SL_actor_id'],o['immutable_rig_mesh_signature']) for o in roots],len(keep))
