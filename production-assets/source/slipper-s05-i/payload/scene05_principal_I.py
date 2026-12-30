"""S05 complete source-native principal authority -> comic chase F1283–1602.
One stable approved cast and exact S04 outgoing world states. No cut-level gate.
"""
from pathlib import Path
import sys,os,json,hashlib,math,importlib.util
BASE=Path(__file__).resolve().parent;argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];MODE=argv[0] if argv else 'keys';FARGS=[int(x) for x in argv[1:] if x.isdigit()];OUT=BASE/os.environ.get('SCENE05_OUT','render/S05-full-I');OUT.mkdir(parents=True,exist_ok=True)
lock=json.loads((BASE/'locked/SCENE04_APPROVAL.json').read_text());src=BASE/'scene04_school.py';assert lock['status']=='INDEPENDENT_SCENE_PASS' and hashlib.sha256(src.read_bytes()).hexdigest()==lock['source_code_sha256'];os.environ['SCENE04_OUT']='audit/.S05_prior';p={'__file__':str(src),'__name__':'s04_locked'};exec(compile(src.read_text().split("\nif __name__=='__main__':",1)[0],str(src),'exec'),p)
for n in ('b','st','S','cam','V','Q','M','rad','e','land','setcam','school','ws','local','home','A','B','P','J','Jm','JB','roles','joints','shoe','GRIP','pin_now','sole','strap','real','setmisc','blue','blues','mint','mints','phone','phone_geometry','phone_pin','PGRIP','cap','cap_geometry','cap_parent','JT','restL','raised','deskTop','arm','setshoe','setphone','fit_eye','hide','geom_sig'):globals()[n]=p[n]
p['pose_scene'](1282);p['camera_scene'](1282);b.context.view_layer.update();out=json.loads((BASE/'locked/SCENE04_OUTGOING_1278_1282.json').read_text())['frames'][-1];assert (shoe.location-V(out['shoe_world'])).length<1e-6 and (phone.location-V(out['phone_world'])).length<1e-6;assert max(abs(cap.matrix_world[i][j]-out['cap_world'][i][j]) for i in range(4) for j in range(4))<1e-6
oldshoeP=shoe.location.copy();oldshoeQ=shoe.matrix_world.to_quaternion().copy();oldcap=cap.matrix_world.copy();oldphone=phone.matrix_world.copy();sonRoot=A.matrix_world.copy();sonLeft=J['Left Arm'].rotation_quaternion.copy();sonRight=J['Right Arm'].rotation_quaternion.copy();sonHead=J['Head'].rotation_quaternion.copy();capScale=oldcap.to_scale();capRel=[cap.matrix_world.inverted_safe()@o.matrix_world@v.co for o in cap_geometry for v in o.data.vertices];previous_school_fx=[x[0] for x in p['cloud']]+p['rain']+p['trail']+p['stars']+[p['bang'],p['dot'],p['hitmark']]
# Actual classroom rear sector was out of sight in earlier scene. Cut it into
# solid door jamb/lintel now; actual corridor and threshold contiguous floors.
for nm in ('School solid back wall','School green panel back','School ivory rail back','School rear white window frame 0','School rear green pane 0'):
 o=b.data.objects.get(nm);assert o is not None;b.data.objects.remove(o,do_unlink=True)
left=-.10;right=4.70;opening_h=5.90;doorX=(left+right)/2;walkX=2.20;floor_top=-.005

def insidebox(n,loc,dm,c,r=.014):return st.part(school,loc,dm,c,r,name=n)
for a,z in ((-8.0,left),(right,8.0)):
 x=(a+z)/2;insidebox('S05 classroom rear separated wall '+str(a),(x,-6.55,4.5),(z-a,.26,9.0),'f2e9d2',0);insidebox('S05 rear actual green panel '+str(a),(x,-6.397,.82),(z-a,.035,1.64),'56a783',0);insidebox('S05 rear actual ivory rail '+str(a),(x,-6.397,1.66),(z-a,.09,.12),'fafaf3',0)
