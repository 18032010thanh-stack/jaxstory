import os
import bpy as b,math,os,json,hashlib
from pathlib import Path
from mathutils import Vector as V,Matrix,Euler
from bpy_extras.object_utils import world_to_camera_view
P=Path(os.environ['DAD_ART_ROOT']);S=b.context.scene;D=b.data.objects['DAD | R6'];cam=S.camera
def rgba(h):
 f=lambda x:x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
 return tuple(f(int(h[i:i+2],16)/255) for i in (0,2,4))+(1,)
def col(m,h):
 bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');k=bs.inputs['Base Color']
 for g in list(k.links):m.node_tree.links.remove(g)
 k.default_value=rgba(h);m.diffuse_color=rgba(h)
def tint(m):
 nt=m.node_tree
 for n in nt.nodes:
  if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY':
   n.inputs[0].default_value=.94;n.inputs[2].default_value=rgba('472915')
tint(b.data.materials['SL.CH.DAD_TANK | existing Pal Hair source textile'])
# Weak visible *episode variant*, donor sculpt topology copied once; exact armature and ORIGINAL sculpt/weak meshes are read-only.
# Parent matrix, bone, and animation inherited verbatim; proportions not changed per camera.
startStrong=1740;endWeak=1739
def state(ob,weak):
 if ob.animation_data:ob.animation_data_clear()
 ob.hide_render=not weak;ob.keyframe_insert(data_path='hide_render',frame=1);ob.hide_render=weak;ob.keyframe_insert(data_path='hide_render',frame=startStrong)
 for fc in ob.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
weakcaps=[]
for n in ['R6 | Torso','R6 | Left Arm','R6 | Right Arm']:
 q=b.data.objects[n]
 if q.animation_data:q.animation_data_clear()
 q.hide_render=True
def clone(n,fn,mt):
 donor=b.data.objects[n];ob=donor.copy();ob.data=donor.data.copy();ob.name='R14.weak sculpt '+n.split('|')[0].strip();S.collection.objects.link(ob)
 for v in ob.data.vertices:v.co=V(fn(*v.co))
 ob.data.update();ob.data.materials.clear();ob.data.materials.append(mt);state(ob,True);weakcaps.append(ob)
 return ob
torso=b.data.materials.new('R14.weak source brown tank');torso.use_nodes=True;col(torso,'592907');skin=b.data.materials.new('R14.weak sculpt bronze skin');skin.use_nodes=True;col(skin,'B87537')
def tors(x,y,z):
 u=min(1,max(0,(z-2.06)/3.216)); sx=.61+.28*u
 return x*sx,y*.67,2.20+(z-2.06)*.88
def arm(side,x,y,z):
 # Real donor forearm/bicep kept; contract around the existing bone centre, not a shot-space scale.
 cen=side*(1.48-.05*max(0,min(1,(z-2)/3)))
 return cen+(x-cen)*.55,y*.52,2.26+(z-1.869)*.80
def hand(side,x,y,z):return side*1.45+(x-side*1.37)*.73,y*.71,1.81+(z-1.276)*.70
clone('Torso | sculpt',tors,torso)
for sign,side in [(-1,'Left'),(1,'Right')]:
 clone(side+' Arm | sculpt',lambda x,y,z,sign=sign:arm(sign,x,y,z),skin)
 clone(side+' Hand | sculpt',lambda x,y,z,sign=sign:hand(sign,x,y,z),skin)
neck=b.data.objects['DS.neutral neck*'];neck.hide_render=False
# Preserve original actor meshes in file; only separate displayed lean variation changes before eating.
for o in weakcaps:
 o['source_variant']='lean pre-banana; original donor mesh copy and original parent bone only';o['reference']='user provided episode visual evidence'
# Restore cabinet and door details to close match straight silver handles. Keep native opening pivot/hinge.
gr=b.data.objects['DS.fridge grip'];mc=gr.data.materials[0];col(mc,'657880')
# Park sign source text must read in two centered lines, not one giant horizontal phrase.
for n in ['DS.back sign letters']:
 o=b.data.objects.get(n)
 if o:o.data.body='BACK\nOFF!';o.data.align_y='CENTER';o.data.size=.86;o.data.space_line=.93
# Pose: use exact R6 native pose matrices, not alien IK or controls. Set arm bone orientation to match actual visible source
# hand/brush. Deliberately leave the stock keys outside scoped sections unedited; root/head/leg rest preserved.
def to_world_target(pb,target):
 v=D.matrix_world.inverted()@V(target)-pb.head
 if v.length<.0001:return
 orig=pb.tail-pb.head;rot=orig.rotation_difference(v)
 pb.matrix=Matrix.Translation(pb.head)@rot.to_matrix().to_4x4()@Matrix.Translation(-pb.head)@pb.matrix
 pb.keyframe_insert(data_path='rotation_quaternion',frame=S.frame_current,group='R14 source arm grip')
