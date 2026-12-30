"""SL09 F463–551 hard vacation→discipline cut at actual new living lounge.
Same approved SON_MOM, original blue shoe still attached, original Brother
seated in true self-built white couch, Mom remains physically at spa."""
from pathlib import Path
import os,sys,json,math,hashlib
BASE=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
MODE=args[0] if args else 'keys';FARGS=[int(x) for x in args[1:] if x.isdigit()]
OUT=BASE/os.environ.get('SL09_OUT','render/SL09-RET-H-finalcheck');OUT.mkdir(exist_ok=True,parents=True)
lock=json.loads((BASE/'locked/SL08-RETAKE-H/APPROVAL.json').read_text());assert lock['status']=='SHOT_INTERNAL_PASS'
src=BASE/'sl08_retake_h.py';assert hashlib.sha256(src.read_bytes()).hexdigest()==lock['code_sha256']
os.environ['SL08_OUT']='audit/.SL09_H_predecessor'
p={'__file__':str(src),'__name__':'locked_predecessor_sl08'}
exec(compile(src.read_text().split("\nif __name__=='__main__':",1)[0],str(src),'exec'),p)
b=p['b'];st=p['st'];S=p['S'];cam=p['cam'];V=p['V'];Q=p['Q'];M=p['M'];e=p['e'];rad=p['rad'];land=p['land'];setcam=p['setcam'];np=p['np'];toL=p['toL'];toW=p['toW'];home=p['home'];pivot=p['pivot'];A=p['A'];P=p['P'];B=p['B'];J=p['J'];Jm=p['Jm'];JB=p['JB'];shoe=p['shoe'];GRIP=p['GRIP'];pin_now=p['pin_now'];sole=p['sole'];strap=p['strap'];drink=p['drink'];drink_geometry=p['drink_geometry']
p['pose8'](462);p['camera8'](462);b.context.view_layer.update()
prev=json.loads((BASE/'locked/SL08-RETAKE-H/outgoing_458_462.json').read_text())['frames'][-1]
def dm(x,y):return max(abs(x[i][j]-y[i][j]) for i in range(4) for j in range(4))
assert dm(A.matrix_world,prev['root'])<1e-6 and dm(shoe.matrix_world,prev['prop_world'])<1e-6 and dm(B.matrix_world,prev['brother_root'])<1e-6 and dm(P.matrix_world,prev['mom_world'])<1e-6 and dm(drink.matrix_world,prev['drink_world'])<1e-6
real=p['p']['real'];setmisc=p['p']['setmisc'];real['url'][134]=str(next((BASE/'Misc').rglob('texture.0134.png')));sm17=setmisc('Son',17);sm134=setmisc('Son',134)
# Physical new living room adjoining original hall, not moving locked
# staircase/doors/sofa or deleting background to hide collisions.
lounge=st.empty('Self-built Family living room | communicating hall',(0,-24,0),home)
def ws(v):return lounge.location+V(v)
def box(n,loc,dim,col,r=.015):return st.part(lounge,loc,dim,col,r,name=n)
oak=b.data.materials.get('Authored amber oak')
def wood(n,loc,dim,r=.01):
 o=box(n,loc,dim,oak,r);o.data=o.data.copy();uv=o.data.uv_layers.active or o.data.uv_layers.new()
 for po in o.data.polygons:
  nd=max(range(3),key=lambda i:abs(po.normal[i]));ii,jj=(0,1) if nd==2 else ((0,2) if nd==1 else (1,2))
  for i in po.loop_indices:
   q=o.data.vertices[o.data.loops[i].vertex_index].co;uv.data[i].uv=(q[ii]/6.2+.5,q[jj]/3.7+.5)
 return o
