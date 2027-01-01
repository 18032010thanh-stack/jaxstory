"""A1 source-verified S02 motion/camera correction. Native authoring only; never renders."""
from pathlib import Path
import bpy,sys,json,math,hashlib
from mathutils import Vector as V, Quaternion as Q
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
S=bpy.context.scene
src,out,report=map(Path,sys.argv[sys.argv.index('--')+1:]);src=src.resolve();out=out.resolve()
assert Path(bpy.data.filepath).resolve()==src and not out.exists() and (S.frame_start,S.frame_end)==(150,610)
assert len(S.timeline_markers)==9 and S.render.resolution_x==1080 and S.render.resolution_y==1920 and S.render.fps==30
D=S.objects['DAD | R6'];R=S.objects['Redhead'];B=S.objects['Brother_Shield'];SIS=S.objects['Baby_Sister'];K=S.objects['Karen_Blue'];P=S.objects['Sunny Park frame-built entrance, pitch and pond']
P1=S.objects['Park_Player_Red'];P2=S.objects['Park_Player_Blue_Plaid'];SG=S.objects['One physical reversible family placard'];BR=S.objects['Single real blue toothbrush'];BA=S.objects['Single real white-black soccer ball']
assert R['family_role']=='OLDER_BROTHER_MAIN' and len(D.pose.bones)==9
def setf(n):S.frame_set(n+1);bpy.context.view_layer.update()
def k(o,n,path,index=-1):o.keyframe_insert(data_path=path,index=index,frame=n+1)
def q(x,y,z):return Q((0,0,1),math.radians(z))@Q((0,1,0),math.radians(y))@Q((1,0,0),math.radians(x))
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def clear(o,paths,a,b):
 if not o.animation_data or not o.animation_data.action:return
 for fc in o.animation_data.action.fcurves:
  if fc.data_path in paths:
   for i in reversed(range(len(fc.keyframe_points))):
    v=fc.keyframe_points[i]
    if a+1<=v.co.x<=b+1:fc.keyframe_points.remove(v,fast=True)
   fc.update()
def linear(o,paths,a,b):
 if not o.animation_data or not o.animation_data.action:return
 for fc in o.animation_data.action.fcurves:
  if fc.data_path in paths:
   for p in fc.keyframe_points:
    if a+1<=p.co.x<=b+1:p.interpolation='LINEAR'
   fc.update()
def meshes(o):return [i for i in o.children_recursive if i.type=='MESH' and not i.hide_render]
def actual_verts(o):
 d=bpy.context.evaluated_depsgraph_get();vs=[]
 for i in meshes(o):
  z=i.evaluated_get(d);m=z.to_mesh()
  try:vs.extend([z.matrix_world@v.co for v in m.vertices])
  finally:z.to_mesh_clear()
 return vs
def actual_min(o):return min(v.z for v in actual_verts(o))
def palm(side):
 sg=1 if side=='Left' else -1
 return D.matrix_world@D.pose.bones[side+' Hand'].matrix@V((.261*sg,.270,-.027))
def target_native(side,t):
 a=D.pose.bones[side+' Arm'];w=D.pose.bones[side+' Hand'];mw=D.matrix_world;lp=V((.261 if side=='Left'else-.261,.270,-.027))
 cs=(mw@a.matrix).translation;ow=(mw@w.matrix).translation;des=V(t)
 l=(ow-cs).length;z=(mw@w.matrix@lp-ow).length;dv=des-cs;dd=dv.length
 if not abs(l-z)<dd<l+z:return False
 along=dv/dd;v=(ow-cs)-along*(ow-cs).dot(along)
 if v.length<1e-6:v=along.cross(V((0,1,0)))
 v.normalize();ax=(l*l-z*z+dd*dd)/(2*dd);nw=cs+along*ax+v*math.sqrt(max(0,l*l-ax*ax))
 quo=(mw@a.matrix).to_quaternion();delta=(ow-cs).rotation_difference(nw-cs);a.rotation_quaternion=a.rotation_quaternion@(quo.inverted()@delta@quo)
 bpy.context.view_layer.update();before=(mw@w.matrix@lp)-(mw@w.matrix).translation
 delta=before.rotation_difference(des-(mw@w.matrix).translation);quo=(mw@w.matrix).to_quaternion();w.rotation_quaternion=w.rotation_quaternion@(quo.inverted()@delta@quo)
 bpy.context.view_layer.update()
 return (palm(side)-des).length<.03