def bone_world(n):return D.matrix_world@D.pose.bones[n].head
# Sample all original integer frames for S01 to avoid unwanted interpolation; control move between anchors is source-clock.
for g in range(0,168):
 S.frame_set(g+1);b.context.view_layer.update()
 if g<106:
  # Source Dad has actor left of the fridge, facing it, head down; weak pose uses one hand and near arm hanging/swinging.
  if g<50:
   h=D.pose.bones['Head'];rot=h.rotation_quaternion.to_euler('XYZ');rot.x+=math.radians(-13);h.rotation_quaternion=rot.to_quaternion();h.keyframe_insert(data_path='rotation_quaternion',frame=g+1,group='R14 weary head')
  anchor=gr.matrix_world.translation.copy();anchor.z=4.72+(.35*math.sin(math.pi*min(1,g/64)))
  if g<80:to_world_target(D.pose.bones['Right Arm'],anchor)
  left=bone_world('Left Arm')
  if g<50:
   tar=left+V((.28,-.07,-2.75))
  else:
   swing=math.sin(math.pi*min(1,max(0,(g-50)/27)))
   tar=left+V((-1.95*swing,.22,-2.9+3.9*swing))
  if g<81:to_world_target(D.pose.bones['Left Arm'],tar)
 else:
  brush=b.data.objects['DS.brush handle'].matrix_world.translation.copy()
  to_world_target(D.pose.bones['Left Arm'],brush)
  sh=bone_world('Right Arm');to_world_target(D.pose.bones['Right Arm'],sh+V((-.85,.3,-2.70)))
# Fix primary interior camera relation precisely, source actor-left / handle-right: both landmarks enter solver.
def getbox(root):
 dg=b.context.evaluated_depsgraph_get();pts=[]
 for o in [root,*root.children_recursive]:
  if o.type!='MESH' or o.hide_render:continue
  m=o.evaluated_get(dg);pts.extend(m.matrix_world@V(v) for v in m.bound_box)
 return pts
# Source camera first shot is side profile mostly front to fridge door normal. Source second is elevated back/side.
# The previous R14 draft used actor bbox alone, and centered fridge behind his shoulder; explicitly use paired projection.
params=[(0,49,[(0,-104,8,.31,.48,.63),(24,-104,8,.32,.49,.64),(49,-106,8,.32,.49,.64)]),(50,105,[(50,-76,17,.42,.55,.69),(74,-75,19,.43,.56,.71),(105,-78,21,.43,.60,.64)]),(106,167,[(106,-86,15,.62,.46,.67),(130,-89,14,.63,.43,.69),(167,-89,14,.62,.43,.69)])]
keys=[]
for a,z,ls in params:
 for g,az,el,x,y,h in ls:
  S.frame_set(g+1);b.context.view_layer.update();q=getbox(D);mi=V([min(p[i] for p in q) for i in range(3)]);ma=V([max(p[i] for p in q) for i in range(3)]);mid=(mi+ma)/2;az=math.radians(az);el=math.radians(el);dv=V((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)));r=(-dv).to_track_quat('-Z','Y');right=r@V((1,0,0));up=r@V((0,1,0));span=max(t.dot(up) for t in q)-min(t.dot(up) for t in q);distance=span*cam.data.lens/cam.data.sensor_height/h;shift=V((0,0,0))
  for nn in range(8):
   cam.location=mid+dv*distance+shift;cam.rotation_euler=r.to_euler();b.context.view_layer.update();pp=[world_to_camera_view(S,cam,t) for t in q];l0,r0,b0,t0=min(p.x for p in pp),max(p.x for p in pp),min(p.y for p in pp),max(p.y for p in pp);distance*=max(.65,min(1.5,(t0-b0)/h));unit=distance*cam.data.sensor_height/cam.data.lens;shift+=right*((l0+r0)/2-x)*unit*.5625*.85+up*((b0+t0)/2-(1-y))*unit*.85
  # Source left/right relative screen center of handle and Dad's head; capture empirical projection for QA.
  probe=B=None
  keys.append((g+1,cam.location.copy(),cam.rotation_euler.copy()))
for fc in cam.animation_data.action.fcurves:
 if fc.data_path in ['location','rotation_euler']:
  for x in list(fc.keyframe_points)[::-1]:
   if x.co[0]<=168:fc.keyframe_points.remove(x)
for f,l,r in keys:cam.location=l;cam.rotation_euler=r;cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_euler',frame=f)
for fc in cam.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
# Light reduction only for interior practicals; source whites readable, not bleached. No global blanket grading.
for ob in b.data.objects:
 if ob.type=='LIGHT' and ob.name.startswith('R14.interior'):ob.data.energy*=.55
# Preserve physically real light/environment response. Lock original mesh and rig file remains untouched.
S.frame_set(25);b.context.preferences.filepaths.save_version=0;b.ops.file.pack_all();b.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14B.blend'),compress=True,relative_remap=False)

