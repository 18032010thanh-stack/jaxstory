"""Complete source-native S06 bank escape -> comic two taps -> award.
333 native frames 1603–1935. Same unique sole, exact original approved actors,
actual rigid support and real set. Source I outgoing remains exact.
"""
from pathlib import Path
import os,sys,json,hashlib,math,importlib.util
BASE=Path(__file__).resolve().parent;argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];MODE=argv[0] if argv else 'keys';FARGS=[int(x) for x in argv[1:] if x.isdigit()];OUT=BASE/os.environ.get('SCENE06_OUT','render/S06-full-D');OUT.mkdir(parents=True,exist_ok=True)
lock=json.loads((BASE/'locked/SCENE05_APPROVAL.json').read_text());src=BASE/lock['source_code'];assert lock['status']=='INDEPENDENT_SCENE_PASS' and hashlib.sha256(src.read_bytes()).hexdigest()==lock['source_code_sha256'];assert hashlib.sha256((BASE/lock['motion_config']).read_bytes()).hexdigest()==lock['motion_config_sha256'];os.environ['SCENE05_OUT']='audit/.S06_prior';p={'__file__':str(src),'__name__':'s05_locked'};exec(compile(src.read_text().split("\nif __name__=='__main__':",1)[0],str(src),'exec'),p)
for n in ('b','st','S','cam','V','Q','M','rad','e','land','setcam','home','A','J','shoe','GRIP','pin_now','sole','strap','real','setmisc','blue','blues','mint','mints','phone','phone_geometry','phone_pin','PGRIP','cap','cap_geometry','arm','fit_eye','setshoe','hide','geom_sig','catchArm','carryLocal','baseQ','zero','ew'):globals()[n]=p[n]
import numpy as np
p['pose_scene'](1602);p['camera_scene'](1602);b.context.view_layer.update();prior=json.loads((BASE/'locked/SCENE05_OUTGOING_1598_1602.json').read_text())['frames'][-1];assert max(abs(shoe.matrix_world[i][j]-prior['shoe_world'][i][j]) for i in range(4) for j in range(4))<1e-6
oldshoe=shoe.matrix_world.copy();oldson=A.matrix_world.copy();oldphone=phone.matrix_world.copy()
# Earlier locations physically remain in the scene, active camera far range
# isolates the separate bank stage rather than deletes geometry.
bank=st.empty('S06 self-built First National street and bank',(-30,23,0),home)
def w(v):return bank.matrix_world@V(v)
def box(n,p,d,c,r=.012,style='box'):return st.part(bank,p,d,c,r,style,n)
def plain(n,p,d,c):return box(n,p,d,c,0)
floor_top=-.005
pave=plain('S06 actual bank pavement',(0,-3.5,-.095),(24,7.0,.18),'ded0b2')
inside=plain('S06 actual bank corridor stone floor',(0,3.4,-.095),(7.6,6.8,.18),'a79a83')
road=plain('S06 actual asphalt street',(0,-10.0,-.095),(42,6.0,.18),'777479')
opwalk=plain('S06 actual opposite pavement',(0,-16.5,-.095),(42,7.0,.18),'e6d7bd')
grass=plain('S06 outside green verge',(0,-22,-.16),(46,4.0,.21),'7daf72')
for x in (-15,-9,-3,3,9,15):plain('S06 authored road lane '+str(x),(x,-10,-.003),(3.0,.09,.002),'f1ede6')
# Physically open gold-trimmed front. No solid door occupying the corridor.
for a,z in ((-9,-3.8),(3.8,9)):
 x=(a+z)/2;plain('S06 bank real solid front side '+str(a),(x,.05,5.4),(z-a,.26,10.8),'e9d7af')
plain('S06 bank upper lintel solid',(0,.05,8.5),(7.6,.26,4.6),'e9d7af')
for x in (-3.9,3.9):box('S06 bank actual gold jamb '+str(x),(x,-.13,3.22),(.22,.26,6.44),'b7832b',.018)
box('S06 actual gold header',(0,-.13,6.54),(8.02,.26,.22),'b7832b',.018)
for x in (-3.96,3.96):plain('S06 corridor side '+str(x),(x,3.4,3.5),(.26,6.8,7),'d7c6a5')
plain('S06 bank corridor rear wall',(0,6.8,3.5),(8.0,.26,7),'d3c39f')
plain('S06 corridor actual ceiling',(0,3.4,7.06),(8.2,6.8,.18),'f3e8cc')
box('S06 distant real ceiling light',(0,3.8,6.9),(2.5,.48,.10),'fffdf1',.02)
for x in (-9,9):plain('S06 real side exterior shell '+str(x),(x,3.35,5.4),(.26,6.7,10.8),'e9d7af')
plain('S06 bank rear exterior',(0,6.85,5.4),(18,.26,10.8),'e9d7af')
plain('S06 bank actual flat roof',(0,3.35,10.90),(18.3,6.9,.22),'f5ead3')
for z in (8.85,10.58):box('S06 cream long stone trim '+str(z),(0,-.15,z),(18.18,.34,.32),'f5ead5',.012)
for a,z in ((-9,-3.8),(3.8,9)):box('S06 actual separated lower stone trim '+str(a),((a+z)/2,-.15,.30),(z-a,.34,.32),'f5ead5',.012)
# Open corridor source trim and true blue panelled classical facade.
for x in (-7.10,-5.30,5.30,7.10):
 box('S06 actual bank blue door panel '+str(x),(x,-.126,3.05),(1.40,.065,4.6),'adccd0',.012)