insidebox('S05 rear actual opening lintel',(doorX,-6.55,(9+opening_h)/2),(right-left,.26,9-opening_h),'f2e9d2',0)
for x in (left-.08,right+.08):insidebox('S05 original authored wood jamb '+str(x),(x,-6.41,opening_h/2),(.15,.24,opening_h),'a56d33',.015)
insidebox('S05 actual wood lintel trim',(doorX,-6.41,opening_h+.07),(right-left+.3,.24,.20),'b68142',.012)
insidebox('S05 corridor actual floor',(doorX,-8.98,-.13),(right-left,4.56,.25),'7893ab',0)
# 1.1-unit blue-gray tile grid as independent inlaid visual surfaces, flush.
for x in [left+.55+i*1.09 for i in range(4)]:
 for y in [-10.50,-9.41,-8.32,-7.23]:insidebox('S05 physical corridor tile %s %s'%(x,y),(x,y,-.010),(1.075,1.075,.009),'839aae',0)
for x in (left-.19,right+.19):insidebox('S05 corridor actual side wall '+str(x),(x,-8.93,3.10),(.24,4.75,6.20),'dce8ed',0)
insidebox('S05 corridor back wall',(doorX,-11.25,3.1),(right-left+.45,.22,6.2),'c5dbe6',0)
insidebox('S05 corridor ceiling',(doorX,-8.93,6.14),(right-left+.6,4.8,.16),'f5f8f7',0)
insidebox('S05 corridor distant light',(doorX,-9.9,5.98),(2.58,.48,.12),'ffffff',.01)
# Approved original Principal only; keep immutable roles and genuine MISC.
CAST=BASE/'render/cast-pack-E/Slipper_Cast_Authoring.blend';ap=json.loads((BASE/'locked/CAST_E/APPROVAL.json').read_text());assert hashlib.sha256(CAST.read_bytes()).hexdigest()==ap['sha256'];names=json.loads((BASE/'audit/approved_all_role_names.json').read_text());exp=json.loads((BASE/'render/cast-pack-E/cast_signature.json').read_text())['verified_models']['Principal'];want=names['SL.CH.PRINCIPAL']['all_objects']
with b.data.libraries.load(os.environ['SLIPPER_CAST_RUNTIME'],link=False) as (s,d):d.objects=want
for o in d.objects:
 if o is not None and o.name not in S.collection.objects:S.collection.objects.link(o)
Pr=b.data.objects['Principal'];JP={k:b.data.objects['Principal '+k] for k in J};assert Pr['SL_actor_id']=='SL.CH.PRINCIPAL' and Pr['immutable_rig_mesh_signature']==exp['signature'] and list(Pr.scale)==exp['scale']
for k,h in exp['body_objects'].items():assert geom_sig(b.data.objects['Principal | '+k])==h
for o in [Pr,*Pr.children_recursive]:o.hide_render=False;o.hide_viewport=False
for v in JP.values():v.rotation_mode='QUATERNION';v.rotation_quaternion=Q((1,0,0),0)
Pr.rotation_mode='QUATERNION';Pr.rotation_quaternion=Q((0,0,1),math.pi);Pr.location=ws((walkX,-8.75,3.0));b.context.view_layer.update()
MISC={}
for role,ids in [('Principal',[17,134,28,16]),('Son',[17,16,134])]:
 for n in ids:real['url'][n]=str(next((BASE/'Misc').rglob('texture.%04d.png'%n)));MISC[role,n]=setmisc(role,n)
def face(role,n):x=MISC[role,n];x[0].image=x[1]
# Exterior same school's self-built outer shell, front and side physically
# connected. Surface textures original authored, no reference pixel imagery.
ext=st.empty('S05 self-built physical Maple Street school exterior',(40,35,0),home)
def ew(v):return ext.matrix_world@V(v)
def extbox(n,c,d,col,r=.012):return st.part(ext,c,d,col,r,name=n)
def mappedmat(n,file,col):
 m=st.mat(n,col);tx=m.node_tree.nodes.new('ShaderNodeTexImage');tx.image=b.data.images.load(str(BASE/'fabric'/file),check_existing=True);tx.image.pack();m.node_tree.nodes.active=tx;tx.extension='REPEAT';m.node_tree.links.new(tx.outputs['Color'],m.node_tree.nodes['Principled BSDF'].inputs['Base Color']);return m
