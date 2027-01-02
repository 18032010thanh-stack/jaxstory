"""Resolve actual two-hand pillow grip, germ/sole contacts and family-wide sightlines; source-native poses retained."""
import math,bpy as b
from mathutils import Vector,Matrix
from pathlib import Path
s=b.context.scene;o=s.objects;G=o['SICK original callback germ'];pa=o['Dad cotton pillow grip'];C=s.camera;so=o['S1 soft cream sole']
def setk(ob,p,f,v):setattr(ob,p,v);ob.keyframe_insert(p,frame=f)
def grip(n,d):
 x=o[n].evaluated_get(d);m=x.to_mesh()
 try:
  v=[x.matrix_world@p.co for p in m.vertices];zlo=min(q.z for q in v);zhi=max(q.z for q in v);targetz=zlo+.18*(zhi-zlo);sel=[q for q in v if q.z<zlo+.39*(zhi-zlo)];miny=min(q.y for q in sel);return min(sel,key=lambda p:abs(p.z-targetz)*1.1+abs(p.y-miny)*.96)
 finally:x.to_mesh_clear()
for n in range(184):
 f=n+1;s.frame_set(f);d=b.context.evaluated_depsgraph_get()
 if n<32:
  # World approach/recoil travels with original hand. Two deliberate swats, not continuous contact.
  beat=7 if n<15 else 23;sign=1 if beat==23 else -1;delta=n-beat;U=(so.matrix_world.to_quaternion()@Vector((sign,0,0))).normalized();sgn=1 if delta<0 else -1;goal=so.matrix_world@Vector((sign*.82,0,0));push=U*(.50+.42*abs(delta));p=goal+push+Vector((0,-.07*abs(delta),.040*delta*delta));setk(G,'location',f,p)
 if n>=32:
  for name,xx,yy in [('Brother',-1.70,-4.30),('BabySister',3.15,-.66)]:
   ob=o[name];p=ob.location.copy();p.x=xx;p.y=yy;setk(ob,'location',f,p)
   if name=='Brother':setk(ob,'rotation_euler',f,(0,0,math.radians(18)))
 if 61<=n<=102:setk(C.data,'lens',f,21.5)
 if 61<=n<=140:
  l,r=grip('Left Arm | sculpt',d),grip('Right Arm | sculpt',d);dx=(r-l).normalized();up=Vector((0,0,1));Y=up.cross(dx).normalized();Z=dx.cross(Y).normalized();Q=Matrix((dx,Y,Z)).transposed().to_quaternion();pa.rotation_mode='QUATERNION';setk(pa,'rotation_quaternion',f,Q);setk(pa,'location',f,(l+r)*.5+.37*Z);setk(pa,'scale',f,((r-l).length/2.10+.060,1,1-.12*(.5+.5*math.sin((n-110)*.20))));burst=pa.location.copy()
 if n>=141:setk(o['Pillow released down'],'location',f,burst)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=b.data.filepath,compress=True)
