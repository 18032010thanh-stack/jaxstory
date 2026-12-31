import os
import bpy as B, math,json
from pathlib import Path
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;D=B.data.objects['DAD | R6'];Son=B.data.objects['Son'];gr=B.data.objects['DS.fridge grip'];brush=B.data.objects['DS.brush handle'];L=B.data.objects['R14.weak sculpt Left Hand'];R=B.data.objects['R14.weak sculpt Right Hand'];sg=B.data.objects['DS.help sign']
def geom(o):
 d=B.context.evaluated_depsgraph_get();e=o.evaluated_get(d);m=e.to_mesh();q=[e.matrix_world@v.co for v in m.vertices];f=[p.vertices[:] for p in m.polygons];e.to_mesh_clear();return q,f
def cent(o):q,_=geom(o);return sum(q,V((0,0,0)))/len(q)
def aim(pb,hand,target):
 inv=D.matrix_world.inverted();p=pb.head.copy();current=inv@cent(hand)-p;want=inv@V(target)-p
 if current.length<.001 or want.length<.001:return
 q=current.rotation_difference(want);pb.matrix=Matrix.Translation(p)@q.to_matrix().to_4x4()@Matrix.Translation(-p)@pb.matrix;pb.keyframe_insert(data_path='rotation_quaternion',frame=s.frame_current);B.context.view_layer.update()
def dirbone(pb,v):
 inv=D.matrix_world.to_quaternion().inverted();q=(pb.tail-pb.head).rotation_difference(inv@V(v));p=pb.head.copy();pb.matrix=Matrix.Translation(p)@q.to_matrix().to_4x4()@Matrix.Translation(-p)@pb.matrix;pb.keyframe_insert(data_path='rotation_quaternion',frame=s.frame_current);B.context.view_layer.update()
def rotate(pb,axis,ang):
 a=D.matrix_world.to_quaternion().inverted()@V(axis);p=pb.head.copy();pb.matrix=Matrix.Translation(p)@Matrix.Rotation(ang,4,a)@Matrix.Translation(-p)@pb.matrix;pb.keyframe_insert(data_path='rotation_quaternion',frame=s.frame_current);B.context.view_layer.update()
def ground(t=.02):
 z=[]
 for o in D.children_recursive:
  if o.type=='MESH' and not o.hide_render:
   q,_=geom(o);z.extend(p.z for p in q)
 if z:
  D.location.z+=t-min(z);D.keyframe_insert(data_path='location',frame=s.frame_current);B.context.view_layer.update()
def mj(t):t=max(0,min(1,t));return t*t*(3-2*t)
def bonecap(o,n):return D.matrix_world@D.pose.bones[n].head
# Source Dad pre-banana weak surface smooth thin; preserve canonical original raw meshes & rest rig.
for ob in D.children_recursive:
 if ob.name.startswith('R14.weak sculpt') and ('Torso' in ob.name or 'Arm' in ob.name):
  m=ob.modifiers.new('source lean variant soft shape','SMOOTH');m.factor=.53;m.iterations=12 if 'Torso' in ob.name else 8
# Rebuild source actions at actual integer source clock, not broad interpolated generic motion. 
# Source g50..72 holds fridge with right hand; left loose arm points back/down, only reaches upward after g78.
for f in range(50,106):
 s.frame_set(f+1);B.context.view_layer.update();u=mj((f-75)/10);ya=math.radians(103)
 D.rotation_euler=(0,0,ya);D.keyframe_insert(data_path='rotation_euler',frame=f+1)
 if f<76:
  pr=D.pose.bones['Right Arm'];tar=cent(gr);tar.x-=.08;tar.y-=.065;tar.z=max(tar.z-.5,min(tar.z+.5,cent(R).z))
  for n in range(3):
   aim(pr,R,tar);diff=tar-cent(R);D.location.x+=diff.x*.88;D.location.y+=diff.y*.88;B.context.view_layer.update()
  p=bonecap(D,'Left Arm');aim(D.pose.bones['Left Arm'],L,p+V((-1.96,.17,.28)))
 else:
  # His feet swing out toward fridge and he drops to seated support by f84; then hands still stretch upward.
  fwd=V((math.sin(ya),-math.cos(ya),0));D.location.x=-1.15-.12*u;D.location.y=-.45;D.location.z=.72-2.10*u;D.keyframe_insert(data_path='location',frame=f+1);B.context.view_layer.update()
  for name in ['Left Leg','Right Leg']:dirbone(D.pose.bones[name],fwd*(2.8*u)+V((0,0,-2.7*(1-u)-.32)))
  p=bonecap(D,'Right Arm');q=bonecap(D,'Left Arm');aim(D.pose.bones['Right Arm'],R,p+fwd*2.4+V((0,0,1.72)));aim(D.pose.bones['Left Arm'],L,q+fwd*2.2+V((0,0,1.55)))
  ground(.015)
 D.keyframe_insert(data_path='location',frame=f+1)
