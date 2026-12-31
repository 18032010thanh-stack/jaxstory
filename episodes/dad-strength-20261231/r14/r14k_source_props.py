import os
import bpy as B, math,json
from pathlib import Path
from mathutils import Vector as V
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;D=B.data.objects['DAD | R6'];T=B.data.objects['DS.banana truck full assembly'];BAd=B.data.objects['DS.banana hero'];Vd=B.data.objects['Student White'];show=[o for o in B.data.objects if o.name.startswith('DS.rain') and o.type=='EMPTY']
# Source truck enters *down the gate walkway*, not sideways across slide. A uniform physical shift of truck, Dad,
# actual held fruit and vendor preserves contacts; the gate entrance movement is separately timed exactly to source.
for f in range(1482,1962):
 s.frame_set(f+1);B.context.view_layer.update();p=T.location.copy();delta=V((180-p.x,0,0))
 if f<1528:delta.y=12*(1-(f-1482)/45)**2
 T.location+=delta;T.keyframe_insert(data_path='location',frame=f+1,group='R14 drive along gate path')
 for o in [D,Vd,BAd,*show]:
  if o.location.z>-12 and abs(o.location.x-p.x)<24 and abs(o.location.y-p.y)<18:
   # Stock actors and exact held props translate together on original physical lane; no scale/expression hack.
   o.location+=delta;o.keyframe_insert(data_path='location',frame=f+1,group='R14 correct truck-relative blocking')
# The approved GLB banana is retained; its roof copy reads as a faceted yellow wedge in actual J witness.
# Episode fallback is a true curved sculpted 3-D banana, constructed locally from observed prop shape; no reference pixels.
root=B.data.objects.get('DS.roof fruit')
if root:
 for o in root.children_recursive:
  if o.type=='MESH':o.hide_render=True
yellow=B.data.materials.get('R14.banana fruit ripe yellow')
if not yellow:
 yellow=B.data.materials.new('R14 banana yellow');yellow.use_nodes=True;yellow.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.88,.67,.028,1)
dark=B.data.materials.new('R14 banana stem');dark.use_nodes=True;dark.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.21,.16,.018,1)
def banana(n,p,scale=(1,1,1),rot=(0,0,0),parent=T):
 vv=[];ff=[];M=22;N=9
 for i in range(M+1):
  t=-1+2*i/M;cx=1.93*t;cz=.16+1.18*t*t;dy=V((1.93,0,2.36*t)).normalized();normal=V((-dy.z,0,dy.x));rad=.40*(max(.10,math.sin(math.pi*i/M)))**.50
  for j in range(N):
   a=2*math.pi*j/N;q=V((cx,0,cz))+normal*(math.cos(a)*rad)+V((0,math.sin(a)*rad*.83,0));vv.append(q)
 for i in range(M):
  for j in range(N):ff.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
 ff.extend([tuple(range(N-1,-1,-1)),tuple(M*N+i for i in range(N))]);me=B.data.meshes.new('R14.'+n);me.from_pydata(vv,[],ff);me.materials.append(yellow);me.materials.append(dark)
 for j,p0 in enumerate(me.polygons):p0.use_smooth=True;p0.material_index=1 if j>=len(ff)-N or j<2*N else 0
 ob=B.data.objects.new(me.name,me);s.collection.objects.link(ob);ob.parent=parent;ob.location=p;ob.rotation_euler=rot;ob.scale=scale;return ob
banana('actual roof crescent',(0,.20,5.43),(1.0,1.0,1.0));banana('white delivery panel banana relief',(3.23,.75,3.95),(.69,.30,.69),(0,0,math.pi/2))
# Source Dad is struck from behind with ball to his left screen and turns side-on. Source-sized ball no face covering.
ball=B.data.objects['DS.soccer ball'];ball.scale*=.69;ball2=B.data.objects.get('DS.kick streak ball')
if ball2:ball2.scale*=.75
for f in range(444,480):
 s.frame_set(f+1);D.rotation_euler.z=math.radians(88);D.keyframe_insert(data_path='rotation_euler',frame=f+1,group='R14 source side impact')
# Brother eats the ball at face-left/lower-mouth, once real incoming trajectory; preserve existing disappearance via original hide keys.
bro=B.data.objects['Brother'];hd=B.data.objects['Brother | Head']
for f in range(728,767):
 s.frame_set(f+1);B.context.view_layer.update();t=(f-728)/38;e=t*t*(3-2*t);front=bro.matrix_world.to_quaternion()@V((0,-1,0));left=bro.matrix_world.to_quaternion()@V((-1,0,0));p=hd.matrix_world.translation+front*(1.03-.18*e)+left*(.58*(1-e)+.23)
 p.z+=1.42*(1-e)-.37*e;ball.location=p;ball.keyframe_insert(data_path='location',frame=f+1,group='R14 mouth encounter side')
# Source pale golden blonde with real approved optical rims rather than flat all-white hair.
m=B.data.materials.get('R14.Karen pale blond')
if m:
 for n in m.node_tree.nodes:
  if n.type=='BSDF_PRINCIPLED':n.inputs['Base Color'].default_value=(.44,.36,.13,1)
for o in B.data.objects:
 if o.name.startswith('Mom optical rims') or o.name in ['Link.006','Link.007','Link.008']:o.hide_render=False
# Lean form source should not be bodybuilder before eating. Preserve actual native topology but soften the episode shell.
for side in ['Left','Right']:
 o=B.data.objects['DS.weak cloth shoulder '+side+' Arm'];o.scale=(.49,.35,.39)
q=B.data.objects['R14.weak sculpt Torso']
for v in q.data.vertices:
 u=max(0,min(1,(v.co.z-3.15)/1.2));v.co.x*=1-.055*(1-u)
 if v.co.y<0:v.co.y=-.34*math.tanh(-v.co.y/.34)
 else:v.co.y*=.89
# Source raised far arm extends diagonally back, not over the head.
lh=B.data.objects['R14.weak sculpt Left Hand']
for f in range(50,80):
 s.frame_set(f+1);B.context.view_layer.update();p=D.pose.bones['Left Arm'];sh=D.matrix_world@p.head;tar=sh+V((-2.38,-.1,.72));dp=B.context.evaluated_depsgraph_get();e=lh.evaluated_get(dp);m=e.to_mesh();c=sum([e.matrix_world@v.co for v in m.vertices],V((0,0,0)))/len(m.vertices);e.to_mesh_clear();inv=D.matrix_world.inverted();o=p.head.copy();rot=(inv@c-o).rotation_difference(inv@tar-o);from mathutils import Matrix;p.matrix=Matrix.Translation(o)@rot.to_matrix().to_4x4()@Matrix.Translation(-o)@p.matrix;p.keyframe_insert(data_path='rotation_quaternion',frame=f+1)
s.frame_set(25);B.context.preferences.filepaths.save_version=0;B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14K.blend'),compress=True,relative_remap=False)