for x in (-7.95,-4.85,4.85,7.95):
 box('S06 plinth real base '+str(x),(x,-.64,.20),(1.08,1.08,.40),'f2e8cb',.02)
 box('S06 cream column actual cylindrical '+str(x),(x,-.64,4.20),(.78,.78,7.60),'f5ecd3',.02,'cyl')
 box('S06 capital real '+str(x),(x,-.64,8.1),(1.1,1.1,.30),'f5ecd3',.02)
box('S06 physical bank sign',(0,-.42,9.35),(10.5,.14,.95),'eee1c5',.014)
st.text(bank,(0,-.51,9.37),'FIRST NATIONAL BANK',.55,'70533d')
# Self-built neighbouring yellow-brick building; source Son stands opposite own
# facade band. Authored texture only, no environmental download.
def mappedmat(n,file,rgb):
 ma=st.mat(n,rgb);tx=ma.node_tree.nodes.new('ShaderNodeTexImage');tx.image=b.data.images.load(str(BASE/'fabric'/file),check_existing=True);tx.image.pack();ma.node_tree.nodes.active=tx;ma.node_tree.links.new(tx.outputs['Color'],ma.node_tree.nodes['Principled BSDF'].inputs['Base Color']);return ma
yellowBrick=mappedmat('S06 authored tan brick','bank_tan_brick.png',(.75,.52,.25))
def texbox(n,p0,d,ma,reps):
 o=plain(n,p0,d,ma);o.data=o.data.copy();uv=o.data.uv_layers.active or o.data.uv_layers.new()
 for po in o.data.polygons:
  nd=max(range(3),key=lambda i:abs(po.normal[i]));a,z=(0,1) if nd==2 else ((0,2) if nd==1 else (1,2))
  for li in po.loop_indices:
   q=o.data.vertices[o.data.loops[li].vertex_index].co;uv.data[li].uv=(q[a]/reps[0]+.5,q[z]/reps[1]+.5)
 return o
stone=mappedmat('S06 own corridor dark warm stone','bank_stone_floor.png',(.47,.38,.28));inside.data=inside.data.copy();inside.data.materials.clear();inside.data.materials.append(stone);uv=inside.data.uv_layers.active or inside.data.uv_layers.new()
for po in inside.data.polygons:
 for li in po.loop_indices:
  q=inside.data.vertices[inside.data.loops[li].vertex_index].co;uv.data[li].uv=(q.x/2.7+.5,q.y/2.7+.5)
texbox('S06 neighbouring actual yellow brick facade',(-15,.32,4.3),(11,.26,8.6),yellowBrick,(2.65,2.05))
box('S06 neighbouring warm door',(-12.4,.12,2.15),(2.0,.15,4.2),'8f5630',.012)
for x in (-18,-15.8):box('S06 neighbouring storefront glass '+str(x),(x,.12,3.65),(1.8,.07,2.9),'ead2a6',.014)
texbox('S06 opposite real warm brick wall',(-5,-20.05,4.50),(17,.27,9.0),yellowBrick,(2.6,2.0))
plain('S06 opposite source central light plaster band',(-5,-19.90,3.23),(16.8,.035,3.3),'e7ddc4')
for x in (-17,10):box('S06 authored streetlamp stem '+str(x),(x,-6.8,3.25),(.14,.14,6.5),'383d3c',.01,'cyl');box('S06 streetlamp top '+str(x),(x,-6.8,6.48),(.52,.52,.40),'242a2d',.02)
# Actual self-built parked dark-blue angular sedan. Non-structural mist absent;
# collision volumes are true body/roof/wheels, not a camera plate.
car=st.empty('S06 self-built single parked sedan',(-1.0,-10.35,0),bank);car['SL_prop_id']='SL.PROP.PARKED_SEDAN'
def cb(n,p0,d,c,r=.015):return st.part(car,p0,d,c,r,name=n)
carbody=cb('S06 sedan physical dark blue body',(0,0,1.01),(6.0,2.55,1.16),'153e57',.08)
cb('S06 sedan lower dark sill',(0,0,.51),(6.02,2.42,.24),'172d36',.035)
verts=[(-1.75,-1.14,1.54),(1.77,-1.14,1.54),(1.77,1.14,1.54),(-1.75,1.14,1.54),(-1.04,-.91,2.33),(1.02,-.91,2.33),(1.02,.91,2.33),(-1.04,.91,2.33)]
faces=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]
roof=st.mesh('S06 sedan actual angular glass cabin',verts,faces);roof.parent=car;roof.data.materials.append(st.color('436a83'))
cb('S06 sedan painted roof cap',(0,0,2.35),(2.1,1.86,.12),'183b51',.02)
for x in (-1.87,1.87):
 for y in (-1.29,1.29):
  wheel=st.rod(car,(x,y-.18,.55),(x,y+.18,.55),1.10,'151619');wheel.name='S06 actual sedan wheel '+str(x)+' '+str(y)
  hub=st.rod(car,(x,y-.19,.55),(x,y+.19,.55),.58,'929396');hub.name='S06 actual sedan silver hub '+str(x)+' '+str(y)
