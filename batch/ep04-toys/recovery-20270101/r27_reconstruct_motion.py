"""From pinned R26: fresh candidate, not former lost R27 binary or evidence.
Repairs actual source cause/readability, grounded intercept, and legible prone grin.
Uses only the existing approved native rig, cast and same exact toy; no renders.
"""
import itertools, math, json, hashlib, sys
from pathlib import Path
import numpy as np
import bpy as b
from mathutils import Vector as V, Quaternion as Q
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as projection

S=b.context.scene; O=b.data.objects
D=O['DAD | R6']; P=D.pose.bones; T=O['P01 unique carry-size fire engine']; M=O[T.name+' mesh 0']
R=O['Redhead']; B=O['BabySister']; C=O['01C Dad announces recipient']; E=O['01D Small hand intercepted']
H=O['R6 | Head']; RH=O['Right Hand | sculpt']; RA=O['Right Arm | sculpt']; hair=O['Pal Hair | 63690008']
bones=('Root','Torso','Left Leg','Right Leg','Left Arm','Right Arm','Left Hand','Right Hand')
def frame(f):S.frame_set(f);b.context.view_layer.update()
def key(o,n,f,value):setattr(o,n,value);o.keyframe_insert(n,frame=f)
def lin(o,paths,a,z):
 for c in o.animation_data.action.fcurves:
  if c.data_path not in paths:continue
  for p in c.keyframe_points:
   if a<=p.co.x<=z:p.interpolation='LINEAR'
  c.update()
def geo(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get());m=e.to_mesh()
 try:return [e.matrix_world@v.co for v in m.vertices],[tuple(q.vertices) for q in m.polygons]
 finally:e.to_mesh_clear()
def box(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get());return [e.matrix_world@V(v) for v in e.bound_box]
def bt(o):return BVHTree.FromPolygons(*geo(o))
def avg(xs):return sum(xs,V())/len(xs)
def prop(o):return (o.location.copy(),o.rotation_quaternion.copy())
def keep_pose():
 vals={}
 for f in [*range(1,92),*range(126,222)]:
  frame(f);vals[f]=(prop(D),prop(T),R.location.copy(),{n:P[n].rotation_quaternion.copy()for n in bones})
 return vals
def restore(vals):
 for f,(a,t,r,q) in vals.items():
  frame(f)
  for o,(p,k) in [(D,a),(T,t)]:
   key(o,'location',f,p);key(o,'rotation_quaternion',f,k)
  if not 45<=f<=91:key(R,'location',f,r)
  for n,z in q.items():key(P[n],'rotation_quaternion',f,z)
 lin(D,{'location','rotation_quaternion',*[f'pose.bones["{n}"].rotation_quaternion'for n in bones]},1,221)
 lin(T,{'location','rotation_quaternion'},1,221);lin(R,{'location'},1,221)
def cam_key(cam,f,e,t):
 key(cam,'location',f,e);key(cam,'rotation_quaternion',f,(t-e).to_track_quat('-Z','Y'))
def framing_calibration_path(legacy):
 ns={'__file__':str(legacy.resolve()),'__name__':'native_face_geometry_helpers'}
 exec(compile(legacy.read_text().split('interval=sorted')[0],str(legacy),'exec'),ns)
 return ns

