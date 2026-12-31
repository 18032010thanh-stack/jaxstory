"""Private donor extraction; unchanged canonical Dad-Tank-V2 native rest rig & meshes; no rendering."""
import bpy as b, hashlib, json, sys
from pathlib import Path
from mathutils import Quaternion, Vector
import numpy as np
src,misc,out=map(Path,sys.argv[sys.argv.index('--')+1:])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(src)=='185881115e4cac44fa2794e9909e5bda55c524f5e305a97e29e34d4876a322b4'
b.ops.wm.open_mainfile(filepath=str(src.resolve()),use_scripts=False)
dad=b.data.objects['DAD | R6']
keep={dad,*[o for o in dad.children_recursive if o.name.endswith('| sculpt') or o.name in {'Pal Hair | 63690008','R6 | Head','Dad | charcoal stringer'}]}
rest=[[x.name,x.parent and x.parent.name,[list(q) for q in x.matrix_local]] for x in dad.data.bones]
for o in tuple(b.data.objects):
 if o not in keep:b.data.objects.remove(o,do_unlink=True)
for o in keep:
 o.animation_data_clear();o.hide_render=False;o.hide_viewport=False;o.hide_set(False)
for pb in dad.pose.bones:
 pb.rotation_mode='QUATERNION';pb.rotation_quaternion=Quaternion();pb.location=(0,0,0);pb.scale=(1,1,1)
dad.rotation_mode='XYZ';dad.rotation_euler=(0,0,0);dad.location=(0,0,0)
def amend(o,slot,name,srgb):
 def lin(c):return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
 c=tuple(lin(x) for x in srgb)
 m=o.data.materials[slot].copy();m.name=name;o.data.materials[slot]=m;m.diffuse_color=(*c,1)
 p=m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None
 if p:p.inputs['Base Color'].default_value=(*c,1)
 return m
amend(b.data.objects['Pal Hair | 63690008'],0,'Dad Warm Chestnut Native Pal',(.48,.17,.09))
amend(b.data.objects['Torso | sculpt'],0,'Dad Burgundy Ribbed Tank Sculpt',(.32,.045,.074))
amend(b.data.objects['Dad | charcoal stringer'],0,'Dad Burgundy Knit',(.38,.061,.092))
amend(b.data.objects['Dad | charcoal stringer'],1,'Dad Burgundy Ribbing',(.26,.039,.059))
head=b.data.objects['R6 | Head'];head.data=head.data.copy()
mat=head.data.materials[0].copy();mat.name='Dad Tank Authentic Misc';head.data.materials[0]=mat;mat.use_nodes=True
bs=mat.node_tree.nodes.get('Principled BSDF');skin=tuple(bs.inputs['Base Color'].default_value[:3])
tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.name='Canonical Dad Misc';mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color']);mat.node_tree.nodes.active=tex
for num in (5,18,24,31,32,102,135):
 srcimg=misc/('texture.%04d.png'%num)
 assert srcimg.exists(),srcimg
 im0=b.data.images.load(str(srcimg.resolve()),check_existing=False);im0.scale(384,384)
 arr=np.empty(384*384*4,dtype=np.float32);im0.pixels.foreach_get(arr)
 pix=arr.reshape(-1,4);alpha=pix[:,3:4].copy();pix[:,:3]=pix[:,:3]*alpha+np.array(skin,dtype='f')*(1-alpha);pix[:,3]=1
 im=b.data.images.new(f'Dad Authentic Misc {num}',384,384,float_buffer=True);im.pixels.foreach_set(pix.ravel());im.update();im.pack();im['authorized_misc_id']=num;im.use_fake_user=True;b.data.images.remove(im0)
tex.image=b.data.images['Dad Authentic Misc 18']
b.context.view_layer.update()
ev=b.context.evaluated_depsgraph_get()
minz=min((o.evaluated_get(ev).matrix_world@Vector(c)).z for o in keep if o.type=='MESH' for c in o.evaluated_get(ev).bound_box)
dad.location.z=-minz
assert rest==[[x.name,x.parent and x.parent.name,[list(q) for q in x.matrix_local]] for x in dad.data.bones]
dad['family_actor_id']='DadTank';dad['canonical_rig_sha256']=sha(src);dad['outfit_intent']='Red-brown Pal hair and burgundy sleeveless garment match source; original mesh topology, head, limbs, rig and skin otherwise unchanged'
b.context.scene.name='Jax Family: canonical Dad Tank; cast only'
b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
d={'canonical_pin':'80a4d152e7f34c38513b5b0d8279552b41dc468f','canonical_path':'lab/Dad-Tank-V2.blend','canonical_file_sha256':sha(src),'out_sha256':sha(out),'actor':'DadTank','family_role':'muscular_father','source_match':'original muscular Tank with native sculpt; deliberate wardrobe and Pal hair palette','sole_floor_adjustment':-minz,'objects':sorted(o.name for o in keep),'rig_rest':rest,'misc_ids':[5,18,24,31,32,102,135],'privacy':'Cast-only protected packed texture; no environment, motion, rendering or raw reference; keep private.'}
out.with_suffix('.inventory.json').write_text(json.dumps(d,indent=2)+'\n')
