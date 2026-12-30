"""S03 narrative scene: coherent question, unopened proof, physical boomerang.
One approved Son/Mom/ Brother relationship state, one licensed shoe and brush.
All cuts are internal. F463–581 already immutable media; F582–809 this timeline.
"""
from pathlib import Path
import os,sys,json,math,hashlib
BASE=Path(__file__).resolve().parent;args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];MODE=args[0] if args else 'keys';FARGS=[int(x) for x in args[1:] if x.isdigit()];OUT=BASE/os.environ.get('SCENE03_OUT','render/S03-full-E');OUT.mkdir(parents=True,exist_ok=True)
src=BASE/'sl11_retake_g.py';os.environ['SL11_OUT']='audit/.S03_priorG';p={'__file__':str(src),'__name__':'scene03_priorG'};exec(compile(src.read_text().split("\nif __name__=='__main__':",1)[0],str(src),'exec'),p)
for k in ('b','st','S','cam','V','Q','M','e','rad','land','setcam','np','home','pivot','A','P','B','J','Jm','JB','shoe','GRIP','pin_now','sole','strap','drink','drink_geometry','lounge','ws','rel','brush','brush_geometry','BGRIP','brush_pin','barm','dm','real','setmisc'):globals()[k]=p[k]
p['pose11'](637);p['camera11'](637);b.context.view_layer.update()
baseA=A.matrix_basis.copy();baseB=B.matrix_basis.copy();baseJ={k:o.matrix_basis.copy() for k,o in J.items()};baseJB={k:o.matrix_basis.copy() for k,o in JB.items()}
base_shoe_q=shoe.matrix_world.to_quaternion().copy();base_shoe_p=shoe.location.copy();base_brush_q=brush.matrix_world.to_quaternion().copy();base_barm=barm.rotation_quaternion.copy()
blue=sole.data.materials[0];blues=strap.data.materials[0];mint=st.color('9adad1');mints=st.color('a8dbd0')
for n in (137,41,26,24):real['url'][n]=str(next((BASE/'Misc').rglob('texture.%04d.png'%n)))
sheets={('Brother',n):setmisc('Brother',n) for n in (88,137,41,26)}
sheets.update({('Son',n):setmisc('Son',n) for n in (17,24)})
def face_code(role,n):
 a=sheets[(role,n)];a[0].image=a[1]
def set_shoe(pos,rot):
 shoe.location=pos;shoe.rotation_euler=rot.to_euler()
def set_brush(pos,rot):
 brush.location=pos;brush.rotation_quaternion=rot
def pose_arm(o,q):o.rotation_mode='QUATERNION';o.rotation_quaternion=q
def local(v):return V(v)-lounge.location
def restore():
 A.matrix_basis=baseA;B.matrix_basis=baseB
 for k,o in J.items():o.matrix_basis=baseJ[k]
 for k,o in JB.items():o.matrix_basis=baseJB[k]
# Original stock shoulder windup, preserve closed exact hand until release.
oldH=json.loads((BASE/'locked/SL09-RETAKE-H/outgoing_547_551.json').read_text())['frames'][-1]
raised=M(oldH['joints_basis']['Left Arm']).to_quaternion();oldq=M(oldH['prop_world']).to_quaternion()
startarm=baseJ['Left Arm'].to_quaternion();empty_arm=V((-.5,0,-1.43)).rotation_difference(V((-.70,-.25,-1.30)))
waitarm=V((-.5,0,-1.43)).rotation_difference(V((-1.40,-.25,.12)))
# Original Brother wrist lowers actual rectangular package onto the empty middle sofa seat.
qflat=Q((0,0,1),rad(14))@M(((0,1,0),(0,0,-1),(-1,0,0))).transposed().to_quaternion()
BPOINT=V((.5,0,-1.43));midarm=BPOINT.rotation_difference(V((1.45,-.10,-.48)));stowarm=BPOINT.rotation_difference(V((1.10,.10,-.95)));armClear=Q((1,0,0),rad(-80));br_release=654;br_land=673
def brush_hand(f):
 qarm=base_barm.slerp(midarm,e(f,638,645)) if f<=645 else midarm.slerp(stowarm,e(f,645,654));pose_arm(barm,qarm);b.context.view_layer.update();q=base_brush_q.slerp(qflat,e(f,644,654));return brush_pin()-q@BGRIP,q
