"""Approved Family Redhead wardrobe from pinned astra/pa10/fabric.py (generated image maps, actual native R6 donor unchanged)."""
from pathlib import Path
import bpy as b

def apply(fabric_dir):
 fabric_dir=Path(fabric_dir)
 for part,imgfile in [('Torso','11-body.png'),('Left Arm','11-arm.png'),('Right Arm','11-arm.png'),('Left Leg','11-L.png'),('Right Leg','11-R.png')]:
  o=b.data.objects['Redhead | '+part];m=o.active_material.copy();o.active_material=m;nt=m.node_tree;n=nt.nodes;l=nt.links.new
  tex=next(x for x in n if x.type=='TEX_IMAGE' and x.image);base=tex.outputs[0]
  fabric=n.new('ShaderNodeTexImage');fabric.image=b.data.images.load(str(fabric_dir/imgfile),check_existing=True);fabric.image.pack();fabric.extension='EXTEND'
  coord=n.new('ShaderNodeTexCoord');split=n.new('ShaderNodeSeparateXYZ');uv=n.new('ShaderNodeCombineXYZ');l(coord.outputs['Generated'],split.inputs[0]);l(split.outputs['X'],uv.inputs['X']);l(split.outputs['Z'],uv.inputs['Y']);l(uv.outputs[0],fabric.inputs[0]);color=fabric.outputs[0]
  if 'Arm' in part:
   mask=n.new('ShaderNodeMath');mask.operation='GREATER_THAN';l(split.outputs['Z'],mask.inputs[0]);mask.inputs[1].default_value=.15
   mix=n.new('ShaderNodeMixRGB');l(mask.outputs[0],mix.inputs[0]);l(base,mix.inputs[1]);l(color,mix.inputs[2]);color=mix.outputs[0]
  shader=next((x for x in n if x.type=='BSDF_PRINCIPLED'),None)
  if shader is None:shader=n.new('ShaderNodeBsdfPrincipled');output=next(x for x in n if x.type=='OUTPUT_MATERIAL');l(shader.outputs[0],output.inputs['Surface'])
  l(color,shader.inputs['Base Color']);shader.inputs['Roughness'].default_value=.56
