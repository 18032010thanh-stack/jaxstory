"""Read-only exact actual scene pack: physical office chair/sole/desk/mug support, original cast and hallway continuity.
No previous stage changes. All source-native proofs refer to actual same-revision packed output.
"""
from pathlib import Path
import sys,bpy as b,json,math,hashlib
from mathutils import Vector as V,Quaternion as Q
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work')]
from sh01_solid_guard import Solid
from containment import enclosed
from misc_preflight import verify_saved
from use_cast_c6 import audit
O=D/sys.argv[sys.argv.index('--')+1];K=('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')
donor=T.parent/'repo/assets/cast/jax/avatar.json';assert hashlib.sha256(donor.read_bytes()).hexdigest()=='ad3208ce41c21d042b13e917b6f7557e339c2986d89a0075d32d0b59f5cf6edf','Exact pinned donor required';rig=json.loads(donor.read_text())['parts'];rho={r['id']:n for n,r in audit.items()}
def mat(o):return [list(a) for a in o.matrix_world]
def check_cast():
 p={}
 for root in (o for o in b.context.scene.objects if o.get('cast_id')):
  n=rho[root['cast_id']];assert root['immutable_look_sha256']==audit[n]['immutable_look_sha256'];assert max(root.scale)-min(root.scale)<1e-6
  for k,r in rig.items():
   x=b.data.objects[n+' | '+k];yz=lambda q:V((q[0],q[2],q[1]));assert x.parent.parent==root and (x.parent.location-yz(r['pivot'])).length<1e-6 and len(x.data.vertices)==len(r['verts']);assert [tuple(p.vertices) for p in x.data.polygons]==[tuple(f[::-1]) for f in r['faces']];assert max((v.co-yz(q)).length for v,q in zip(x.data.vertices,r['verts']))<1e-6
  p[n]={'id':root['cast_id'],'stock_parts_exact':6,'scale':list(root.scale),'visible':not root.hide_render}
 assert verify_saved() and not len(b.data.libraries)
 return p
def setmesh(G):return {o.name:{'world':mat(o),'mesh_hash':hashlib.sha256(repr((tuple(tuple(v.co) for v in o.data.vertices),tuple(tuple(p.vertices) for p in o.data.polygons))).encode()).hexdigest()} for o in G.children_recursive if o.type=='MESH' and not any(o.name.startswith(z) for z in ('Original hollow ceramic white mug body','Mug authored real ceramic curved handle segment','Actual coffee visible inside cup'))}
def raygap(body,support,pts):
 rows=[]
 for x,y in pts:
  p,n,*_=body.tree.ray_cast(V((x,y,-.20)),V((0,0,1)),12)
  q,nn,*_=support.tree.ray_cast(V((x,y,8.5)),V((0,0,-1)),10)
  if p is not None and q is not None and nn.z>.30:rows.append(float(p.z-q.z))
 return rows
def rect(x0,x1,y0,y1,N=41):
 return [(x0+(x1-x0)*(i+.5)/N,y0+(y1-y0)*(j+.5)/N) for i in range(N) for j in range(N)]
def metrics(rows):
 assert rows
 return {'actual_rays':len(rows),'min_surface_gap':min(rows),'max_surface_gap':max(rows),'near_.012rays':sum(-1e-5<=g<=.012 for g in rows)}
def sole_points(ob,N=41):
 vs=[v.co for v in ob.data.vertices];z=min(v.z for v in vs);xs=[v.x for v in vs if abs(v.z-z)<.001];ys=[v.y for v in vs if abs(v.z-z)<.001];M=ob.matrix_world
 pts=[M@V((x,y,z)) for x,y in rect(min(xs),max(xs),min(ys),max(ys),N)]
 return [(p.x,p.y) for p in pts],sum(pts,V())/len(pts)
