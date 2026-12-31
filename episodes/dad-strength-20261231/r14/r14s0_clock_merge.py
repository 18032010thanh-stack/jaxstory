import os
import bpy as B,math,json,os
from pathlib import Path
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;Son=B.data.objects['Son'];door=B.data.objects['DS.opening fridge door'];gr=B.data.objects['DS.fridge grip'];C=s.camera
# Source g236-242 closed, g244 starts, g248 panel near edge-on, g254 fully open, back-facing pause through g260;
# source g266 profile, g276 final worried pose. No global speed change. Original accepted g276 and later keys untouched.
s.frame_set(277);finalangle=door.rotation_euler.z
s.frame_set(272);posend=Son.location.copy();rotend=Son.rotation_euler.copy();camend=(C.location.copy(),C.rotation_euler.copy(),C.data.lens)
for fc in door.animation_data.action.fcurves:
 if fc.data_path=='rotation_euler' and fc.array_index==2:
  for p in list(fc.keyframe_points)[::-1]:
   if 237<=p.co.x<272:fc.keyframe_points.remove(p)
for f,a in [(236,0),(243,0),(245,-.32),(248,-1.40),(251,-1.71),(254,finalangle),(260,finalangle),(270,finalangle)]:
 s.frame_set(f+1);door.rotation_euler.z=a;door.keyframe_insert('rotation_euler',index=2,frame=f+1)
for fc in door.animation_data.action.fcurves:
 if fc.data_path=='rotation_euler' and fc.array_index==2:
  for p in fc.keyframe_points:
   if 237<=p.co.x<272:p.interpolation='LINEAR'
def exact(ob):
 e=ob.evaluated_get(B.context.evaluated_depsgraph_get());m=e.to_mesh();q=[e.matrix_world@v.co for v in m.vertices];f=[p.vertices[:] for p in m.polygons];e.to_mesh_clear();return q,f
def ctr(ob):q,_=exact(ob);return sum(q,V((0,0,0)))/len(q)
def ep(name):return next(o for o in Son.children if o.type=='EMPTY' and name+' Arm' in o.name)
def pm(name):
 o=ep(name);a,_=exact(B.data.objects['Son | '+name+' Arm']);p=o.matrix_world.translation;q=sorted(a,key=lambda v:(v-p).length,reverse=True)[:max(1,len(a)//3)];return sum(q,V((0,0,0)))/len(q)
def aim(name,t):
 o=ep(name);p=o.matrix_world.translation.copy();a=pm(name)-p;b=V(t)-p
 if a.length>.01 and b.length>.01:o.matrix_world=Matrix.Translation(p)@a.rotation_difference(b).to_matrix().to_4x4()@Matrix.Translation(-p)@o.matrix_world;o.keyframe_insert('rotation_quaternion',frame=s.frame_current);B.context.view_layer.update()
# Save the exact previously accepted final-arm quaternions for smooth approach, not generating a new accept pose.
s.frame_set(272);qend={name:ep(name).rotation_quaternion.copy() for name in ['Left','Right']};rec=[]
for f in range(236,272):
 s.frame_set(f+1);u=max(0,min(1,(f-247)/7));u=u*u*(3-2*u);v=max(0,min(1,(f-260)/11));v=v*v*(3-2*v)
 Son.location=V((5.68-.63*u,-1.17-2.53*u,2.76));Son.rotation_euler.z=-math.pi*(1-v);Son.keyframe_insert('location',frame=f+1);Son.keyframe_insert('rotation_euler',frame=f+1);B.context.view_layer.update()
 # At first, source shows his back and one arm reaching at the low end of physical handle. Other arm extends outward.
 pa=ep('Left').matrix_world.translation.copy();pr=ep('Right').matrix_world.translation.copy()
 if f<=246:
  t=ctr(gr);t.z-=.54;t.y-=.07;aim('Right',t);aim('Left',pa+V((.85,.30,.10)))
  a,_=exact(B.data.objects['Son | Right Arm']);vv,ff=exact(gr);tree=BVHTree.FromPolygons(vv,ff);gap=min(tree.find_nearest(z)[3] for z in a);reach=(pm('Right')-t).length;rec.append({'ordinal':f,'actual_handle_surface_gap':gap,'right_distal_to_lower_handle':reach})
 else:
  fr=Son.matrix_world.to_quaternion()@V((0,-1,0));ri=Son.matrix_world.to_quaternion()@V((1,0,0));aim('Right',pr+ri*.55+fr*.80+V((0,0,-.22)));aim('Left',pa-ri*.76+V((0,0,.05)))
  if f>=261:
   for name in ['Left','Right']:
    o=ep(name);o.rotation_quaternion=o.rotation_quaternion.slerp(qend[name],v);o.keyframe_insert('rotation_quaternion',frame=f+1)
# Do not move the source's camera at every body key. Static source back-view holds, then blends to exact accepted camera.
s.frame_set(261);pos0=V((3.9,-12.1,4.5));rot0=(V((4.2,-.2,4.0))-pos0).to_track_quat('-Z','Y').to_euler();keys=[(236,pos0,rot0,25),(260,pos0,rot0,25),(271,*camend)]
for fc in C.animation_data.action.fcurves:
 if fc.data_path in ('location','rotation_euler'):
  for p in list(fc.keyframe_points)[::-1]:
   if 237<=p.co.x<272:fc.keyframe_points.remove(p)
for fc in C.data.animation_data.action.fcurves:
 if fc.data_path=='lens':
  for p in list(fc.keyframe_points)[::-1]:
   if 237<=p.co.x<272:fc.keyframe_points.remove(p)
for f,p,r,mm in keys:C.location=p;C.rotation_euler=r;C.data.lens=mm;C.keyframe_insert('location',frame=f+1);C.keyframe_insert('rotation_euler',frame=f+1);C.data.keyframe_insert('lens',frame=f+1)
for a in [C.animation_data.action,C.data.animation_data.action]:
 for fc in a.fcurves:
  for p in fc.keyframe_points:
   if 237<=p.co.x<=272:p.interpolation='LINEAR'
s.frame_set(277);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/os.getenv('DAD_R14R_NATIVE','native/V1_ART_R14S0.blend')),compress=True,relative_remap=False);(P/'qa/R14S0_timing.json').write_text(json.dumps({'source_frames':{'closed':[236,243],'rapid_open':[244,254],'back_facing_pause':[254,260],'turn':[261,271],'accepted_final':[276,296]},'physical_hand_samples':rec},indent=2))