tilemat=mappedmat('S05 authored blue tile grout','school_corridor_tile.png',(.36,.48,.60));cor=b.data.objects['S05 corridor actual floor'];cor.data=cor.data.copy();cor.data.materials.clear();cor.data.materials.append(tilemat);
brick=mappedmat('S05 authored red brick','school_red_brick.png',(.66,.23,.15));grass=mappedmat('S05 authored natural grass','school_grass.png',(.32,.68,.23))
def texbox(n,c,d,ma,reps):
 o=extbox(n,c,d,ma,0);o.data=o.data.copy();uv=o.data.uv_layers.active or o.data.uv_layers.new()
 for po in o.data.polygons:
  nd=max(range(3),key=lambda k:abs(po.normal[k]));j,k=(0,1) if nd==2 else ((0,2) if nd==1 else (1,2))
  for i in po.loop_indices:
   v=o.data.vertices[o.data.loops[i].vertex_index].co;uv.data[i].uv=(v[j]/reps[0]+.5,v[k]/reps[1]+.5)
 return o
# Grass beneath but not coplanar with actual sidewalk.
exGrass=texbox('S05 actual green lawn',(2,2,-.19),(62,58,.28),grass,(4,4));walkFront=extbox('S05 actual front sidewalk',(-1.50,-3.15,-.095),(22,4.65,.18),'e1ded3',.015);walkSide=extbox('S05 actual side sidewalk',(-10.70,3.98,-.095),(4.75,16.0,.18),'e1ded3',.015)
for name,xyz,dim in [('front',(0,-.72,4.86),(16.0,.22,9.72)),('right',(7.91,3.75,4.86),(.22,9.2,9.72)),('left',(-7.91,3.75,4.86),(.22,9.2,9.72)),('back',(0,8.24,4.86),(16,.22,9.72))]:texbox('S05 school red brick '+name+' actual wall',xyz,dim,brick,(4.8,3.8))
extbox('S05 school actual roof slab',(0,3.75,9.82),(16.35,9.45,.24),'f0eee4',.025);extbox('S05 exterior roof white trim front',(0,-.88,9.72),(16.4,.20,.30),'e8e7e0',.012);extbox('S05 exterior roof white trim side',(8.06,3.74,9.72),(.18,9.45,.30),'e8e7e0',.012)
for z in (4.80,9.22):
 extbox('S05 facade horizontal white front trim '+str(z),(0,-.88,z),(16.10,.16,.18),'f5f5ec',.008);extbox('S05 facade horizontal white side trim '+str(z),(8.06,3.75,z),(.16,9.2,.18),'f5f5ec',.008);extbox('S05 facade horizontal white left trim '+str(z),(-8.06,3.75,z),(.16,9.2,.18),'f5f5ec',.008)
for x in (-5.7,-2.8,.15,3.3,6.1):
 for z in (2.50,6.90):
  if x==-2.8 and z<3:continue
  extbox('S05 front window white trim '+str(x)+' '+str(z),(x,-.856,z),(1.85,.16,2.40),'f1efe5',.018);extbox('S05 front actual blue window '+str(x)+' '+str(z),(x,-.955,z),(1.60,.035,2.13),'b2d8e8',.012)
for y in (1.0,3.70,6.30):
 for z in (2.50,6.90):
  extbox('S05 side window white trim '+str(y)+' '+str(z),(8.04,y,z),(.17,1.88,2.36),'f1efe5',.018);extbox('S05 side actual blue window '+str(y)+' '+str(z),(8.142,y,z),(.035,1.60,2.10),'b2d8e8',.012);extbox('S05 left side window white trim '+str(y)+' '+str(z),(-8.04,y,z),(.17,1.88,2.36),'f1efe5',.018);extbox('S05 left side actual blue window '+str(y)+' '+str(z),(-8.142,y,z),(.035,1.60,2.10),'b2d8e8',.012)
extbox('S05 front school door white surround',(-2.60,-.91,2.55),(3.5,.22,5.1),'dedbd3',.018);extbox('S05 real blue entrance panels',(-2.60,-1.045,2.46),(3.10,.08,4.84),'3878b7',.010);extbox('S05 blue door central seam',(-2.60,-1.104,2.45),(.045,.022,4.75),'b9d1de',0)
extbox('S05 actual school sign plaque',(-2.60,-.98,5.62),(8.7,.14,.84),'edece1',.015);st.text(ext,(-2.60,-1.065,5.62),'MAPLE STREET MIDDLE SCHOOL',.40,'344d70')
# Actual self-built trees to read in front outside angle; no external scene asset.
for i,(x,y,r) in enumerate([(-15.2,7.2,1.48),(-13.9,-7.8,1.26),(10.0,5.0,1.42)]):
 extbox('S05 tree trunk '+str(i),(x,y,1.30),(.42,.38,2.60),'775338',.06)
 for j,(dx,dy,z) in enumerate([(-.60,0,2.69),(.45,.2,2.82),(0,-.28,3.44),(0,.47,3.16)]):
  o=st.oval(ext,(x+dx,y+dy,z),(r*1.46,r*1.24,r*1.38),['468443','438647','559948','497f3d'][j]);o.name='S05 own tree crown %s %s'%(i,j)
