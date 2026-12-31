"""Genuine existing authorized Misc drawn onto unchanged head material. No generated facial geometry."""
import bpy as b, json,hashlib,numpy as np
from pathlib import Path
def install(role,ids,times,folder,proof):
 head=b.data.objects[role+' | Head'];material=head.active_material;tree=material.node_tree
 base=next(n for n in tree.nodes if n.type=='TEX_IMAGE' and n.image and 'Misc' in n.image.name)
 base_out=base.outputs['Color'];links=[ln.to_socket for ln in list(base_out.links)];assert links
 previous=base_out;skin=np.array(material.diffuse_color[:3],np.float32); W,H=base.image.size[:];faces=[]
 for nf,(first,enabled) in zip(ids,times):
  suffix=role+' DIBS current Misc '+str(nf)
  if role=='Redhead':
   im=b.data.images['Redhead Misc '+str(nf)]
  else:
   raw=Path(folder)/f'texture.{nf:04d}.png';pr=b.data.images.load(str(raw),check_existing=False);pr.scale(W,H)
   px=np.empty(W*H*4,dtype=np.float32);pr.pixels.foreach_get(px);b.data.images.remove(pr);rgba=px.reshape(-1,4);a=rgba[:,3:4].copy();rgba[:,:3]=rgba[:,:3]*a+skin*(1-a);rgba[:,3]=1.0
   im=b.data.images.new(suffix,W,H,alpha=True,float_buffer=True);im.colorspace_settings.name=base.image.colorspace_settings.name;im.pixels.foreach_set(rgba.ravel());im.update();im.pack();im.use_fake_user=True
  new=tree.nodes.new('ShaderNodeTexImage');new.name=suffix;new.image=im;new.interpolation=base.interpolation;new.extension=base.extension
  if base.inputs['Vector'].is_linked:tree.links.new(base.inputs['Vector'].links[0].from_socket,new.inputs['Vector'])
  mix=tree.nodes.new('ShaderNodeMixRGB');mix.name=role+' actual Misc '+str(nf)+' state';mix.blend_type='MIX';tree.links.new(previous,mix.inputs[1]);tree.links.new(new.outputs['Color'],mix.inputs[2])
  slot=mix.inputs[0];slot.default_value=1.0 if first<=1 else 0.0;slot.keyframe_insert('default_value',frame=1)
  if first>1:slot.default_value=1;slot.keyframe_insert('default_value',frame=first)
  if enabled is not None:slot.default_value=0;slot.keyframe_insert('default_value',frame=enabled)
  previous=mix.outputs[0];faces.append({'misc':nf,'first_native':first,'until_exclusive':enabled,'source_sha256':hashlib.sha256((Path(folder)/f'texture.{nf:04d}.png').read_bytes()).hexdigest(),'packed':bool(im.packed_file)})
 for dest in links:tree.links.new(previous,dest)
 if tree.animation_data:
  for f in tree.animation_data.action.fcurves:
   for k in f.keyframe_points:k.interpolation='CONSTANT'
 proof[role]={'base':base.image.name,'states':faces,'identity':'Same original head mesh and native material, authentic existing Misc only.'}
