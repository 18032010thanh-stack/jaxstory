"""EP01 owner SOURCE-matched visual look, not toy/candy and not photoreal.
Non-render native material and motivated-light authoring only. Source timing/geometry
and original protected cast/BRDF/rig/camera/performances remain unchanged.
"""
from pathlib import Path
import bpy,math,json,hashlib,re
from mathutils import Vector as V

PROFILE='owner_source_matched_20270101_A1-S01-r17'
PREVIOUS='owner_bright_cartoon_20270101_A1-S01-r16'
SOURCE='a9513999bad24335b1f974724e890994ce5ae5c1c7d3d234d8b86d756f27cef2'
WITNESSES=[25,63,90,136]
def H(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':'),default=str).encode()).hexdigest()
def srgb(s):
 v=[int(s[i:i+2],16)/255. for i in (0,2,4)]
 return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4)for x in v)+(1.,)
def Vals(x):
 if isinstance(x,(str,float,int,bool))or x is None:return x
 try:return [Vals(v)for v in x]
 except TypeError:return str(type(x))
def image_binding(i):
 if not i:return None
 return [i.name,list(i.size),i.colorspace_settings.name,hashlib.sha256(bytes(i.packed_file.data)).hexdigest()if i.packed_file else None]
def node_graph(t,seen=None):
 if not t:return None
 seen=set()if seen is None else seen
 if t.name in seen:raise ValueError('recursive material graph')
 nodes=[]
 for n in sorted(t.nodes,key=lambda x:x.name):
  row=[n.name,n.bl_idname,[[x.identifier,Vals(x.default_value)]for x in n.inputs if hasattr(x,'default_value')and not x.is_linked]]
  if getattr(n,'image',None):row.append(image_binding(n.image))
  if n.type=='GROUP':row.append(node_graph(n.node_tree,seen|{t.name}))
  if hasattr(n,'color_ramp'):row.append([n.color_ramp.interpolation,[[a.position,list(a.color)]for a in n.color_ramp.elements]])
  nodes.append(row)
 return [nodes,sorted([l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier]for l in t.links)]
def material_binding(o):
 return [[sl.link,m.name,list(m.diffuse_color),m.use_nodes,node_graph(m.node_tree)if m.use_nodes else None]for sl in o.material_slots if (m:=sl.material)]
def protected_materials(scene):
 roots=[o for o in scene.objects if o.get('family_actor_id')]
 assert len(roots)==8 and {'Redhead','DadTank'}<={o['family_actor_id']for o in roots}
 protected=set(roots)
 for o in roots:protected.update(o.children_recursive)
 brush=scene.objects['Single real blue toothbrush'];protected.update((brush,*brush.children_recursive))
 return {o.name:H(material_binding(o))for o in sorted(protected,key=lambda x:x.name)}
def object_geometry(o):
 if o.type!='MESH':return None
 m=o.data
 return [m.name,len(m.vertices),len(m.edges),len(m.polygons),H([tuple(v.co)for v in m.vertices]),H([list(p.vertices)for p in m.polygons]),
  H([list(uv.uv)for uv in m.uv_layers.active.data])if m.uv_layers.active else None,
  [(k.name,len(k.data),H([tuple(v.co)for v in k.data]))for k in m.shape_keys.key_blocks]if m.shape_keys else []]
def structure(scene):
 # All original object geometry/rest/animation and 149 real evaluated stage transforms.
 names=sorted(o.name for o in scene.objects if o.type!='LIGHT')
 static={}
 for n in names:
  o=scene.objects[n]
  static[n]=[o.type,o.parent.name if o.parent else None,object_geometry(o),[(m.name,m.type)for m in o.modifiers],o.rotation_mode]
 old=scene.frame_current
 frames={}
 # Real evaluated structural world state sampled across full original source clock.
 for f in range(1,150):
  scene.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
  frames[f]=H([scene.camera.name,[[(n,o.hide_render,o.matrix_world)for n in []]],[(n,scene.objects[n].hide_render,[[round(float(v),9)for v in row]for row in scene.objects[n].evaluated_get(d).matrix_world],
   int(scene.objects[n].get('canonical_misc',-1))if 'canonical_misc'in scene.objects[n]else None)for n in names],
   [(o.name,[(bone.name,[[round(float(v),9)for v in row]for row in bone.matrix])for bone in o.pose.bones])for o in scene.objects if o.type=='ARMATURE'],
   [(o.name,o.data.lens,o.data.shift_x,o.data.shift_y,o.data.clip_start,o.data.clip_end)for o in scene.objects if o.type=='CAMERA']])
 scene.frame_set(old);bpy.context.view_layer.update()
 return H(static),frames
