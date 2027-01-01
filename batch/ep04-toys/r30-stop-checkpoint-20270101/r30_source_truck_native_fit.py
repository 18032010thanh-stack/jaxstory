"""No-raster actual Blender CC0 mesh fit; no scene save in probe."""
import bpy as b,sys,math,json,itertools,hashlib,time
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q,Matrix
from mathutils.bvhtree import BVHTree as BV
from bpy_extras.object_utils import world_to_camera_view as screen
import numpy as np
S=b.context.scene;O=b.data.objects;D=O['DAD | R6'];T=O['P01 unique carry-size fire engine'];M=O[T.name+' mesh 0']
P=D.pose.bones;L=O['Left Hand | sculpt'];R=O['Right Hand | sculpt']
ACTORS=('DAD | R6','Redhead','BabySister');asset,save,dest=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+4]);print('old root, mesh',T.parent,M.parent.name,M.matrix_basis,flush=True)
def update(f):S.frame_set(f);b.context.view_layer.update()
def data(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get());m=e.to_mesh()
 try:
  v=np.array([list(e.matrix_world@p.co)for p in m.vertices],dtype='f');return v,[tuple(q.vertices)for q in m.polygons]
 finally:e.to_mesh_clear()
def vis(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get())
 while e:
  if e.hide_render:return False
  e=e.parent
 return True
before=set(O);b.ops.import_scene.gltf(filepath=str(asset));b.context.view_layer.update();new=[o for o in O if o not in before and o.type=='MESH'];assert len(new)==1
obj=new[0];raw=np.array([list(obj.matrix_world@v.co)for v in obj.data.vertices],dtype='f');lo=raw.min(0);hi=raw.max(0);length=3.18
# One fixed actual scale source: engine roughly spans adult Dad shoulder width 3.27m; long axis Y, source side profile.
xyz=(raw-np.array([*((lo+hi)/2)[:2],lo[2]]))*(length/(hi[1]-lo[1]));faces=[tuple(p.vertices)for p in obj.data.polygons];mesh_lo=xyz.min(0);mesh_hi=xyz.max(0)
truck=BV.FromPolygons(xyz.tolist(),faces,all_triangles=True);dim=[float(q)for q in mesh_hi-mesh_lo];print('new canonical truck physical dims',dim,flush=True)
# Cache real world mesh arrays per sample. Candidate ground/actor relations come from new true triangle BVH, not a bounding-box surrogate.
def state(f):
 update(f);arms={};actors={};
 for rt in ACTORS:
  for o in O[rt].children_recursive:
   if o.type=='MESH'and vis(o):actors[o.name]=data(o)
 for o in (L,R):arms[o.name]=data(o)
 return arms,actors
corners=np.array(list(itertools.product(*zip(mesh_lo,mesh_hi))))
def transform(a,yaw,pos):
 c,s=math.cos(yaw),math.sin(yaw);M0=np.array([[c,-s,0],[s,c,0],[0,0,1]],dtype='f');return (a-pos)@M0

def check(arms,actors,yaw,p,required,checkbody=True):
 c,s=math.cos(yaw),math.sin(yaw);M0=np.array([[c,-s,0],[s,c,0],[0,0,1]],dtype='f');pos=np.array(p,dtype='f');results={};bad={};near={};
 def query(n,g):
  v,ff=g;local=(v-pos)@M0; a=local.min(0);z=local.max(0)
  if any(z<=mesh_lo)or any(a>=mesh_hi):return 0
  return len(truck.overlap(BV.FromPolygons(local.tolist(),ff)))
 for name in required:
  n=query(name,arms[name]);results[name]=n
  if n==0:return results,{'NO_REAL_HAND_CONTACT':name}
 if checkbody:
  for name,g in actors.items():
   if name in required:continue
   n=query(name,g)
   if n:bad[name]=n
 return results,bad