def actual_stock_interfaces(roles):
 out={}
 for n in roles:
  part={k:Solid(b.data.objects[n+' | '+k]) for k in K}
  joint=b.data.objects[n+' | Head'].parent;mode=joint.rotation_mode;old=joint.matrix_basis.copy();oldq=joint.rotation_quaternion.copy();olde=joint.rotation_euler.copy();olda=tuple(joint.rotation_axis_angle);head=part['Head'];torso=part['Torso'];actual=[list(head.depth(torso)),list(torso.depth(head))]
  joint.rotation_mode='QUATERNION';joint.rotation_quaternion=Q((1,0,0),0);b.context.view_layer.update();neutral=Solid(b.data.objects[n+' | Head']);expected=[list(neutral.depth(torso)),list(torso.depth(neutral))]
  joint.rotation_mode=mode
  if mode=='QUATERNION':joint.rotation_quaternion=oldq
  elif mode=='AXIS_ANGLE':joint.rotation_axis_angle=olda
  else:joint.rotation_euler=olde
  b.context.view_layer.update();assert max(abs(x-y) for a,z in zip(joint.matrix_basis,old) for x,y in zip(a,z))<1e-6
  shoulders={}
  for k in ('Left Arm','Right Arm'):
   a=part[k];b0=torso;ob0=b.data.objects[n+' | '+k];ob1=b.data.objects[n+' | Torso'];ax=[ob0.matrix_world.to_3x3().col[i].normalized() for i in range(3)];bx=[ob1.matrix_world.to_3x3().col[i].normalized() for i in range(3)];axes=ax+bx+[u.cross(v).normalized() for u in ax for v in bx if u.cross(v).length>1e-5];g=[]
   for axis in axes:
    aa=[p.dot(axis) for p in a.v];bb=[p.dot(axis) for p in b0.v];g.append(float(min(max(aa),max(bb))-max(min(aa),min(bb))))
   shoulders[k]={'actual_separating_axis_overlap':min(g),'actual_signed_depth_arm_torso':a.depth(b0),'actual_signed_depth_torso_arm':b0.depth(a)}
  out[n]={'same_original_head_joint_canonical_neutral_interface':expected,'actual_animated_original_head_to_torso_interface':actual,'actual_original_adjacent_shoulder_interfaces':shoulders}
 return out
def same_old_hall():
 b.ops.wm.open_mainfile(filepath=str(T/'scene05_work/scene05_r5/snapshots/S05_Paper_1102.blend'),use_scripts=False);b.context.view_layer.update();G=b.data.objects['Westview real second-floor stair landing']
 return setmesh(G),{o.name:mat(o) for o in b.context.scene.objects if o.get('s05_ownership_state')=='landed'},{k:[list(a) for a in getattr(b.data.objects['PROP-TCH-PHONE-01 original black phone'],k)] for k in ('matrix_local','matrix_basis','matrix_parent_inverse')},mat(next(o for o in b.context.scene.objects if o.get('cast_id')=='TCH-DAVIS'))