restore();brP,brQ=brush_hand(br_release);set_brush(brP,brQ);b.context.view_layer.update()
brMin=min((o.matrix_world@v.co).z for o in brush_geometry for v in o.data.vertices)-brP.z
brEnd=brP.copy();brEnd.z=1.163-brMin
print('BRUSH REST',local(brP),local(brEnd),flush=True)
# Actual released footwear root path, not a camera-facing duplicate. Preserve stock grip at both ends.
def windup(f):
 pose_arm(J['Left Arm'],startarm.slerp(raised,e(f,638,647)));b.context.view_layer.update();q=base_shoe_q.slerp(oldq,e(f,638,647));return pin_now()-q@GRIP,q
def bro_head(f):
 bh=baseJB['Head'].to_quaternion();t=e(f,685,714);r=e(f,717,724);u=e(f,744,755);q=bh.slerp(Q((0,0,1),rad(-24)),t);return Q((1,0,0),rad(-7*t+9*r))@Q((0,0,1),rad(10*u))@q
restore();release_frame=652;releaseP,releaseQ=windup(release_frame);set_shoe(releaseP,releaseQ);b.context.view_layer.update()
# Source f718 overhead soft comic hair-cap tap: no head penetration.
pose_arm(JB['Head'],bro_head(718));b.context.view_layer.update()
hair=[o for o in B.children_recursive if o.type=='MESH' and ('hair' in o.name.lower() or 'crown' in o.name.lower() or 'fringe' in o.name.lower())]
top=max((o.matrix_world@v.co).z for o in hair+[b.data.objects['Brother | Head']] for v in o.data.vertices)
hitQ=Q((0,0,1),rad(-16))@Q((1,0,0),rad(-34));hitp=JB['Head'].matrix_world.translation.copy();hitp.y-=.055;hitp.x+=.14
relvs=[shoe.matrix_world.inverted_safe()@o.matrix_world@v.co for o in (sole,strap) for v in o.data.vertices]
hitp.z=top-min((hitQ@v).z for v in relvs)+.035
# Catch coordinates are computed from exact same real original Son palm.
restore();pose_arm(J['Left Arm'],waitarm);b.context.view_layer.update()
catchQ=Q((0,0,1),rad(100))@Q((0,1,0),rad(28))@Q((1,0,0),rad(-8));catchP=pin_now()-catchQ@GRIP
print('PROJECTILE release/hit/catch',local(releaseP),local(hitp),local(catchP),flush=True)
def cubic(a,b0,c,d,t):
 return ((1-t)**3)*a+3*((1-t)**2)*t*b0+3*(1-t)*t*t*c+t**3*d
def flight(f):
 if f<=652:return releaseP,releaseQ
 if f<=718:
  t=(f-652)/66;v=releaseP.lerp(hitp,t);v.z+=2.45*4*t*(1-t)
  q=releaseQ.slerp(hitQ,t)@Q((.85,.45,.25),2*math.pi*2*t);return v,q
 if f<=751:
  t=(f-718)/33;v=cubic(hitp,ws((5.4,-.6,6.7)),ws((5.45,4.9,6.85)),ws((-4.70,4.6,6.1)),t);q=hitQ@Q((.55,.4,.75),math.tau*1.25*t);return v,q
 t=(f-751)/43;v=cubic(ws((-4.70,4.6,6.1)),ws((-6.0,4.8,5.95)),ws((-5.9,2.80,3.25)),catchP,t)
 q0=hitQ@Q((.55,.4,.75),math.tau*1.25);q=q0.slerp(catchQ,t)@Q((.6,.4,.2),math.tau*t);return v,q
# Cartoon graphics are intentionally nonsolid, derived from actual prop motion.
fx=[]
for i in range(4):
 o=st.part(None,(0,0,0),(.045,.045,1),'ffffff',0,name='S03 physical projectile trail '+str(i));o['VFX_only']=True;fx.append(o)
stars=[]
for i in range(3):
 o=st.part(None,(0,0,0),(.27,.10,.47),'ffeb19',.02,name='S03 comic orbit diamond '+str(i));o['VFX_only']=True;stars.append(o)
