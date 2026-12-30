"""Narrow native retake: baby swings warning board toward blue sleeve, uninterrupted wrist contact before/after cut."""
from pathlib import Path
import bpy as b,math,json,os
from mathutils import Vector as V,Quaternion as Q,Euler as E
from mathutils.bvhtree import BVHTree
s=b.context.scene;root=Path(os.environ.get('DAD_DIR',str(Path.cwd())));version=os.getenv('DAD_VER','V1');v2=version=='V2';c=s.camera;pl=b.data.objects['DS.back sign'];face=b.data.objects['DS.back sign face'];mom=b.data.objects['Mom'];bb=next(o for o in s.objects if o.type=='EMPTY' and o.name.split('.')[0]=='Baby' and o.parent is None);hand=next(o for o in bb.children_recursive if o.name.split('.')[0]=='Baby | Right Arm');arm=b.data.objects['Mom | Left Arm'];lo,hi=1360,1481;contact=1393 if v2 else 1392

def clamp(t):return min(1,max(0,t))
def ease(t):u=clamp(t);return u*u*(3-2*u)
def Vmid(p):return sum(p,V((0,0,0)))/len(p)
def palm():
 e=hand.evaluated_get(b.context.evaluated_depsgraph_get());z=[v.co.z for v in e.data.vertices];a=min(z)+.25*(max(z)-min(z));return Vmid([e.matrix_world@v.co for v in e.data.vertices if v.co.z<a])
def euc(o):return o.rotation_euler.copy()
def meshworld(o):
 t=o.evaluated_get(b.context.evaluated_depsgraph_get());return [t.matrix_world@v.co for v in t.data.vertices]
def clear(o,fr,to,props):
 for fc in o.animation_data.action.fcurves:
  if fc.data_path not in props:continue
  for p in list(fc.keyframe_points)[::-1]:
   if fr<=p.co.x<=to:fc.keyframe_points.remove(p)
def ins(o,prop,g):o.keyframe_insert(data_path=prop,frame=g+1,group='DS contact retake')

donor={}
for g in range(lo-1,hi+2):
 s.frame_set(g+1);donor[g]=(pl.rotation_euler.to_quaternion(),palm(),mom.location.copy(),euc(mom),c.location.copy(),euc(c),Vmid(meshworld(arm)))
# Keep source-of-truth guards bracketing retake, never letting a new curve propagate into neighboring shots.
for oo,paths,st,en in [(pl,['rotation_euler','location'],lo,hi),(mom,['rotation_euler','location'],lo,1428),(c,['rotation_euler','location'],lo,1405)]:
 for g in [st-1,en+1]:
  s.frame_set(g+1)
  for pp in paths:ins(oo,pp,g)
 clear(oo,st+1,en+1,paths)
startq=donor[lo-1][0];G=donor[contact][1];target=donor[contact][6]+V((.14,-.035,.12));main=V((0,0,1)).rotation_difference((target-G).normalized());follow=Q(V((0,1,0)),math.radians(-11 if not v2 else -14))@main;wind=E((math.radians(-4), math.radians(9 if not v2 else 13), math.radians(-4)),'XYZ').to_quaternion();neutral=E((math.radians(-4),math.radians(-17),math.radians(-6)),'XYZ').to_quaternion()
# Prevent sign font ever driving the actor, and check orientation/physical board contact against evaluated original mesh.
for g in range(lo,hi+1):
 oldq,p,mp,mr,cp,cr,armpos=donor[g]
 if g<1376:q=startq.slerp(wind,ease((g-lo)/(1375-lo)))
 elif g<=contact:q=wind.slerp(main,ease((g-1376)/(contact-1376)))
 elif g<1404:q=main.slerp(follow,ease((g-contact)/(1403-contact)))
 elif g<1421:q=follow
 else:q=follow.slerp(neutral,ease((g-1421)/30))
 # Relative to actual blue outer sleeve, not global right or actor forward.
 pl.rotation_euler=q.to_euler('XYZ');pl.location=p-q@V((0,0,.34));ins(pl,'rotation_euler',g);ins(pl,'location',g)
 if g<=1428:
  r=ease((g-contact)/10)*(1-ease((g-1413)/15));mom.location=mp+V((-.72*r,-.18*r,.18*r));mom.rotation_euler=E((mr.x+math.radians(7)*r,mr.y-math.radians(14)*r,mr.z-math.radians(6)*r),'XYZ');ins(mom,'location',g);ins(mom,'rotation_euler',g)
 if g<=1405:
  u=(g-lo)/45;tt=ease((g-1375)/24);aim=V((181.15-.28*tt,.49,2.9));angle=V((.26 if not v2 else .43,-1,.19 if not v2 else .12)).normalized();dist=13.2+.34*tt if not v2 else 13.1-.38*tt;
  c.location=aim+angle*dist;c.rotation_euler=(aim-c.location).to_track_quat('-Z','Y').to_euler();ins(c,'location',g);ins(c,'rotation_euler',g)
for oo in (pl,mom,c):
 for fc in oo.animation_data.action.fcurves:
  for k in fc.keyframe_points:
   if lo<=int(k.co.x)<=hi+2:k.interpolation='CONSTANT' if int(k.co.x) in [lo,1406,1482] else 'LINEAR'
rows=[]
for g in [1359,1360,1375,1380,1386,1390,1392,1393,1395,1400,1405,1406,1412,1420,1438,1481]:
 s.frame_set(g+1);b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get();P=pl.evaluated_get(dg).matrix_world;bp=face.evaluated_get(dg);board=BVHTree.FromPolygons([bp.matrix_world@v.co for v in bp.data.vertices],[list(y.vertices) for y in bp.data.polygons]); sleeve=meshworld(arm);dist=min(board.find_nearest(v)[3] for v in sleeve);rows.append({'ordinal':g,'wrist_error_native':round((P@V((0,0,.34))-palm()).length,5),'blue_sleeve_to_board_vertex':round(dist,5),'face_center':list(bp.matrix_world.translation),'arm_center':list(Vmid(sleeve))})
assert max(r['wrist_error_native'] for r in rows if r['ordinal']>=lo)<.001 and min(r['blue_sleeve_to_board_vertex'] for r in rows if 1386<=r['ordinal']<=1395)<.30,rows
(root/'qa'/('R7-impact-'+version+'.json')).write_text(json.dumps(rows,indent=2));s.frame_set(1);b.context.preferences.filepaths.save_version=0;dst=Path(os.environ.get('DAD_PATCH_OUT',str(root/'out'/('DAD_STRENGTH_'+version+'.blend'))));b.ops.wm.save_as_mainfile(filepath=str(dst.resolve()),compress=True,relative_remap=False);print('CORRECTED IMPACT',version,contact,'nearest',min(r['blue_sleeve_to_board_vertex'] for r in rows),'maxgrip',max(r['wrist_error_native'] for r in rows if r['ordinal']>=lo),dst)