env0,pages0,phone0,root0=same_old_hall();rows=[];hallfeet0={};office_mem0=None
for p in sorted((O/'snapshots').glob('S07_*.blend')):
 f=int(p.stem[-4:]);b.ops.wm.open_mainfile(filepath=str(p),use_scripts=False);b.context.view_layer.update();cast=check_cast();interfaces=actual_stock_interfaces(cast)
 if 'Hall' in p.stem:
  G=b.data.objects['Westview real second-floor stair landing'];env=setmesh(G);assert env==env0;pages={o.name:mat(o) for o in b.context.scene.objects if o.get('s05_ownership_state')=='landed'};assert pages==pages0 and len(pages)==9;phone=b.data.objects['PROP-TCH-PHONE-01 original black phone'];assert phone.parent==b.data.objects['Davis | Right Arm'] and [list(a) for a in phone.matrix_basis]==phone0['matrix_basis'] and [list(a) for a in phone.matrix_parent_inverse]==phone0['matrix_parent_inverse'];phone_delta=max(abs(x-y) for a,z in zip(phone.matrix_local,phone0['matrix_local']) for x,y in zip(a,z));assert phone_delta<1e-6
  landing=Solid(b.data.objects['School second floor gray landing slab'],ev=True);feet={}
  for k in ('Left Leg','Right Leg'):
   o=b.data.objects['Davis | '+k];pts,cen=sole_points(o);g=raygap(Solid(o),landing,pts);m=metrics(g);m['sole_centroid']=list(cen);first=hallfeet0.setdefault(k,cen);m['world_xy_drift']=(cen-first).length;assert m['actual_rays']==1681 and m['max_surface_gap']<.0001 and m['world_xy_drift']<1e-6;feet[k]=m
  rows.append({'f':f,'part':'Hall','cast':cast,'actual_stock_adjacent_original_interfaces':interfaces,'exact_prior_stage_meshes':len(env),'all_9_prior_assigned_landed_pages_world_exact':True,'same_phone_local_on_original_right_hand':True,'exact_parent_basis_and_inverse_unchanged':True,'max_float_local_delta':phone_delta,'previous_source_root_world':root0,'current_source_plant_world':mat(next(o for o in b.context.scene.objects if o.get('cast_id')=='TCH-DAVIS')),'feet':feet});continue
 # Same actual present-memory-present office architecture and stock supported geometry
 G=b.data.objects['Teacher Principal true consistent office'];env=setmesh(G);office_mem0=office_mem0 or env;assert env==office_mem0
 principal=next(o for o in b.context.scene.objects if o.get('cast_id')=='TCH-PRINCIPAL');seat=Solid(b.data.objects['Principal upholstered actual chair seat'],ev=True);torso=Solid(b.data.objects['Principal | Torso']);seat_xy=rect(seat.b[0][0]+.025,seat.b[0][1]-.025,seat.b[1][0]+.025,seat.b[1][1]-.025);hip=metrics(raygap(torso,seat,seat_xy));assert hip['min_surface_gap']>=-.0001 and hip['near_.012rays']>1500
 feet={}
 for k in ('Left Leg','Right Leg'):
  o=b.data.objects['Principal | '+k];w=Solid(b.data.objects['Principal under desk real planted sole footrest wedge '+k],ev=True);pts,cen=sole_points(o);m=metrics(raygap(Solid(o),w,pts));m['actual_original_sole_centroid']=list(cen);assert m['near_.012rays']>1500 and m['min_surface_gap']>=-.0001;feet[k]=m
 memory=1355<=f<1442;desk=Solid(b.data.objects['Principal walnut actual desktop'],ev=True);mug=b.data.objects['PROP-TCH-COFFEE-01 same physical white mug'];cup=Solid(b.data.objects['Original hollow ceramic white mug body'],ev=True);cupscale=list(mug.matrix_world.to_scale())
 if memory:
  assert mug.parent==G
  center=mug.matrix_world.translation;rr=.32*.78;gp=raygap(cup,desk,[(x,y) for x,y in rect(center.x-rr,center.x+rr,center.y-rr,center.y+rr) if (x-center.x)**2+(y-center.y)**2<(rr*.985)**2]);mu=metrics(gp);assert mu['min_surface_gap']>=-.0001 and mu['max_surface_gap']<.01
  davis={};floor=Solid(b.data.objects['Office deep red real carpet floor'],ev=True)
  for k in ('Left Leg','Right Leg'):
   o=b.data.objects['Davis | '+k];pt,c=sole_points(o);m=metrics(raygap(Solid(o),floor,pt));assert m['actual_rays']==1681 and abs(m['max_surface_gap'])<.001;davis[k]=m
  hands={}
  for k in ('Left Arm','Right Arm'):
   a=Solid(b.data.objects['Principal | '+k]);x0,x1=a.b[0];y0=max(a.b[1][0],desk.b[1][0]);y1=min(a.b[1][1],desk.b[1][1]);assert y1>y0
   m=metrics(raygap(a,desk,rect(x0+.008,x1-.008,y0+.002,y1-.002)));assert m['min_surface_gap']>=-.0001 and m['near_.012rays']>0;hands[k]=m
  h=b.data.objects['Davis | Head'];target=b.data.objects['Principal | Head'];eye=h.matrix_world@V((0,-.55,.10));crown=target.matrix_world@V((-.12,.23,.50));forward=(h.matrix_world.to_3x3()@V((0,-1,0))).normalized();to=(crown-eye).normalized();angle=math.degrees(math.acos(max(-1,min(1,forward.dot(to)))));hit=Solid(target).tree.ray_cast(eye,forward,6)[0]
  prop={'mug_identity':mug.get('prop_id'),'owner':'same physical desk remembered scene','true_cup_underside':mu,'source_mug_fixed_scale':cupscale,'desk_hand_true_near_surfaces':hands,'Davis_true_planted_soles':davis,'Davis_actual_head_forward_to_bald_crown_angle_deg':angle,'Davis_head_forward_ray_hit_actual_principal_head':list(hit) if hit is not None else None}
 else:
  arm=Solid(b.data.objects['Principal | Left Arm']);assert mug.parent==arm.ob and max(abs(x-y) for a,z in zip(mug.matrix_local,json.loads(b.context.scene['teacher_mug_grip_local'])) for x,y in zip(a,z))<1e-6
  hh=[]
  for q in mug.children_recursive:
   if q.type=='MESH' and 'handle segment' in q.name:
    h=Solid(q,ev=True);hh.append((min(arm.tree.find_nearest(x,100)[3] for x in h.v),h.depth(arm)[1]))
  prop={'mug_identity':mug.get('prop_id'),'owner':'same original left stock arm','same_parent_relative_grip':True,'sole_held_handle_nearest_actual_stock_surface':min(x[0] for x in hh),'intended_small_handle_grip_contact_depth':max(x[1] for x in hh),'cup_body_unrelated_stock_no_intersection':not (cup.overlap(arm) and cup.tree.overlap(arm.tree)),'source_mug_fixed_scale':cupscale};assert prop['cup_body_unrelated_stock_no_intersection']
 rows.append({'f':f,'part':'Office-memory' if memory else 'Office-present','cast':cast,'actual_stock_adjacent_original_interfaces':interfaces,'same_actual_office_mesh_world_state':len(env),'real_chair_under_hip_support':hip,'real_slanted_source_sole_footrest_support':feet,'prop':prop})
(O/'actual_packed_native_support_and_continuity.json').write_text(json.dumps(rows,indent=2));print('Actual all packed snapshots: original cast, same physical office hallway, same source narrative prop ownership and actual sole/chair/mug contact',len(rows),flush=True)