wood('Living actual oak floor',(0,0,-.13),(15,13,.244),.01)
box('Living warm TV wall',(0,5.65,4.65),(15,.25,9.3),'f1eade',0)
box('Living warm left return',(-7.30,0,4.65),(.25,11.5,9.3),'f0e9db',0)
box('Living warm right return',(7.30,0,4.65),(.25,11.5,9.3),'efe8d8',0)
box('Living warm ceiling',(0,0,9.40),(14.7,12,.22),'faf7ed',0)
box('Living wall skirting',(0,5.49,.19),(14.8,.12,.38),'faf7ec',0)
wood('Living adjoining hall floor',(0,7.75,-.13),(3.5,2.8,.244))
box('Living warm amber rug',(0,.6,.009),(7.20,7.10,.018),'cc8057',0)
# Real TV cabinet, authored form and materials, not a fetched model.
wood('Living media cabinet top',(-1.50,4.69,2.24),(5.5,1.22,.16),.025)
wood('Living media cabinet body',(-1.50,4.79,1.10),(5.48,1.14,2.14),.025)
for x in (-3.2,-1.5,.2):box('Living media drawer seam '+str(x),(x,4.202,1.19),(1.67,.023,.025),'a05c30')
box('Living blue-TV frame',(-1.60,5.10,4.1),(4.63,.22,2.5),'171a1b',.03)
box('Living TV cobalt screen',(-1.60,4.975,4.1),(4.45,.025,2.31),'88b7ce',.008)
# Authored house plant, ceramic orange pot, 12 leaves.
plant_x=2.96;plant_y=4.54
po=st.disc(lounge,(plant_x,plant_y,.58),.63,1.17,'d59355');po.name='Living ceramic orange planter'
for i in range(12):
 t=i*2.399;v=V((.60*math.cos(t),.54*math.sin(t),3.15+.20*(i%4)))
 o=st.oval(lounge,(plant_x+v.x*.48,plant_y+v.y*.48,1.22+v.z*.5),(.49,.18,2.24+.10*(i%3)),('218e2f','42b740','339d39')[i%3]);o.rotation_euler=v.to_track_quat('Z','Y').to_euler();o.name='Living self-built plant leaf '+str(i)
# Camera sees white sofa back and cushion foreground, seat physically
# faces Son and TV (+Y). Rounded self-authored volumes same style.
sofa_w=9.30;seat_y=-1.60
box('Living sofa base',(0,seat_y,.48),(sofa_w,2.12,.96),'ddd9d0',.20)
box('Living sofa back',(0,seat_y-.92,1.25),(sofa_w,.57,1.30),'e9e5dd',.24)
for i in (-1,0,1):
 box('Living sofa real seat cushion '+str(i),(i*sofa_w*.268,seat_y+.20,1.00),(sofa_w*.264,1.52,.32),'f4f1e9',.13)
 box('Living sofa back cushion '+str(i),(i*sofa_w*.268,seat_y-.91,1.86),(sofa_w*.267,.63,1.62),'eeeae2',.18)