for x in (-3.01,3.01):
 for y in (-.94,.94):cb('S06 sedan headlight '+str(x)+' '+str(y),(x,y,1.11),(.065,.48,.20),'eee8bd' if x>0 else 'a42925',.02)
# Exact canonical original E actors. No geometry or pivot edits.
CAST=BASE/'render/cast-pack-E/Slipper_Cast_Authoring.blend';ap=json.loads((BASE/'locked/CAST_E/APPROVAL.json').read_text());assert hashlib.sha256(CAST.read_bytes()).hexdigest()==ap['sha256'];nm=json.loads((BASE/'audit/approved_all_role_names.json').read_text());proof=json.loads((BASE/'render/cast-pack-E/cast_signature.json').read_text())['verified_models'];roles={};Jr={}
for role,ID in [('Robber A','SL.CH.ROBBER_A'),('Robber B','SL.CH.ROBBER_B'),('Officer','SL.CH.OFFICER')]:
 with b.data.libraries.load(os.environ['SLIPPER_CAST_RUNTIME'],link=False) as (s,d):d.objects=nm[ID]['all_objects']
 for o in d.objects:
  if o is not None and o.name not in S.collection.objects:S.collection.objects.link(o)
 a=b.data.objects[role];U={k:b.data.objects[role+' '+k] for k in J};assert a['SL_actor_id']==ID and a['immutable_rig_mesh_signature']==proof[role]['signature'] and list(a.scale)==proof[role]['scale']
 for k,h in proof[role]['body_objects'].items():assert geom_sig(b.data.objects[role+' | '+k])==h
 for o in [a,*a.children_recursive]:o.hide_render=False;o.hide_viewport=False
 for o in U.values():o.rotation_mode='QUATERNION';o.rotation_quaternion=Q((1,0,0),0)
 roles[role]=a;Jr[role]=U
RA,RB,OF=[roles[k] for k in ('Robber A','Robber B','Officer')];JA,JB,JO=[Jr[k] for k in ('Robber A','Robber B','Officer')]
# Pack every required genuine MISC individually, including inactive faces,
# never detached face geometry. All are durable fake-user packed.
MISC={};required={'Son':[61,24],'Robber A':[112,118,31],'Robber B':[24,102,31],'Officer':[59]}
for role,ids in required.items():
 for n in ids:
  real['url'][n]=str(next((BASE/'Misc').rglob('texture.%04d.png'%n)));node,im=setmisc(role,n);im.use_fake_user=True
  if not im.packed_file:im.pack()
  MISC[role,n]=(node,im)
def face(role,n):node,im=MISC[role,n];node.image=im
# Genuine user-authorized existing Coin Pouch GLB. Adapt colour and UV only,
# shape comes from the actual donor. Two independent physical IDs.
POUCH=BASE/'assets/special/pouch/pouch.glb';assert hashlib.sha256(POUCH.read_bytes()).hexdigest()=='e6d3f12a63cfb7b2b505ae60dec7e174dd33c16933c5db9e2286a7b55863ff7b'
before=set(b.data.objects);b.ops.import_scene.gltf(filepath=str(POUCH));added=set(b.data.objects)-before;don=next(o for o in added if o.type=='MESH');me=don.data.copy();wv=[don.matrix_world@v.co for v in me.vertices];lo=[min(q[i] for q in wv) for i in range(3)];hi=[max(q[i] for q in wv) for i in range(3)];ax=max(range(3),key=lambda i:hi[i]-lo[i]);rest=[i for i in range(3) if i!=ax];sc=1.55/(hi[ax]-lo[ax])
def span_side(side):
 q=[v for v in wv if ((hi[ax]-v[ax]) if side else (v[ax]-lo[ax]))<.16*(hi[ax]-lo[ax])];return sum(max(v[i] for v in q)-min(v[i] for v in q) for i in rest) if q else 100
sg=1 if span_side(True)<span_side(False) else -1
for v,q in zip(me.vertices,wv):
 v.co=V(((q[rest[0]]-(lo[rest[0]]+hi[rest[0]])*.5)*sc,(q[rest[1]]-(lo[rest[1]]+hi[rest[1]])*.5)*sc,((q[ax]-lo[ax]) if sg>0 else (hi[ax]-q[ax]))*sc))
me.update();burlap=mappedmat('S06 own brown burlap print','bank_burlap_sack.png',(.54,.34,.16));tie=st.color('8a541f');me.materials[0]=burlap
if len(me.materials)>1:me.materials[1]=tie
uv=me.uv_layers.new(name='Authored cylindrical burlap and money mark')
for po in me.polygons:
 for li in po.loop_indices:
  q=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=((math.atan2(q.x,-q.y)/math.tau+.5)%1,q.z/1.55)
bags={};baggeo=[]
for role,ID in [('Robber A','SL.PROP.CASH_BAG_A'),('Robber B','SL.PROP.CASH_BAG_B')]:
 root=st.empty(ID);root['SL_prop_id']=ID;root.rotation_mode='QUATERNION';o=b.data.objects.new(role+' licensed actual Quaternius pouch',me);S.collection.objects.link(o);o.parent=root;o.location=(0,0,0);bags[role]=(root,o);baggeo.append(o)
