import bpy as B, math,json,os
from pathlib import Path
from mathutils import Vector as V, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;D=B.data.objects['DAD | R6'];C=s.camera;gr=B.data.objects['DS.fridge grip'];brush=B.data.objects['DS.brush handle'];L=B.data.objects['R14.weak sculpt Left Hand'];R=B.data.objects['R14.weak sculpt Right Hand'];sg=B.data.objects['DS.help sign'];pb=D.pose.bones
cm={}
for o in (L,R,brush,gr):cm[o.name]=sum((v.co for v in o.data.vertices),V((0,0,0)))/len(o.data.vertices)
def centre(o):return o.matrix_world@cm[o.name]
def update():B.context.view_layer.update()
def rotate(b,world_axis,a):
 if abs(a)<1e-6:return
 axis=D.matrix_world.to_quaternion().inverted()@V(world_axis);p=b.head.copy();b.matrix=Matrix.Translation(p)@Matrix.Rotation(a,4,axis)@Matrix.Translation(-p)@b.matrix;update()
def aim(b,o,t):
 inv=D.matrix_world.inverted();p=b.head.copy();a=inv@centre(o)-p;d=inv@V(t)-p
 if a.length>.0001 and d.length>.0001:b.matrix=Matrix.Translation(p)@a.rotation_difference(d).to_matrix().to_4x4()@Matrix.Translation(-p)@b.matrix;update()
def direction(b,w):
 a=b.tail-b.head;d=D.matrix_world.to_quaternion().inverted()@V(w)
 if a.length>.001 and d.length>.001:
  p=b.head.copy();b.matrix=Matrix.Translation(p)@a.rotation_difference(d).to_matrix().to_4x4()@Matrix.Translation(-p)@b.matrix;update()
def shoulder(n):return D.matrix_world@pb[n+' Arm'].head
legs=[B.data.objects['R14.weak slim Left leg display'],B.data.objects['R14.weak slim Right leg display']]
def physical_parts(allbody=False):return [o for o in D.children_recursive if o.type=='MESH' and not o.hide_render] if allbody else legs
def floor(allbody=False):
 z=10000
 for o in physical_parts(allbody):
  m=o.matrix_world;z=min(z,min((m@v.co).z for v in o.data.vertices))
 D.location.z+=.025-z;update();return z
def smooth(u):u=min(1,max(0,u));return u*u*(3-2*u)
def start(f,loc,yaw,rootpitch=0,torlean=0,headlean=0):
 s.frame_set(f+1);D.location=loc;D.rotation_euler=(rootpitch,0,yaw)
 for n in ('Root','Torso','Head','Left Arm','Right Arm','Left Hand','Right Hand','Left Leg','Right Leg'):
  pb[n].rotation_quaternion=(1,0,0,0)
 update();fw=D.matrix_world.to_quaternion()@V((0,-1,0));flat=V((fw.x,fw.y,0)).normalized();axis=V((0,0,1)).cross(flat).normalized()
 if torlean:rotate(pb['Torso'],axis,torlean)
 if headlean:rotate(pb['Head'],axis,headlean)
 return flat,axis
def key():
 D.keyframe_insert('location',frame=s.frame_current);D.keyframe_insert('rotation_euler',frame=s.frame_current)
 for n in ('Root','Torso','Head','Left Arm','Right Arm','Left Hand','Right Hand','Left Leg','Right Leg'):
  pb[n].keyframe_insert('rotation_quaternion',frame=s.frame_current)
def exact(o):
 e=o.evaluated_get(B.context.evaluated_depsgraph_get());m=e.to_mesh();a=[e.matrix_world@v.co for v in m.vertices];f=[p.vertices[:] for p in m.polygons];e.to_mesh_clear();return a,f
def surface(a,b):
 v,_=exact(a);q,f=exact(b);tree=BVHTree.FromPolygons(q,f);return min(tree.find_nearest(p)[3] for p in v)
# Physical V10 full review found only early HELP text clipped left. Keep source primary actual left hand and rigid board/pole.
# Foreground source arm reaches toward lens rather than out of frame, ending at exactly same overhead arm trajectory.
tor=B.data.objects['R14.weak sculpt Torso'];arm=B.data.objects['R14.weak sculpt Left Arm'];o=B.data.objects['DS.weak cloth shoulder Left Arm'];pole=B.data.objects['DS.help sign pole']
def tree(o):
 v,f=exact(o);return BVHTree.FromPolygons(v,f)
rec=[]
for f in range(168,198):
 s.frame_set(f+1);update();a=smooth((f-186)/12);u=smooth((f-194)/16)
 if u>0:
  rec.append({'ordinal':f,'unchanged_V10_overhead':True});continue
 sh=shoulder('Left');t=sh+V((-.50,-3.05,.55)).lerp(V((-.12,-.04,3.80)),a);aim(pb['Left Arm'],L,t)
 p=centre(L);g=1.23+2*a;sg.location=p-sg.rotation_euler.to_matrix()@V((0,0,g));sg.keyframe_insert('location',frame=f+1);pb['Left Arm'].keyframe_insert('rotation_quaternion',frame=f+1);update()
 A=tree(arm);T=tree(tor);h=shoulder('Left');p=A.find_nearest(h)[0];q=T.find_nearest(p)[0];d=p-q;mid=(p+q)*.5
 if d.length<.001:d=V((1,0,0))
 o.matrix_world=Matrix.Translation(mid)@d.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((.25,.25,d.length*.5+.19,1));update();o.keyframe_insert('location',frame=f+1);o.keyframe_insert('rotation_euler',frame=f+1);o.keyframe_insert('scale',frame=f+1)
 rec.append({'ordinal':f,'left_actual_pole_grip_gap':(centre(L)-sg.matrix_world@V((0,0,g))).length,'surface_gap':surface(L,pole)})
s.frame_set(181);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14V11_S01.blend'),compress=True,relative_remap=False);(P/'qa/R14V11_S01_early_sign_contact.json').write_text(json.dumps(rec,indent=2))
