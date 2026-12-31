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
def actual_misc(n,frame):
 mat=s.objects[n].data.materials[0];nt=mat.node_tree
 active=[]
 for node in nt.nodes:
  if not node.name.startswith('Misc ID ') or not node.name.endswith(' selector'):continue
  i=int(node.name.split()[2]);p=node.inputs[0].path_from_id('default_value')
  fc=nt.animation_data.action.fcurves.find(p)
  assert fc is not None and all(x.interpolation=='CONSTANT' for x in fc.keyframe_points),(n,i)
  if fc.evaluate(frame)>.5:
   textures=[t for t in nt.nodes if t.type=='TEX_IMAGE' and t.label==f'Official Misc {i:04}']
   assert len(textures)==1 and textures[0].image.packed_file and textures[0].image.name.startswith(f'texture.{i:04}'),(n,i)
   active.append(i)
 assert len(active)==1,(n,frame,active)
 return active[0]

records=[];errors=[];whole=[]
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
 if f not in (17,106):continue
 t={**r,'camera_world':rounded(cam.matrix_world.translation),'lens_mm':cam.data.lens,'role_toy_bounds_uv_depth':group}
 t['actual_selected_authentic_misc']={k:actual_misc(n,f) for k,n in face_meshes.items()}
 expected_misc={'Redhead':130,'DadTank':5,'BabySister':47}
 if t['actual_selected_authentic_misc']!=expected_misc:
  errors.append([f,'Misc','authorized setup expressions must not suggest premature conflict',t['actual_selected_authentic_misc']])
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
   key='front_marked' if 8<=ob.location.y<=11 else ('near_marked' if -.5<=ob.location.y<=.8 else 'far_marked')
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
 records.append(t)
assert len(whole)==147 and len(records)==2
assert records[0]['camera']!=records[1]['camera'] and records[1]['camera_world'][2]>records[0]['camera_world'][2]+10
out.write_text(json.dumps({'scope':'actual native camera full 147 projection, selected optical rays and marks; not rendered or approved',
 'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'issue_ids':['FAM02-S01-HOOK-READABILITY-002',
 'FAM02-S01-LOT-ESTABLISH-003','FAM02-S01-EARLY-MISC-004'],'witness_observations':records,'silhouette_observations':whole,'issues':errors},indent=2)+'\n')
assert not errors,('S01 actual visual prerequisite requires repair',len(errors),errors[:8])
print('S01 native: 147 full silhouettes, early facial anchors, true lot geometry reveal; provider actual picture QA remains.')
