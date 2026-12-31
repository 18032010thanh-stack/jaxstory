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

# R16F: finish source photo/physical catch, ensure true sphere remains visible and mouth contact.
# All wide true impacts and source rig untouched.
for g in range(695,728):
 s.frame_set(g+1);u=(g-695)/32;ball.location.z-=.72*math.sin(math.pi*u);ball.keyframe_insert('location',frame=g+1)
# Source sidewalk actual light gray, alter only its scene material (don't grade actors or wardrobe).
i=B.data.materials['DS.walkway'].node_tree.nodes['Principled BSDF'].inputs['Base Color']
for g in (537,860):i.default_value=(.43,.43,.40,1);i.keyframe_insert('default_value',frame=g+1)
hd=B.data.objects['Brother | Head'];le=B.data.objects['Brother | Left Arm'];ri=B.data.objects['Brother | Right Arm'];bm=next(o for o in ball.children if 'ball leather' in o.name)
def aimno(root,n,t):
 o=ep(root,n+' Arm');p=o.matrix_world.translation.copy();a=palm(root,n)-p;b=V(t)-p
 if a.length>.01 and b.length>.01:o.matrix_world=Matrix.Translation(p)@a.rotation_difference(b).to_matrix().to_4x4()@Matrix.Translation(-p)@o.matrix_world;update()
def overlap(o,b):
 a,af=geo(o);p,pf=geo(b);return len(BVHTree.FromPolygons(a,af).overlap(BVHTree.FromPolygons(p,pf)))
def occluded(o,p,ra):
 t=tree(o);cam=C.matrix_world.translation;rv=p-cam;axis=rv.normalized()
 # Camera-to-sphere central and quarter radius rays, require clearly visible actual ball center.
 r=V((axis.y,-axis.x,0)).normalized();u=r.cross(axis).normalized()
 cnt=0
 for target in (p,p+r*ra*.30,p-r*ra*.30,p+u*ra*.30,p-u*ra*.30):
  v=target-cam;h=t.ray_cast(cam,v.normalized(),max(0,v.length-ra*.60))[0];cnt+=h is not None
 return cnt
records=[];prior={}
for g in range(728,771):
 s.frame_set(g+1);update();head=cent(hd);fw=Bro.matrix_world.to_quaternion()@V((0,-1,0));rr=Bro.matrix_world.to_quaternion()@V((1,0,0));u=smooth((g-728)/14);ra=bm.dimensions.x/2
 # Source ball enters from above front, never passes through the face. Near lip only as it shrinks.
 mouth=tree(hd).find_nearest(head+fw*3+V((0,0,-.27)))[0]
 front=mouth+fw*(ra+.18+.19*math.sin(math.pi*smooth((g-741)/24)))
 p=front+V((0,0,1.72*(1-u)-.04*u))
 t=smooth((g-760)/8);p=p.lerp(mouth+fw*(ra*.74),t)
 ball.location=p;ball.keyframe_insert('location',frame=g+1);update()
 rec={'ordinal':g,'diameter':bm.dimensions.x,'head_overlap':overlap(bm,hd)}
 for n,sgn,arm in [('Left',-1,le),('Right',1,ri)]:
  obj=ep(Bro,n+' Arm');sh=obj.matrix_world.translation;opened=sh+rr*(sgn*1.72)+fw*.25+V((0,0,.16));base=p+rr*(sgn*(ra+.35))-fw*.22+V((0,0,-.28));base=opened.lerp(base,u)
  if g<739:
   aimno(Bro,n,base);obj.keyframe_insert('rotation_quaternion',frame=g+1);continue
  initial=obj.rotation_quaternion.copy();cands=[]
  # Native fixed-length arm solution: physically contact side/lower hemisphere; keep actual sphere centre sight ray open.
  for side,depth,z in [(0,-.22,-.27),(.12,-.23,-.24),(-.10,-.22,-.22),(.08,-.35,-.14),(.10,-.40,-.05),(-.05,-.35,-.12),(.18,-.30,-.16),(.02,-.12,-.35),(.03,-.45,-.04),(.22,-.18,-.18),(-.16,-.32,-.16),(.12,-.48,.02)]:
   obj.rotation_quaternion=initial;update()
   target=p+rr*(sgn*(ra+.35+side))+fw*depth+V((0,0,z));aimno(Bro,n,target);a=overlap(arm,bm);occ=occluded(arm,p,ra);q=obj.rotation_quaternion.copy()
   # During capture/eating hold, physical sphere contact preferred. As tiny enters mouth, keep sight and natural low palms.
   want=g<=762;diff=0 if n not in prior else q.rotation_difference(prior[n]).angle
   score=(12*occ + (0 if a else 45 if want else 0) + max(0,a-16)*.15+diff*3+abs(side)*2+abs(z+.22))
   cands.append((score,q,a,occ))
  _,q,a,occ=min(cands,key=lambda x:x[0]);obj.rotation_quaternion=q;obj.keyframe_insert('rotation_quaternion',frame=g+1);update();prior[n]=q.copy();rec[n]={'overlap':a,'camera_blocked_5rays':occ}
 records.append(rec)
# Source late return far-right: move body+sign away along camera-to-actor line preserving projection and genuine grip.
for g in range(821,861):
 s.frame_set(g+1);u=smooth((g-821)/32);rv=D.location-C.location;rv.z=0;d=rv*(.34*u);D.location+=d;sg.location+=d;D.keyframe_insert('location',frame=g+1);sg.keyframe_insert('location',frame=g+1)
(P/'qa/R16F_source_visible_catch_solve.json').write_text(json.dumps(records,indent=2))
s.frame_set(753);B.context.preferences.filepaths.save_version=0;B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R16F_S03.blend'),compress=True,relative_remap=False)