def choose_arm(side,vector):
 shoulder=(D.matrix_world@D.pose.bones[side+' Arm'].matrix).translation
 w=(D.matrix_world@D.pose.bones[side+' Hand'].matrix).translation
 a=(w-shoulder).length;b=(palm(side)-w).length
 return target_native(side,shoulder+V(vector).normalized()*(a*.92+b*.56))
def setmisc(o,n,id):
 assert id in o['canonical_misc_states'];o['canonical_misc']=id;k(o,n,'["canonical_misc"]')
def boolprop(o,n,hide):
 for x in (o,*o.children_recursive):x.hide_render=hide;k(x,n,'hide_render')
def key_actor_pose(n,loc,rotation,pose):
 setf(n);D.location=loc;D.rotation_quaternion=rotation
 for key,v in pose.items():D.pose.bones[key].rotation_quaternion=v
 k(D,n,'location');k(D,n,'rotation_quaternion')
 for key in pose:k(D,n,'pose.bones["'+key+'"].rotation_quaternion')
# Correct the failed old source behavior: after Karen's causal fall, Dad must remain
# on the ground, not pop to standing behind Jax. Keep the original actual nine-bone rig.
setf(517);fall_loc=D.location.copy();fall_q=D.rotation_quaternion.copy()
hold_pose={p.name:p.rotation_quaternion.copy()for p in D.pose.bones}
paths={'location','rotation_quaternion',*['pose.bones["'+n+'"].rotation_quaternion'for n in hold_pose]}
clear(D,paths,518,609)
# Native source-directed move from old final falling posture into a real horizontal hold on grass.
hold_loc=V((P.location.x+5.75,-2.95,fall_loc.z))
hold_pose['Left Leg']=q(8,0,0);hold_pose['Right Leg']=q(-8,0,0);hold_pose['Head']=q(5,0,-4)
for n in (522,537,562,575,595,609):
 key_actor_pose(n,hold_loc,q(-90,0,-103),hold_pose)
 for side,aim in [('Left',(-.12,.13,.85)),('Right',(.14,-.10,1.0))]:
  choose_arm(side,aim)
  for part in (side+' Arm',side+' Hand'):k(D,n,'pose.bones["'+part+'"].rotation_quaternion')
 setmisc(D,n,31 if n<563 else 135)
# Source shove happens before Dad reacts. Preserve true source standing posture at
# 480–484, use a continuous physical leaf-fall and correct floor/hedge support.
setf(480);stloc=D.location.copy();stq=D.rotation_quaternion.copy();stpose={p.name:p.rotation_quaternion.copy()for p in D.pose.bones}
clear(D,paths,481,484);key_actor_pose(484,stloc,stq,stpose)
# Current original roll/pose path already delivers first soccer contact n225.
# Correct actual min actual mesh, never bone rest, scaling or actor geometry.
support=[]
for n in range(149,610):
 setf(n);was=actual_min(D)
 if n<=224 or 431<=n<=484 or 522<=n:desired=.018
 elif 255<=n<=397:desired=.15  # head/shoulder can be within leaves; cannot pierce soil
 elif 488<=n<=521:desired=max(.018,.73*math.sin(math.pi*(n-488)/(522-488)))
 else:desired=max(.018,was)
 dz=desired-was
 if abs(dz)>1e-6:D.location.z+=dz;k(D,n,'location',2)
 support.append([n,round(was,5),round(desired,5)])
linear(D,{'location'},149,609)
# Correct baseline sign and toothbrush custody after source floor/pose adjustment.
# Same genuine licensed toothbrush mesh, same reversible BACK OFF/HELP board.
clear(SG,{'location','rotation_quaternion'},149,609)
clear(BR,{'location','rotation_quaternion'},518,609)
for n in range(149,610):
 setf(n)
 # Front red BACK OFF in open park; physical handle in same weak father's hand.
 # First flight retains vertical warning despite the actor inversion; later lay it over torso.
 rot=q(-90,0,18) if n>=522 else q(2,-4,0 if n>=223 else 159)
 if n<149:continue
 SG.rotation_mode='QUATERNION';SG.rotation_quaternion=rot
 SG.location=palm('Left')-rot@V((0,0,.65 if n>=522 else .40))
 k(SG,n,'location');k(SG,n,'rotation_quaternion')
 if n>=518:
  rot=q(0,-88,8);grip=V((-.243,.030,-.017))*(1.46/.87)
  BR.rotation_mode='QUATERNION';BR.rotation_quaternion=rot;BR.location=palm('Right')-rot@grip
  k(BR,n,'location');k(BR,n,'rotation_quaternion')