for s in (-1,1):box('Living sofa padded arm '+str(s),(s*4.36,seat_y+.03,1.20),(.53,2.02,1.47),'e3dfd6',.16)
# Real cushion contours and a warm woven local material. Rotate the whole
# self-built couch about its actual seat-center for the source diagonal.
texmat=st.mat('Living authored beige fabric',(.65,.62,.57));nt=texmat.node_tree;tx=nt.nodes.new('ShaderNodeTexImage');tx.image=b.data.images.load(str(BASE/'fabric/sofa_weave_soft.png'),check_existing=True);tx.image.pack();tx.extension='REPEAT';nt.nodes.active=tx;nt.links.new(tx.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color'])
couch_q=Q((0,0,1),rad(14))
couch_p=ws((0,seat_y,0));rot=M.Translation(couch_p)@couch_q.to_matrix().to_4x4()@M.Translation(-couch_p)
for o in [x for x in lounge.children_recursive if x.type=='MESH' and x.name.startswith('Living sofa')]:
 o.data=o.data.copy();uv=o.data.uv_layers.active or o.data.uv_layers.new()
 for po in o.data.polygons:
  nd=max(range(3),key=lambda i:abs(po.normal[i]));ii,jj=(0,1) if nd==2 else ((0,2) if nd==1 else (1,2))
  for i in po.loop_indices:
   q=o.data.vertices[o.data.loops[i].vertex_index].co;uv.data[i].uv=(q[ii]/1.5+.5,q[jj]/1.5+.5)
 o.data.materials.clear();o.data.materials.append(texmat);o.matrix_world=rot@o.matrix_world
# Exact previously approved raised original shoulder pose in same actor,
# transform into now-physical lounge; one same blue shoe and same grip.
ref=json.loads((BASE/'locked/SL02-RETAKE-C/outgoing_148_152.json').read_text())['frames'][-1]
raised_basis=M(ref['joints_basis']['Left Arm']);rbq=raised_basis.to_quaternion()@Q((1,0,0),rad(-8));raised_basis=M.LocRotScale(raised_basis.translation,rbq,raised_basis.to_scale())
rel=M(ref['joints_world']['Left Arm']).to_quaternion().inverted()@M(ref['prop_world']).to_quaternion()
A.rotation_mode='QUATERNION';A.rotation_quaternion=Q((0,0,1),rad(4));A.location=ws((-.18,2.12,3*A.scale.x+.01))
for k,o in J.items():o.rotation_mode='QUATERNION';o.rotation_quaternion=Q((1,0,0),0)
armvec=V((-.5,0,-1.43));aimarm=V((-.35,-.85,1.12))
fit=json.loads((BASE/'audit/sl09_handfit.json').read_text())[0];J['Left Arm'].rotation_quaternion=Q(fit[1])
raised_basis=J['Left Arm'].matrix_basis.copy()
# physically grounded Son: rug top .018, ordinary shoes contact.
b.context.view_layer.update();floorz=.019
z=min((b.data.objects['Son | '+k].matrix_world@v.co).z for k in ('Left Leg','Right Leg') for v in b.data.objects['Son | '+k].data.vertices);A.location.z+=floorz-z
baseA=A.matrix_basis.copy();baseJ={k:o.matrix_basis.copy() for k,o in J.items()}
rootrel=M(ref['root']).to_quaternion().inverted()@M(ref['prop_world']).to_quaternion()
goal=Q(json.loads((BASE/'audit/sl09_toe_fit.json').read_text())[0][1])
rel=J['Left Arm'].matrix_world.to_quaternion().inverted()@goal
# Brother sits facing Son and TV, native hip rotations, genuine support
# height from actual leg vertices on the cushion instead of body clipping.
B.rotation_mode='QUATERNION';B.rotation_quaternion=couch_q@Q((0,0,1),math.pi+rad(-6));B.location=couch_p+couch_q@V((2.15,.33,2.54))
for k,o in JB.items():o.rotation_mode='QUATERNION';o.rotation_quaternion=Q((1,0,0),0)
for k,s in (('Left Leg',-1),('Right Leg',1)):JB[k].rotation_quaternion=Q((0,0,1),rad(3*s))@Q((1,0,0),rad(-91))
JB['Left Arm'].rotation_quaternion=Q((1,0,0),rad(-28))
JB['Right Arm'].rotation_quaternion=Q((1,0,0),rad(-26))
b.context.view_layer.update()
legverts=[b.data.objects['Brother | '+k].matrix_world@v.co for k in ('Left Leg','Right Leg') for v in b.data.objects['Brother | '+k].data.vertices]
# real seat cushion top 1.16. Body is behind front edge with thighs resting.
B.location.z+=1.162-min(v.z for v in legverts);b.context.view_layer.update()
baseB=B.matrix_basis.copy();baseJB={k:o.matrix_basis.copy() for k,o in JB.items()}
def pose9(f):
 A.matrix_basis=baseA;B.matrix_basis=baseB
 for k,o in J.items():o.matrix_basis=baseJ[k]
 for k,o in JB.items():o.matrix_basis=baseJB[k]
 # Source calm stare→sharp irritated real face; hand/sole follows same stock
 # shoulder. Slight head lead and independent seated response.
 t=e(f,477,489);anger=e(f,503,510);tilt=e(f,515,524)
 J['Head'].rotation_mode='QUATERNION';J['Head'].rotation_quaternion=Q((0,1,0),rad(4*t-5*anger+2*tilt))@Q((0,0,1),rad(4+4*t-4*anger))@Q((1,0,0),rad(-4*anger))
 ka=J['Left Arm'];ka.rotation_mode='QUATERNION';ka.rotation_quaternion=raised_basis.to_quaternion()@Q((0,1,0),rad(3*t-2*anger))
 JB['Head'].rotation_mode='QUATERNION';JB['Head'].rotation_quaternion=Q((1,0,0),rad(-3*anger))@Q((0,0,1),rad(5*anger))
 sm17[0].image=sm17[1] if f<505 else sm134[1]
 b.context.view_layer.update()
 q=ka.matrix_world.to_quaternion()@rel;shoe.location=pin_now()-q@GRIP;shoe.rotation_euler=q.to_euler();b.context.view_layer.update()
 # Existing real Mom stays in spa, actual attached juice and sunglasses unchanged.
# Correct physical source performance, keeping G scene/camera/cast unchanged.
# Original stock shoulder path, relative two-key anticipations and angry accent.
_g_pose9=pose9
PERF={463:[0,0,0,0],470:[0,0,0,8],474:[4,4,4,18],481:[8,6,6,13],489:[8,8,0,7],495:[8,8,0,12],500:[8,12,6,18],505:[10,12,6,18],511:[9,-8,-4,2],519:[8,-12,-6,-3],530:[8,-8,-6,-3],540:[8,-8,-6,-3],551:[8,4,6,13]}
def perf_params(f):
 ks=sorted(PERF)
 if f<=ks[0]:return PERF[ks[0]]
 if f>=ks[-1]:return PERF[ks[-1]]
 lo=max(i for i in ks if i<=f);hi=min(i for i in ks if i>f);t=e(f,lo,hi)
 return [(1-t)*a+t*b0 for a,b0 in zip(PERF[lo],PERF[hi])]
def pose9(f):
 _g_pose9(f);qg=shoe.matrix_world.to_quaternion().copy();xd,yd,zd,hd=perf_params(f)
 J['Head'].rotation_quaternion=Q((0,0,1),rad(hd))@J['Head'].rotation_quaternion
 ka=J['Left Arm'];ka.rotation_quaternion=Q((0,1,0),rad(yd))@Q((0,0,1),rad(zd))@Q((1,0,0),rad(xd))@ka.rotation_quaternion
 b.context.view_layer.update()
 q=ka.matrix_world.to_quaternion()@rel;comp=.66*min(1.0,(abs(xd)+abs(yd)+abs(zd))/16);q=q.slerp(qg,comp);shoe.location=pin_now()-q@GRIP;shoe.rotation_euler=q.to_euler();b.context.view_layer.update()
def camera9(f):
 t=e(f,463,475);v=e(f,505,519)
 eye=ws((-.95+.08*v,-6.02+.20*t,5.15));aim=ws((-.05+.12*v,1.55,3.00))
 setcam(eye,aim,26.2+1.8*t+.2*v);b.context.view_layer.update()
def meta(f):
 return dict(source_frame=f,pts=f/60,actor_ids=[A['SL_actor_id'],P['SL_actor_id'],B['SL_actor_id']],visible_roles=[A['SL_actor_id'],B['SL_actor_id']],active_misc=17 if f<505 else 134,same_son_plot_state='SON_MOM',carrier='SL.CH.SON original Left Arm',prop_pin_error=(shoe.matrix_world@GRIP-pin_now()).length,mom_root_delta=dm(P.matrix_world,prev['mom_world']),mom_drink_delta=dm(drink.matrix_world,prev['drink_world']),screen_son_eye=land(J['Head'].matrix_world@V((0,-.54,.48))),screen_sole=land(shoe.location),screen_brother=land(JB['Head'].matrix_world@V((0,0,.46))),room='living lounge new hard source cut',performance_stock_rotation_delta=perf_params(f))
if __name__=='__main__':
 ff=list(range(463,552)) if MODE=='motion' else FARGS or [463,477,504,505,519,551]
 rr=[]
 for f in ff:
  pose9(f);camera9(f);rr.append(meta(f));S.render.filepath=str(OUT/f'f{f:05d}.png');b.ops.render.render(write_still=True)
  if f==519 and MODE=='motion':
   for im in b.data.images:
    if im.users and not im.packed_file and im.size[0]>0 and im.name not in ('Render Result','Viewer Node'):
     try:im.pack()
     except RuntimeError:pass
   S.render.filepath='//diagnostic.png';b.ops.wm.save_as_mainfile(filepath=str(OUT/'SL09_F519_reopen.blend'),compress=True)
 (OUT/'camera_contact.json').write_text(json.dumps(dict(previous_shot_approved=lock['actual_sha256'],frames=rr),indent=2))