def rank(f,arms,actors,mode):
 left=arms[L.name][0];right=arms[R.name][0];lc=left.mean(0);rc=right.mean(0);mid=(lc+rc)/2;cam=S.camera;cr=cam.matrix_world.to_quaternion()@V((1,0,0));ang=math.atan2(cr.y,cr.x)-math.pi/2
 old=np.array(T.matrix_world.translation);camold=V(tuple(old));req=[L.name,R.name] if mode in ('carry','prone')else[R.name];cands=[]
 if mode=='carry':
  for a,x,y,z in itertools.product((0.,-.10,.10,-.20,.20,-.35,.35),(0.,-.10,.10,-.22,.22),(.44,.52,.60,.68,.76,.84,.92,.36,1.0),(-.43,-.36,-.50,-.28,-.19,-.60,-.10,0.)):
   p=mid+np.array([x,-y,z]);cost=4*abs(x)+3*abs(a)+abs(y-.60)+abs(z+.35);cands.append((cost,ang+a,p))
 elif mode=='raised':
  for a,x,y,z in itertools.product((0.,-.12,.12,-.24,.24,-.40,.40),(0.,-.10,.10,-.22,.22,-.36,.36),(0.,-.10,.10,-.22,.22,-.34,.34),(.26,.32,.20,.38,.14,.44,.08,.50,.02)):
   p=rc+np.array([x,y,z]);cost=2.0*abs(x)+2.0*abs(y)+abs(a)+1.5*abs(z-.29);cands.append((cost,ang+a,p))
 elif mode=='prone':
  for a,x,y in itertools.product((0.,-.05,.05,-.1,.1,-.2,.2),(0.,-.05,.05,-.12,.12,-.20,.20),(1.15,1.22,1.29,1.36,1.43,1.50,1.57,1.64,1.71,1.78,.95,1.05)):
   p=np.array([mid[0]+x,mid[1]-y,.046]);cost=2*abs(x)+2*abs(a)+abs(y-1.50);cands.append((cost,a,p))
 opts=sorted(cands,key=lambda z:z[0]);good=[];fails=[];tested=0
 for cost,a,p in opts:
  tested+=1;touch,bad=check(arms,actors,a,p,req)
  if bad:
   if len(touch)==len(req) and all(touch.values()) and len(fails)<10:fails.append({'cost':cost,'root':p.tolist(),'yaw':a,'touch':touch,'bad':bad})
   continue
  # Count alone doesn't ensure readable palm support; real contact with both palm required, later direct support/ray and source review mandatory.
  proj=[screen(S,cam,V(tuple(p))+Q((0,0,1),a)@V(tuple(v)))for v in corners];x=[q.x for q in proj];y=[q.y for q in proj]
  o={'position':p.tolist(),'yaw':a,'contacts':touch,'screen_bounds':[min(x),max(x),min(y),max(y)],'tested':tested,'cost':cost};good.append(o)
  if len(good)>=5:break
 print('f',f,'mode',mode,'good',len(good),'tested',tested,'sample',good[:1],'fail',fails[:1],flush=True)
 return {'mode':mode,'camera_right':list(cr),'mid':mid.tolist(),'candidates':good,'near_invalid':fails,'tested':tested}

from mathutils import Matrix as MX
start=time.monotonic();baseQ=Q((0,0,1),-1.315)
for i,v in enumerate(obj.data.vertices):v.co=V(tuple(xyz[i]))
obj.data.update();M.data=obj.data;M.matrix_basis=MX.Identity(4);b.data.objects.remove(obj,do_unlink=True)
M['EP04 CC0 exact source asset SHA256']=hashlib.sha256(asset.read_bytes()).hexdigest();M['EP04 source uniform carry-size long metres']=length
for ma in M.data.materials:
 for n in ma.node_tree.nodes:
  if n.type=='TEX_IMAGE'and n.image and n.image.source=='FILE'and not n.image.packed_file:n.image.pack()
A=O['Right Arm | sculpt'];H=O['R6 | Head'];B=O['BabySister'];BH=O['BabySister | Head'];Rhead=O['Redhead | Head'];panel=O['First gate sign lacquered placard'];claim=O['First claim sign lacquered placard']
def key(o,n,f,v):setattr(o,n,v);o.keyframe_insert(n,frame=f)
def linear(o,paths,a,z):
 if o.animation_data and o.animation_data.action:
  for c in o.animation_data.action.fcurves:
   if c.data_path in paths:
    for k in c.keyframe_points:
     if a<=k.co.x<=z:k.interpolation='LINEAR'
    c.update()
def setT(f,p,yaw):
 key(T,'location',f,V(tuple(p)));key(T,'rotation_quaternion',f,Q((0,0,1),yaw));b.context.view_layer.update()
def camera(f,cam,p,q,lens):
 key(cam,'location',f,p);key(cam,'rotation_quaternion',f,q);key(cam.data,'lens',f,lens);b.context.view_layer.update()
