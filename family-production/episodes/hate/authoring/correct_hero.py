"""Correct the actual reverse-shot gesture and the same physical keyboard. Never render locally."""
from pathlib import Path
import bpy as b,numpy as np,json,math,hashlib
from mathutils import Vector as V,Quaternion as Q,Matrix as M
from types import SimpleNamespace
p=Path(__import__('os').environ['FAMILY_EPISODE_WORK']).resolve();ds=p/'S01';s=b.context.scene;dg=b.context.evaluated_depsgraph_get();a=s.objects['DAD | R6']
def verts(n):
 o=s.objects[n].evaluated_get(dg);vs=np.empty(3*len(o.data.vertices),np.float32);o.data.vertices.foreach_get('co',vs);A=np.array(o.matrix_world);return vs.reshape(-1,3)@A[:3,:3].T+A[:3,3]
def cam_basis(cam):
 A=np.array(cam.matrix_world);return A[:3,3],A[:3,:3],cam.data.lens
def uv(camera,vs):
 cam,rot,ln=camera;v=(vs-cam)@rot;D=-v[:,2];return np.stack([.5+ln*v[:,0]/(18*D),.5-ln*v[:,1]/(32*D)],axis=1)
# Shift the entire true older brother 0.47 in world, all shots, never hiding or teleporting him. The edge disappears only in reverse perspective.
kid=s.objects['Redhead'];kid.location+=V((-.15,-.46,0))
# Move the physical keyboard fully onto the supported desk return, evaluating BOTH source shot compositions in the same placement.
cs=[]
for f in [71,101]:s.frame_set(f);cs.append(cam_basis(s.camera))
v=verts('Kenney keyboard');bottom=v[:,2].min();centre=v.mean(0);edge=np.array([[v[:,0].min(),v[:,1].min()],[v[:,0].min(),v[:,1].max()],[v[:,0].max(),v[:,1].min()],[v[:,0].max(),v[:,1].max()]])
def orient(P,ang,x,y):
 r=math.radians(ang);R=np.array([[math.cos(r),-math.sin(r)],[math.sin(r),math.cos(r)]]);return(P-centre[:2])@R.T+np.array([x,y])
def pred(P):
 an,x,y=P;xy=orient(v[:,:2],an,x,y);w=np.column_stack([xy,v[:,2]]);out=[]
 for C in cs:
  qq=np.clip(uv(C,w),0,1);out.append(np.r_[qq.min(0),qq.max(0)])
 return out
def loss(P):
 an,x,y=P;xy=orient(edge,an,x,y);over=np.maximum(0,xy[:,1]-np.maximum(-2.81,np.minimum(1.15,-2.81+1.18*(xy[:,0]-2.88))));b0,b1=pred(P);tar0=[.345,.653,.64,.736];tar1=[0,.642,.424,.791]
 return .6*np.sum((b0-tar0)**2)+2.65*np.sum((b1-tar1)**2)+5*(over@over)+3.*np.maximum(0,xy[:,0]-8.0).sum()**2+.000065*max(0.,abs(an)-79)**2
res=SimpleNamespace(x=np.array([45.835798759873654, 3.724657205157933, -2.4131948373509102]));an,x,y=res.x;root=s.objects['Tracked keyboard'];T=M.Translation((x,y,centre[2]))@M.Rotation(math.radians(an),4,'Z')@M.Translation(-V(centre));root.matrix_world=T@root.matrix_world
# Pre-evaluate untouched bone pose independently for every incoming sample. Aim a genuine arm/hand sculpt shoulder rotation at source anonymous avatar.
s.frame_set(71);o=s.objects['Anonymous silhouette disk'];origin=s.camera.matrix_world.translation;tar=o.matrix_world.translation
print('kbd',res.x,loss(res.x),[j.tolist()for j in pred(res.x)],'world',verts('Kenney keyboard').mean(0),flush=True)
states={};choice=[]
for f in range(56,87):
 s.frame_set(f);cam=s.camera;co=cam.matrix_world.translation;avatar=s.objects['Anonymous silhouette disk'].matrix_world.translation;cr=cam.matrix_world.to_quaternion();to=(avatar-co).normalized()
 # Source wrist/hand centre just left of avatar centre, fingers touch eye: authored small wrist drift.
 goal=avatar + cr@V((-.58+.105*math.sin((f-55)*.13),-.008+.055*math.cos((f-55)*.18),0));ray=(goal-co).normalized()
 for n in ['Right','Left']:
  bn=a.pose.bones[n+' Arm'];should=a.matrix_world@bn.head;hand=V(verts(n+' Hand | sculpt').mean(0));dist=(hand-should).length;t0=(should-co).dot(ray);base=co+ray*t0;off=(base-should).length
  cand=[]
  for sign in [-1,1]:
   if off<=dist:
    h=math.sqrt(max(0,dist*dist-off*off));aim=co+ray*(t0+sign*h)
   else:aim=should+(base-should).normalized()*dist
   motion=(hand-should).rotation_difference(aim-should);C=(a.matrix_world@bn.matrix).to_quaternion();new=bn.rotation_quaternion@(C.inverted()@motion@C);rating=-(aim.y-should.y)+(aim.x-should.x)*.3
   cand.append((rating,new.copy(),aim.copy(),dist,off))
  best=max(cand,key=lambda j:j[0]);states[(n,f)]=best; 
  if f==71:choice.append([n,best[2][:],best[3],best[4]])
print('actual reachable wrist candidates',choice,flush=True)
# Use the near-camera left shoulder; its reaching direction naturally points away at the screen and away from the profile words.
side='Left'
path='pose.bones["'+side+' Arm"].rotation_quaternion'
fcs=sorted([fc for fc in a.animation_data.action.fcurves if fc.data_path==path],key=lambda fc:fc.array_index);assert len(fcs)==4
prior={f:Q([fc.evaluate(f)for fc in fcs])for f in range(1,192)if f<56 or f>86}
for f in range(1,192):
 if f in prior:
  pn=a.pose.bones[side+' Arm'];pn.rotation_quaternion=prior[f];pn.keyframe_insert('rotation_quaternion',frame=f);continue
 rot=states[side,f][1];pn=a.pose.bones[side+' Arm'];pn.rotation_quaternion=rot;pn.keyframe_insert('rotation_quaternion',frame=f)
# Preserve surrounding base pose with exact separate keys (no excursion outside the shot through distant interpolation).
for fc in fcs:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
# Re-target two floating heckles from eyes to just above the original brow; the author reference displays BOOO behind the hair and PILLOWS entirely across the chest.
for n in ['Opening boo','Real allegation']:
 for suff in [' bubble',' words',' tail']:
  ob=s.objects[n+suff];cam=ob.parent;H=32*.86/cam.data.lens;W=18*.86/cam.data.lens
  if n=='Opening boo':ob.location.y+=.052*H;ob.location.x+=.065*W
  else:ob.location.y-=.030*H;ob.location.x-=.029*W
s.frame_set(71);print('palm actual',[(n,np.round(uv(cam_basis(s.camera),verts(n+' Hand | sculpt')).min(0),3),np.round(uv(cam_basis(s.camera),verts(n+' Hand | sculpt')).max(0),3))for n in ['Right','Left']],flush=True)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(ds/'native.blend'),compress=True,relative_remap=False);(p/'hero-note.json').write_text(json.dumps({'keyboard_rotation_translation':res.x.tolist(),'predicted_keyboard_boxes':[j.tolist()for j in pred(res.x)],'arm':side,'gesture_candidates':choice,'old_rev_unmutated':'R10','scope':'Native preparation: not proof of actual render.'},indent=1))
