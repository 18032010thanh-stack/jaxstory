"""No-render loaded native dimensional witness / defect triage, not automatic QA."""
import hashlib,json,math,sys
from pathlib import Path
import bpy as b
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector as V
S=b.context.scene
out=Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else Path('preflight.json')
def role(name):return S.objects.get(name)
def vis(o):
  return not o.hide_render
def world(o):
  return o.matrix_world.translation
def vec(o):return tuple(round(float(v),5) for v in o)
def size(o):return tuple(round(float(v),5) for v in o.dimensions)
def extrema(ob):
  pts=[ob.matrix_world@V(q) for q in ob.bound_box]
  return [min(q.z for q in pts),max(q.z for q in pts)]
R=role('Redhead');D=role('DAD | R6')
B=role('Brother_Shield');T=role('Banana vendor truck')
markers=sorted((m.frame,m.camera.name) for m in S.timeline_markers if m.camera)
assert 3<=len(markers)<=35 and 1<=S.frame_start<=S.frame_end<=1458
pivots=['Head','Left Arm','Right Arm','Left Leg','Right Leg','Torso']
actors=[D,R,B,role('Baby_Sister'),role('Karen_Blue'),role('Banana_Seller')]
dom={
  '01A':['DadTank'],'01B':['DadTank'],'01C':['DadTank'],'01D':['DadTank'],'01E':['Redhead'],
  '02A':['DadTank','Redhead'],'02B':['DadTank','Redhead'],'02C':['DadTank'],
  '02D':['Brother_Shield'],'02E':['Redhead'],'02F':['Brother_Shield'],
  '02G':['Karen_Blue'],'02H':['Karen_Blue','DadTank'],'02I':['DadTank','Redhead'],
  '03A':['Baby_Sister'],'03B':['Baby_Sister'],'03C':['Karen_Blue'],
  '04A':[],'04B':['DadTank'],'04C':['DadTank'],'04D':['DadTank'],'04E':[],
  '05A':[],'05B':['Karen_Blue'],'05C':['DadTank','Baby_Sister'],'05D':['Karen_Blue'],'05E':['DadTank'],
  '05F':['Baby_Sister','Banana_Seller'],'06A':['Karen_Blue'],'06B':['Karen_Blue','DadTank'],
  '06C':['Karen_Blue','DadTank'],'06D':['Karen_Blue'],'06E':['DadTank'],
  '06F':['DadTank','Karen_Blue'],'06G':['Redhead','DadTank'],
}
def palm(o,side):
  if o==D:
    pb=o.pose.bones[side+' Hand']
    return o.matrix_world@pb.matrix@V((.261 if side=='Left' else -.261,.27,-.027))
  q=role(o.name+' | '+side+' Arm')
  return q.matrix_world@V((0,-.42,-.82))
def proj(C,p):return vec(world_to_camera_view(S,C,p))
def A(name):return next(x for x in actors if x['family_actor_id']==name)
rows=[]
ranges=[]
frames=sorted(set([1,1458]+[i for x,(f,n) in enumerate(markers) for i in (f,max(1,f-1),((markers[x+1][0] if x<len(markers)-1 else 1459)+f)//2)]+[int(round(t*30))+1 for t in [.42,1.03,1.4,1.66,2.31,2.60,3.08,3.66,4.7,7.55,8.3,10.45,11.36,12.39,16,17.4,20.69,22.84,23.41,24.4,27.56,28.78,29.13,29.73,30.10,30.69,32.62,35.59,39.54,43.23,43.41,44.68,45.33,46.84,48.5]]))
frames=[f for f in frames if S.frame_start<=f<=S.frame_end]
for f in frames:
  S.frame_set(f)
  deps=b.context.evaluated_depsgraph_get()
  c=S.camera
  key=c.name.split()[0]
  rec={'f':f,'sec':round((f-1)/30,5),'camera':c.name,'primary':{},'contacts':{},'flags':[]}
  for n in dom[key]:
    o=A(n)
    if o.hide_render: rec['flags'].append(n+':primary_hidden')
    h=role('R6 | Head') if o==D else role(o.name+' | Head')
    hpos=h.matrix_world@V((0,-.32,0))
    uv=proj(c,hpos);delta=hpos-world(c)
    ray_origin=world(c).copy(); ray_vector=delta.normalized()
    length=delta.length+.001
    hit=S.ray_cast(deps,ray_origin,ray_vector,distance=length)
    for unused in range(30):
        if not hit[0] or not hit[4].hide_render:break
        new=hit[1]+ray_vector*.0003
        length-=(new-ray_origin).length;ray_origin=new
        if length<.0003:
            hit=(False,None,None,None,None,None);break
        hit=S.ray_cast(deps,ray_origin,ray_vector,distance=length)
    if not all(.035<q<.965 for q in uv[:2]) or uv[2]<.35:rec['flags'].append(n+':primary_face_outside')
    outside=not all(.035<q<.965 for q in uv[:2])
    hit_nm=hit[4].name if hit[0] else None
    if not outside and vis(o) and hit_nm and not (hit_nm==h.name or hit_nm in {z.name for z in o.children_recursive}):
      rec['flags'].append(n+':primary_face_occluded_by:'+hit_nm)
    feet=[role(z+' | sculpt' if o==D else o.name+' | '+z) for z in ('Left Leg','Right Leg')]
    bb=min(extrema(q)[0] for q in feet)
    rec['primary'][n]={'root':vec(world(o)),'head_uv_depth':uv,'head_ray_first_hit':hit_nm,'sole_bbox_min_z':bb,
                       'misc':o.get('canonical_misc')}
  if key in ('01A','01B'):
    h=role('Fridge lower functional pull')
    rec['contacts']['grip_fridge']=round((palm(D,'Right')-world(h)).length,4)
  if key=='01C':
    br=role('Single real blue toothbrush')
    rec['contacts']['brush_grip']=round((palm(D,'Right')-world(br)).length,4)
  if key in ('01D','03A','03B'):
    ob=D if key=='01D' else role('Baby_Sister')
    sg=role('One physical reversible family placard')
    rec['contacts']['wood_sign_owned_grip']=round((world(sg)-palm(ob,'Left')).length,4)
  if key=='04D':
    g=role('Vehicle chassis')
    z=extrema(g)[0]
    rec['contacts']['truck_underside_world_z']=z
    rec['contacts']['truck_lhand_dz']=round(palm(D,'Left').z-z,4)
    rec['contacts']['truck_rhand_dz']=round(palm(D,'Right').z-z,4)
    rec['contacts']['truck_palm_span']=round((palm(D,'Left')-palm(D,'Right')).length,4)
  if key=='06C':
    rec['contacts']['karen_fist_to_dad_chest']=round((palm(role('Karen_Blue'),'Right')-world(role('Torso | sculpt'))).length,4)
  rows.append(rec)
j={"method":"actual_reopened_blender_numeric_sample","status":"NO_RENDER_NOT_APPROVED",
   "native_sha256":hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),"actual_checked_frames":len(rows),
   "cast":{o['family_actor_id']:{'root':o.name,'has_rig':o.type=='ARMATURE','scale':vec(o.scale)} for o in actors}, "cameras":len(markers),"source_actual_frozen_range":[S.frame_start-1,S.frame_end-1], "rows":rows}
out.write_text(json.dumps(j,indent=2)+'\n')
counts={}
for r in rows:
  for x in r['flags']:
    counts[x]=counts.get(x,0)+1
print('True reopened scene numeric measurements',len(rows),len(markers),'sensor defects',counts)