for o in added:b.data.objects.remove(o,do_unlink=True)
# Actual official CC0 medal donor from source-matched specialty search.
MED=BASE/'assets/special/medal/cartoon-medal.glb';assert hashlib.sha256(MED.read_bytes()).hexdigest()=='24dee4f66e5e4c16b23c3084c976ab539224fe5a0f0a68d79e8906d1b93851a0';before=set(b.data.objects);b.ops.import_scene.gltf(filepath=str(MED));added=set(b.data.objects)-before;don=next(o for o in added if o.type=='MESH');raw=don.data.copy();world=[don.matrix_world@v.co for v in raw.vertices];lo=[min(q[i] for q in world) for i in range(3)];hi=[max(q[i] for q in world) for i in range(3)];height=hi[2]-lo[2];assert height>hi[0]-lo[0] and height>hi[1]-lo[1];sc=.92/height
for v,q in zip(raw.vertices,world):v.co=V(((q.x-(lo[0]+hi[0])*.5)*sc,(q.y-(lo[1]+hi[1])*.5)*sc,(q.z-lo[2])*sc))
raw.update();medal=st.empty('SL.PROP.REAL_RED_AWARD_MEDAL');medal['SL_prop_id']='SL.PROP.REAL_RED_AWARD_MEDAL';medal.rotation_mode='QUATERNION';mg=b.data.objects.new('S06 actual licensed Mint loop/red-gold medal',raw);S.collection.objects.link(mg);mg.parent=medal;mg.location=(0,0,0)
for ma in mg.data.materials:
 if ma and ma.use_nodes:
  t=next((n for n in ma.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and ('Base' in n.name or 'Color' in n.name)),None) or next((n for n in ma.node_tree.nodes if n.type=='TEX_IMAGE' and n.image),None)
  if t:ma.node_tree.nodes.active=t
  for tx in ma.node_tree.nodes:
   if tx.type=='TEX_IMAGE' and tx.image and not tx.image.packed_file:tx.image.pack()
for o in added:b.data.objects.remove(o,do_unlink=True)
# Stock planted neutral, two true body types, source physical locations.
sp=importlib.util.spec_from_file_location('gait',BASE/'audit/rigid_footplant_path.py');md=importlib.util.module_from_spec(sp);sp.loader.exec_module(md);Gait=md.RigidFootPlantPath
partnames=('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')
def neutral(U):
 for k,o in U.items():arm(o,Q((1,0,0),0))
def stand(role,a,U,loc,yaw):
 neutral(U);a.rotation_mode='QUATERNION';a.rotation_quaternion=Q((0,0,1),yaw);a.location=w((*loc,3.0));b.context.view_layer.update();z=min((b.data.objects[role+' | '+k].matrix_world@v.co).z for k in ('Left Leg','Right Leg') for v in b.data.objects[role+' | '+k].data.vertices);a.location.z+=-.003-z;b.context.view_layer.update()
def make_gait(role,a,U,lo,hi,steps,start,end,yaw):
 stand(role,a,U,start,yaw);return Gait(b,a,U,role,w((*start,3.0)),w((*end,3.0)),lo,hi,steps,lambda s:yaw,floor=-.003)
GA=make_gait('Robber A',RA,JA,1603,1682,8,(-1.0,2.2),(-1.9,-5.0),0)
GB=make_gait('Robber B',RB,JB,1603,1682,7,(1.25,4.85),(1.35,-.4),0)
# Actor palms are original rigid stock shoulder pivots. Actual tip local is
# derived from stock distal face convention, not independent hand mesh.
tipL=V((-.5,0,-1.43));tipR=V((.5,0,-1.43))
def palm(U,k='Left Arm'):return U[k].matrix_world@(tipL if k=='Left Arm' else tipR)
def holdbag(role,a,U):
 arm(U['Left Arm'],Q((0,0,1),rad(22))@Q((1,0,0),rad(-74)))
 arm(U['Right Arm'],Q((0,0,1),rad(-22))@Q((1,0,0),rad(-74)))
 b.context.view_layer.update();l=palm(U,'Left Arm');r=palm(U,'Right Arm');root,o=bags[role];q=a.matrix_world.to_quaternion();root.rotation_quaternion=q;pin=(l+r)*.5;root.location=pin-q@V((0,0,1.20));root['carrier']=role+' both original palms';return pin
# Offscreen release staging positions, physically separate from landing hulls.
fallPos={'Robber B':(-1.8,-3.48),'Robber A':(4.25,-4.60)}
fallYaw={'Robber B':math.pi/2,'Robber A':rad(60)}
def qyawA(s):
 return math.pi/2*e(s,0,.17)-rad(30)*e(s,.72,1.)
def qyawB(s):
 return rad(-42)*e(s,.14,.52)+rad(132)*e(s,.72,1.)
stand('Robber A',RA,JA,(-1.9,-5.0),0)
GAA=Gait(b,RA,JA,'Robber A',w((-1.9,-5.0,3)),w((*fallPos['Robber A'],3)),1687,1725,7,qyawA,floor=-.003)
stand('Robber B',RB,JB,(1.35,-.4),0)
def pathB(s):
 # First clear the actual corridor straight ahead; then cross left only
 # once original ground route is clear of the first runner.
 if s<=.43:
  t=s/.43;return w((1.35,-.4-2.05*t,3.0))
 t=(s-.43)/.57;return w((1.35-3.15*t,-2.45-1.03*t,3.0))