def bb(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get());return np.asarray([list(e.matrix_world@V(k))for k in e.bound_box],dtype='f')
def projectpts(pts):
 cam=S.camera;return [screen(S,cam,V(tuple(v)))for v in pts]
def span(pts):
 vp=projectpts(pts);return [float(min(v.x for v in vp)),float(max(v.x for v in vp)),float(min(v.y for v in vp)),float(max(v.y for v in vp))]
def clear_prop(required):
 vv,ff=data(M);q=BV.FromPolygons(vv.tolist(),ff,all_triangles=True);near={};hands={};
 for r in ACTORS:
  for o in O[r].children_recursive:
   if o.type!='MESH'or not vis(o):continue
   a=bb(o);mn=a.min(0);mx=a.max(0)
   if np.any(mx<vv.min(0))or np.any(mn>vv.max(0)):continue
   xx,ff=data(o);n=len(q.overlap(BV.FromPolygons(xx.tolist(),ff)))
   if n and o.name in required:hands[o.name]=n
   elif n:near[o.name]=n
 return hands,near
# A/B fixed relative palms, C one source ground arrangement, E true raised
# supporting palm and F rear push. D is explicitly withheld: existing native
# story/grounded-snatch defects must remain OPEN; new truck needs its own solve.
allrows={};flags=[]
for f in range(1,45):
 arms,actors=state(f);mid=(arms[L.name][0].mean(0)+arms[R.name][0].mean(0))/2;pos=mid+np.array([0.,-.84,-.36]);yaw=-1.315
 ca,ba=check(arms,actors,yaw,pos,[L.name,R.name]);
 if ba:flags.append({'f':f,'kind':'carry','actual':ba})
 setT(f,pos,yaw);allrows[str(f)]={'source_interval':'A/B','touch':ca,'unexpected':ba,'projection':span(bb(M)),'ground_z':float(pos[2])}
print('A/B source native44',len([x for x in flags if x['kind']=='carry']),'flags',flush=True)
# C source single unchanged floor placement. Evaluate true new geometry and
# all visible actors over all47 native frames before choosing one placement.
cache={}
for f in range(45,92):
 a,z=state(f);cache[f]=(a,z)
base=(.64,2.58,.053);options=[]
for x,y,yaw in itertools.product((.64,.84,1.04,1.24,.44,.24), (2.58,2.80,2.36,3.0,2.14),(-.226,-.35,-.10,.0,-.5)):
 options.append((abs(x-base[0])+abs(y-base[1])+abs(yaw+.226)*.5,np.array([x,y,.053]),yaw))
choice=None
for cost,pos,yaw in sorted(options,key=lambda c:c[0]):
 fail=[]
 for f,(a,z) in cache.items():
  _,bad=check(a,z,yaw,pos,[],True)
  if bad:fail.append((f,bad));break
 if not fail:choice=(pos,yaw);break
assert choice is not None,'C source ground new vehicle intersects an actor, no waiver'
for f in range(45,92):
 update(f);setT(f,*choice);allrows[str(f)]={'source_interval':'C','ground_z':.053,'touch':{},'unexpected':{},'projection':span(bb(M))}
print('C source ground stable candidate',choice,flush=True)
# E source standing: canonical native arm aims inward while same real palm
# supports the vehicle at center chassis. The left sign hand stays untouched.
# Freeze untouched source input every frame before writing any interpolated key.
# Otherwise newly inserted E keys change the next source interpolation and
# compound camera/arm/Baby movement (caught by genuine current native checks).
frozenE={}
for f in range(126,172):
 update(f);cam=S.camera;frozenE[f]=(P['Right Arm'].rotation_quaternion.copy(),B.location.copy(),B.rotation_quaternion.copy(),cam.location.copy(),cam.rotation_quaternion.copy())
