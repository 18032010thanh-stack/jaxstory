"""SOURCE-ONLY S08 coherent scene draft. DO NOT RUN until S07 whole-scene
independent picture/physical gate and immutable outgoing state exist.
No new prop downloads, no alternate actor/rig. 208 native F2551..2758.
"""
from pathlib import Path
import hashlib,json,math,os,sys,importlib.util
BASE=Path(__file__).resolve().parent
LOCK=BASE/'locked/SCENE07_APPROVAL.json'
assert LOCK.exists(),'S07 independent full scene lock required before S08 production'
lock=json.loads(LOCK.read_text());assert lock['status'] in ('INDEPENDENT_SCENE_PASS','INDEPENDENT_PROVISIONAL_SCENE_PICTURE_PHYSICS_PASS')
src=BASE/lock['source_code']; assert hashlib.sha256(src.read_bytes()).hexdigest()==lock['source_code_sha256']
if lock.get('camera_configuration'):
 assert hashlib.sha256((BASE/lock['camera_configuration']).read_bytes()).hexdigest()==lock['camera_configuration_sha256']
if 'PROVISIONAL' in lock.get('asset_mode',''):os.environ['S07_PROVISIONAL_ORIGINAL']='1'
os.environ['SCENE07_OUT']='audit/.S08_source_prior'
old={'__file__':str(src),'__name__':'S07_locked'}
if os.getenv('S08_FAST_PACKED')=='1':
 adapter=BASE/'audit/S08_locked_stage_fast_adapter.py';old['__file__']=str(adapter);exec(compile(adapter.read_text(),str(adapter),'exec'),old)
else:exec(compile(src.read_text().split("\nif __name__=='__main__':",1)[0],str(src),'exec'),old)
for n in ('b','st','S','cam','V','Q','M','rad','e','land','setcam','H','DX','A','J','shoe','GRIP','pin_now','sole','strap','real','setmisc','blue','blues','mint','mints','arm','setshoe','hide','geom_sig','catchArm','zero','medal','mg','awardLocal','cv','w7','hinge','hingeR','hold_same','set_same','SUP','FLOOR'):globals()[n]=old[n]
old['pose_scene'](2550);old['camera_scene'](2550);b.context.view_layer.update()
prev=json.loads((BASE/lock['outgoing_state']).read_text())['frames'][-1]
def dm(a,z):return max(abs(a[i][j]-z[i][j]) for i in range(4) for j in range(4))
assert dm(shoe.matrix_world,prev['sole_world'])<1e-5 and dm(medal.matrix_world,prev['medal_world'])<1e-5
assert shoe['carrier']=='SL.CH.SON original Left Arm' and (shoe.matrix_world@GRIP-pin_now()).length<1e-5
sonRoot=A.matrix_world.copy();sonBasis=A.matrix_basis.copy();sonJ={n:o.matrix_basis.copy() for n,o in J.items()};startSole=shoe.matrix_world.copy();sonCarrierLocal=J['Left Arm'].matrix_world.inverted_safe()@shoe.matrix_world
# Explicit source elapsed-time cut: Dad has completed the chores and is
# already in bed. Source Mom enters a clean walking path, not the earlier
# shoes-off insert. Store the SAME existing two physical removed shoes
# off the gait path (do not delete, duplicate or hide the rigid props).
for i,(obj,geo) in enumerate(old['shoes']):
 old['place_rest'](obj,geo,H,(9.2+(-.83 if i==0 else .83),-3.5,.45),rad(-5 if i==0 else 7),SUP)
 for q in (obj,*geo):hide(q,False)