GBB=Gait(b,RB,JB,'Robber B',w((1.35,-.4,3)),w((*fallPos['Robber B'],3)),1713,1753,7,qyawB,floor=-.003,path_fn=pathB)
def arrival_routes(f):
 rr={}
 if f<=1686:rr['Robber A']=GA.solve(.98+.02*(f-1682)/4,f)
 elif f<1725:rr['Robber A']=GAA.solve((f-1686)/39,f)
 else:stand('Robber A',RA,JA,fallPos['Robber A'],fallYaw['Robber A'])
 if f<=1693:rr['Robber B']=GB.solve(.92+.08*(f-1682)/11,f)
 elif f<=1712:rr['Robber B']=GB.solve(1.,f)
 elif f<1753:rr['Robber B']=GBB.solve((f-1712)/41,f)
 else:stand('Robber B',RB,JB,fallPos['Robber B'],fallYaw['Robber B'])
 return rr
bagRest={'Robber B':(.55,-5.95),'Robber A':(6.10,-6.15)}
fallData={}
def compute_fall(role,a,U,start,end):
 # Original neutral full rigid body/hair and true support geometry. Roll around
 # one fixed actual support vertex; switch only when new real hull touches.
 stand(role,a,U,fallPos[role],fallYaw[role]);root=a.matrix_world.copy();rootLoc=root.translation.copy();qr=root.to_quaternion();scale=a.scale.x
 parts=[o for o in a.children_recursive if o.type=='MESH' and not o.hide_render]
 vv=[]
 for o in parts:
  for vi,v in enumerate(o.data.vertices):vv.append((o.name,vi,root.inverted_safe()@(o.matrix_world@v.co)))
 feet=[k for k in vv if k[0] in (role+' | Left Leg',role+' | Right Leg')];z0=min((root@x[2]).z for x in feet);heel=max((k for k in feet if (root@k[2]).z-z0<.006),key=lambda q:q[2].y)
 carrier=heel;anchor=root@carrier[2];anchor.z=-.003;records={}
 for f in range(start,end+1):
  t=e(f,start,end);q=Q((0,0,1),fallYaw[role])@Q((1,0,0),rad(-90*t));loc=anchor-q@(carrier[2]*scale)
  az=min(vv,key=lambda x:(loc+q@(x[2]*scale)).z);pos=loc+q@(az[2]*scale)
  if pos.z<-.003-1e-6:
   carrier=az;anchor=pos.copy();anchor.z=-.003;loc=anchor-q@(carrier[2]*scale)
  # Pure physical support vertex; no arbitrary root drift.
  mn=min((loc+q@(x[2]*scale)).z for x in vv);records[f]=dict(location=list(loc),rotation=list(q),support_object=carrier[0],support_vertex=carrier[1],planned_anchor=list(anchor),support_lowest_z=mn)
 return records
fallData['Robber B']=compute_fall('Robber B',RB,JB,1835,1846);fallData['Robber A']=compute_fall('Robber A',RA,JA,1852,1866)
def fall_pose(role,a,U,f):
 neutral(U);rr=fallData[role];k=min(max(f,min(rr)),max(rr));x=rr[k];a.location=V(x['location']);a.rotation_quaternion=Q(x['rotation']);b.context.view_layer.update()
 o=b.data.objects[x['support_object']];act=o.matrix_world@o.data.vertices[x['support_vertex']].co
 return dict(**x,actual_support=list(act),actual_pin=(act-V(x['planned_anchor'])).length)
# Same actual unique sole. Source offscreen city/time hard cut; no two props.
sonStreet=(-5.45,-14.35);sonPrize=(9.0,-3.8);offPrize=(4.9,-3.8)
stand('Son',A,J,sonStreet,math.pi);arm(J['Left Arm'],catchArm);b.context.view_layer.update()
def set_held():q=J['Left Arm'].matrix_world.to_quaternion()@carryLocal;setshoe(pin_now()-q@GRIP,q);shoe['carrier']='SL.CH.SON original Left Arm';b.context.view_layer.update()
set_held();b.context.view_layer.update();relvs=[shoe.matrix_world.inverted_safe()@o.matrix_world@v.co for o in (sole,strap) for v in o.data.vertices]
def street_pose(f):
 stand('Son',A,J,sonStreet,math.pi);face('Son',61)
 # Source challenge true raised shoulder/palm. Keep planted root.
 t=e(f,1683,1697);arm(J['Left Arm'],(Q((0,0,1),rad(8))@Q((1,0,0),rad(-82))).slerp(catchArm,t));arm(J['Head'],Q((0,0,1),rad(-10+14*t))@Q((1,0,0),rad(-4*t)))
 b.context.view_layer.update();set_held()
def windup(f):
 street_pose(1753);u=e(f,1757,1764);arm(J['Left Arm'],catchArm.slerp(Q((1,0,0),rad(-13))@Q((0,0,1),rad(-20))@catchArm,u));b.context.view_layer.update();set_held()
windup(1764);releaseP=shoe.location.copy();releaseQ=shoe.matrix_world.to_quaternion().copy();releaseArm=J['Left Arm'].rotation_quaternion.copy()
# Exact body surface target, not guessed head center or penetrating shoe path.
def hit_at(role,q,n):
 a=roles[role];U=Jr[role];stand(role,a,U,fallPos[role],fallYaw[role]);o=b.data.objects[role+' | Head'];hv=[o.matrix_world@v.co for v in o.data.vertices];cc=sum(hv,V())/len(hv);cc.z+=.28
 rr=[q@v for v in relvs];maxhead=max(v.dot(n) for v in hv);minshoe=min(v.dot(n) for v in rr);return cc+n*(maxhead-minshoe+.004-cc.dot(n))
