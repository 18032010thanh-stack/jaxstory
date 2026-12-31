"""Actual S01 whole silhouette, face and location evidence; no pixels/approval.
Closed native motion and physical checks stay separate and never waived by composition.
"""
import bpy as b, hashlib, json, sys
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
s=b.context.scene
out=Path(sys.argv[sys.argv.index('--')+1])
role_roots={'Redhead':'Redhead','DadTank':'DAD | R6','BabySister':'BabySister','toy':'TOY | bubble coupe root'}
face_meshes={'Redhead':'Redhead | Head','DadTank':'R6 | Head','BabySister':'BabySister | Head'}
roots={k:s.objects[v] for k,v in role_roots.items()}
assert s.frame_start==1 and s.frame_end==147
def ancestors(o):
 while o.parent:
  o=o.parent
  yield o
def mesh_group(o,frame):
 if o.type in {'MESH','FONT'}:return [o] if not o.hide_render else []
 return [x for x in o.children_recursive if x.type in {'MESH','FONT'} and not x.hide_render
         and (o!=roots['toy'] or roots['BabySister'] not in ancestors(x))]
def rounded(seq):return [round(float(q),6) for q in seq]
def projected(cam,dep,objs):
 xyzd=[world_to_camera_view(s,cam,x.evaluated_get(dep).matrix_world@V(q)) for x in objs for q in x.bound_box]
 if not xyzd:return []
 return rounded([min(q.x for q in xyzd),min(q.y for q in xyzd),max(q.x for q in xyzd),max(q.y for q in xyzd),min(q.z for q in xyzd),max(q.z for q in xyzd)])
def within(B,pad=.032):
 return B and pad<=B[0]<=B[2]<=1-pad and pad<=B[1]<=B[3]<=1-pad and B[4]>0.03
def uvpoint(cam,p):return rounded(world_to_camera_view(s,cam,p))
def ray(cam,dep,p):
 orig=cam.matrix_world.translation;d=p-orig
 hit,_,_,_,o,_=s.ray_cast(dep,orig,d.normalized(),distance=d.length+.07)
 return o.name if hit else None
def pos(cam,dep,obj,lp=(0,0,0)):
 return obj.evaluated_get(dep).matrix_world@V(lp)
def visible_geometry(cam,dep,ob,span=.012):
 bb=projected(cam,dep,mesh_group(ob,s.frame_current))
 return bb, bool(within(bb,.035) and bb[2]-bb[0]>=span)
def w(B):return B[2]-B[0] if B else 0
image_digest_cache={}
def actual_misc(n,frame,dep):
 obj=s.objects[n].evaluated_get(dep)
 assert set(x.material_index for x in obj.data.polygons)=={0},n
 mat=obj.material_slots[0].material;nt=mat.node_tree
 outs=[x for x in nt.nodes if x.type=='OUTPUT_MATERIAL' and x.is_active_output and x.target in {'ALL','CYCLES'}]
 assert len(outs)==1 and len(outs[0].inputs['Surface'].links)==1,(n,'actual active material slot')
 found={};selected=[];node_paths={}
 def walk(node,trail=()):
  if len(trail)>len(nt.nodes):raise ValueError('Cyclic role shader path '+n)
  path=(*trail,node.name)
  if node.type=='TEX_IMAGE' and node.image:
   found[node.name]=node;node_paths[node.name]=path
  if node.name.startswith('Misc ID ') and node.name.endswith(' selector'):
   i=int(node.name.split()[2]);p=node.inputs[0].path_from_id('default_value')
   fc=nt.animation_data.action.fcurves.find(p)
   assert fc is not None and all(x.interpolation=='CONSTANT' for x in fc.keyframe_points),(n,i)
   real_value=node.inputs[0].default_value
   assert abs(real_value-fc.evaluate(frame))<1e-6,(n,i,'loaded shader differs from authored curve')
   live=node.inputs[2] if real_value>.5 else node.inputs[1]
   if real_value>.5:selected.append(i)
   assert len(live.links)==1
   walk(live.links[0].from_node,path)
  else:
   for socket in node.inputs:
    for link in socket.links:walk(link.from_node,path)
 walk(outs[0])
 assert len(selected)==1,(n,frame,'wrong rendered material branch',selected)
 i=selected[0]
 textures=[t for t in found.values() if t.type=='TEX_IMAGE' and t.label.startswith('Official Misc ')]
 assert len(textures)==1 and textures[0].label==f'Official Misc {i:04}',(n,'actual live source is not one exact official texture',list(found))
 assert all(t.image.name!='Redhead Misc 18' for t in found.values()),(n,'old fallback still live')
 tx=textures[0];img=tx.image;assert img.packed_file and img.name.startswith(f'texture.{i:04}')
 if img.name not in image_digest_cache:
  from array import array
  px=array('f',[0.0])*len(img.pixels);img.pixels.foreach_get(px)
  image_digest_cache[img.name]={'packed_official_bytes_sha256':hashlib.sha256(bytes(img.packed_file.data)).hexdigest(),
      'evaluated_texture_rgba_f32_sha256':hashlib.sha256(px.tobytes()).hexdigest()}
 exact_archive_samples={130:'5930c8499436724533e95ffb98ca6106b71a62a43274100cd6c75b968023711d',
     5:'62e948761f6faddf6fdc9d1ee96948668e8442e822d90534c2e7dba8ccc916d9',
     47:'a8e8a83147906362dd762e2ae36f5a8a260c73ca9761fef04f53fa14dd1aa298'}
 if i in exact_archive_samples:assert image_digest_cache[img.name]['packed_official_bytes_sha256']==exact_archive_samples[i]
 surface=outs[0].inputs['Surface'].links[0].from_node
 if n=='Redhead | Head':
  assert surface.type=='EMISSION' and any('Hue/Saturation' in v for v in node_paths[tx.name]),(n,node_paths[tx.name])
 return {'misc_id':i,'texture':img.name,'actual_surface':surface.type,'live_material_path':node_paths[tx.name],
   'material_slot':0,'official_alpha_texture_dimensions':list(img.size),**image_digest_cache[img.name]}