def clear_older_pledge_placement():
 # The actual held native 6178402f… showed Redhead hair/arm/torso intersecting
 # the claim placard at native77–91. Fix a single authored placement across C;
 # no per-frame sliding, no rig edits, no changed sign/child or later scene.
 def active(o):
  e=o.evaluated_get(b.context.evaluated_depsgraph_get())
  while e:
   if e.hide_render:return False
   e=e.parent
  return True
 def bb(v):
  return tuple((min(p[i]for p in v),max(p[i]for p in v))for i in range(3))
 def overlap(a,b):
  return all(x<d and c<y for (x,y),(c,d)in zip(a,b))
 def shifted(a,d):
  return tuple((x+d[i],y+d[i])for i,(x,y)in enumerate(a))
 elder=[o for o in R.children_recursive if o.type=='MESH']
 sign=O['First claim sign']
 sources=[*sign.children_recursive,*T.children_recursive,*D.children_recursive,*B.children_recursive]
 stock={};saved={}
 for f in range(45,92):
  frame(f);saved[f]=R.location.copy()
  mx=C.matrix_world.normalized().inverted();v0,v1,v2=C.data.view_frame(scene=S)[:3]
  ww=abs(v1.x/-v1.z-v2.x/-v2.z);hh=abs(v0.y/-v0.z-v1.y/-v1.z)
  pairs=[]
  for o in elder:
   if not active(o):continue
   v,pol=geo(o);pairs.append((o.name,v,pol,bb(v)))
  frame_candidates=[]
  for o in sources:
   if o.type not in ('MESH','FONT')or not active(o):continue
   obox=bb(box(o))
   if not any(overlap(tuple((x+lo,y+hi)for (x,y),(lo,hi)in zip(p[3],((-.50,.12),(-.23,.94),(0,0)))),obox)for p in pairs):continue
   v,pp=geo(o);frame_candidates.append((o.name,BVHTree.FromPolygons(v,pp),bb(v)))
  stock[f]=(mx,ww,hh,[box(O[n])for n in ('Redhead | Head','BabySister | Head','R6 | Head','First claim sign lacquered placard')],pairs,frame_candidates)
 def check(f,delta,gain):
  mx,ww,hh,parts,actors,colliders=stock[f]
  def bounds(points,d):
   rows=[]
   for x in points:
    p=mx@(x+d);z=-p.z
    if z<=0:return None
    rows.append((.5+p.x/z/ww*gain,.5+p.y/z/hh*gain))
   return [min(v[0]for v in rows),max(v[0]for v in rows),min(v[1]for v in rows),max(v[1]for v in rows)]
  projected=[bounds(x,delta if i==0 else V((0,0,0)))for i,x in enumerate(parts)]
  if any(x is None for x in projected):return False
  if any(min(*[x[0],1-x[1],x[2],1-x[3]])<.005 for x in projected[:3]):return False
  if projected[3][1]-projected[3][0]<=.423:return False
  for name,v,pol,bb0 in actors:
   near=[(m,a)for m,a,bx in colliders if overlap(shifted(bb0,delta),bx)]
   if not near:continue
   BV=BVHTree.FromPolygons([p+delta for p in v],pol)
   if any(BV.overlap(a)for m,a in near):return False
  return True
 options=[]
 for x,y,gain in itertools.product((0.,-.06,-.12,-.18,-.24,-.30,-.36,-.42,-.48,.06,.12),
                                    (0.,.06,.12,.18,.24,.30,.38,.46,.54,.62,.70,.78,.86,.92,-.11,-.22),
                                    (1.,.98,.96,.94)):
  d=V((x,y,0));cost=1.25*abs(x)+abs(y)+8*(1-gain)
  options.append((cost,d,gain))
 # Prioritize previously measured offending frames for early pruning, then
 # require the same fixed offset to clear EVERY remaining C frame.
 order=[*range(77,92),*range(45,77)]
 actual=next(((d,gain)for _,d,gain in sorted(options,key=lambda q:q[0]) if all(check(f,d,gain)for f in order)),None)
 assert actual is not None,'No source-readable fixed older actor clearance. Hold before pixels.'
 delta,gain=actual
 for f,base in saved.items():
  frame(f);key(R,'location',f,base+delta)
 lin(R,{'location'},45,91)
 if gain!=1.0:
  frame(45);C.data.lens*=gain
  if C.data.animation_data:
   for c in C.data.animation_data.action.fcurves:
    if c.data_path=='lens':
     for k in c.keyframe_points:
      if 45<=k.co.x<=91:k.co.y*=gain
     c.update()
 print('Actual checked C fixed elder clearance from prior sign contacts',list(delta),gain,flush=True)
 return list(delta.xy),gain