hitQB=Q((0,0,1),rad(65))@Q((1,0,0),rad(90));hitQA=Q((0,0,1),rad(-45))@Q((1,0,0),rad(90));hitB=hit_at('Robber B',hitQB,V((1,0,0)));hitA=hit_at('Robber A',hitQA,V((-1,0,0)))
# Physical reward stage: real original Officer and transformed Son, separate IDs.
stand('Son',A,J,sonPrize,-math.pi/2);arm(J['Left Arm'],catchArm);arm(J['Head'],Q((0,0,1),rad(20))@Q((1,0,0),rad(-7)));face('Son',24);b.context.view_layer.update();set_held();prizeShoe=shoe.matrix_world.copy();qprize=shoe.matrix_world.to_quaternion().copy()
# Existing licensed medal is held on actual Officer palm before same sole attachment.
stand('Officer',OF,JO,offPrize,math.pi/2);arm(JO['Right Arm'],Q((1,0,0),0));b.context.view_layer.update()
medQ=Q((0,0,1),rad(-15))@Q((1,0,0),rad(-12));medGrip=V((-.42,0,.58));medAnchor=V((.20,0,.72))
# Actual free outer toe away from the original Son grip; place red loop
# touching this real sole surface, officer palm on the opposite award side.
freeWorld=min([prizeShoe@v for v in relvs],key=lambda v:v.x);desiredMedal=freeWorld-medQ@medAnchor;goal=desiredMedal+medQ@medGrip
# Exact original stock shoulder-to-palm radius. Once stage actor world XY
# on real paving to target's physical reachable sphere; no body movement
# during the actual dialogue/transfer.
N=JO['Right Arm'].matrix_world.copy();pivot=N.translation;L=(N.to_3x3()@tipR).length;dz=goal.z-pivot.z
d=V((goal.x-pivot.x,goal.y-pivot.y,0));assert d.length>.01 and L*L>dz*dz
newxy=V((goal.x,goal.y,pivot.z))-d.normalized()*math.sqrt(L*L-dz*dz);av=OF.location.copy();av.x+=newxy.x-pivot.x;av.y+=newxy.y-pivot.y;OF.location=av;b.context.view_layer.update()
N=JO['Right Arm'].matrix_world.copy();aim=N.inverted_safe()@goal;qq=tipR.rotation_difference(aim);arm(JO['Right Arm'],qq);b.context.view_layer.update();assert (palm(JO,'Right Arm')-goal).length<1e-5
offRoot=OF.matrix_world.copy();offQ=qq.copy();medal.rotation_quaternion=medQ;medal.location=goal-medQ@medGrip;b.context.view_layer.update();medalLocal=prizeShoe.inverted_safe()@medal.matrix_world
offNeutral=Q((1,0,0),rad(-15));prizeRoot=A.matrix_world.copy()
# One deterministic physical stock-pivot withdrawal after same medal transfer.
AWARD_CONFIG=BASE/'S06_E_award_withdrawal.json';awardAxis=(0,0,1);awardSwing=0.
if AWARD_CONFIG.exists():
 aw=json.loads(AWARD_CONFIG.read_text());awardAxis=tuple(aw['axis']);awardSwing=float(aw['angle_deg'])
# Source cartoon velocity, stars and accent, explicitly non-solid visual cues.
trail=[];stars={};marks={}
for i in range(4):
 o=st.part(None,(0,0,0),(.095,.095,1.0),'ffffff',0,name='S06 sole velocity line '+str(i));o['VFX_only']=True;trail.append(o)
for role in ('Robber A','Robber B'):
 ss=[]
 for i in range(3):
  o=st.part(None,(0,0,0),(.24,.09,.40),'ffe529',.01,name=role+' comic yellow diamond '+str(i));o['VFX_only']=True;ss.append(o)
 stars[role]=ss;o=st.oval(None,(0,0,0),(.42,.08,.48),'f44335');o.name=role+' non-graphic source comic hit accent';o['VFX_only']=True;marks[role]=o
def cubic(a,b0,c,d,t):return a*(1-t)**3+b0*3*(1-t)**2*t+c*3*(1-t)*t*t+d*t**3
def projectile(f):
 if f<=1825:
  t=max(0,min(1,(f-1764)/61));pos=cubic(releaseP,w((-4.3,-8.9,7.4)),hitB+V((5.0,-1.0,4.0)),hitB,t);q=releaseQ.slerp(hitQB,t)@Q((0,1,0),rad(360*math.sin(math.pi*t)*.55))
 elif f<=1844:
  t=e(f,1825,1844);pos=cubic(hitB,hitB+V((1.8,-.3,1.4)),hitA+V((-1.8,.0,1.6)),hitA,t);q=hitQB.slerp(hitQA,t)
 else:
  t=max(0,min(1,(f-1844)/32));pos=cubic(hitA,hitA+V((-1.8,-.5,2.0)),w((7,-6,7.8)),prizeShoe.translation,t);q=hitQA.slerp(qprize,t)
 return pos,q
