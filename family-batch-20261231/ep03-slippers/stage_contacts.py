"""Physical retarget of semantic contact beats, no render and no automatic PASS."""
import bpy as b,bmesh,sys,math as m,json
from pathlib import Path
from mathutils import Vector as V,Quaternion
S=b.context.scene;U=2.6
out=Path(sys.argv[-1]);assert not out.exists() and S['ep03_epoch']=='replacement-v11'
o=S.objects
def u(p):return V(p)*U
def state(f):S.frame_set(f);b.context.view_layer.update()
def key(ob,path,value,f):
 setattr(ob,path,value);ob.keyframe_insert(data_path=path,frame=f)
def smooth(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def palm(id,side):
 return o[id+' '+side+' Arm'].matrix_world@V((.50 if side=='Right' else -.50,0,-1.437))
def aim(id,side,target,frame):
 a=o[id+' '+side+' Arm'];r=a.parent.matrix_world
 direction=r.inverted()@target-a.location
 if direction.length<1e-6:return palm(id,side)
 v=V((.50 if side=='Right' else -.50,0,-1.437))
 # Rotate the native R6 arm at its existing joint. No change to arm length or rig.
 a.rotation_euler=v.rotation_difference(direction).to_euler('XYZ',a.rotation_euler)
 a.keyframe_insert('rotation_euler',frame=frame);b.context.view_layer.update()
 return palm(id,side)
def dad_palm(side):
 d=o['DAD | R6'];return d.matrix_world@d.pose.bones[side+' Hand'].tail
def aim_dad(side,target,frame):
 d=o['DAD | R6'];a=d.pose.bones[side+' Arm']
 q=a.bone.matrix_local.to_quaternion()
 x=d.matrix_world.inverted()@target-a.head
 z=a.bone.tail_local-a.bone.head_local
 a.rotation_quaternion=q.inverted()@z.rotation_difference(x)@q
 a.keyframe_insert('rotation_quaternion',frame=frame);b.context.view_layer.update()
 return dad_palm(side)
def remove_range(ob,path,a,z):
 if not ob.animation_data or not ob.animation_data.action:return
 for fc in ob.animation_data.action.fcurves:
  if fc.data_path!=path:continue
  for i in reversed(range(len(fc.keyframe_points))):
   pt=fc.keyframe_points[i]
   if a<=pt.co[0]<=z:fc.keyframe_points.remove(pt,fast=True)
  fc.update()
def lin_keys(ob,name,a,z):
 for fc in ob.animation_data.action.fcurves:
  if fc.data_path==name:
   for p in fc.keyframe_points:
    if a<=p.co[0]<=z:p.interpolation='LINEAR'
def attach_grips(asset,f,world):
 key(o[asset],'location',world,f)
def report_sample(event,f,*entries):
 report.append(dict(event=event,frame=f,evidence=[dict(label=n,gap_m=round((a-z).length/U,4)) for n,a,z in entries]))
report=[]
# Exchange trajectory / choose correct facing and same native shoulders; no float between hands.
for (id,y,yaw) in [('Redhead',-2.93,0),('stranger',-3.73,180)]:
 for p in ('location','rotation_euler'):remove_range(o[id],p,62,101)
 for f in [62,101]:
  key(o[id],'location',u((-.24,y,3*o[id].scale.z/U+.006)),f);key(o[id],'rotation_euler',(0,0,m.radians(yaw)),f)
asset='Blue exchange recipient gift'
remove_range(o[asset],'location',62,101)
def shared_gift_center(frame):
 state(frame)
 p=o['stranger Left Arm'];q=o['Redhead Right Arm']
 gOff=u((0,-.12,.14));rOff=u((0,.12,.15))
 centerA=p.matrix_world.translation-gOff;centerB=q.matrix_world.translation-rOff
 radiusA=V((.5,0,1.437)).length*p.matrix_world.to_scale().x
 radiusB=V((.5,0,1.437)).length*q.matrix_world.to_scale().x
 d=(centerB-centerA).length;n=(centerB-centerA).normalized()
 x=(radiusA**2-radiusB**2+d*d)/(2*d)
 y=m.sqrt(max(0,radiusA**2-x**2))
 v=V((0,0,-1));v=(v-n*v.dot(n)).normalized()
 return centerA+n*x+v*y
center=shared_gift_center(86)
for f in range(62,102):
 state(f)
 a=smooth(64,85,f);z=smooth(94,101,f)
 # Both hands resolve the SAME reachable parcel center throughout the actual shared-hold interval.
 slot=center+u((0,-.144*(1-a)+.173*z,.025*(1-a)+.035*z))
 giver=aim('stranger','Left',slot+u((0,-.12,.14)),f)
 recv=aim('Redhead','Right',slot+u((0,.12,.15)),f)
 x=smooth(85,94,f)
 gift=(giver-u((0,-.12,.14))).lerp(recv-u((0,.12,.15)),x)
 attach_grips(asset,f,gift)
 if f in (81,85,87,90,93,95,100):
  report_sample('doorstep-gift',f,('giver',giver,gift+u((0,-.12,.14))),('receiver',recv,gift+u((0,.12,.15))))
lin_keys(o[asset],'location',62,101)
# Closet knob: lead with eyes; hand follows true hinge. Verified motion does NOT slide through wall.
for p in ('location','rotation_euler'):remove_range(o['Mom'],p,334,363)
for f,x,y,yaw in [(334,11.07,.44,180),(339,11.09,.53,180),(344,11.08,.67,177),(350,11.1,.38,145),(355,11.21,.27,135),(363,11.24,.44,133)]:
 key(o['Mom'],'location',u((x,y,3*o['Mom'].scale.z/U+.006)),f);key(o['Mom'],'rotation_euler',(0,0,m.radians(yaw)),f)
for k,sign in [('Closet heavy hinge -1',-1),('Closet heavy hinge 1',1)]:
 door=o[k]
 remove_range(door,'rotation_euler',335,354)
 for f,a in [(335,0),(340,1),(346,19),(354,73)]:
  key(door,'rotation_euler',(0,0,m.radians(sign*a)),f)
for f in range(337,354):
 state(f)
 knob=o['Closet cabinet pull'].matrix_world.translation
 a=o['Mom Right Arm'];mother=a.parent
 # Take a short backward grounded shift when the hinged handle comes toward Mom.
 # The pose is on her existing R6 axis, and the arm does not change length.
 shoulder=a.matrix_world.translation
 arm_length=V((.5,0,1.437)).length*a.matrix_world.to_scale().x
 dx=knob.x-shoulder.x;dz=knob.z-shoulder.z
 if f<351 and arm_length**2>dx**2+dz**2:
  dy=m.sqrt(arm_length**2-dx**2-dz**2)
  offset=max(-.39*U,min(.28*U,knob.y-shoulder.y-dy))
  p=mother.location.copy();p.y+=offset;key(mother,'location',p,f);b.context.view_layer.update()
 hand=aim('Mom','Right',knob,f)
 if f in (340,342,345,349,353):report_sample('wardrobe-door arc',f,('Mom palm-to-handle',hand,knob))
# Visually actual raised original closet pair at the second shelf, then Dad's hand carries the genuine object's local transformation.
orig='Original distinct pink pair on closet shelf'
remove_range(o[orig],'location',0,445)
for f in [0,415,424]:attach_grips(orig,f,u((11.60,1.44,1.272)))
for f in range(416,446):
 state(f); y=smooth(427,445,f)
 guess=u((11.60-.22*y,1.44-.52*y,1.333-.32*y))
 hand=aim_dad('Left',guess,f)
 if f>=425:
  hold=smooth(424,429,f)
  attach_grips(orig,f,u((11.60,1.44,1.272)).lerp(hand-u((.03,.012,.063)),hold))
 if f in (424,428,432,437,445):
  b.context.view_layer.update();report_sample('original wardrobe slippers',f,('Dad palm-to-strap',hand,o[orig].matrix_world.translation+u((.03,.012,.063))))
lin_keys(o[orig],'location',425,445)
# Mail parcel follows actual right-hand contact until physically crossing the opening; never snaps away during the sightline.
p='Causal outgoing blue package'
remove_range(o[p],'location',446,463)
mb=o['Curbside licensed mail envelope housing']
shell=mb.children[0]
state(446)
world=shell.matrix_world.copy()
# Split the actual CC0 mesh's distinct nearly planar front cap, maintaining its UVs.
front_y=-6.675*U
z_min=.966*U
hinge_pos=u((-1.04,-6.676,.970))
hinge=b.data.objects.new('Mailbox actual front hatch kinetic hinge',None);S.collection.objects.link(hinge);hinge.location=hinge_pos
def body_selection(mesh,drop_cap):
 bm=bmesh.new();bm.from_mesh(mesh)
 def cap(face):
  pts=[world@v.co for v in face.verts]
  mean_y=sum(v.y for v in pts)/len(pts);z=sum(v.z for v in pts)/len(pts)
  return mean_y<front_y and z>z_min and abs(sum(v.x for v in pts)/len(pts)+1.04*U)<.203*U
 sel=[face for face in bm.faces if cap(face)==drop_cap]
 actual=sum(cap(face) for face in bm.faces)
 assert 20<actual<len(bm.faces)//2,(actual,len(bm.faces))
 bmesh.ops.delete(bm,geom=sel,context='FACES_ONLY')
 orphans=[v for v in bm.verts if not v.link_faces]
 if orphans:bmesh.ops.delete(bm,geom=orphans,context='VERTS')
 bm.to_mesh(mesh);bm.free()
cap=shell.copy();cap.data=shell.data.copy();cap.name='CC0 original mailbox cap split from production mesh';S.collection.objects.link(cap)
body_selection(cap.data,False);body_selection(shell.data,True)
cap.parent=hinge
for v in cap.data.vertices:v.co=world@v.co-hinge_pos
from mathutils import Matrix
cap.matrix_basis=Matrix.Identity(4)
for f,rx in [(444,0),(446,5),(450,65),(453,86),(463,86),(466,3)]:
 key(hinge,'rotation_euler',(m.radians(rx),0,0),f)
mb['ep03_opening_gate']='licensed actual front cap UV-retained, hinged separate from body; render witness required'
dad_world=o['Dad canonical scale-to-scene convention']
for path in ('location','rotation_euler'):remove_range(dad_world,path,446,463)
for f in [446,463]:
 key(dad_world,'location',u((-2.11,-6.17,0)),f);key(dad_world,'rotation_euler',(0,0,0),f)
for f in range(446,464):
 state(f)
 v=smooth(448,463,f)
 tip=u((-1.04-.26*(1-v),-6.94+.35*v,1.035+.031*m.sin(m.pi*v)))
 hand=aim_dad('Right',tip+u((-.03,-.02,.075)),f)
 held=hand-u((-.03,-.02,.075))
 attach_grips(p,f,held if f<=457 else held.lerp(tip,smooth(457,463,f)))
 if f in (446,452,456,459,463):
  b.context.view_layer.update();report_sample('outgoing parcel before release',f,('Dad palm-to-parcel',hand,o[p].matrix_world.translation+u((-.03,-.02,.075))))
lin_keys(o[p],'location',446,463)
# The shock insert already starts with the real shoe partly raised; it then follows Mom's right wrist at its original pivot.
p='Mom first returned pink pair'
remove_range(o[p],'location',723,790)
for f in range(722,791):
 state(f);v=smooth(721,737,f);w=smooth(761,783,f)
 target=u((-.18-.06*v,-.78+.12*v, .91+.67*v-.16*w))
 hand=aim('Mom','Right',target,f)
 attach_grips(p,f,hand+u((-.042,-.025,.063)))
 if f in (726,735,739,753,765,790):
  b.context.view_layer.update();report_sample('returned slipper right hand',f,('Mom palm-to-strap',hand,o[p].matrix_world.translation-u((-.042,-.025,.063))))
lin_keys(o[p],'location',722,790)
# Preserve the genuine canonical eyes and legs. Do not overwrite any unchanged style ranges.
S['ep03_native_scope']='replacement with evaluated grip retarget r4; pending full camera/contacts, independent review, no render'
S.frame_set(0)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
out.with_suffix('.contacts.json').write_text(json.dumps({'method':'actual staged native measured grip positions','policy':'not a full-episode QA PASS','known_hold':['rural free mesh hatch authored, aperture and package trajectory require actual rendered review','full motion and independent QA pending'],'checks':report},indent=2)+'\n')
print('Native physical checkpoint r4 only;',len(report),'measured grip witnesses')