b.context.view_layer.update()
# Immutable original stock rigid feet, exact fixed world planted support.
sp=importlib.util.spec_from_file_location('rigid_footplant_path',BASE/'audit/rigid_footplant_path.py');md=importlib.util.module_from_spec(sp);sp.loader.exec_module(md);Gait=md.RigidFootPlantPath
# Continuous actual porch/corridor/threshold route. World neutral root adjusted
# from exact real sole points; floor top -.005, planted support +.002.
int_start=ws((walkX,-8.65,3.0));int_end=ws((walkX,-6.15,3.0));int_yaw=lambda s:math.pi+rad(28)*max(0,min(1,(s-.42)/.58))**2;int_walk=Gait(b,Pr,JP,'Principal',int_start,int_end,1283,1303,4,int_yaw,floor=-.003)
# Physical outside route around own real building corner, no root teleport
# between the two camera views. Straight x, smooth quarter turn, straight y.
startx=-5.05;y0=-3.40;curveStart=-8.60;rrad=2.10;cy=y0+rrad;l1=startx-curveStart;l2=rrad*math.pi/2;l3=9.0;total=l1+l2+l3

def route(s):
 d=max(0,min(1,s))*total
 if d<=l1:return V((startx-d,y0,3.0))
 if d<=l1+l2:
  a=(d-l1)/rrad;return V((curveStart-rrad*math.sin(a),cy-rrad*math.cos(a),3.0))
 return V((curveStart-rrad,cy+(d-l1-l2),3.0))
def heading(s):
 d=max(0,min(1,s))*total;theta=math.pi if d<=l1 else math.pi-min(math.pi/2,(d-l1)/rrad) if d<=l1+l2 else math.pi/2;return theta+math.pi/2
path=lambda s:ew(route(s));ext_walk=Gait(b,Pr,JP,'Principal',path(0),path(1),1481,1602,17,heading,floor=-.003,path_fn=path)
baseP={k:o.matrix_basis.copy() for k,o in JP.items()};
# Physically continue the outgoing same prop and cap while first Principal angle
# hides them from camera by framing, not by deleting actual world geometry.
baseQ=p['p']['oldq'].copy();catchArm=p['raised'].copy();catchF=1307
arm(J['Left Arm'],catchArm);arm(J['Head'],Q((0,0,1),rad(8))@Q((1,0,0),rad(-3)));b.context.view_layer.update();catchP=pin_now()-baseQ@GRIP;carryLocal=J['Left Arm'].matrix_world.to_quaternion().inverted()@baseQ
endcapQ=Q((0,0,1),rad(-10));capmin=min((endcapQ@V((v.x*capScale.x,v.y*capScale.y,v.z*capScale.z))).z for v in capRel);endcapP=ws((6.93,2.0,-.001-capmin));capR=oldcap.to_quaternion()
leftOrder=Q((0.7153992056846619, -0.6908529996871948, -0.07261157780885696, 0.07519148290157318));rightPanic=Q((0,1,0),rad(-5))@Q((0,0,1),rad(0))@Q((1,0,0),rad(-115));leftPanic=Q((0.4383711516857147, -0.8987940549850464, 0.0, 0.0));zero=Q((1,0,0),0)
# Nonsolid procedural sweat / lens glint / actual velocity streaks.
sweat=[];gl=[];trail5=[]
for i in range(3):
 o=st.oval(None,(0,0,0),(.11,.045,.23),'7ac7ea');o.name='S05 comic sweat '+str(i);o['VFX_only']=True;sweat.append(o)
for i in range(4):
 o=st.part(None,(0,0,0),(.045,.045,.45),'ffffff',0,name='S05 comic glasses glint '+str(i));o['VFX_only']=True;o.rotation_mode='QUATERNION';gl.append(o)
for i in range(4):
 o=st.part(None,(0,0,0),(.073,.073,1.0),'ffffff',0,name='S05 actual slipper travel streak '+str(i));o['VFX_only']=True;trail5.append(o)