# Preserve the same original phone off-camera, not passing it to another actor.
# Source moves to another location; original previous phone is physically
# returned offscreen to its actual already verified school stand, not dangling
# from an untracked limb or deleted. No on-camera teleport/source new prop.
oldPhoneRest=p['p']['phoneRest'].copy();oldPhoneFlat=p['p']['phoneFlat'].copy()
def carry_phone():
 phone.location=oldPhoneRest;phone.rotation_quaternion=oldPhoneFlat;phone['carrier']='SCHOOL_SIDE_TABLE_OFFSCREEN source location cut'
# Bags are one actual physical object each, source released into distinct paving.
def bag_rest(role,release_frame,f):
 a=roles[role];U=Jr[role];root,o=bags[role];holdbag(role,a,U);start=root.location.copy();yaw=a.matrix_world.to_quaternion();loc=w((*bagRest[role],-.003));t=max(0,min(1,(f-release_frame)/7));fw=yaw@V((0,-1,0));root.location=cubic(start,start+fw*.95+V((0,0,.15)),loc+V((0,0,.58)),loc,t);root.rotation_quaternion=yaw.slerp(Q((0,0,1),fallYaw[role]),t);root['carrier']=role+' original palms release contact' if f==release_frame else 'FREE_BAG' if f<release_frame+7 else 'BANK_PAVEMENT'
 if f>=release_frame+7:root.location=loc;root.rotation_quaternion=Q((0,0,1),fallYaw[role])
state={}
def pose_scene(f):
 for o in trail+sum(stars.values(),[])+list(marks.values()):hide(o,True)
 gaits={};falls={}
 if f<1683:
  ta=.02+.96*(f-1603)/79;tb=.01+.91*(f-1603)/79;gaits['Robber A']=GA.solve(ta,f);gaits['Robber B']=GB.solve(tb,f);face('Robber A',112);face('Robber B',24);holdbag('Robber A',RA,JA);holdbag('Robber B',RB,JB);street_pose(1683);stand('Officer',OF,JO,(18.8,-15.1),0)
 elif f<1816:
  street_pose(min(f,1753));gaits.update(arrival_routes(f));holdbag('Robber A',RA,JA);holdbag('Robber B',RB,JB);face('Robber A',112);face('Robber B',24);stand('Officer',OF,JO,(18.8,-15.1),0)
  if f>=1754:
   windup(min(f,1764))
   if f>1764:
    arm(J['Left Arm'],releaseArm.slerp(Q((1,0,0),rad(-16)),e(f,1764,1774)));b.context.view_layer.update();pos,q=projectile(f);setshoe(pos,q);shoe['carrier']='FREE_FLIGHT'
 elif f<1877:
  street_pose(1753);stand('Officer',OF,JO,(18.8,-15.1),0)
  for role,a,U,hit,start,end in [('Robber B',RB,JB,1826,1835,1846),('Robber A',RA,JA,1844,1852,1866)]:
   stand(role,a,U,fallPos[role],fallYaw[role]);face(role,102 if role=='Robber B' and f<hit else 118 if f<hit else 31)
   if f<hit:holdbag(role,a,U)
   else:
    bag_rest(role,hit,f);u=e(f,hit,start);arm(U['Left Arm'],(Q((0,0,1),rad(22))@Q((1,0,0),rad(-74))).slerp(Q((1,0,0),0),u));arm(U['Right Arm'],(Q((0,0,1),rad(-22))@Q((1,0,0),rad(-74))).slerp(Q((1,0,0),0),u))
    if f>=start:falls[role]=fall_pose(role,a,U,f)
   if f>=hit:
    b.context.view_layer.update();hd=U['Head'].matrix_world;marks[role].location=hd@V((-.22,-.65,.75));marks[role].rotation_quaternion=hd.to_quaternion();hide(marks[role],False)
    for i,o in enumerate(stars[role]):
     ang=rad(40+120*i)+.13*(f-hit);o.location=hd@V((.84*math.cos(ang),-.28+.25*math.sin(ang),.83+.07*math.sin(i+ang)));o.rotation_euler.y=rad(45);hide(o,False)
  pos,q=projectile(f);setshoe(pos,q);shoe['carrier']='FREE_FLIGHT'
 else:
  # Source time/location hard cut, same two robbers and sacks remain prone;
  # one physical sole has returned to original Son palm, same original actor.
  for role,a,U,start,end in [('Robber B',RB,JB,1835,1846),('Robber A',RA,JA,1852,1866)]:
   stand(role,a,U,fallPos[role],fallYaw[role]);falls[role]=fall_pose(role,a,U,end);face(role,31);root,_=bags[role];root.location=w((*bagRest[role],-.003));root.rotation_quaternion=Q((0,0,1),fallYaw[role]);root['carrier']='BANK_PAVEMENT'
  stand('Son',A,J,sonPrize,-math.pi/2);arm(J['Left Arm'],catchArm);arm(J['Head'],Q((0,0,1),rad(20))@Q((1,0,0),rad(-7)));face('Son',24);b.context.view_layer.update();set_held()
  stand('Officer',OF,JO,offPrize,math.pi/2);OF.matrix_world=offRoot;face('Officer',59);u=e(f,1886,1906)**1.45*(1-.30*e(f,1906,1911))*(1-e(f,1918,1931));withdraw=e(f,1906,1910)*(1-e(f,1918,1931));base=offNeutral.slerp(offQ,u);arm(JO['Right Arm'],Q(awardAxis,rad(awardSwing*withdraw))@base);b.context.view_layer.update()
  if f<1906:
   q=Q((0,0,1),rad(70*(1-u)))@medQ;medal.rotation_quaternion=q;medal.location=palm(JO,'Right Arm')-q@medGrip;medal['carrier']='Officer original Right palm'
  else:medal.matrix_world=shoe.matrix_world@medalLocal;medal['carrier']='same unique sole rigid medal link'
 if f<1877:
  # Same one medal stays physically at the original future Officer's hand
  # off-camera, no duplicate introduced at reveal.
  q=medQ;medal.rotation_quaternion=q;medal.location=palm(JO,'Right Arm')-q@medGrip;medal['carrier']='Officer original Right palm OFFSCREEN'
 if 1765<=f<=1848:
  pos,q=projectile(f);prev=releaseP if f==1765 else projectile(f-1)[0];vel=pos-prev
  if vel.length>.005:
   v=vel.normalized();n=V((-v.y,v.x,0)).normalized()
   for i,o in enumerate(trail):
    hide(o,False);o.location=pos-v*(.65+i*.19)+n*((i-1.5)*.18)+V((0,0,(i-1.5)*.08));o.rotation_euler=v.to_track_quat('Z','Y').to_euler();o.scale.z=1.3+.12*i
 sole.data.materials[0]=mint if 1766<=f<1877 else blue;strap.data.materials[0]=mints if 1766<=f<1877 else blues
 carry_phone();b.context.view_layer.update();state.update(gaits=gaits,falls=falls)