for f in range(126,172):
 update(f);arm=P['Right Arm'];q0,bl,bq,cl,cq=frozenE[f];arm.rotation_quaternion=q0.copy();B.location=bl.copy();B.rotation_quaternion=bq.copy();S.camera.location=cl.copy();S.camera.rotation_quaternion=cq.copy();b.context.view_layer.update();base=D.matrix_world@arm.parent.matrix@arm.parent.bone.matrix_local.inverted()@arm.bone.matrix_local;origin=(D.matrix_world@arm.matrix).translation;orig=data(R)[0].mean(0);v0=V(tuple(orig))-origin
 target=v0+V((-.9,.1,0.));rot=v0.rotation_difference(target);arm.rotation_quaternion=base.to_quaternion().inverted()@rot@base.to_quaternion()@q0;b.context.view_layer.update()
 rc=data(R)[0].mean(0);pos=rc+np.array([0.,0.,.32]);yaw=-1.622
 key(arm,'rotation_quaternion',f,arm.rotation_quaternion.copy());setT(f,pos,yaw)
 # Source infant remains foreground looking at Dad, no scale changed.
 old=B.location.copy();head0=BH.matrix_world.translation.copy();d0=H.matrix_world.translation-head0;d1=H.matrix_world.translation-(head0+V((-.95,-.80,0.)));yaw_delta=math.atan2(d1.y,d1.x)-math.atan2(d0.y,d0.x)
 key(B,'location',f,old+V((-.95,-.80,0.)));key(B,'rotation_quaternion',f,Q((0,0,1),yaw_delta)@B.rotation_quaternion.copy())
 cam=S.camera;oldRot=cam.rotation_quaternion.copy();camera(f,cam,cam.location.copy(),Q((0,0,1),math.radians(-.8))@cq,49.)
 b.context.view_layer.update();hands,bad=clear_prop([R.name]);
 if not hands or bad:flags.append({'f':f,'kind':'raised','hands':hands,'actual':bad})
 s1=span(bb(panel));s2=span(bb(M));s3=span(bb(BH));s4=span(bb(H));
 allrows[str(f)]={'source_interval':'E','right_palm_center':rc.tolist(),'actual_angle_change':rot.angle,'touch':hands,'unexpected':bad,'projection':s2,'sign_projection':s1,'baby_head_projection':s3,'dad_head_projection':s4}
 if min(s2[0],1-s2[1],s2[2],1-s2[3])<.012 or min(s1[0],1-s1[1],s1[2],1-s1[3])<.012 or min(s3[0],1-s3[1],s3[2],1-s3[3])<.012:flags.append({'f':f,'kind':'E source focal frame','car_screen':s2,'sign':s1,'baby':s3})
print('E source native46 checked',len([x for x in flags if x['kind']=='raised']), 'prop flags',len([x for x in flags if x['kind']=='E source focal frame']),'screen flags',flush=True)
# F source actual unique physical same model stays on real rug and both palms
# push behind it. The actual long truck requires a genuine camera track rather
# than scaling it smaller; actor route remains exact.
for f in range(172,221):
 arms,actors=state(f);mid=(arms[L.name][0].mean(0)+arms[R.name][0].mean(0))/2;pos=np.array([mid[0],mid[1]-1.50,.046]);yaw=0.
 ca,ba=check(arms,actors,yaw,pos,[L.name,R.name]);
 if ba:flags.append({'f':f,'kind':'prone','actual':ba})
 setT(f,pos,yaw);allrows[str(f)]={'source_interval':'F','touch':ca,'unexpected':ba,'ground_z':.046,'new_vehicle_position':pos.tolist()}
# Fit one fixed continuous source-motivated F camera relation and lens over
# all actual49 frames. Real native geometry bounds used for optics before
# later true mesh visible-face rays and actual Github stills.
selected=(172,184,197,208,220);geometry=[]
for f in selected:
 update(f);geometry.append([bb(M),bb(H),bb(O['Torso | sculpt']),bb(Rhead)])
