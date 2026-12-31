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
# S03 source g537..860, native scene1/2 frozen raw. Five source views: shield / kicks / bounce / eat / goal safe.
Son=B.data.objects['Son'];Bro=B.data.objects['Brother'];Y=B.data.objects['Baby'];K=B.data.objects['Student Blond'];Vendor=B.data.objects['Student White'];ball=B.data.objects['DS.soccer ball'];sg=B.data.objects['DS.back sign'];pole=B.data.objects['DS.back sign pole'];tor=B.data.objects['R14.weak sculpt Torso'];ids=[1,5,8,14,16,17,18,20,23,25,39,44,47,52,59,88,98,99,102,121,133,137,116,95]
def expr(name,i,f):
 m=B.data.materials['DS.Native Misc '+name];v=next(n for n in m.node_tree.nodes if n.type=='MAPPING').inputs['Location'];j=ids.index(i);v.default_value=(j%6/6,(3-j//6)/4,0);v.keyframe_insert('default_value',frame=f+1)
def move(o,p,yaw,f):o.location=p;o.rotation_euler=(0,0,yaw);o.keyframe_insert('location',frame=f+1);o.keyframe_insert('rotation_euler',frame=f+1);update()
def geo(o):
 e=o.evaluated_get(B.context.evaluated_depsgraph_get());m=e.to_mesh();a=[e.matrix_world@v.co for v in m.vertices];fs=[p.vertices[:] for p in m.polygons];e.to_mesh_clear();return a,fs
def mesh(o):return geo(o)[0]
def cent(o):v=mesh(o);return sum(v,V())/len(v)
def tree(o):v,f=geo(o);return BVHTree.FromPolygons(v,f)
def ep(root,n):return next(o for o in root.children if o.type=='EMPTY' and (root.name+' '+n)==o.name.split('.')[0])
def palm(root,n):
 o=ep(root,n+' Arm');h=B.data.objects[root.name+' | '+n+' Arm'];a=mesh(h);p=o.matrix_world.translation;q=sorted(a,key=lambda v:(v-p).length,reverse=True)[:max(1,len(a)//3)];return sum(q,V())/len(q)
def aimcast(root,n,t):
 o=ep(root,n+' Arm');p=o.matrix_world.translation.copy();a=palm(root,n)-p;b=V(t)-p
 if a.length>.01 and b.length>.01:o.matrix_world=Matrix.Translation(p)@a.rotation_difference(b).to_matrix().to_4x4()@Matrix.Translation(-p)@o.matrix_world;o.keyframe_insert('rotation_quaternion',frame=s.frame_current);update()
def leg(root,n,x):
 o=ep(root,n+' Leg');o.rotation_quaternion=Euler((math.radians(x),0,0),'XYZ').to_quaternion();o.keyframe_insert('rotation_quaternion',frame=s.frame_current);update()
def ground_cast(root,f):
 z=min(v.z for n in ['Left','Right'] for v in mesh(B.data.objects[root.name+' | '+n+' Leg']));root.location.z+=.06-z;root.keyframe_insert('location',frame=f+1);update()
def arms_out(root,amount=1):
 fw=root.matrix_world.to_quaternion()@V((0,-1,0));r=root.matrix_world.to_quaternion()@V((1,0,0))
 for n,sgn in [('Left',-1),('Right',1)]:
  p=ep(root,n+' Arm').matrix_world.translation;aimcast(root,n,p+r*(sgn*1.78*amount)+fw*.35+V((0,0,.02)))
def arm_low(root):
 for n in ['Left','Right']:
  p=ep(root,n+' Arm').matrix_world.translation;aimcast(root,n,p+V((0,0,-1.9)))

M=B.data.objects['Mom'];Tor=B.data.objects['R14.weak sculpt Torso'];MA=B.data.objects['Mom | Left Arm'];MT=B.data.objects['Mom | Torso'];MH=B.data.objects['Mom | Head']
def co(a,b):av,af=geo(a);bv,bf=geo(b);return len(BVHTree.FromPolygons(av,af).overlap(BVHTree.FromPolygons(bv,bf)))
def restarm(n):
 o=ep(M,n+' Arm');o.rotation_quaternion=(1,0,0,0);o.keyframe_insert('rotation_quaternion',frame=s.frame_current);update()
# Contact is the visible near sleeve physically pushing the LOWER weak torso. Solve exact three-frame contact with stock rig.
contacts={};rec=[]
for g in range(978,981):
 s.frame_set(g+1);update();obj=ep(M,'Left Arm');org=M.location.copy();baseq=obj.rotation_quaternion.copy();best=None
 for x in [181.45,181.65,181.25,181.85,181.05,182.0]:
  if best and best[3] and best[4]==0 and best[5]==0 and best[3]<35:break
  for y in [1.88,2.12,1.62,2.35,1.4]:
   M.location=(x,y,org.z);obj.rotation_quaternion=(1,0,0,0);update();sh=obj.matrix_world.translation;target=tree(Tor).find_nearest(sh+V((2.2,.15,.68)))[0];aimcast(M,'Left',target);a=co(MA,Tor);b=co(MT,Tor);c=co(MH,Tor);gap=surface(MA,Tor)
   score=(0 if a else 100)+b*4+c*6+max(0,a-22)*.15+10*gap+abs(x-181.45)*.8+abs(y-1.88)*.5
   p=(score,M.location.copy(),obj.rotation_quaternion.copy(),a,b,c,gap)
   if best is None or score<best[0]:best=p
 # If distance solver misses, translate actual distal corner to nearest actual Dad surface, bounded and checked.
 score,pos,rot,a,b,c,gap=best
 if not a:
  M.location=pos;obj.rotation_quaternion=rot;update();sh=obj.matrix_world.translation;q=tree(Tor);vs=sorted(mesh(MA),key=lambda v:(v-sh).length,reverse=True);vs=vs[:max(1,len(vs)//2)]
  _,v,qq=min((q.find_nearest(v)[3],v,q.find_nearest(v)[0])for v in vs)
  delta=qq-v;delta.z=0
  if delta.length<.85:
   for amt in (.95,1.04,1.10,1.18):
    M.location=pos+delta*amt;obj.rotation_quaternion=rot;update();aa=co(MA,Tor);bb=co(MT,Tor);cc=co(MH,Tor)
    if aa and not bb and not cc:pos=M.location.copy();a,b,c=aa,bb,cc;break
 M.location=pos;obj.rotation_quaternion=rot;M.keyframe_insert('location',frame=g+1);obj.keyframe_insert('rotation_quaternion',frame=g+1);update()
 contacts[g]=(pos.copy(),rot.copy());rec.append({'ordinal':g,'near_left_arm_dad_torso':co(MA,Tor),'mom_torso_dad_torso':co(MT,Tor),'mom_head_dad_torso':co(MH,Tor),'gap':surface(MA,Tor),'mom_root':list(pos)})
# Source approach/withdraw preserve causal sequence and no premature body intersection.
for g in list(range(966,978))+list(range(981,995)):
 s.frame_set(g+1);update();old=M.location.copy();sh0=ep(M,'Left Arm').matrix_world.translation
 if g<978:u=smooth((g-966)/12);p=V((179.80,1.88,old.z)).lerp(contacts[978][0],u)
 else:u=1-smooth((g-981)/13);p=V((179.80,1.88,old.z)).lerp(contacts[980][0],u)
 M.location=p;M.keyframe_insert('location',frame=g+1);update();restarm('Right');restarm('Left');fw=M.matrix_world.to_quaternion()@V((0,-1,0));sh=ep(M,'Left Arm').matrix_world.translation
 aimcast(M,'Left',sh+fw*(1.87*u)+V((0,0,.48*u-1.90*(1-u))))
 # Actual body cannot touch before source push or remain stuck after. Lower palm gently if needed.
 for j in range(6):
  if not co(MA,Tor):break
  sh=ep(M,'Left Arm').matrix_world.translation;aimcast(M,'Left',sh+fw*(1.8*u)+V((0,0,.45*u-1.9*(1-u)-.22*(j+1))))
 rec.append({'ordinal':g,'near_left_arm_dad_torso':co(MA,Tor),'mom_torso_dad_torso':co(MT,Tor),'mom_head_dad_torso':co(MH,Tor),'gap':surface(MA,Tor),'mom_root':list(M.location)})
# Source soccer ball visibly on grass behind narrator, same real football from S03.
stationary=B.data.objects['R16 source football 4'];q=next(o for o in stationary.children if 'ball leather' in o.name)
for g in range(1048,1084):
 s.frame_set(g+1);ball.location=(0,-90,-34);ball.keyframe_insert('location',frame=g+1);stationary.location=(169.2,-3.25,q.dimensions.x/2+.04);stationary.keyframe_insert('location',frame=g+1)
s.frame_set(1085);stationary.location=(171.0,4.15,q.dimensions.x/2+.04);stationary.keyframe_insert('location',frame=1085)
(P/'qa/R17C_S04_true_push.json').write_text(json.dumps(sorted(rec,key=lambda x:x['ordinal']),indent=2))
s.frame_set(979);B.context.preferences.filepaths.save_version=0;B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R17C_S04.blend'),compress=True,relative_remap=False)