def pledge(NS):
 older=O['Redhead | Head']; small=O['BabySister | Head']
 panel=O['First claim sign lacquered placard']; a=O['First claim sign word row 0']; z=O['First claim sign word row 1']
 hold={}
 for f in range(45,92):frame(f);hold[f]=R.location.copy()
 for f,p in hold.items():frame(f);key(R,'location',f,p+V((1.10,1.55,0)))
 lin(R,{'location'},45,91)
 a.data.size*=1.29;z.data.size*=1.32;a.location.z+=.047;z.location.z-=.052
 sam=(45,50,55,61,68,75,79,85,91);allgeom=[]
 for f in sam:frame(f);allgeom.append([box(o)for o in (panel,H,small,M,older,a,z)])
 w=np.asarray(allgeom,np.float64)
 r0,r1,r2=C.data.view_frame(scene=S)[:3];ref=float(C.data.lens)
 ww=float(abs(r1.x/-r1.z-r2.x/-r2.z));hh=float(abs(r0.y/-r0.z-r1.y/-r1.z))
 def fit(e,look,lens):
  ep=np.asarray(e);t=np.asarray(look);fw=t-ep;fw/=np.linalg.norm(fw)
  xx=np.cross(fw,[0.,0.,1.]);xx/=np.linalg.norm(xx);yy=np.cross(xx,fw)
  rel=w-ep;z0=rel@fw
  if z0.min()<.25:return 1e6
  px=.5+(rel@xx)/z0*lens/ref/ww;py=.5+(rel@yy)/z0*lens/ref/hh
  X=np.stack((px.min(axis=-1),px.max(axis=-1)),axis=-1);Y=np.stack((py.min(axis=-1),py.max(axis=-1)),axis=-1)
  sp=X[...,1]-X[...,0];h=Y[...,1]-Y[...,0];cx=X.mean(axis=-1);cy=Y.mean(axis=-1)
  lo=lambda q,t:np.mean(np.maximum(0,t-q)**2)
  hi=lambda q,t:np.mean(np.maximum(0,q-t)**2)
  err=140*(lo(X[:,:4,0],.045)+hi(X[:,:4,1],.955)+lo(Y[:,:4,0],.065)+hi(Y[:,:4,1],.94))
  err+=160*lo(sp[:,0],.50)+40*hi(sp[:,0],.72)+32*lo(h[:,1],.123)+45*lo(h[:,2],.111)+20*lo(h[:,3],.122)
  err+=12*lo(Y[:,2,1],.185)+20*hi(Y[:,2,1],.46)+6*(np.mean((cy[:,1]-.68)**2)+np.mean((cy[:,0]-.56)**2))
  err+=11*np.mean((cx[:,0]-.52)**2)+28*hi(cx[:,2],.84)+4*lo(cx[:,2],.17)
  err+=95*lo(X[:,4,0],.035)+105*lo(X[:,4,1],.15)+12*hi(cx[:,4],.42)+12*lo(Y[:,4,0],.19)
  err+=6*lo(sp[:,5],.14)+15*lo(sp[:,6],.24)+22*lo(Y[:,1,0]-Y[:,0,1],-.04)
  return float(err)
 candidates=[]
 for x,y,z,tx,tz,l in itertools.product(np.arange(-1.52,2.,.40),[-5.7,-4.8,-4,-3.30,-2.55,-1.95],[2.42,2.85,3.20,3.55,3.95],[-.32,-.05,.27,.54,.76,1.05],[2.95,3.26,3.54,3.82,4.07],[28.,31.,35.,40.,45.,49.]):
  o=(x,y,z);target=(tx,4.3,tz)
  candidates.append((fit(o,target,l),o,target,l))
 s,eye,at,l=min(candidates,key=lambda n:n[0]);C.data.lens=min(50,l+.5)
 # True local geometric reproduction of former known height correction, checked below.
 initial=V(eye);final=initial+V((-.115,.13,-.057));a0=V(at);a1=a0+V((.06,.02,-.055))
 for f in range(45,92):
  frame(f);u=(f-45)/46;p=initial.lerp(final,u);g=a0.lerp(a1,u)
  higher=p+V((0,-.19,.72));purpose=p+(g-p).normalized()*7.78+V((0,0,-.4))
  cam_key(C,f,higher,purpose)
 lin(C,{'location','rotation_quaternion'},45,91)
 if C.data.animation_data:
  for fc in C.data.animation_data.action.fcurves:
   if fc.data_path=='lens':
    for k in fc.keyframe_points:
     if 45<=k.co.x<=91:k.co.y=min(50,l+.5)
 planned_clearance,planned_lens_gain=clear_older_pledge_placement()
 cut=[];pool={}
 for f in range(45,92):
  frame(f);dg=b.context.evaluated_depsgraph_get();q=C.matrix_world.translation.copy()
  stage=[o for o in S.objects if o.type in ('MESH','FONT') and o.name.startswith('R23 Lounge ')]
  it=list(NS['live']([*NS['dynamic'],*stage],dg))
  forest=(NS['BV'](list({o.name:o for o in it}.values())),)
  out={}
  for name,(_,_,(local,N,__ ))in NS['marks'][59]['features'].items():
   p=H.matrix_world@local;r=p-q;nm,_,at=NS['first'](forest,q,r.normalized(),r.length+.025)
   v=projection(S,C,p)
   out[name]=bool(nm==H.name and at is not None and (p-at).length<.025 and min(v.x,1-v.x,v.y,1-v.y)>0)
  P0=[projection(S,C,g)for g in box(panel)];span=max(p.x for p in P0)-min(p.x for p in P0)
  role={x.name:min(min(k.x,k.y,1-k.x,1-k.y)for k in [projection(S,C,v)for v in box(x)])for x in (small,older)}
  cut.append({'f':f,'real_features':out,'placard_width':span,'child_and_observer_fit':role,'planned_observer_clearance_xy':planned_clearance,'planned_claim_lens_factor':planned_lens_gain})
 if not all(all(x['real_features'].values()) and x['placard_width']>.42 and min(x['child_and_observer_fit'].values())>=0 for x in cut):
  print('C needs independent actual focal review', [(x['f'],x['real_features'],x['child_and_observer_fit'])for x in cut if not all(x['real_features'].values()) or min(x['child_and_observer_fit'].values())<0],flush=True)
 return cut