for q in (*old['marks'],*old['removedMud']):hide(q,True)
# Earlier wall fragments actually landed across the porch edge. Read-only
# Mom arrival confirms F2551–55 actual original right foot would hit two
# left fragments if left there. Source elapsed-time cleanup: same detached
# left debris pieces physically rest on adjacent real lawn, not walking
# path; right debris and actual wall opening unchanged.
for i,(obj,_,ix,iz) in enumerate(x for x in old['panels'] if x[2]<3):
 obj.location.x=11.8+3.0*(i%3);obj.location.y=4.0+3.0*(i//3);b.context.view_layer.update();mn=min((obj.matrix_world@v.co).z for v in obj.data.vertices);obj.location.z+=SUP-mn
b.context.view_layer.update()
# Exact persistent real Mom already loaded from approved E/earlier S02.
P=b.data.objects['Mom'];assert P['SL_actor_id']=='SL.CH.MOM_REAL';Jm={k:b.data.objects['Mom '+k] for k in J}
cast=json.loads((BASE/'render/cast-pack-E/cast_signature.json').read_text())['verified_models'];assert P['immutable_rig_mesh_signature']==cast['Mom']['signature'] and list(P.scale)==cast['Mom']['scale']
for k,h in cast['Mom']['body_objects'].items():assert geom_sig(b.data.objects['Mom | '+k])==h
MISC={}
for role,ids in {'Mom':[115,47,59],'Son':[17,5]}.items():
 for i in ids:
  real['url'][i]=str(next((BASE/'Misc').rglob('texture.%04d.png'%i)));node,im=setmisc(role,i);im.use_fake_user=True
  if not im.packed_file:im.pack()
  MISC[role,i]=(node,im)
def face8(role,i):n,im=MISC[role,i];n.image=im
# Same approved blue sunglasses, now visibly pushed up on same original
# Mom's hair per source plot. No new face or accessory geometry.
ga=b.data.objects['Mom | blue sunglasses plot variation'];glasses=[ga,*ga.children_recursive];glassesOld=ga.location.copy()
for o in (P,*P.children_recursive):hide(o,False)
ga.location=glassesOld+V((0,-.05,.49)) # read-only exact approved E hair/head BVH verified
for o in glasses:hide(o,False)
# Same Son actor, exact immutable approved cosmetic transformation members.
basehair=[o for o in A.children_recursive if o.name=='Son hair' or o.name.startswith('Son / curved asymmetric black lock')]
swapanchors=[b.data.objects['Son | transformation platinum hair and square frames'],b.data.objects['Son | transformation pearl necklace']]
swapobjects=[o for a in swapanchors for o in (a,*a.children_recursive)];assert len(basehair)==6 and len(swapobjects)>25
def restore_son(on):
 for o in basehair:hide(o,not on)
 for o in swapobjects:hide(o,on)
# Generic real background blue neighbor behind the PREVIOUS exterior
# camera and strictly outside prior physical Spa x<=6.90 H local. Source
# Mom arrives from that neighborhood; do not put a giant floor over Spa.
def box(n,loc,dim,mat,rr=.018):return old['box'](H,n,loc,dim,mat,rr)
box('S08 far actual blue neighbor facade',(11.0,29.5,6.3),(7.7,.34,12.6),'80b9dd')
box('S08 far actual warm roof overhang',(11.0,29.30,12.78),(8.05,1.2,.37),'80503d')
box('S08 far actual blue window',(11.0,29.25,6.1),(3.4,.12,4.1),'8cc6e4')
for x0 in (7.2,9.2,11.2,13.2,15.2):box('S08 true white roadside fence '+str(x0),(x0,28.2,.8),(.17,.17,1.6),'fffaf2')
box('S08 white actual distant fence rail',(11.2,28.2,.91),(8.16,.13,.13),'fffaf2')
# Adjacent physical distant extension entirely x>=6.95: no older Spa
# frame overlap, actual new floor begins beyond prior S07 foreground.
road8=box('S08 actual distant road extension',(10.8,26.7,-.10),(7.7,3.0,.19),'8b8b8e',0)
grass8=box('S08 actual distant grass',(10.8,30.15,-.10),(7.7,3.90,.19),'73bf69',0)
sp=importlib.util.spec_from_file_location('gait',BASE/'audit/r6_sagittal_footplant.py');md=importlib.util.module_from_spec(sp);sp.loader.exec_module(md)
def mom_stand(loc,yaw=0):
 for o in Jm.values():arm(o,zero)
 P.location=w7((*loc,3.0));P.rotation_mode='QUATERNION';P.rotation_quaternion=Q((0,0,1),yaw);b.context.view_layer.update()
 minz=min((b.data.objects['Mom | '+k].matrix_world@v.co).z for k in ('Left Leg','Right Leg') for v in b.data.objects['Mom | '+k].data.vertices);P.location.z+=SUP-minz;b.context.view_layer.update()
start=(DX,3.45);mom_stand(start);MGait=md.R6SagittalPlant(b,P,Jm,'Mom',SUP);xyz=w7((*start,0));segments=[(2551,2558,'Left Leg',-26,26),(2559,2566,'Right Leg',-26,26),(2567,2574,'Left Leg',-26,26),(2575,2582,'Right Leg',-26,26),(2583,2590,'Left Leg',-26,0)];MGait.plan((xyz.x,xyz.y),segments);end0=H.matrix_world.inverted_safe()@V(MGait.frames[2590]['root']);end=(end0.x,end0.y)
# Same actual former G sole+award against original Mom raised stock arm: read-only actual BVH yaw90 proposed orientation gave .393 deep carrier penetration; physically safer horizontal-facing yaw165/7 at true distal palm tip leaves zero noncarrier triangles and allowed .1717 small held overlap.
tip=V((-.5,0,-1.50))
def mom_palm():return Jm['Left Arm'].matrix_world@tip
receiveArm=Q((0,0,1),rad(8))@Q((1,0,0),rad(-86))
def mother(f):
 if f<=2590:
  for o in Jm.values():arm(o,zero)
  t=max(0,min(1,(f-2550)/40));gait=MGait.apply(f);arm(Jm['Left Arm'],Q((1,0,0),rad(8*math.sin(t*7*math.pi))));arm(Jm['Right Arm'],Q((1,0,0),rad(-8*math.sin(t*7*math.pi))));arm(Jm['Head'],Q((1,0,0),rad(-3)));face8('Mom',115)
 else:
  mom_stand(end);gait=None;u=e(f,2609,2618);arm(Jm['Left Arm'],zero.slerp(receiveArm,u));arm(Jm['Right Arm'],Q((1,0,0),rad(2)));arm(Jm['Head'],Q((0,0,1),rad(-8*e(f,2688,2699)))@Q((1,0,0),rad(-2)));face8('Mom',115 if f<=2597 else (59 if f>=2699 else 47))
 b.context.view_layer.update();return gait
def son(f):
 A.matrix_basis=sonBasis
 for k,o in J.items():o.matrix_basis=sonJ[k]
 restore_son(f>=2661);face8('Son',5 if f>=2661 else 17)
 # Genuine arm and original head lead the sole release, no root movement.
 tt=e(f,2651,2656);u=e(f,2657,2672);arm(J['Left Arm'],catchArm.slerp(Q((0,0,1),rad(-20))@catchArm,tt).slerp(zero,u));b.context.view_layer.update()
son(2656);hold_same();relP=shoe.matrix_world.translation.copy();relQ=shoe.matrix_world.to_quaternion().copy()
mother(2704);catchQ=Q((0,0,1),rad(165))@Q((1,0,0),rad(7));catchP=mom_palm()-catchQ@GRIP
momHead=Jm['Head'].matrix_world@V((0,0,.45))
# Read-only actual original same sole/award 48-native path BVH: prior near-head offset .78,-1.25,.35 hit Mom palm early F2702; tested .45,-1.9,.45 clears all noncarrier/structure and keeps actual source F2704 pin.
nearHead=momHead+V((.45,-1.90,.45))
def cubic(a,z,c,d,t):return a*(1-t)**3+3*z*(1-t)**2*t+3*c*(1-t)*t*t+d*t**3
def projectile8(f):
 if f<=2698:
  t=max(0,min(1,(f-2656)/42));pos=cubic(relP,relP+V((1.5,0,3.5)),nearHead+V((-1.9,-.6,2.0)),nearHead,t);q=relQ.slerp(catchQ,t)@Q((0,1,0),rad(360*math.sin(math.pi*t)))
 else:
  t=max(0,min(1,(f-2698)/6));pos=cubic(nearHead,nearHead+V((-.38,0,-.25)),catchP+V((.35,-.22,.15)),catchP,t);q=catchQ.copy()
 return pos,q
# Genuine procedural transformation puffs, trails and heart effects only.
puffs=[];trails=[];hearts=[]
for i in range(10):
 o=st.oval(None,(0,0,0),(1,1,1),('fdfbf4','faf8ef','f7f4e8')[i%3]);o.name='S08 source-inspired nonsolid restoration puff '+str(i);o['VFX_only']=True;puffs.append(o)
for i in range(4):
 o=old['box'](None,'S08 actual same sole velocity streak '+str(i),(0,0,0),(.10,.10,1.1),'ffffff',0);o['VFX_only']=True;trails.append(o)
def make_heart(i):
 vv=[]
 for j in range(48):
  t=math.tau*j/48;x=16*math.sin(t)**3/32;y=(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/32;vv.append((x,0,y))
 o=st.mesh('S08 original red heart effect '+str(i),vv,[tuple(range(48))]);o.data.materials.append(st.color('e42c44'));o['VFX_only']=True;return o
for i in range(5):hearts.append(make_heart(i))
state={}
def pose8(f):
 assert 2551<=f<=2758;state.clear();gait=mother(f);state['gait']=gait;son(f)
 ang=94*(1-e(f,2606,2619));hinge.rotation_quaternion=Q((0,0,1),rad(-ang));hingeR.rotation_quaternion=Q((0,0,1),rad(ang));b.context.view_layer.update()
 for o in (*puffs,*trails,*hearts):hide(o,True)
 if f<=2656:hold_same()
 elif f<2704:
  pos,q=projectile8(f);set_same(pos,q,'FREE_FLIGHT');previous,_=projectile8(f-1);d=pos-previous
  if d.length>.002:
   v=d.normalized();side=V((-v.y,v.x,0));side=side.normalized() if side.length>.001 else V((1,0,0))
   for i,o in enumerate(trails):
    o.location=pos-v*(.6+.22*i)+side*((i-1.5)*.23);o.rotation_mode='QUATERNION';o.rotation_quaternion=v.to_track_quat('Z','Y');o.scale.z=1.2+.18*i;hide(o,False)
 else:
  pin=mom_palm();set_same(pin-catchQ@GRIP,catchQ,'SL.CH.MOM_REAL original Left Arm');state['mom_pin']=(shoe.matrix_world@GRIP-pin).length
  if f<=2706:
   for i,o in enumerate(trails):o.location=shoe.matrix_world.translation+V((.2*i,-.1,.55+.2*i));o.rotation_mode='QUATERNION';o.rotation_quaternion=Q((0,1,0),rad(28));o.scale.z=.7*(1-e(f,2704,2707));hide(o,False)
 if 2654<=f<=2677:
  t=e(f,2654,2662);u=e(f,2661,2676);head=J['Head'].matrix_world@V((0,0,.4))
  for i,o in enumerate(puffs):
   a=math.tau*i/len(puffs);o.location=head+V((math.cos(a)*(.47+.75*t),math.sin(a)*(.43+.60*t),.10+.18*math.sin(a)+.25*t-.38*e(f,2660,2664)));o.scale=V((1,1,1))*(.45+1.10*t)*(1-u);hide(o,False)
 if f>=2720:
  for i,o in enumerate(hearts):
   u=((f-2720)/40+i*.19)%1;o.location=P.matrix_world.translation+V((-1.15-.17*i,-.88,.62+1.72*u));o.scale=V((1,1,1))*(.32+.16*math.sin(math.pi*u));hide(o,False)
 sole.data.materials[0]=mint if 2657<=f<2703 else blue;strap.data.materials[0]=mints if 2657<=f<2703 else blues;b.context.view_layer.update()
def camera8(f):
 loc=H.matrix_world.inverted_safe()@P.location;sky=(.30,.63,.94);normal=(.78,.73,.62)
 if f<=2597:cv(H,(loc.x-1.0,loc.y-5.8,3.0),(loc.x,loc.y,2.9),23.5,45,False,sky)
 elif f<2647:cv(H,(loc.x+.15,loc.y-5.7,3.0),(loc.x,loc.y,2.86),24.0,45,False,sky if f<=2619 else normal)
 elif f<2657:cv(H,(-4.8,-12.75,4.9),(-3.0,-8.45,3.85),20.0,30)
 elif f<2699:
  p=H.matrix_world.inverted_safe()@shoe.matrix_world.translation;u=e(f,2657,2698);v=e(f,2664,2676);eye=V((-4.8,-12.75,4.9)).lerp(V((-2.8+5.9*u,-12.9+1.7*u,5.3)),v);aim=V((-3.0,-8.45,3.85)).lerp(V((p.x,p.y,p.z-.24)),v)
  # Follow the same real sole around Mom's OUTER right side, not through
  # her body. Source rear/side arrival before true frontal payoff cut.
  if f>2676:
   t=e(2676,2657,2698);start=V((-2.8+5.9*t,-12.9+1.7*t,5.3))
   if f<=2686:eye=start.lerp(V((6.95,-11.35,5.3)),e(f,2676,2686))
   else:eye=V((6.95,-11.35,5.3)).lerp(V((7.25,-3.05,4.8)),e(f,2686,2698))
   dr=p-eye;side=V((dr.y,-dr.x,0));side.normalize();aim=V((p.x,p.y,p.z-.24))+side*(.52*e(f,2685,2698))
  cv(H,eye,aim,20.0+(17.5-20.0)*v,30)
 else:cv(H,(loc.x+.2,loc.y-6.15,3.2),(loc.x-.10,loc.y,2.9),25.0+.3*e(f,2707,2746),45)
 # Exact prior approved original R6 Mom material view: S02 FLAT/WORLD,
 # no S07 muscular ridge-outline effect or changed actual mesh/material.
 sh=S.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_cavity=True;sh.cavity_type='WORLD';sh.cavity_ridge_factor=.25;sh.cavity_valley_factor=.23;sh.show_specular_highlight=False;sh.show_shadows=False;b.context.view_layer.update()
def meta8(f):
 mat=lambda o:[list(r) for r in o.matrix_world]
 return dict(native=f,pts=f/60,actors=['SL.CH.SON','SL.CH.MOM_REAL'],source_root_son=mat(A),mom_root=mat(P),source_son_joints={k:mat(o) for k,o in J.items()},mom_joints={k:mat(o) for k,o in Jm.items()},same_sole=mat(shoe),same_award=mat(medal),carrier=shoe.get('carrier'),same_award_local_delta=dm(shoe.matrix_world.inverted_safe()@medal.matrix_world,awardLocal),state=state.copy(),camera=mat(cam),lens=cam.data.lens,source_restored_son=f>=2661,source_mom_expression=115 if f<=2597 else (47 if f<2699 else 59))
# This draft deliberately does not launch a render. Production requires
# actual latest parent/independent scene gate, physical source validation,
# full exact native scene proof and clean standalone reopens.