linear(SG,{'location','rotation_quaternion'},149,609);linear(BR,{'location','rotation_quaternion'},518,609)
# Park floor is solid; the authored soccer ball has a real mesh with finite radius.
# Eliminate old resting ball floor clipping without replacing true first kick.
ball_support=[]
for n in list(range(241,311)):
 setf(n)
 if BA.hide_render:continue
 mn=actual_min(BA)
 if mn<.012:BA.location.z+=.012-mn;k(BA,n,'location',2)
 ball_support.append([n,round(mn,5)])
linear(BA,{'location'},241,310)
# Source Karen actually approaches Dad before his reaction. Solve a true surface
# target on Dad torso for the native block arm, not arbitrary actor/body scaling.
def tree_mesh(name):
 ob=S.objects[name];d=bpy.context.evaluated_depsgraph_get();z=ob.evaluated_get(d);m=z.to_mesh()
 try:return BVHTree.FromPolygons([z.matrix_world@v.co for v in m.vertices],[list(p.vertices)for p in m.polygons])
 finally:z.to_mesh_clear()
setf(484);hmesh=S.objects[K.name+' | Right Arm'];hp=hmesh.matrix_world@V((0,-.42,-.82))
tree=tree_mesh('Torso | sculpt');contact=tree.find_nearest(hp)[0]
d=contact-hp;delta=V((d.x,d.y,0))
assert delta.length<3.1,delta.length
base={}
for n in range(475,495):
 setf(n);base[n]=K.location.copy()
for n in range(475,495):
 setf(n);wt=smooth((n-475)/9)*smooth((494-n)/8)
 K.location=base[n]+delta*wt*.87;k(K,n,'location')
linear(K,{'location'},475,494)
# Younger brother, not Redhead, is near Karen in the source reaction reverse.
setf(430);kl=K.location.copy();setf(398);bl=B.location.copy()
clear(B,{'location'},399,609)
for n,t in [(399,0),(414,.45),(430,1),(609,1)]:
 setf(n);B.location=bl.lerp(V((kl.x+1.35,kl.y+1.25,bl.z)),t);k(B,n,'location')
linear(B,{'location'},399,609)
# Source smile on Karen at the final callback, authentic existing Misc only.
for n in (596,609):setf(n);setmisc(K,n,67)
for o in (D,K):
 for fc in o.animation_data.action.fcurves:
  if fc.data_path=='["canonical_misc"]':
   for v in fc.keyframe_points:v.interpolation='CONSTANT'
# Camera authored by meaning, not copied projection/pixel coordinates. The source
# exact cuts divide the distinct causal actions. Focal actual subjects determine safe optics.
for m in list(S.timeline_markers):S.timeline_markers.remove(m)
for c in [o for o in S.objects if o.type=='CAMERA']:bpy.data.objects.remove(c,do_unlink=True)
def pts(roots):
 d=bpy.context.evaluated_depsgraph_get();v=[]
 for o in roots:
  ls=meshes(o) if o.type!='MESH' else [o]
  for a in ls:
   if a.hide_render:continue
   z=a.evaluated_get(d);v.extend([z.matrix_world@V(p)for p in z.bound_box])
 return v