def material_copy(o,tag,c,rough=.84,spec=.08):
 assert o.type in ('MESH','FONT')and len(o.material_slots)==1
 z=o.material_slots[0];old=z.material
 assert old and old.use_nodes
 ma=old.copy();ma.name='EP01 R17 source surface '+tag+' | '+old.name
 p=next((n for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
 assert p is not None and not p.inputs['Base Color'].is_linked
 ma.diffuse_color=srgb(c);p.inputs['Base Color'].default_value=ma.diffuse_color;p.inputs['Roughness'].default_value=rough;p.inputs['Specular IOR Level'].default_value=spec;p.inputs['Metallic'].default_value=0.
 p.inputs['Emission Strength'].default_value=0.
 z.link='OBJECT';z.material=ma
 return ma,p
def build_wood(ma,p,variant):
 nt=ma.node_tree;n=nt.nodes;L=nt.links
 co=n.new('ShaderNodeTexCoord');co.name='Source wood grain in physical object units'
 g=n.new('ShaderNodeVectorMath');g.operation='MULTIPLY';g.inputs[1].default_value=(.31,17.,3.2);L.new(co.outputs['Object'],g.inputs[0])
 grain=n.new('ShaderNodeTexNoise');grain.name='Long directional fine stylized wood fibres';grain.inputs['Scale'].default_value=1.1;grain.inputs['Detail'].default_value=2.2;grain.inputs['Roughness'].default_value=.64;grain.inputs['Distortion'].default_value=.12;L.new(g.outputs['Vector'],grain.inputs['Vector'])
 b=n.new('ShaderNodeVectorMath');b.operation='MULTIPLY';b.inputs[1].default_value=(.085,1.6,.4);L.new(co.outputs['Object'],b.inputs[0])
 broad=n.new('ShaderNodeTexNoise');broad.name='Gentle broad grain tonal bands';broad.inputs['Scale'].default_value=1.0;broad.inputs['Detail'].default_value=1.3;L.new(b.outputs['Vector'],broad.inputs['Vector'])
 mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[0].default_value=.20;L.new(grain.outputs['Fac'],mix.inputs[1]);L.new(broad.outputs['Fac'],mix.inputs[2])
 ramp=n.new('ShaderNodeValToRGB');ramp.name='Source brown orange diffuse, not candy paint';ramp.color_ramp.interpolation='LINEAR'
 colors=('53220C','743611','9D4B1D','BA6B2F')if variant=='floor'else('43200E','6F3A19','935628','B98248')
 rr=ramp.color_ramp;rr.elements[0].position=.17;rr.elements[0].color=srgb(colors[0]);rr.elements[1].position=.83;rr.elements[1].color=srgb(colors[-1])
 for q,c in [(.40,colors[1]),(.61,colors[2])]:rr.elements.new(q).color=srgb(c)
 L.new(mix.outputs[0],ramp.inputs[0]);L.new(ramp.outputs['Color'],p.inputs['Base Color'])
 p.inputs['Roughness'].default_value=.78;p.inputs['Specular IOR Level'].default_value=.07
 # Light micro-normal only; no displacement/geometry; source grain visible through color.
 bump=n.new('ShaderNodeBump');bump.name='Subtle source timber matte fibre response';bump.inputs['Strength'].default_value=.105;bump.inputs['Distance'].default_value=.015
 L.new(grain.outputs['Fac'],bump.inputs['Height']);L.new(bump.outputs['Normal'],p.inputs['Normal'])
def build_stone(ma,p,variant):
 N=ma.node_tree.nodes;L=ma.node_tree.links
 co=N.new('ShaderNodeTexCoord');co.name='Stone in real counter scale'
 noise=N.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1.25;noise.inputs['Detail'].default_value=2.;noise.inputs['Roughness'].default_value=.65;L.new(co.outputs['Object'],noise.inputs['Vector'])
 distortion=N.new('ShaderNodeVectorMath');distortion.operation='SCALE';distortion.inputs['Scale'].default_value=.42;L.new(noise.outputs['Color'],distortion.inputs[0])
 warp=N.new('ShaderNodeVectorMath');warp.operation='ADD';L.new(co.outputs['Object'],warp.inputs[0]);L.new(distortion.outputs['Vector'],warp.inputs[1])
 edge=N.new('ShaderNodeTexVoronoi');edge.feature='DISTANCE_TO_EDGE';edge.inputs['Scale'].default_value=1.35;L.new(warp.outputs['Vector'],edge.inputs['Vector'])
 ramp=N.new('ShaderNodeValToRGB');ramp.name='Original-style restrained marble veins without photographic copy';rr=ramp.color_ramp
 cols=('ADBECB','758D9B','526B80')if variant=='kitchen' else ('F1EFEB','DAD5CE','C4C2BF')
 rr.elements[0].position=.010;rr.elements[0].color=srgb(cols[0]);rr.elements[1].position=.095;rr.elements[1].color=srgb(cols[2]);rr.elements.new(.035).color=srgb(cols[1]);rr.interpolation='EASE'
 L.new(edge.outputs['Distance'],ramp.inputs[0]);L.new(ramp.outputs['Color'],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.71;p.inputs['Specular IOR Level'].default_value=.085
def build_rug(ma,p):
 N=ma.node_tree.nodes;L=ma.node_tree.links;co=N.new('ShaderNodeTexCoord')
 noise=N.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=12.;noise.inputs['Detail'].default_value=1.8;L.new(co.outputs['Object'],noise.inputs['Vector'])
 ramp=N.new('ShaderNodeValToRGB');rr=ramp.color_ramp;rr.elements[0].color=srgb('7CAFC0');rr.elements[1].color=srgb('87BDCF');L.new(noise.outputs['Fac'],ramp.inputs[0]);L.new(ramp.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.97;p.inputs['Specular IOR Level'].default_value=.035
def pick(scene,o):
 n=o.name;base=re.sub(r'\.[0-9]{3}$','',n)
 if n in ('Morning kitchen real matte ceiling','Morning kitchen actual enclosing ceiling'):return ('kitchen ceiling','DADDD8',.94,.045,None)
 if n.endswith('actual enclosing ceiling'):return ('neutral enclosure ceiling','DBDDDA',.94,.045,None)
 for root,c,ground in [('Morning kitchen','EAE0AF','DCD5C7'),('Upstairs mint bathroom','B7DCCB','E4DED6'),('Family mint living room','B8D9C9','98521F')]:
  if n==root+' floor':
   return (root+' floor',ground,.86,.065,'wood_floor'if root.startswith('Family')else None)
  if n==root+' far wall'or n.startswith((root+' side return ',root+' joining upper ')):return (root+' diffuse source wall',c,.92,.055,None)
 if base=='Kitchen blue shaker cabinet':return ('kitchen source blue cabinet','91B9CF',.84,.09,None)
 if base=='Kitchen inset frame':return ('kitchen blue inset trim','A7C3D0',.84,.075,None)
 if base=='Kitchen stone service counter':return ('blue gray source marble','657F91',.72,.08,'stone_kitchen')
 if base=='Bathroom porcelain check':return ('bath neutral gray checker','C4C0BD',.88,.07,None)
 if base in ('Basin side strong lip','Basin end stone lip'):return ('bath pale source stone counter rim','DAD5CD',.75,.082,'stone_bath')
 if base=='Basin hollow actual pan':return ('porcelain basin physical pan','E6E3DE',.82,.075,None)
 if base=='Bathroom mirror tinted face':return ('bath muted silver mirror tint','C7CECB',.89,.07,None)
 if base=='Fridge deeply shaded rear liner':return ('source warm refrigerator interior liner','D6CAA3',.87,.055,None)
 if base=='Fridge empty blue glass shelf':return ('source muted cool glass shelf','A8BBC3',.75,.105,None)
 if base.startswith('Fridge ivory')or base in ('Fridge lower heavy steel door','Fridge top freezer','Fridge stiff jamb facing door','Fridge real divider at freezer floor'):return ('source ivory fridge body','E1E3DD',.85,.075,None)
 if base=='Living rug cyan':return ('source muted fabric cyan rug','81B9CB',.97,.035,'rug')
 if base in ('Living television oak credenza','Living coffee table top','Living wooden leg'):return ('source room timber furniture','885024',.79,.07,'wood_furniture')
 if base=='Living television blue landscape':return ('source simple television sky','66A9D1',.84,.065,None)
 if n=='Two-sided ivory sign plate':return ('source pale sky-blue placard','A0B9CA',.91,.04,None)
 if n=='Reverse help':return ('source deep red pigmented nonemissive HELP','B01912',1.,0.,None)
 return None
def apply_source_look(scene,output_native=None,output_proof=None):
 assert scene.name=='EP01 Strength | V1.1 | native portrait' and (scene.frame_start,scene.frame_end)==(1,149) and list(scene['exact_existing_source_output_ordinal_range'])==[0,148]
 assert scene['owner_style_profile_applied']==PREVIOUS and len(scene.timeline_markers)==6
 start=scene.frame_current
 protected0=protected_materials(scene);geometry0,frames0=structure(scene)
 parts={};cache={}
 for o in sorted(scene.objects,key=lambda s:s.name):
  plan=pick(scene,o)
  if not plan:continue
  tag,c,rough,spec,variant=plan
  assert o.name not in protected0 and o.type in ('MESH','FONT')and len(o.material_slots)==1
  old=o.material_slots[0].material.name
  cachekey=(old,tag,c,rough,spec,variant)
  if cachekey not in cache:
   ma,p=material_copy(o,tag,c,rough,spec)
   if variant=='wood_floor':build_wood(ma,p,'floor')
   elif variant=='wood_furniture':build_wood(ma,p,'furniture')
   elif variant=='stone_kitchen':build_stone(ma,p,'kitchen')
   elif variant=='stone_bath':build_stone(ma,p,'bath')
   elif variant=='rug':build_rug(ma,p)
   cache[cachekey]=ma
  else:
   o.material_slots[0].link='OBJECT';o.material_slots[0].material=cache[cachekey]
  parts[o.name]={'from':old,'to':o.material_slots[0].material.name,'source_material_target':tag,'base_srgb':c,'response':variant or 'nonemissive matte diffuse','graph_sha256':H(node_graph(o.material_slots[0].material.node_tree))}
 assert len(parts)>110 and any(v['response']=='wood_floor'for v in parts.values()) and any(v['response']=='stone_kitchen'for v in parts.values())
 lights={}
 profile={
 'Morning kitchen key':((5.8,2.2,10.2),(-1.7,1.8,4.8),1780.,7.0,(1.0,.965,.925)),
 'Morning kitchen fill':((-6.9,-6.4,9.0),(-3.3,-.2,4.0),520.,7.5,(.97,.98,1.0)),
 'Upstairs mint bathroom key':((5.0,2.8,10.2),(1.1,2.7,4.3),1640.,6.7,(1.0,.98,.94)),
 'Upstairs mint bathroom fill':((-5.7,-6.0,8.7),(1.8,.7,3.7),480.,7.5,(.97,.985,1.0)),
 'Family mint living room key':((-4.3,10.0,9.2),(0.,-1.1,4.3),1780.,6.0,(1.0,.95,.89)),
 'Family mint living room fill':((3.0,-7.0,9.0),(0.,.6,3.9),245.,7.5,(.95,.98,1.0)),
 }
 for name,(pos,aim,energy,size,tint)in profile.items():
  o=scene.objects[name];assert o.type=='LIGHT' and o.data.type=='AREA' and o.name not in protected0 and o.animation_data is None
  old=[list(o.location),o.data.energy,o.data.size,list(o.data.color),list(o.rotation_quaternion)]
  o.location=pos;o.rotation_mode='QUATERNION';o.rotation_quaternion=(V(aim)-o.location).to_track_quat('-Z','Y');o.data.energy=energy;o.data.size=size;o.data.color=tint
  lights[name]={'before':old,'after':[list(o.location),energy,size,list(tint),list(o.rotation_quaternion)],'source_motive':'Broad side/back daylight from the physically established room/camera direction; no front candy flood.'}
 # Actual source f136 visible refrigerator interior lamp when the door opens.
 # Parent to exact existing fridge (no altered fixture mesh/collision). Dark when closed.
 fr=scene.objects['Actual two-door refrigerator'];assert scene.objects.get('Source refrigerator interior practical R17')is None
 dl=bpy.data.lights.new('Source refrigerator interior practical R17','AREA');dl.energy=0.;dl.shape='DISK';dl.size=1.36;dl.color=(1.,.935,.815)
 ob=bpy.data.objects.new(dl.name,dl);scene.collection.objects.link(ob);ob.parent=fr;ob.location=(-.95,0.,4.88);ob.rotation_mode='QUATERNION';ob.rotation_quaternion=(V((1.2,0.,2.7))-ob.location).to_track_quat('-Z','Y')
 for n,v in [(0,0.),(120,0.),(121,0.),(123,65.),(126,185.),(128,240.),(148,240.)]:dl.energy=v;dl.keyframe_insert(data_path='energy',frame=n+1)
 for fc in dl.animation_data.action.fcurves:
  for pt in fc.keyframe_points:pt.interpolation='LINEAR'
 scene.view_settings.view_transform='Khronos PBR Neutral';scene.view_settings.look='None';scene.view_settings.exposure=0.;scene.view_settings.gamma=1.
 bg=scene.world.node_tree.nodes['Background'];bg.inputs['Strength'].default_value=.32;bg.inputs['Color'].default_value=srgb('E7ECEB')
 scene.frame_set(start);bpy.context.view_layer.update()
 protected1=protected_materials(scene);geometry1,frames1=structure(scene)
 assert protected0==protected1 and geometry0==geometry1 and frames0==frames1,'protected source pose, camera, mesh, identity or material changed'
 report={'schema':1,'profile':PROFILE,'previous_profile':PREVIOUS,'source_sha256':SOURCE,'actual_protected_material_bindings_same_count':len(protected0),'protected_material_mapping_sha256':H(protected1),'original_geometry_and_meshUV_shape_signature_unchanged':geometry1,'actual_nonlight_pose_camera_prop_frame_signatures_unchanged':frames1,
 'authored_source_surface_materials':parts,'source_key_fill_lighting':lights,'source_practical':{'object':ob.name,'source_witness_ordinal':136,'door_open_source_only':[[0,0],[120,0],[121,0],[123,65],[126,185],[128,240],[148,240]],'no_actor_or_geometry_edits':True},
 'view':{'transform':'Khronos PBR Neutral','look':'None','exposure':0.,'world_fill':.32,'numeric_numeric_LUT_only_prior_justification':'Actual installed Blender 57³ LUT numerical comparison chose neutral for highlight rolloff and material hue/near-black retention; not actual raster approval.'},
 'actual_requested_witnesses':WITNESSES,'source_timing_moods':'Three source soft daylight interiors, source window shade in living and localized open refrigerator practical, no generic bright candy and no invented night.','status':'NATIVE SOURCE-LOOK AUTHORING ONLY; requires fresh exact source comparison GitHub witnesses and independent A5/Root review; no render/stage approval'}
 scene['owner_style_profile_applied']=PROFILE;scene['owner_source_look_r17_proof_sha256']=H(report)
 if output_native:
  bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(output_native),copy=True,compress=True)
  report['private_new_actual_native_sha256']=hashlib.sha256(Path(output_native).read_bytes()).hexdigest()
 if output_proof:Path(output_proof).write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 return report

if __name__=='__main__':
 import sys
 out,proof=map(Path,sys.argv[sys.argv.index('--')+1:])
 assert not out.exists() and not proof.exists()
 report=apply_source_look(bpy.context.scene,out,proof)
 print('R17 source look authored,',len(report['authored_source_surface_materials']),'actual materials;',len(report['actual_nonlight_pose_camera_prop_frame_signatures_unchanged']),'same source ordinates; NO RENDER.')