def cubic(a,b0,c,d,t):return a*(1-t)**3+b0*3*(1-t)**2*t+c*3*(1-t)*t*t+d*t**3
def cap_settle(f):
 t=e(f,1282,1326);q=capR.slerp(endcapQ,t);pos=oldcap.translation.lerp(endcapP,t);pos.z+=.90*4*t*(1-t);cap.parent=None;cap.matrix_world=M.LocRotScale(pos,q,capScale)
def shoe_inside(f):
 if f<=catchF:
  t=e(f,1282,catchF);arm(J['Left Arm'],sonLeft.slerp(catchArm,e(f,1288,catchF)));arm(J['Head'],sonHead.slerp(Q((0,0,1),rad(8))@Q((1,0,0),rad(-3)),t));b.context.view_layer.update();pos=cubic(oldshoeP,ws((-1.4,2.0,6.7)),ws((-6.70,-3.45,5.85)),catchP,t);q=oldshoeQ.slerp(baseQ,t);setshoe(pos,q);shoe['carrier']='FREE_FLIGHT' if f<catchF else 'SL.CH.SON original Left Arm'
 elif f<=1475:
  if 1384<=f<1439:
   # Source near-sleeve/side-profile anticipation then actual original
   # head-and-shoulder turn. Root/body/feet remain planted exactly as H.
   t=e(f,1384,I_CONFIG['challenge_reveal_end']);q0=Q((0,0,1),rad(I_CONFIG['challenge_arm_initial_yaw']))@catchArm
   arm(J['Left Arm'],q0.slerp(catchArm,t));arm(J['Head'],Q((0,0,1),rad(I_CONFIG['challenge_head_initial_yaw']*(1-t)+20*t))@Q((1,0,0),rad(-3-4*t)))
   b.context.view_layer.update();q=J['Left Arm'].matrix_world.to_quaternion()@carryLocal if t<1-1e-8 else baseQ;setshoe(pin_now()-q@GRIP,q);shoe['carrier']='SL.CH.SON original Left Arm'
  else:
   turn=e(f,1384,1395);arm(J['Left Arm'],catchArm);arm(J['Head'],Q((0,0,1),rad(8-18*e(f,1378,1384)+30*turn))@Q((1,0,0),rad(-3-4*turn)));b.context.view_layer.update();setshoe(pin_now()-baseQ@GRIP,baseQ);shoe['carrier']='SL.CH.SON original Left Arm'
 else:
  t=e(f,1475,1480);arm(J['Left Arm'],catchArm.slerp(zero,t));arm(J['Head'],Q((0,0,1),rad(23)));b.context.view_layer.update();start=catchP;pos=cubic(start,ws((-3.5,-1.6,6.1)),ws((.1,-3.2,6.3)),ws((2.2,-4.4,5.2)),t);setshoe(pos,baseQ.slerp(Q((0,0,1),rad(30)),t));shoe['carrier']='FREE_FLIGHT'
 sole.data.materials[0]=blue if f>=catchF else mint;strap.data.materials[0]=blues if f>=catchF else mints

def run_s(f):return .018+.970*max(0,min(1,(f-1481)/121))
def outside_shoe_position(f):
 s=run_s(f);q0=max(0,s-.17);pr=route(q0);theta=heading(q0)-math.pi/2;tan=V((math.cos(theta),math.sin(theta),0));outward=V((-tan.y,tan.x,0))
 if s<.17:pr-=tan*(.17-s)*total
 pr+=outward*(.65+1.18*math.sin((f-1562)*.24-math.pi/2));pr.z=6.02+.26*math.sin(f*.17);return ew(pr),tan,outward,heading(q0)
def outside_shoe(f):
 pos,tan,n,h=outside_shoe_position(f);old=outside_shoe_position(max(1481,f-3))[0];vel=pos-old;v=vel.normalized() if vel.length>.015 else tan;q=Q((0,0,1),h)@Q((1,0,0),rad(I_CONFIG['chase_roll_center']+I_CONFIG['chase_roll_amplitude']*math.sin(f*.21)));setshoe(pos,q);shoe['carrier']='FREE_FLIGHT';local_chase_color(chaseMint,I_CONFIG['chase_mint']);local_chase_color(chaseStrap,I_CONFIG['chase_strap']);sole.data.materials[0]=chaseMint;strap.data.materials[0]=chaseStrap;return v,n