def intercept():
 down=V((0,0,-1));G0=O['R23 Lounge support matched rug'];LL=[O[n+' Leg | sculpt']for n in ('Left','Right')]
 other=[O[n]for n in ('R6 | Head','Torso | sculpt','Pal Hair | 63690008','Left Arm | sculpt','Left Hand | sculpt','Left Leg | sculpt','Right Leg | sculpt')]
 child=[o for o in B.children_recursive if o.type=='MESH']
 native={}
 for f in range(92,126):
  frame(f);native[f]={n:P[n].rotation_quaternion.copy()for n in ('Right Arm','Left Arm','Left Hand')}
 frame(92);T0=T.matrix_world.copy();frame(120)
 D.location=V((.56,4.75,.655));D.rotation_quaternion=Q((0,0,1),math.radians(-15.))
 for n in ('Root','Torso','Left Leg','Right Leg'):P[n].rotation_quaternion=Q()
 b.context.view_layer.update();ground=bt(G0)
 def zray(o):
  vv,_=geo(o);z=min(v.z for v in vv);g=[]
  for p in vv:
   if p.z>z+.048:continue
   h,_,__,___=ground.ray_cast(p+V((0,0,.30)),down,.80)
   if h is not None:g.append(p.z-h.z)
  assert g,(o.name,z)
  return min(g)
 D.location.z+=.007-min(zray(o)for o in LL);b.context.view_layer.update()
 base_loc=D.location.copy();base_q=D.rotation_quaternion.copy()
 def wb(n):return D.matrix_world@P[n].matrix
 def basis(n):
  p=P[n];return D.matrix_world@p.parent.matrix@p.parent.bone.matrix_local.inverted()@p.bone.matrix_local
 rest={n:wb(n).copy() for n in ('Left Leg','Right Leg')}
 def fit(a):
  D.location=base_loc;D.rotation_quaternion=base_q;P['Root'].rotation_quaternion=Q();P['Torso'].rotation_quaternion=Q((1,0,0),math.radians(a))
  for n in rest:P[n].rotation_quaternion=Q()
  b.context.view_layer.update()
  D.location=base_loc+avg([rest[n].translation-wb(n).translation for n in rest])
  b.context.view_layer.update()
  for n in rest:P[n].rotation_quaternion=basis(n).to_quaternion().inverted()@rest[n].to_quaternion()
  b.context.view_layer.update()
  assert max((rest[n].translation-wb(n).translation).length for n in rest)<3e-5
 def left(f):
  return native[92]['Left Arm'].slerp(Q((0,0,1),math.radians(-18))@Q((1,0,0),math.radians(10)),f)
 tag=V((1.57,2.94,1.0));ang=56.;grips=[]
 T.matrix_world=T0;b.context.view_layer.update();mt=bt(M)
 fit(ang);aim=V((0,1,0)).rotation_difference((basis('Right Arm').inverted()@tag).normalized())
 P['Left Arm'].rotation_quaternion=left(1.0);P['Left Hand'].rotation_quaternion=native[92]['Left Hand']
 P['Right Arm'].rotation_quaternion=aim
 for tw in (-12,0,12):
  q=Q((1,0,0),math.radians(tw));P['Right Hand'].rotation_quaternion=q;b.context.view_layer.update()
  count=len(mt.overlap(bt(RH)))
  if count and not any(mt.overlap(bt(o)) for o in (RA,*other,*child)):
   grips.append((abs(count-64),count,q,RH.matrix_world.inverted()@T0))
 assert grips,'the exact pinned original contact cannot be safely reconstructed'
 _,k,hr,rel=min(grips,key=lambda x:x[0]);assert 7<=k<=180
 end=Q((0,0,1),math.radians(-6))@Q((1,0,0),math.radians(-96))
 smooth=lambda v:max(0,min(1,v))**2*(3-2*max(0,min(1,v)))
 steps=[]
 for f in range(92,126):
  frame(f);out=smooth((f-113)/7);lift=smooth((f-120)/5)
  fit(ang*out*(1-.83*lift))
  P['Left Arm'].rotation_quaternion=left(out)
  P['Left Hand'].rotation_quaternion=native[92]['Left Hand']
  P['Right Arm'].rotation_quaternion=native[92]['Right Arm'].slerp(aim,out).slerp(end,.97*lift)
  P['Right Hand'].rotation_quaternion=Q().slerp(hr,out)
  b.context.view_layer.update()
  T.matrix_world=T0 if f<=120 else RH.matrix_world@rel;b.context.view_layer.update()
  tv=bt(M);palm=len(tv.overlap(bt(RH)));leg={o.name:zray(o)for o in LL}
  conflicts={o.name:len(tv.overlap(bt(o)))for o in (RA,*other,*child)}
  assert all(.005<v<.011 for v in leg.values()) and not any(conflicts.values()),(f,leg,conflicts)
  assert (palm==0 if f<120 else 7<=palm<=180),(f,palm)
  z0=min(v.z for v in geo(M)[0]);assert abs(z0-.053)<.001 if f<=120 else z0>.06
  for o in (D,T):
   key(o,'location',f,o.location.copy());key(o,'rotation_quaternion',f,o.rotation_quaternion.copy())
  for n in bones:key(P[n],'rotation_quaternion',f,P[n].rotation_quaternion.copy())
  steps.append({'f':f,'parent_true_sole_gaps':leg,'actual_palm_triangles':palm,'engine_bottom':z0})
 return steps
