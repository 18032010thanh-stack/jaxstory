"""Apply actual art-only source-bright colorful 3D cartoon finish to a V1.2 staging job AFTER its genuine V1.1 approved lock. No local render. No cast/camera/prop movement."""
import bpy as b,json,sys
from pathlib import Path
J=Path(b.data.filepath).resolve().parent;sp=json.loads((J/'spec.json').read_text());s=b.context.scene;inv=json.loads((J/'inventory.json').read_text());assert sp['stage']=='V1.2' and sp['resolution_policy']=='family_four_owner_720_20270101' and sp['resolution']==[720,1280] and (J/sp['v11_lock']).is_file()
actor={z['object']for a in inv['actors'].values() for z in a['parts']};protected={sl.material for n in actor if s.objects[n].type=='MESH'for sl in s.objects[n].material_slots if sl.material};changes=[]
for n,r in inv['art'].items():
 ob=s.objects[n]
 if ob.type not in {'MESH','FONT','CURVE'}:continue
 for slot in ob.material_slots:
  m=slot.material
  if not m or m in protected or m.get('SICK bright source') or not m.use_nodes:continue
  t=m.node_tree;bs=t.nodes.get('Principled BSDF');out=next((v for v in t.nodes if v.type=='OUTPUT_MATERIAL' and v.is_active_output),None)
  if bs is None or out is None or not out.inputs['Surface'].is_linked:continue
  cat=r['category'];balance=.30 if cat in ('set','environment') else .14;alpha=bs.inputs['Alpha'];c=bs.inputs['Base Color']
  if alpha.is_linked or alpha.default_value<.99:continue
  hue=t.nodes.new('ShaderNodeHueSaturation');hue.name='SICK local cartoon color planes';hue.inputs['Saturation'].default_value=1.19 if cat in ['environment','set'] else 1.08;hue.inputs['Value'].default_value=1.13
  if c.is_linked:t.links.new(c.links[0].from_socket,hue.inputs['Color'])
  else:hue.inputs['Color'].default_value=c.default_value
  flat=t.nodes.new('ShaderNodeEmission');flat.name='SICK source-colored diffuse fill';flat.inputs['Strength'].default_value=.78;t.links.new(hue.outputs['Color'],flat.inputs['Color']);old=out.inputs['Surface'].links[0].from_socket;combined=t.nodes.new('ShaderNodeMixShader');combined.name='Source brightness without neutralizing color';combined.inputs[0].default_value=balance;t.links.new(old,combined.inputs[1]);t.links.new(flat.outputs[0],combined.inputs[2]);t.links.new(combined.outputs[0],out.inputs['Surface']);m['SICK bright source']=True;changes.append([m.name,cat,balance])
# Source yard at k0–31 exposes true sky at the upper corners. A camera-only world shader gives the correct clear cyan without increasing diffuse energy on Mom's pale sleeves or bedroom.
wt=s.world.node_tree;end=next(n for n in wt.nodes if n.type=='OUTPUT_WORLD' and n.is_active_output);old=end.inputs['Surface'].links[0].from_socket
sky=wt.nodes.new('ShaderNodeBackground');sky.name='SICK clear blue sky on source front yard';rgb=[77,178,213];lin=lambda x:(((x/255+.055)/1.055)**2.4 if x/255>.04045 else x/255/12.92)
sky.inputs[0].default_value=tuple(lin(x)for x in rgb)+(1,);sky.inputs['Strength'].default_value=1.0;lp=wt.nodes.new('ShaderNodeLightPath');sw=wt.nodes.new('ShaderNodeMixShader');wt.links.new(lp.outputs['Is Camera Ray'],sw.inputs[0]);wt.links.new(old,sw.inputs[1]);wt.links.new(sky.outputs[0],sw.inputs[2]);wt.links.new(sw.outputs[0],end.inputs['Surface']);changes.append(['yard-only visible world','camera-ray sky',rgb])
assert changes and not any(m.get('SICK bright source')for m in protected);s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(J/'native.blend'),compress=True);(J/'source-art-finish.json').write_text(json.dumps({'scope':'V1.2 art only. Actual output color/leg motion QA remains until full scene on GitHub.','untouched_actor_materials':len(protected),'changes':changes,'look':'Soft, bright and saturated Roblox cartoon: preserve actual color/hue on wall, curtains, blanket shading and props; avoid clipping source whites.'},indent=1))