I_CONFIG=json.loads((BASE/'S05_I_motion_config.json').read_text())
chaseMint=st.mat('S05 same plot-mint sole local exterior read',(.20,.72,.64));chaseStrap=st.mat('S05 same plot-mint strap local exterior read',(.30,.78,.70))
def local_chase_color(m,code):
 rgb=tuple((int(code[i:i+2],16)/255)**2.2 for i in (0,2,4));m.diffuse_color=(*rgb,1)
 m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=m.diffuse_color
state={}
def pose_scene(f):
 # Exact pinned outgoing state already loaded; only actual commanded stock
 # joints and same props change in this coherent scene. Avoid recomputing
 # the entire prior full school timeline every native frame.
 A.matrix_world=sonRoot;arm(J['Left Arm'],sonLeft);arm(J['Right Arm'],sonRight);arm(J['Head'],sonHead);phone.matrix_world=oldphone;phone['carrier']='SL.CH.SON original Right Arm';b.context.view_layer.update()
 for o in previous_school_fx:hide(o,True)
 for o in sweat+gl+trail5:hide(o,True)
 for k,v in JP.items():v.matrix_basis=baseP[k]
 cap_settle(f)
 if f<1481:
  S.display.shading.light='FLAT';S.display.shading.show_shadows=False;S.world.color=(.74,.71,.65)
  s=e(f,1283,1303);gait=int_walk.solve(s,f);a=.60*math.sin(math.pi*4*s)*math.sin(math.pi*s)
  arm(JP['Right Arm'],Q((1,0,0),a));arm(JP['Left Arm'],Q((1,0,0),-a));arm(JP['Head'],Q((0,0,1),rad(12+10*e(f,1294,1318))))
  if f<1319:face('Principal',17);face('Son',17)
  elif f<1439:
   t=e(f,1325,1335);arm(JP['Left Arm'],zero.slerp(leftOrder,t));face('Principal',134);face('Son',17)
  else:
   u=e(f,1439,1454);arm(JP['Left Arm'],leftOrder.slerp(leftPanic,u));arm(JP['Right Arm'],zero.slerp(rightPanic,e(f,1444,1454)));arm(JP['Head'],Q((0,0,1),rad(22-12*u))@Q((1,0,0),rad(-8*u)));face('Principal',28);face('Son',16)
  shoe_inside(f)
  if 1439<=f<=1480:
   for i,o in enumerate(sweat):hide(o,False);o.location=JP['Head'].matrix_world@V((-.38+i*.27,-.63,.86-((f-1439+i*8)%20)*.012))
  if 1415<=f<=1427:
   t=math.sin(math.pi*(f-1414)/14);head=J['Head'].matrix_world;ctr=head@V((-.25,-.63,.61));
   for i,o in enumerate(gl):hide(o,False);o.location=ctr;o.rotation_quaternion=(head.to_quaternion()@Q((0,1,0),rad(45+90*i)));o.scale.z=max(.02,t*(1.0 if i<2 else .72))
 else:
  # Explicit source time/place cut: same actors and same sole; indoor states remain physically real.
  S.world.color=(.32,.655,.99);S.display.shading.background_type='WORLD';S.display.shading.light='FLAT';S.display.shading.show_shadows=True
  s=run_s(f);gait=ext_walk.solve(s,f);phase=math.tau*17*s/2;am=rad(52)*math.sin(phase);arm(JP['Left Arm'],Q((0,1,0),rad(6))@Q((1,0,0),am));arm(JP['Right Arm'],Q((0,1,0),rad(-6))@Q((1,0,0),-am));arm(JP['Head'],Q((0,0,1),rad(6*math.sin(phase*.5)))@Q((1,0,0),rad(6)));face('Principal',16);face('Son',16);tan,n=outside_shoe(f)
  for i,o in enumerate(sweat):hide(o,False);o.location=JP['Head'].matrix_world@V((-.34+i*.26,-.63,.87-((f-1481+i*7)%20)*.012))
  for i,o in enumerate(trail5):hide(o,False);o.location=shoe.location-tan*(.74+i*.22)+n*((i-1.5)*.12)+V((0,0,(i-1.5)*.05));o.rotation_euler=tan.to_track_quat('Z','Y').to_euler();o.scale.x=I_CONFIG['trail_width'];o.scale.y=I_CONFIG['trail_width'];o.scale.z=(1.08+.15*i)*I_CONFIG['trail_length']
 # Same actual right-palm phone remains physically carried at S04 exact grip.
 b.context.view_layer.update();state['gait']=gait