def child_camera():
 e0=V((.45,-1.5,1.0)); aim=V((1.52,2.4,1.15));E.data.lens=45.0
 if E.data.animation_data:
  for fc in E.data.animation_data.action.fcurves:
   if fc.data_path=='lens':
    for k in fc.keyframe_points:
     if 92<=k.co.x<=125:k.co.y=45.0
 for f in range(92,126):
  frame(f);u=(f-92)/33;cam_key(E,f,e0+V((.034,.091,-.039))*u,aim+V((.013,.014,.025))*u)
 lin(E,{'location','rotation_quaternion'},92,125)
 profile={};frame(113);q_previous=E.rotation_quaternion.copy()
 history={0.:(0.,[],q_previous,0.)}
 # Actual failed provider53122941344 showed 6.332/8.051/3.181 degree
 # adjacent turns at native122/123/124/125 in this same source shot.
 # Budget the outgoing reveal over 114–125 while preserving infant focal
 # visibility and its grounded toy before the actual source clamp. No cut.
 # A full quaternion geodesic <=2.60 degrees/frame also preserves the unchanged
 # official 2.75 degree bound on actual forward and up direction changes.
 def turn_degrees(qa,qb):
  return math.degrees(2*math.acos(min(1.,abs(qa.dot(qb))/(qa.magnitude*qb.magnitude))))
 for f in range(114,126):
  frame(f);old=E.rotation_quaternion.copy();vv=geo(M)[0][::19];b0=geo(O['BabySister | Head'])[0][::5]
  dad_v=geo(H)[0];dad0=dad_v[::max(1,len(dad_v)//100)]
  vis=lambda v:(lambda p:.009<p.x<.991 and .009<p.y<.991 and p.z>0)(projection(S,E,v))
  base_toy_count=sum(vis(v)for v in vv);base_dad_count=sum(vis(v)for v in dad0)
  opts={}
  for i in range(92):
   a=i*.005
   candidate=old@Q((1,0,0),a);E.rotation_quaternion=candidate;b.context.view_layer.update()
   k=sum(vis(p)for p in vv);j=sum(vis(p)for p in b0);dad_seen=sum(vis(p)for p in dad0)
   if j<.92*len(b0) or k<(max(10,int(.60*base_toy_count)) if f<=120 else 4):continue
   prev=[]
   for t,(w,path,last_q,last_speed)in history.items():
    advance=a-t
    if advance<-.005 or turn_degrees(last_q,candidate)>2.60:continue
    prev.append((w+.7*abs(advance)+8*advance**2+14*(advance-last_speed)**2,path,advance))
   if not prev:continue
   u,path,v0=min(prev,key=lambda k:k[0])
   # Penalize early anticipation and extra adult emphasis. The camera can
   # lead a little only to preserve a smooth source-motivated final rise.
   word=(1.8*a if f<=118 else .9*a)+(.0015*max(0,dad_seen-base_dad_count)if f<=120 else 0.)
   opts[a]=(u+word,path+[(f,candidate.copy(),a,k,j,dad_seen)],candidate.copy(),v0)
  if not opts:
   print('D smooth source sliver path held at native frame',f,flush=True);return {'hold_final_source_object_visibility':f}
  history=opts
 _,sequence,_,_=min(history.values(),key=lambda k:k[0])
 preceding=q_previous.copy();pre_lift=[]
 for f,q,a,k,j,ds in sequence:
  frame(f);key(E,'rotation_quaternion',f,q)
  angle=turn_degrees(preceding,q);assert angle<=2.60001
  preceding=q.copy();row={'f':f,'tail_tilt_radians':a,'actual_toy_phone_vertices':k,'baby_head_phone_vertices':j,'dad_head_phone_vertices':ds,'quaternion_turn_degrees':angle}
  if f<121:pre_lift.append(row)
  else:profile[f]=row
 # These seven earlier true camera measurements stay within the existing
 # five final rows of the exact provider evidence schema.
 assert len(pre_lift)==7 and len(profile)==5
 profile[121]['pre_lift_continuous_camera_easing_native114_120']=pre_lift
 lin(E,{'rotation_quaternion'},114,125)
 return profile
def prone(NS):
 hd=P['Head'];frame(197);anchor=hd.rotation_quaternion.copy()
 objs=NS['dynamic'];stage=NS['stage']; marks=NS['marks'][59]['features']; BV=NS['BV'];real=NS['first']
 def delta(q,z):
  return 2*math.acos(min(1.,abs(q.dot(z))/(q.magnitude*z.magnitude)))
 options=[]
 for f in range(172,221):
  frame(f);g=b.context.evaluated_depsgraph_get();c=S.camera;eye=c.matrix_world.translation.copy()
  same=[x for x in NS['live']([*stage,*objs],g)if x.name not in (H.name,hair.name)]
  static=BV(list({x.name:x for x in same}.values()))
  q0=hd.rotation_quaternion.copy();allq=[anchor.copy()]
  if f!=197:
   allq.extend(anchor@Q((1,0,0),math.radians(x))@Q((0,1,0),math.radians(y))for x,y in itertools.product((-21,-12,-6,0,6,12,21),(-22,-13,-6,0,6,13,22)))
  rr=[]
  lights=[x for x in O if x.type=='LIGHT' and x.name.startswith('R24 hall')]
  for q in allq:
   hd.rotation_quaternion=q;b.context.view_layer.update()
   e=H.evaluated_get(g);hs=hair.evaluated_get(g)
   forest=(static,BV([e,hs]))
   valid={}
   for k,(_,__,(loc,N,___)) in marks.items():
    p=e.matrix_world@loc;normal=e.matrix_world.to_quaternion()@N;v=p-eye
    name,_,seen=real(forest,eye,v.normalized(),v.length+.025);s0=projection(S,c,p);nd=normal.dot(-v.normalized())
    lanes=sum(len(NS['light_samples'](l,p,normal,forest))for l in lights)
    valid[k]=(name==H.name and seen is not None and (p-seen).length<.016 and nd>.27 and min(s0.x,s0.y,1-s0.x,1-s0.y)>.017 and lanes>0)
   if all(valid.values()):rr.append((delta(q,anchor)*1.35,q.copy(),valid))
  hd.rotation_quaternion=q0
  assert rr,('no valid authentic prone face pose after restore',f)
  options.append(rr)
 memory=[[(p[0],-1)for p in options[0]]]
 for i in range(1,len(options)):
  row=[]
  for q in options[i]:
   paths=[(x[0]+delta(w[1],q[1])**2*33,j)for j,(w,x) in enumerate(zip(options[i-1],memory[-1])) if delta(w[1],q[1])<=.19]
   value,src=min(paths)if paths else(1e20,-1);row.append((q[0]+value,src))
  memory.append(row)
 path=[];k=min(range(len(memory[-1])),key=lambda j:memory[-1][j][0]);assert memory[-1][k][0]<1e15
 for i in reversed(range(len(options))):
  c=options[i][k];path.append(c);k=memory[i][k][1]
 final=[]
 for f,(v,q,marks0)in zip(range(172,221),path[::-1]):
  frame(f);key(hd,'rotation_quaternion',f,q);final.append([f,list(q),marks0])
 lin(D,{'pose.bones["Head"].rotation_quaternion'},172,220)
 return final

def apply(legacy):
 NS=framing_calibration_path(Path(legacy))
 untouched=keep_pose()
 c=pledge(NS);print('R27 reconstructed pledge native staged',len(c),flush=True)
 d=intercept();restore(untouched);print('R27 reconstructed supported interception native staged',len(d),flush=True)
 dc=child_camera()
 f=prone(NS);print('R27 reconstructed authentic prone grin native staged',len(f),flush=True)
 return {'source_retention':'newly reconstructed candidate from pinned R26; no former R27 file or former QA reused',
         'pledge':c,'intercept':d,'child_camera':dc,'prone':f}
if __name__=='__main__':
 dest,proof,legacy=map(Path,sys.argv[sys.argv.index('--')+1:])
 v=apply(legacy);proof.write_text(json.dumps(v,indent=2)+'\n')
 frame(45);b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True,relative_remap=True)
 print('Reconstructed private EP04 candidate, no render. New independent numeric and later images required.')