records=[];errors=[];whole=[];actual_expression_transition={}
for f in range(1,148):
 s.frame_set(f);b.context.view_layer.update();dep=b.context.evaluated_depsgraph_get();cam=s.camera
 group={k:projected(cam,dep,mesh_group(o,f)) for k,o in roots.items()}
 shot='hook' if f<=69 else 'lot'
 r={'blender_frame':f,'output_ordinal':f-1,'source_ordinal':2*(f-1),'camera':cam.name,'intent':shot}
 for k,B in group.items():
  if not within(B,.028 if k!='toy' else .045):errors.append([f,k,'full visible 3D bounds outside safe action',B])
 if shot=='hook' and not (.205<=w(group['toy'])<=.57):
  errors.append([f,'toy','hook hero toy must be large enough',group['toy']])
 whole.append({**r,'role_toy_bounds_uv_depth':group})
 if f in (118,121):
  v={k:actual_misc(n,f,dep) for k,n in face_meshes.items()}
  intended={'Redhead':130,'DadTank':5,'BabySister':47} if f==118 else {'Redhead':5,'DadTank':5,'BabySister':117}
  found={k:t['misc_id'] for k,t in v.items()}
  if found!=intended:errors.append([f,'actual material did not switch as intended',found,intended])
  actual_expression_transition[str(f)]=v
 if f not in (17,106):continue
 t={**r,'camera_world':rounded(cam.matrix_world.translation),'lens_mm':cam.data.lens,'role_toy_bounds_uv_depth':group}
 t['actual_surface_face_readback']={k:actual_misc(n,f,dep) for k,n in face_meshes.items()}
 t['actual_selected_authentic_misc']={k:v['misc_id'] for k,v in t['actual_surface_face_readback'].items()}
 expected_misc={'Redhead':130,'DadTank':5,'BabySister':47}
 if t['actual_selected_authentic_misc']!=expected_misc:
  errors.append([f,'Misc','authorized setup expressions must not suggest premature conflict',t['actual_selected_authentic_misc']])
 if f==106:
  t['later_exact_authentic_face_checks']={'previous_src_setup_until_frame':119,'face_modes':'Actual material route separate from one-hot assignment.'}

 if f==17:
  face={}
  for role,n in face_meshes.items():
   o=s.objects[n]
   p=[]
   for delta in [(-.12,-.50,.05),(.12,-.50,.05),(0,-.50,-.14)]:
    at=pos(cam,dep,o,delta);hit=ray(cam,dep,at);uv=uvpoint(cam,at)
    visible=hit==n and .045<=uv[0]<=.955 and .045<=uv[1]<=.955
    p.append({'uv_depth':uv,'first_hit':hit,'expected':n,'target_visible':visible})
    if not visible:errors.append([f,role,'real face target is occulted/cropped',uv,hit])
   face[role]=p
  t['face_rays']=face
  light=s.objects['Restrained pavement face bounce']
  face_obj=s.objects['BabySister | Head']
  assert tuple(o.name for o in light.light_linking.receiver_collection.objects)==(face_obj.name,)
  assert .30<=light.data.energy<=.70 and light.data.type=='SUN'
  incoming=light.matrix_world.to_quaternion()@V((0,0,1))
  direct=[]
  for delta in [(-.12,-.50,.05),(.12,-.50,.05),(0,-.50,-.14)]:
   at=pos(cam,dep,face_obj,delta);origin=cam.matrix_world.translation;line=at-origin
   h,actual,normal,_,obj,_=s.ray_cast(dep,origin,line.normalized(),distance=line.length+.07)
   assert h and obj.name==face_obj.name
   blocked,_,_,_,first,_=s.ray_cast(dep,actual+normal*.001,incoming,distance=150)
   direct.append({'ambient_bounce_light':light.name,'lambert':round(incoming.dot(normal),7),
        'direct_first_occluder':first.name if blocked else None})
   if blocked or incoming.dot(normal)<.65:
    errors.append([f,'baby reflected-light cone blocked',direct[-1]])
  t['actual_direct_fill_verified']=direct
  if not .45<=group['toy'][0]<=.67:errors.append([f,'hook','driver/car intentional lower-right composition',group['toy']])
 else:
  # Camera B does not promise an extreme facial insert. It tells a different story:
  # moving toy on a real route, the occupied marked rows, facade entrance and clock.
  a,bay={},[]
  for k in ('Independent storefront wording BASKET MARKET','Market doorway','MARKET | clock anchor'):
   ob=s.objects[k];bb,visible=visible_geometry(cam,dep,ob)
   target=pos(cam,dep,ob)
   a[k]={'bounds':bb,'visible_span':visible,'center_ray':ray(cam,dep,target)}
   if not visible:errors.append([f,k,'wide story landmark clipped or too small',bb])
  for ob in s.objects:
   if ob.type!='EMPTY' or not (ob.name.startswith('Occupied bay supporting car') or ob.name=='Blue sedan'):continue
   key='front_marked' if 8<=ob.location.y<=12.25 else ('near_marked' if -.5<=ob.location.y<=.8 else 'far_marked')
   if key=='far_marked':continue
   extent,visible=visible_geometry(cam,dep,ob,.035)
   marker=pos(cam,dep,ob,(0,0,1.01));found=ray(cam,dep,marker)
   child_names={x.name for x in ob.children_recursive}
   if visible and found in child_names:bay.append({'row':key,'root':ob.name,'extent':extent,'visual_ray':found})
  a['parked_rows_ray_and_bounds']=bay
  a['bay_visible_counts']={key:sum(x['row']==key for x in bay) for key in ('front_marked','near_marked')}
  wheel=s.objects['Toy actual rubber wheel'];canopy=s.objects['Warm ivory molded toy canopy']
  a['toy_body_or_roof_rays']={o.name:ray(cam,dep,pos(cam,dep,o)) for o in (wheel,canopy)}
  if not any(k==v for k,v in a['toy_body_or_roof_rays'].items()):
   errors.append([f,'toy','actual establishing silhouette obscured',a['toy_body_or_roof_rays']])
  if a['bay_visible_counts']['front_marked']<3 or a['bay_visible_counts']['near_marked']<2:
   errors.append([f,'parked rows','requires >=3 front and >=2 near physically visible parked cars',a['bay_visible_counts']])
  if not .075<=w(group['toy'])<=.2:
   errors.append([f,'toy','establishing view must show (not crop/repeat close) whole small vehicle',group['toy']])
  t['lot_geography']=a
  assert abs(s.objects['Restrained pavement face bounce'].data.energy)<1e-7,'Hook fill must not alter established wide lighting'
 records.append(t)
assert len(whole)==147 and len(records)==2
assert records[0]['camera']!=records[1]['camera'] and records[1]['camera_world'][2]>records[0]['camera_world'][2]+10
out.write_text(json.dumps({'scope':'actual native camera full 147 projection, selected optical rays and marks; not rendered or approved',
 'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'issue_ids':['FAM02-S01-HOOK-READABILITY-002',
 'FAM02-S01-LOT-ESTABLISH-003','FAM02-S01-EARLY-MISC-004'],'witness_observations':records,'silhouette_observations':whole,
 'actual_surface_expression_transition':actual_expression_transition,'issues':errors},indent=2)+'\n')
assert not errors,('S01 actual visual prerequisite requires repair',len(errors),errors[:8])
print('S01 native: 147 full silhouettes, early facial anchors, true lot geometry reveal; provider actual picture QA remains.')