# Source brush scene: grips the actual small brush with near hand, leans backward as the weight proves impossible.
proof=[]
for f in range(106,168):
 s.frame_set(f+1);B.context.view_layer.update();u=mj((f-142)/25);ya=math.radians(-74);D.rotation_euler.z=ya;D.keyframe_insert(data_path='rotation_euler',frame=f+1);B.context.view_layer.update()
 axis=(math.cos(ya),math.sin(ya),0);rotate(D.pose.bones['Torso'],axis,math.radians(-9-22*u))
 # Body leans away from tiny prop, actual native hand keeps gripping; use constrained world-X/Y body adjustment.
 q=cent(brush);q.z+=.09;q.x+=.14
 for n in range(3):
  aim(D.pose.bones['Left Arm'],L,q);diff=q-cent(L)
  D.location.x+=max(-.23,min(.23,diff.x))*.72;D.location.y+=max(-.23,min(.23,diff.y))*.72;B.context.view_layer.update()
 p=bonecap(D,'Right Arm');aim(D.pose.bones['Right Arm'],R,p+V((-.7,.13,-2.7)));D.keyframe_insert(data_path='location',frame=f+1);ground(.018);proof.append({'ordinal':f,'brush_to_palm_center':(cent(brush)-cent(L)).length,'body_lean_phase':u})
# HELP stage camera in front; sofa outside true horizontal fall corridor. Preserve source continuous room.
so=B.data.objects.get('DS.sofa')
if so:so.location.x=72.5;so.location.y=3.4
for f in range(168,236):
 s.frame_set(f+1);u=mj((f-192)/18);theta=math.radians(-80*u);D.location=(80.0-.14*u,-1.15-2.23*u,.72);D.rotation_euler=(theta,0,-.09);D.keyframe_insert(data_path='location',frame=f+1);D.keyframe_insert(data_path='rotation_euler',frame=f+1);B.context.view_layer.update()
 # Source initial arms are spread; at f192..204 they raise while falling, after g210 lie extended upward.
 lp=bonecap(D,'Left Arm');rp=bonecap(D,'Right Arm');lift=mj((f-185)/14)
 if f<204:aim(D.pose.bones['Left Arm'],L,lp+V((-2.42*(1-lift)-.20*lift,.07,.20+2.1*lift)));aim(D.pose.bones['Right Arm'],R,rp+V((1.67,.07,-1.10+3.1*lift)))
 else:aim(D.pose.bones['Left Arm'],L,lp+V((-.40,.44,2.68)));aim(D.pose.bones['Right Arm'],R,rp+V((.48,.30,2.48)))
 ground(.02+(.12*math.sin(math.pi*u) if f<210 else 0))
 # Hold actual pole from rendered hand, then orient backward with the source fall; not static floating sign.
 sg.rotation_euler=(math.radians(-50*u),0,math.radians(8*u));q=sg.rotation_euler.to_matrix()@V((0,0,.24));sg.location=cent(L)-q;sg.keyframe_insert(data_path='location',frame=f+1);sg.keyframe_insert(data_path='rotation_euler',frame=f+1)
# Son (correct original R6 base 2.76) opens then turns front and gestures in source. Stay on camera side of open door.
# A reach phase tracks current handle with native pivot and its actual evaluated arm distal face; release before speaking.
def emp(side):return next(x for x in Son.children if x.type=='EMPTY' and (side+' Arm') in x.name)
def handmesh(side):return B.data.objects['Son | '+side+' Arm']
def palm(side):
 o=emp(side);h=handmesh(side);g,_=geom(h);p=o.matrix_world.translation;v=sorted(g,key=lambda q:(q-p).length,reverse=True)[:max(1,len(g)//4)];return sum(v,V((0,0,0)))/len(v)
def aim_son(side,tar):
 o=emp(side);p=o.matrix_world.translation.copy();a=palm(side)-p;b=V(tar)-p
 if a.length>.01 and b.length>.01:o.matrix_world=Matrix.Translation(p)@a.rotation_difference(b).to_matrix().to_4x4()@Matrix.Translation(-p)@o.matrix_world;o.keyframe_insert(data_path='rotation_quaternion',frame=s.frame_current);B.context.view_layer.update()
for f in range(236,297):
 s.frame_set(f+1);u=mj((f-236)/22);turn=mj((f-260)/10);Son.location=(4.62+.61*u,-1.2-2.42*u,2.76);Son.rotation_euler.z=math.radians(-78)*(1-turn);Son.keyframe_insert(data_path='location',frame=f+1);Son.keyframe_insert(data_path='rotation_euler',frame=f+1);B.context.view_layer.update()
 if f<260:
  aim_son('Left',cent(gr))
  p=emp('Right').matrix_world.translation;aim_son('Right',p+V((.27,.10,-1.52)))
 else:
  p=emp('Left').matrix_world.translation;q=emp('Right').matrix_world.translation;aim_son('Left',p+V((-1.36,-.45,.6+.3*turn)));aim_son('Right',q+V((1.21,-.42,.55+.39*turn)))
# Source Karen hairstyle is short pale bob; reuse same native hair mesh copies with shorter shape, original raw hair retained
# hidden as reference. No face rig/Misc change, no per-shot silhouette edits.
W=B.data.objects['Mom'];palette=B.data.materials.get('R14.Karen pale blond')
for ob in list(W.children_recursive):
 if ob.type!='MESH' or not ob.name.startswith('Mom hair'):continue
 src=ob;new=ob.copy();new.data=ob.data.copy();new.name='R14 Karen source bob '+ob.name[11:];s.collection.objects.link(new);src.hide_render=True
 for p in new.data.vertices:
  if p.co.z<.08:p.co.z=.08+(p.co.z-.08)*.57
  if 'fringe' in ob.name:
   p.co.x+=.16*(.76-p.co.z);p.co.z+=.045
  if 'curtain' in ob.name:p.co.y*=.86
 if palette:
  new.data.materials.clear();new.data.materials.append(palette)
 new.hide_render=False
s.frame_set(25);B.context.preferences.filepaths.save_version=0;B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14M.blend'),compress=True,relative_remap=False);(P/'qa/R14M_brush_motion.json').write_text(json.dumps(proof,indent=2))