def camera_scene(f):
 cam.data.clip_end=120 if f<1481 else I_CONFIG['exterior_clip_end']
 if f<1319:
  t=e(f,1283,1312);setcam(ws((-.18,-3.45,3.82)),ws((walkX,-6.30,3.0)),17.6-5.4*t);fit_eye(JP['Head'].matrix_world@V((0,-.54,.44)),.52,.32)
 elif f<1384:
  t=e(f,1319,1383);setcam(ws((-.18,-3.45,3.94)),ws((walkX,-6.15,3.5)),12.7+.30*t);fit_eye(JP['Head'].matrix_world@V((0,-.54,.44)),.57,.32)
 elif f<1439:
  t=e(f,1384,I_CONFIG['challenge_reveal_end']);old_t=e(f,1384,1396);eye=V(I_CONFIG['challenge_cam_start']).lerp(V((-4.10,-5.58,4.28)),t);setcam(ws(eye),ws((-5.45,-1.44,3.60)),I_CONFIG['challenge_cam_lens']*(1-t)+(18.0+.50*old_t)*t);fit_eye(J['Head'].matrix_world@V((0,-.54,.44)),I_CONFIG['challenge_early_eye_x']*(1-t)+.55*t,.40)
 elif f<1481:
  t=e(f,1439,1458);setcam(ws((-.15,-3.45,4.08)),ws((walkX,-6.15,3.50)),15.25+.40*t);fit_eye(JP['Head'].matrix_world@V((0,-.54,.44)),.52,.34)
 else:
  s=run_s(f);r=route(s);r.z=0;h=heading(s)-math.pi/2;forward=V((math.cos(h),math.sin(h),0));outward=V((-forward.y,forward.x,0))
  if f<1562:eye=r+forward*3.0+outward*6.5+V((0,0,I_CONFIG['chase_high_z']));aim=r+forward*.4+V((0,0,2.65));lens=I_CONFIG['chase_high_lens'];setcam(ew(eye),ew(aim),lens);fit_eye(JP['Head'].matrix_world@V((0,-.54,.44)),.40,.54)
  else:eye=r+forward*6.50+outward*1.10+V((0,0,I_CONFIG['chase_front_z']));aim=r+V((0,0,2.65));lens=I_CONFIG['chase_front_lens'];setcam(ew(eye),ew(aim),lens);fit_eye(JP['Head'].matrix_world@V((0,-.54,.44)),.49,.40)
 b.context.view_layer.update()

def meta(f):
 def mat(o):return [list(r) for r in o.matrix_world]
 return dict(f=f,pts=f/60,actor_ids=['SL.CH.PRINCIPAL','SL.CH.SON'],gait=state['gait'],principal_root=mat(Pr),son_root=mat(A),shoe_world=mat(shoe),shoe_carrier=shoe.get('carrier'),sole_pin=(shoe.matrix_world@GRIP-pin_now()).length if shoe.get('carrier')=='SL.CH.SON original Left Arm' else None,phone_world=mat(phone),phone_carrier=phone.get('carrier'),phone_pin=(phone.matrix_world@PGRIP-phone_pin()).length,cap_world=mat(cap),cap_parent=cap.parent.name if cap.parent else None,principal_eye=land(JP['Head'].matrix_world@V((0,-.54,.44))),shoe_screen=land(shoe.location))
if __name__=='__main__':
 fs=list(range(1283,1603)) if MODE=='motion' else FARGS or [1283,1292,1303,1319,1335,1378,1384,1394,1419,1439,1454,1480,1481,1501,1519,1535,1561,1562,1580,1602];rr=[]
 for f in fs:
  pose_scene(f);camera_scene(f);rr.append(meta(f));S.render.filepath=str(OUT/f'f{f:05}.png');b.ops.render.render(write_still=True)
  if f in (1292,1335,1419,1454,1519,1580) and MODE=='motion':
   for im in b.data.images:
    if im.users and not im.packed_file and im.size[0]>0 and im.name not in ('Render Result','Viewer Node'):
     try:im.pack()
     except RuntimeError:pass
   S.render.filepath='//diagnostic.png';b.ops.wm.save_as_mainfile(filepath=str(OUT/f'S05_F{f}_reopen.blend'),compress=True)
 (OUT/'camera_contact.json').write_text(json.dumps(dict(scene='S05',native_range=[1283,1602],frames=rr),indent=2))