bang=st.part(None,(0,0,0),(.20,.10,.46),'ed4038',.045,name='S03 comic exclamation stem');dot=st.part(None,(0,0,0),(.18,.10,.18),'ed4038',.045,name='S03 comic exclamation dot')
for o in (bang,dot):o['VFX_only']=True
def hide(o,h):o.hide_render=h;o.hide_viewport=h
def set_fx(f):
 for o in fx+stars+[bang,dot]:hide(o,True)
 if 648<=f<=734:
  pos=shoe.location.copy()
  old=flight(max(653,f-6))[0] if f>=654 else pos+V((0,0,-.7))
  v=pos-old
  if v.length>.03:
   for i,o in enumerate(fx):
    a=pos-v.normalized()*(.44+i*.19)+V((0,(i-1.5)*.09,0));length=min(1.32,max(.42,v.length*(.75+.05*i)));hide(o,False);o.location=a-v.normalized()*length*.5;o.rotation_euler=v.to_track_quat('Z','Y').to_euler();o.scale.z=length
 if f>=720:
  h=JB['Head'].matrix_world.translation.copy()
  for i,o in enumerate(stars):
   t=rad(48+120*i)+(f-720)*.065;hide(o,False);o.location=h+V((math.cos(t)*.92,math.sin(t)*.58,1.02+.11*math.sin(t*2)));o.rotation_euler=Q((0,1,0),rad(45+8*math.sin(t))).to_euler()
  hide(bang,False);hide(dot,False);off=V((-.20,.71,.96));bang.location=h+off;dot.location=h+off+V((0,0,-.34));bang.rotation_euler.z=rad(-9);dot.rotation_euler.z=rad(-9)
# Camera pans along actual projectile and then returns over sofa. Physically within house boundaries.
def pose_scene(f):
 for o in fx+stars+[bang,dot]:hide(o,True)
 if f<=637:
  p['pose11'](f);sole.data.materials[0]=blue;strap.data.materials[0]=blues;brush['carrier']='SL.CH.BROTHER original Right Arm';shoe['carrier']='SL.CH.SON original Left Arm';return
 restore()
 face_code('Son',17 if f<766 else 24);face_code('Brother',88 if f<715 else 137 if f<720 else 41 if f<755 else 26)
 # Brother physical package leaves his actual right palm once, falls onto cushion and stays.
 if f<=br_release:
  bp,bq=brush_hand(f);set_brush(bp,bq);brush['carrier']='SL.CH.BROTHER original Right Arm'
 else:
  t=max(0,min(1,(f-br_release)/(br_land-br_release)));bp=brP.lerp(brEnd,t*t);set_brush(bp,brQ);brush['carrier']='IN_FLIGHT_SETDOWN' if f<br_land else 'LIVING_SOFA_CUSHION'
  pose_arm(barm,stowarm.slerp(armClear,e(f,654,659)) if f<=663 else armClear.slerp(Q((1,0,0),rad(-55)),e(f,675,700)))
 pose_arm(JB['Left Arm'],baseJB['Left Arm'].to_quaternion().slerp(Q((1,0,0),rad(-57)),e(f,638,681)))
 # Stable seated listener follows sole, frightens, then holds actual comic response.
 pose_arm(JB['Head'],bro_head(f))
 if f<=release_frame:
  pos,q=windup(f);set_shoe(pos,q);shoe['carrier']='SL.CH.SON original Left Arm'
 elif f<794:
  if f<766:arm=raised.slerp(empty_arm,e(f,652,656))
  else:arm=empty_arm.slerp(waitarm,e(f,766,773))
  pose_arm(J['Left Arm'],arm);b.context.view_layer.update();pos,q=flight(f);set_shoe(pos,q);shoe['carrier']='FREE_FLIGHT'
 else:
  u=e(f,796,809);catch_raised=Q((0.5180686712265015,-0.8529028296470642,-0.05800071731209755,0.028244972229003906));pose_arm(J['Left Arm'],waitarm.slerp(catch_raised,u));b.context.view_layer.update();q=catchQ.slerp(oldq,u);set_shoe(pin_now()-q@GRIP,q);shoe['carrier']='SL.CH.SON original Left Arm'
 # Source eyes/head anticipate hand throw and follow away, then satisfied catch.
 baseh=baseJ['Head'].to_quaternion()
 if f<766:
  glance=baseh.slerp(Q((0,0,1),rad(-10))@Q((1,0,0),rad(5)),e(f,638,642));glance=Q((1,0,0),rad(-12*e(f,642,652)+7*e(f,688,714)))@Q((0,0,1),rad(15*e(f,656,680)))@glance;opt=e(f,644,647)*(1-e(f,647,651));glance=Q((1,0,0),rad(-3*opt))@glance;pose_arm(J['Head'],glance)
 else:pose_arm(J['Head'],Q((0,0,1),rad(-9-3*e(f,766,777)+6*e(f,795,809)))@Q((1,0,0),rad(-1)))
 sole.data.materials[0]=mint if 648<=f<794 else blue;strap.data.materials[0]=mints if 648<=f<794 else blues
 b.context.view_layer.update();set_fx(f);b.context.view_layer.update()
