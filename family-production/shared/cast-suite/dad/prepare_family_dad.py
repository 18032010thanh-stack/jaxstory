"""Prepare canonical Jax Family muscular father from authorized, already-restored Slipper cast.
Run in Blender 4.3.2 with --disable-autoexec and --python-exit-code. No render, network,
public artifact, cipher, upload, source footage/audio or embedded raster data in this recipe.
Private runtime only. The ink/face textures remain licensed by their respective holders.
"""
from pathlib import Path
import argparse,hashlib,json,sys
import bpy as b,numpy as np
from mathutils import Vector as V,Matrix
a=argparse.ArgumentParser();a.add_argument('--repo',type=Path,required=True);a.add_argument('--slipper-native',type=Path,required=True);a.add_argument('--misc-dir',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--report',type=Path,required=True)
args=a.parse_args(sys.argv[sys.argv.index('--')+1:]);r=args.repo.resolve();native=args.slipper_native.resolve();misc=args.misc_dir.resolve();out=args.out.resolve();out.parent.mkdir(exist_ok=True,parents=True)
reg=r/'production-assets/source/slipper';cast=json.loads((reg/'render/cast-pack-E/cast_signature.json').read_text())['verified_models']['Dad']
names=json.loads((reg/'audit/approved_all_role_names.json').read_text())['SL.CH.DAD_TANK']['all_objects'];assert len(names)==16 and cast['signature']=='5b1f2055bacfd8128b725e858363a4efaaf0c89bb7032d226ee884ce73771a4a'
assert native.is_file() and out!=native and not out.exists();b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene
with b.data.libraries.load(str(native),link=False) as (have,get):
 assert set(names)<=set(have.objects);get.objects=names
for o in get.objects:
 if o and o.name not in s.collection.objects:s.collection.objects.link(o)
d=s.objects['DAD | R6'];assert d['SL_actor_id']=='SL.CH.DAD_TANK' and d['immutable_rig_mesh_signature']==cast['signature'] and len(d.data.bones)==9 and list(d.scale)==cast['scale']
for o in [d]+list(d.children_recursive):
 if o.animation_data:o.animation_data_clear()
 active=o==d or o.name.endswith('| sculpt') or o.name in ('Pal Hair | 63690008','R6 | Head')
 o.hide_render=not active;o.hide_viewport=not active;o.hide_set(not active)
for pb in d.pose.bones:pb.rotation_mode='QUATERNION';pb.matrix_basis=Matrix.Identity(4)
d.rotation_mode='XYZ';d.rotation_euler=(0,0,0);d.location.x=d.location.y=0;b.context.view_layer.update()
def box(o):
 ev=o.evaluated_get(b.context.evaluated_depsgraph_get());w=[ev.matrix_world@V(i) for i in ev.bound_box]
 return [[min(v[j] for v in w)for j in range(3)],[max(v[j] for v in w)for j in range(3)]]
d.location.z-=min(box(s.objects[n])[0][2] for n in ['Right Leg | sculpt','Left Leg | sculpt']);b.context.view_layer.update()
head=s.objects['R6 | Head'];base=head.active_material;face=base.node_tree.nodes.active
assert face.image and face.image.name=='Dad Misc 5' and face.image.packed_file
skin=np.array(base.diffuse_color[:3],dtype=np.float32);face.image.use_fake_user=True
states=[32,24,102,31,135,20];source_hash={}
for k in states:
 path=misc/f'texture.{k:04d}.png';assert path.is_file();source_hash[str(k)]=hashlib.sha256(path.read_bytes()).hexdigest()
 src=b.data.images.load(str(path),check_existing=False);src.scale(384,384);buf=np.empty(384*384*4,dtype=np.float32);src.pixels.foreach_get(buf);b.data.images.remove(src)
 rgba=buf.reshape(-1,4);alpha=rgba[:,3:4].copy();rgba[:,:3]=rgba[:,:3]*alpha+skin*(1-alpha);rgba[:,3]=1
 img=b.data.images.new('Dad Authentic Misc '+str(k),384,384,float_buffer=True);img.pixels.foreach_set(rgba.ravel());img.update();img.pack();img.use_fake_user=True
for _ in range(2):b.ops.outliner.orphans_purge(do_recursive=True)
b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True);b.ops.wm.open_mainfile(filepath=str(out),use_scripts=False);s=b.context.scene;d=s.objects['DAD | R6'];all_obj=[d]+list(d.children_recursive)
visible=[o for o in all_obj if o.type=='MESH' and not o.hide_render and o.visible_get()]
assert len(s.objects)==16 and len(visible)==9 and all(o.name.endswith('| sculpt') or o.name in ('Pal Hair | 63690008','R6 | Head')for o in visible)
fx=s.objects['R6 | Head'].active_material.node_tree.nodes.active;neutral=fx.image
for k in states:
 im=b.data.images['Dad Authentic Misc '+str(k)];assert im.packed_file and list(im.size)==[384,384];fx.image=im;assert fx.image==im
fx.image=neutral;assert neutral.name=='Dad Misc 5'
args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps({'canonical_dad_signature':cast['signature'],'current_native_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'objects':len(s.objects),'visible_sculpts_head_hair':sorted(o.name for o in visible),'anchor':list(d.location),'scale':list(d.scale),'rest_bone_count':len(d.data.bones),'active_misc':5,'additional_packed_states':states,'authorized_texture_input_digests':source_hash,'not_a_render':True},indent=1))