V0=np.array(geometry,dtype='d');centers=np.array([allrows[str(f)]['new_vehicle_position']for f in selected]);cam=S.camera;pr=cam.data.view_frame(scene=S);ref=cam.data.lens
ww=abs(pr[1].x/-pr[1].z-pr[2].x/-pr[2].z);hh=abs(pr[0].y/-pr[0].z-pr[1].y/-pr[1].z)
# Blender view_frame corner ordering may be vertical in one axis: derive extents.
factor=np.array([[p.x/-p.z,p.y/-p.z]for p in pr]);ww=float(np.ptp(factor[:,0]));hh=float(np.ptp(factor[:,1]));assert ww>0 and hh>0
def ffit(x,dist,z,tx,tz,lens):
 eye=np.array([[x,p[1]-dist,z]for p in centers]);at=np.array([[tx,p[1]+3.75,tz]for p in centers]);dr=at-eye;dr/=np.linalg.norm(dr,axis=1)[:,None];rt=np.cross(dr,[0,0,1.]);rt/=np.linalg.norm(rt,axis=1)[:,None];up=np.cross(rt,dr);rel=V0-eye[:,None,None,:];depth=np.einsum('ijkl,il->ijk',rel,dr)
 if depth.min()<=.1:return 1e6,None
 xx=.5+np.einsum('ijkl,il->ijk',rel,rt)/depth*lens/ref/ww;yy=.5+np.einsum('ijkl,il->ijk',rel,up)/depth*lens/ref/hh
 lo=np.stack((xx.min(-1),yy.min(-1)),axis=-1);hi=np.stack((xx.max(-1),yy.max(-1)),axis=-1);mid=(lo+hi)/2;sz=hi-lo;P0=lambda n,t:np.mean(np.maximum(0,n-t)**2);M0=lambda n,t:np.mean(np.maximum(0,t-n)**2)
 score=150*(M0(lo[:,[0,1,3]],.023)+P0(hi[:,[0,1,3]],.977))+22*np.mean((mid[:,0,0]-.28)**2)+40*np.mean((sz[:,0,0]-.215)**2)+8*np.mean((mid[:,1,0]-.43)**2)+8*np.mean((mid[:,3,0]-.81)**2)+20*M0(sz[:,1,0],.12)+25*M0(sz[:,2,0],.42)+10*np.mean((mid[:,1,1]-.48)**2)+8*np.mean((mid[:,0,1]-.37)**2)+.015*(dist-7.5)**2
 return float(score),[lo.tolist(),hi.tolist()]
opts=[]
for x,dist,z,tx,tz,lens in itertools.product((-1.0,-.5,0,.5,1.,1.5), (6.8,7.4,8.0,8.6,9.2), (2.45,2.75,3.05,3.35),(-.8,-.4,0.,.4,.8),(1.35,1.65,1.95,2.25),(28.,31.,34.,37.)):
 pc=(x,dist,z,tx,tz,lens);cost,_=ffit(*pc);opts.append((cost,pc))
cost,pc=min(opts);x,dist,z,tx,tz,lens=pc;print('F camera actual full sampled source fit',cost,pc,ffit(*pc)[1],flush=True)
for f in range(172,221):
 update(f);cam=S.camera;p=allrows[str(f)]['new_vehicle_position'];eye=V((x,p[1]-dist,z));at=V((tx,p[1]+3.75,tz));camera(f,cam,eye,(at-eye).to_track_quat('-Z','Y'),lens);s0=span(bb(M));s1=span(bb(H));s2=span(bb(Rhead));
 allrows[str(f)].update({'camera_position':list(eye),'camera_focal_lens':lens,'projection':s0,'actual_head_screen':s1,'observer_head_screen':s2})
 if min(s0[0],1-s0[1],s0[2],1-s0[3])<.015 or min(s1[0],1-s1[1],s1[2],1-s1[3])<.015 or min(s2[0],1-s2[1],s2[2],1-s2[3])<.015:flags.append({'f':f,'kind':'F source focal frame','truck':s0,'Dad':s1,'observer':s2})
for o,p,a,z in ((T,{'location','rotation_quaternion'},1,91),(T,{'location','rotation_quaternion'},126,220),(D,{'pose.bones["Right Arm"].rotation_quaternion'},126,171),(B,{'location','rotation_quaternion'},126,171),(O['01E Excuse sign and lifted toy'],{'location','rotation_quaternion'},126,171),(O['01E Excuse sign and lifted toy'].data,{'lens'},126,171),(O['01F Prone push below eye level'],{'location','rotation_quaternion'},172,220),(O['01F Prone push below eye level'].data,{'lens'},172,220)):linear(o,p,a,z)
proof={'source_scope':'A/B C E F current genuine continuous physical geometry and optical candidate. D92-125 source interception motion explicitly NOT corrected or approved; all whole motion remains HOLD.','actual_rows':allrows,'actual_flags':flags,'source_uniform_model_max_dimension':length,'actual_asset_sha256':hashlib.sha256(asset.read_bytes()).hexdigest(),'continuous_F_camera_parameters':pc,'held_source_reference_model':True,'elapsed_s':time.monotonic()-start,'no_raster':True}
save.write_text(json.dumps(proof,indent=2,default=float)+'\n');print('Full current A/B C E F actual rows',len(allrows),'flags',len(flags),'first',flags[:7],'seconds',proof['elapsed_s'],flush=True)
# Preserve candidate for actual independent native review even if flags exist;
# never call this approved, don't auto-render.
update(144);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True,relative_remap=True)
