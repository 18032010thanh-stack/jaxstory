import os
import bpy as B, math,json
from pathlib import Path
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene
# Source exact black-clothing ROI g276/g752 median RGB0 versus actual E42/Q3~43. Isolate black textile shading per
# approved native cast object. No global exposure, skin, face, source face lights, backdrop or raw texture modification.
cache={};receipt=[]
def assign(o,i,m):
 slot=o.material_slots[i];slot.link='OBJECT';slot.material=m

def fabric(old,mode):
 key=(old.name,mode)
 if key in cache:return cache[key]
 m=old.copy();m.name='R14U source near-black textile | '+old.name;nt=m.node_tree;q=nt.nodes.get('Principled BSDF');base=q.inputs['Base Color'];spec=q.inputs['Specular IOR Level'];rough=q.inputs['Roughness']
 if mode in ('texture','texture_blue') and base.is_linked:
  src=base.links[0].from_socket;lum=nt.nodes.new('ShaderNodeRGBToBW');nt.links.new(src,lum.inputs[0]);r=nt.nodes.new('ShaderNodeValToRGB');r.name='R14U dark textile only, preserve skin and printed details';r.color_ramp.elements[0].position=.012;r.color_ramp.elements[0].color=(1,1,1,1);r.color_ramp.elements[1].position=.072;r.color_ramp.elements[1].color=(0,0,0,1);nt.links.new(lum.outputs[0],r.inputs[0]);mask=r.outputs[0]
  if mode=='texture_blue':
   # Source kicker wears black, not approved donor's blue sleeve. Restrict extra mask to blue hue; tan hand stays unchanged.
   sep=nt.nodes.new('ShaderNodeSeparateColor');sep.mode='RGB';nt.links.new(src,sep.inputs[0]);mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=1.14;nt.links.new(sep.outputs[0],mul.inputs[0]);blue=nt.nodes.new('ShaderNodeMath');blue.operation='GREATER_THAN';nt.links.new(sep.outputs[2],blue.inputs[0]);nt.links.new(mul.outputs[0],blue.inputs[1]);mx=nt.nodes.new('ShaderNodeMath');mx.operation='MAXIMUM';nt.links.new(mask,mx.inputs[0]);nt.links.new(blue.outputs[0],mx.inputs[1]);mask=mx.outputs[0]
  dm=nt.nodes.new('ShaderNodeMixRGB');dm.blend_type='MULTIPLY';dm.inputs[2].default_value=(.035,.035,.035,1);nt.links.new(mask,dm.inputs[0]);nt.links.new(src,dm.inputs[1]);nt.links.new(dm.outputs[0],base)
  # Source fabric specular nearly black matte, keep skin/zip/logo original roughness/spec separately by same local mask.
  sp=nt.nodes.new('ShaderNodeMath');sp.operation='MULTIPLY_ADD';sp.inputs[1].default_value=-.495;sp.inputs[2].default_value=.5;nt.links.new(mask,sp.inputs[0]);nt.links.new(sp.outputs[0],spec)
  rr=nt.nodes.new('ShaderNodeMath');rr.operation='MULTIPLY_ADD';rr.inputs[1].default_value=.25;rr.inputs[2].default_value=.72;nt.links.new(mask,rr.inputs[0]);nt.links.new(rr.outputs[0],rough)
 else:
  for l in list(base.links):nt.links.remove(l)
  base.default_value=(.00018,.00018,.00022,1);spec.default_value=.005;rough.default_value=.97; q.inputs['Metallic'].default_value=0
 cache[key]=m;return m
for name in ['Son','Brother','Baby','Student Blond']:
 root=B.data.objects[name]
 for o in root.children_recursive:
  if o.type!='MESH' or not any(x in o.name for x in ['Torso','Arm','Leg']):continue
  for i,old in enumerate(o.data.materials):
   if not old or not old.use_nodes:continue
   mode='texture_blue' if name=='Student Blond' and 'Arm' in o.name else ('texture' if old.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].is_linked else 'plain')
   m=fabric(old,mode);assign(o,i,m);receipt.append({'cast':name,'object':o.name,'original_material':old.name,'isolated_material':m.name,'mask':mode})
# Source Dad wears black sculpt pants, brown tank remains exactly unchanged. Original source rig meshes untouched; black fabric
# only by object-level slots on the exact sculpt and display variants. Do not alter source skin or dark hair materials.
D=B.data.objects['DAD | R6']
for o in D.children_recursive:
 if o.type!='MESH' or not ('Leg' in o.name or 'pants waist' in o.name or 'trousers' in o.name or 'weak slim' in o.name):continue
 for i,old in enumerate(o.data.materials):
  if not old or old.name!='0d0d10':continue
  m=fabric(old,'plain');assign(o,i,m);receipt.append({'cast':'Dad','object':o.name,'original_material':old.name,'isolated_material':m.name,'mask':'plain black trousers only'})
s.frame_set(277);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14U_BLACK.blend'),compress=True,relative_remap=False);(P/'qa/R14U_black_textile_material_receipt.json').write_text(json.dumps(receipt,indent=2))