def camera_scene(f):
 if f<=637:p['camera11'](f);return
 if f<715:
  t=e(f,650,688);u=e(f,688,714);eye=V((-4.90,-2.05,4.65)).lerp(V((-5.30,-.65,5.65)),t);eye=eye.lerp(V((-3.8,.35,5.20)),u)
  aim=V((-.25,2.10,3.59)).lerp(local(shoe.location)+V((.10,0,-.64)),t);aim=aim.lerp(V((1.7,-.60,3.8)),u*.72);setcam(ws(eye),ws(aim),23.2-1.5*t+1.0*u)
 elif f<766:
  t=e(f,715,755);setcam(ws((4.7,3.30,4.55)),ws((1.98,-.72,2.98+.08*t)),26.0+1.6*t)
 else:
  t=e(f,766,784);setcam(ws((-1.50,-5.33,5.05)),ws((-.68,1.55,3.05)),27.0+.8*t)
 b.context.view_layer.update()
def meta(f):
 return dict(f=f,pts=f/60,carrier=shoe.get('carrier'),brush_carrier=brush.get('carrier'),shoe_world=list(shoe.location),shoe_quat=list(shoe.matrix_world.to_quaternion()),palm=list(pin_now()),shoe_pin=(shoe.matrix_world@GRIP-pin_now()).length if f<=652 or f>=794 else None,brush_world=list(brush.location),brush_pin=(brush.matrix_world@BGRIP-brush_pin()).length if f<=654 else None,shoe_screen=land(shoe.location),son_eye=land(J['Head'].matrix_world@V((0,-.54,.48))),bro_eye=land(JB['Head'].matrix_world@V((0,-.54,.48))),actor_ids=[A['SL_actor_id'],B['SL_actor_id'],P['SL_actor_id']],source_misc=dict(son=17 if f<766 else 24,brother=88 if f<715 else 137 if f<720 else 41 if f<755 else 26),brush_support_z=brEnd.z+brMin if f>=br_land else None)
if __name__=='__main__':
 ff=list(range(582,810)) if MODE=='motion' else FARGS or [582,598,637,638,647,653,670,685,705,714,718,721,727,745,755,766,773,785,793,794,799,809];rr=[]
 for f in ff:
  pose_scene(f);camera_scene(f);rr.append(meta(f));S.render.filepath=str(OUT/f'f{f:05d}.png');b.ops.render.render(write_still=True)
  if (f in (617,685,721,799) and MODE=='motion') or (f==647 and MODE=='patch'):
   for im in b.data.images:
    if im.users and not im.packed_file and im.size[0]>0 and im.name not in ('Render Result','Viewer Node'):
     try:im.pack()
     except RuntimeError:pass
   S.render.filepath='//diagnostic.png';b.ops.wm.save_as_mainfile(filepath=str(OUT/f'S03_F{f}_reopen.blend'),compress=True)
 (OUT/'camera_contact.json').write_text(json.dumps(dict(scene='S03',native_range=[582,809],frames=rr,physical_release_frame=652,actual_catch_frame=794,brush_stow=[654,673],old_media=['SL09-H','SL10-F']),indent=2))