head=S.objects['R6 | Head'];hair=S.objects['Pal Hair | 63690008'];DR=S.objects['Right Arm | sculpt'];DH=S.objects['Right Hand | sculpt'];BH=S.objects[B.name+' | Head'];BL=S.objects[B.name+' | Left Arm'];BRight=S.objects[B.name+' | Right Arm'];KH=S.objects[K.name+' | Head'];RH=S.objects[R.name+' | Head']
sign_plate=S.objects['Two-sided ivory sign plate']
park_board=S.objects['Sunny Park letterboard']
# source true cut clocks, specific subjects and deliberate perspectives.
shots=[
 (149,192,'02R01 Arrival family worried', [D,R,B,SIS],(-.55,-1,.19),32,.06),
 (193,221,'02R02 Sunny Park full group', [D,R,B,SIS,park_board],(.10,-1,.16),34,.07),
 (222,239,'02R03 First ball and source Dad flinch',[head,hair,DR,DH,BA],(-.55,-1,.20),42,.08),
 (240,268,'02R04 Follow actual airborne Dad to shrub',[D,SG],(.15,-1,.24),31,.07),
 (269,303,'02R05 Younger shield and warning sign',[B,sign_plate],(-.13,-1,.16),36,.06),
 (304,338,'02R06 Redhead kick at real goal',[R,BA],(.28,-1,.20),32,.07),
 (339,363,'02R07 Side impact and no pain',[BH,BL,BRight,BA],(-.65,-1,.12),40,.07),
 (364,397,'02R08 Front comic catch and bite',[B,BA],(.10,-1,.12),38,.075),
 (398,430,'02R09 Wide kick-group followup',[R,P1,P2],(.03,-1,.24),34,.08),
 (431,452,'02R10 Karen approaches',[K],(-.20,-1,.12),40,.07),
 (453,475,'02R11 Side Dad and Karen faceoff',[D,K],(.0,-1,.13),34,.07),
 (476,499,'02R12 Contact before leaf fall',[D,K],(-.20,-1,.17),33,.06),
 (500,523,'02R13 Falling silhouette and supported landing',[D,SG],(-.05,-1,.25),32,.06),
 (524,541,'02R14 Redhead deadpan entrance',[R],(.15,-1,.09),43,.08),
 (542,562,'02R15 Raised view of three reactions',[D,K,R],(-.26,-1,.60),31,.06),
 (563,595,'02R16 Tiny toothbrush callback',[head,hair,DR,DH,BR,sign_plate],(.45,-.69,.86),44,.08),
 (596,609,'02R17 Karen smug reverse',[K],(-.05,-1,.06),42,.07)]
def fit(cam,points,direction,margin):
 assert points
 mn=V(tuple(min(v[i]for v in points)for i in range(3)));mx=V(tuple(max(v[i]for v in points)for i in range(3)));center=(mn+mx)*.5
 vec=V(direction).normalized();ori=(-vec).to_track_quat('-Z','Y');right=ori@V((1,0,0));up=ori@V((0,1,0));front=ori@V((0,0,-1))
 lens=cam.data.lens;height=cam.data.sensor_height;aspect=1080/1920
 dist=max(2.,(mx-mn).length*.45);count=0
 while True:
  loc=center+dist*vec
  valid=True
  for p in points:
   v=p-loc;z=v.dot(front)
   if z<.3:valid=False;break
   x=.5+lens*v.dot(right)/(height*aspect*z);y=.5+lens*v.dot(up)/(height*z)
   if not(margin<=x<=1-margin and margin<=y<=1-margin):valid=False;break
  if valid:break
  count+=1;dist*=1.075;assert count<80
 cam.location=loc-P.location;cam.rotation_mode='QUATERNION';cam.rotation_quaternion=ori
 return dist
shot_report=[]
for a,b,name,focus,vec,lens,margin in shots:
 cd=bpy.data.cameras.new(name);cd.sensor_fit='VERTICAL';cd.sensor_height=32;cd.lens=lens;cd.clip_start=.10;cd.clip_end=100
 cam=bpy.data.objects.new(name,cd);S.collection.objects.link(cam);cam.parent=P
 samples=sorted(set([a,b,(a+b)//2,*range(a,b+1,5)]));allpoints=[]
 for n in samples:setf(n);allpoints+=pts(focus)
 # Do not force both Redhead and the travelling soccer ball in a huge combined
 # frame once it is released. Running kick framing follows source launch.
 if name.startswith('02R06'):
  allpoints=[]
  for n in (a,a+5,a+10,a+15,a+20):setf(min(n,b));allpoints+=pts([R,BA]if n<a+16 else [R])
 dist=fit(cam,allpoints,vec,margin);S.timeline_markers.new(name,frame=a+1).camera=cam
 shot_report.append({'range':[a,b],'camera':name,'focus':[o.name for o in focus],'sample_scope':samples,'position':list(cam.location),'fit_distance':dist,'source_clock':['same source frame mapping 2n']})
S.camera=S.timeline_markers[0].camera;setf(149)
S['s02_source_authored_corrective_scope']=[149,609]
S['s02_source_exact_true_cut_markers']=[i[0]for i in shots]
S['s02_source_physical_review_pending']=True
S['s02_previous_r16_s01_not_modified']=True
bpy.context.preferences.filepaths.save_version=0
# Save separate native exact private candidate, no rendering.
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
report.write_text(json.dumps({'schema':1,'scope':[149,609],'basis_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'actual_floor_correction_samples':support,'actual_ball_floor_samples':ball_support,'actual_karen_contact_attempt_delta':list(delta),'source_camera_authored_intents':shot_report,'no_stage_or_render_approval':True},indent=2)+'\n')
print('S02 source-corrected native saved; actual physical and camera audit pending',len(shots),'shots')