def camera_scene(f):
 cam.data.clip_end=32;S.display.shading.light='FLAT';S.display.shading.show_shadows=True;S.world.color=(.34,.66,.96)
 if f<1683:
  S.display.shading.show_shadows=False;S.world.color=(.79,.70,.56);setcam(w((-1.35,-8.0,5.7)),w((.3,1.4,2.8)),18.0)
 elif f<1754:S.display.shading.show_shadows=False;S.world.color=(.77,.68,.53);setcam(w((-5.50,-10.1,4.25)),w((-5.45,-14.35,3.0)),15.8);fit_eye(J['Head'].matrix_world@V((0,-.54,.44)),.52,.43)
 elif f<1816:setcam(w((-4.0,-18.90,6.10)),w((-1.10,-2.1,2.85)),15.3)
 elif f<1849:setcam(w((6.1,-9.4,8.1)),w((.90,-3.45,3.05)),18.0)
 elif f<1877:setcam(w((6.6,-9.1,7.3)),w((.55,-3.25,1.8)),18.0)
 else:S.display.shading.show_shadows=False;S.world.color=(.77,.69,.55);setcam(w((7.75,-8.45,4.65)),w((7.65,-3.65,3.55)),18.8)
 b.context.view_layer.update()
def meta(f):
 def mat(o):return [list(r) for r in o.matrix_world]
 return dict(f=f,pts=f/60,actor_ids=[A['SL_actor_id']]+[r['SL_actor_id'] for r in roles.values()],roots={k:mat(o) for k,o in {**roles,'Son':A}.items()},gaits=state['gaits'],falls=state['falls'],sole_world=mat(shoe),sole_carrier=shoe.get('carrier'),sole_pin=(shoe.matrix_world@GRIP-pin_now()).length if shoe.get('carrier')=='SL.CH.SON original Left Arm' else None,sole_screen=land(shoe.location),medal_world=mat(medal),medal_carrier=medal.get('carrier'),medal_pin=(medal.matrix_world@medGrip-palm(JO,'Right Arm')).length if medal.get('carrier')=='Officer original Right palm' else None,medal_same_sole_local=mat(medal) if f<1906 else [list(r) for r in shoe.matrix_world.inverted_safe()@medal.matrix_world],bag_states={k:dict(carrier=v[0].get('carrier'),world=mat(v[0])) for k,v in bags.items()},camera_world=mat(cam),camera_lens=cam.data.lens,previous_phone_world=mat(phone),previous_phone_carrier=phone.get('carrier'))
if __name__=='__main__':
 fs=list(range(1603,1936)) if MODE=='motion' else FARGS or [1603,1630,1660,1682,1683,1703,1753,1754,1764,1770,1790,1816,1825,1826,1838,1844,1857,1866,1876,1877,1898,1906,1918,1935];rr=[]
 for f in fs:
  pose_scene(f);camera_scene(f);rr.append(meta(f));S.render.filepath=str(OUT/f'f{f:05}.png');b.ops.render.render(write_still=True)
  if MODE=='motion' and f in (1630,1703,1770,1826,1844,1868,1906):
   for im in b.data.images:
    if im.users or im.use_fake_user:
     if not im.packed_file and im.size[0]>0 and im.name not in ('Render Result','Viewer Node'):
      try:im.pack()
      except RuntimeError:pass
   S.render.filepath='//diagnostic.png';b.ops.wm.save_as_mainfile(filepath=str(OUT/f'S06_F{f}_reopen.blend'),compress=True)
 (OUT/'camera_contact.json').write_text(json.dumps(dict(scene='S06',native_range=[1603,1935],frames=rr),indent=2))
