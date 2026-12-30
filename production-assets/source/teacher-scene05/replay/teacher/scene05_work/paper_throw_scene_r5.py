"""S05 whole grading confession and stair-paper consequence F781–1102.
Loads the exact same ordinary corridor/staircase and original phone + paper stack from S04.
Sheet separation and visible contacts use real 3D local/world transforms and pointerless physical floor support.
"""
from pathlib import Path
import sys,json,math,bpy as b
from mathutils import Vector as V,Quaternion as Q,Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work')]
from sets_and_cast import st,empty,piece,simple_mesh,tex_material
from use_cast_c6 import authentic_faces
from sh01_solid_guard import Solid
from containment import enclosed,inside
args=sys.argv[sys.argv.index('--')+1:];mode=args[0] if args else 'keys';O=D/(args[1] if len(args)>1 else 'scene05_r1');O.mkdir(exist_ok=True);N=O/'native';N.mkdir(exist_ok=True)
base=T/'scene04_work/scene04_r4/snapshots/S04_Hall_0671.blend';b.ops.wm.open_mainfile(filepath=str(base),use_scripts=False);S=b.context.scene;C=S.camera;st.S=S;st.C=S.collection;st.cam=C;st.cache={};st.mc={}
S.frame_start=782;S.frame_end=1103
sl=b.context.preferences.studio_lights.load(str(T/'ClassScreenSoft.sl'),type='STUDIO');S.display.shading.studio_light=sl.name
G=b.data.objects['Westview real second-floor stair landing'];Davis=next(o for o in S.objects if o.get('cast_id')=='TCH-DAVIS')
j={k:b.data.objects['Davis | '+k].parent for k in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')};left=j['Left Arm'];right=j['Right Arm'];left.rotation_mode=right.rotation_mode='QUATERNION';h=b.data.objects['Davis | Head']
phone=b.data.objects['PROP-TCH-PHONE-01 original black phone'];stack=b.data.objects['PROP-TCH-PAPERS-01 white worksheets on left stock hand'];assert phone.parent.name=='Davis | Right Arm' and stack.parent.name=='Davis | Left Arm'
sheets=sorted([o for o in stack.children if o.type=='MESH' and o.name.startswith('Individual paper stack sheet')],key=lambda o:o.name,reverse=True);assert len(sheets)==9
locals0={o.name:o.matrix_local.copy() for o in sheets};rootQ=right.rotation_quaternion.copy()
# Exact same nine physical pages are used. Original local worksheet texture, white until timed grade reveal.
tex=tex_material(D/'art/original_math_worksheet_readable.png')
for i,o in enumerate(sheets):
 o['prop_id']=f'PROP-TCH-PAPERS-01-SHEET-{int(o.name[-2:]):02d}';mesh=o.data
 mesh.materials.append(tex);idx=len(mesh.materials)-1;uv=mesh.uv_layers.new(name='Original worksheet face local XZ')
 xs=[v.co.x for v in mesh.vertices];zs=[v.co.z for v in mesh.vertices];x0,x1=min(xs),max(xs);z0,z1=min(zs),max(zs)
 for p in mesh.polygons:
  if abs(p.normal.y)>.7:p.material_index=idx
  for k in p.loop_indices:
   v=mesh.vertices[mesh.loops[k].vertex_index].co;uv.data[k].uv=((v.x-x0)/(x1-x0),(v.z-z0)/(z1-z0))
# Upper surface of page on floor uses its original local -Y cap. Original handwritten A mark only after causal landing.
first=sheets[0];grade=empty('S05 first landed paper grade A reveal',(0,-.012,0),first)
def stroke(n,a,z,w):
 a,z=V(a),V(z);d=z-a;q=V((-d.y,d.x)).normalized()*w/2
 v=[(pt.x,0,pt.y) for pt in (a+q,a-q,z-q,z+q)];return simple_mesh(n,v,[(0,1,2,3)],grade,mats=('df241e',))
stroke('Original red A slanted left stroke',(-.19,-.12),(-.020,.24),.10);stroke('Original red A slanted right stroke',(-.020,.24),(.19,-.13),.10);stroke('Original red A crossbar',(-.12,.035),(.135,.055),.073)
stroke('Original red grade underline accent',(-.21,-.18),(.24,-.147),.054)
def show(o,visible):
 o.hide_render=not visible
 for k in o.children_recursive:k.hide_render=not visible
show(grade,False)
change=authentic_faces((0,0,{}),{'Davis':[(0,1),(814,59),(847,24),(901,17),(941,5)]})
rings=[o for o in S.objects if o.type=='EMPTY' and o.name.startswith('Original expanding golden ring')]
PAT=.36
# Actual physical top surface and all stair tread edges/landings, not simplified guessed floor height.
treads=[o for o in G.children_recursive if o.type=='MESH' and any(k in o.name.lower() for k in ('gray physical stair tread','yellow physical stair leading','yellow landing actual','school second floor gray landing slab','lower physical stairwell landing floor','yellow lower landing strip'))]
assert len(treads)>=20,len(treads)
support=[(o.name,Solid(o,ev=True)) for o in treads]
def top(x,y):
 ans=[]
 for name,o in support:
  if not (o.b[0][0]-1e-4<=x<=o.b[0][1]+1e-4 and o.b[1][0]-1e-4<=y<=o.b[1][1]+1e-4):continue
  q,n,k,di=o.tree.ray_cast(V((x,y,6)),V((0,0,-1)),18)
  if q is not None:ans.append((q.z,name))
 return max(ans,key=lambda z:z[0]) if ans else None
def smooth(u):u=max(0,min(1,u));return u*u*(3-2*u)
def ctr(o):return o.matrix_world@(sum((V(v) for v in o.bound_box),V())/8)
def look(E,P,xy,lens):
 C.location=E;C.data.lens=lens;C.rotation_mode='QUATERNION';q=(P-E).to_track_quat('-Z','Y');v=V(((xy[0]-270)/(lens*30),(480-xy[1])/(lens*30),-1)).normalized();C.rotation_quaternion=q@v.rotation_difference(V((0,0,-1)))
FIT=json.loads((D/'s05_camera_fit_r4.json').read_text())['cameras']
def use_fitted_camera(f0,f1,u):
 c=[a*(1-u)+z*u for a,z in zip(FIT[str(f0)],FIT[str(f1)])];x,y,z,yaw,pitch,roll,lens=c;cp,sp=math.cos(pitch),math.sin(pitch);cy,sy=math.cos(yaw),math.sin(yaw);r=V((cy,-sy,0));d=V((sy*cp,cy*cp,sp));up=r.cross(d);r,up=r*math.cos(roll)+up*math.sin(roll),up*math.cos(roll)-r*math.sin(roll);C.location=(x,y,z);C.data.lens=lens;C.rotation_mode='QUATERNION';C.rotation_quaternion=Matrix((r,up,-d)).transposed().to_quaternion()
def set_actor(f):
 S.frame_set(f+1);t=(f-781)/60
 # Still talking privately into the same phone. Original arm stays on original stock shoulder; no detached prop.
 right.rotation_quaternion=rootQ
 a=smooth((f-904)/18);throw=smooth((f-974)/11);relax=smooth((f-1005)/17)
 pitch=-89+3*math.sin(t*3.1)+9*a-20*throw+6*relax
 left.rotation_quaternion=Q((1,0,0),math.radians(pitch))
 j['Head'].rotation_euler.z=math.radians(3+5*math.sin(t*2.9)+23*(1-smooth((f-809)/9))-30*smooth((f-931)/5)+28*smooth((f-938)/7));j['Head'].rotation_euler.x=math.radians(-2+2.2*math.sin(t*2.1));j['Head'].rotation_euler.y=math.radians(2.5*math.sin(t*3))
 change(f)
 for i,r in enumerate(rings):
  u=((f-781)*.033+i/4)%1.;k=.55+1.42*u;r.scale=(k,k,k);show(r,f<1028)
 b.context.view_layer.update()
# Actual release starts after stock arm preparation. Capture exact world position/orientation and scale from original attached stack.
RELEASE=(981,984,987,990,993,996,999,1002,1005)
LAND=(1038,1080,1052,1048,1055,1061,1069,1078,1089)
targets=[(-.82,-9.72),(1.65,-9.25),(-2.85,-2.75),(-.20,-4.15),(-3.65,-5.50),(1.7,-5.60),(-1.6,-6.95),(3.5,-7.67),(-4.25,-8.90)]
starts=[]
for i,(ob,f) in enumerate(zip(sheets,RELEASE)):
 set_actor(f);M=ob.matrix_world.copy();loc,q,sc=M.decompose();starts.append((loc,q,sc))
# Dense real face points in every actual sheet. Our flat paper's thickness axis is Y; XZ face densely sampled.
mesh_samples=[]
for ob in sheets:
 xs=[v.co.x for v in ob.data.vertices];ys=[v.co.y for v in ob.data.vertices];zs=[v.co.z for v in ob.data.vertices]
 mesh_samples.append([V((min(xs)+(max(xs)-min(xs))*a,min(ys)+(max(ys)-min(ys))*bb,min(zs)+(max(zs)-min(zs))*c)) for a in (0,.2,.4,.6,.8,1) for c in (0,.2,.4,.6,.8,1) for bb in (0,1)])
q_land=Q((1,0,0),-math.pi/2)
def page_matrix(i,f):
 a,z=RELEASE[i],LAND[i];start,q0,sc=starts[i];u=max(0,min(1,(f-a)/(z-a)));target=V((*targets[i],0));h0=top(target.x,target.y)
 assert h0 is not None,(i,target)
 # Actual paper settles in original shape/scale. Target support height from real floor or tread.
 qfinal=Q((0,0,1),math.radians(-34 if i==0 else (-13+11*i)%40-20))@q_land
 age=f-a;egress=smooth(age/10);taper=(1-u)**1.2;outward=q0@V((0,-1,0));s=.20*u+.80*u**1.75;loc=start.lerp(target,s);loc.x+=(-.72*egress*taper-.28*math.sin(math.pi*min(1,u*3))+.26*math.sin(u*math.tau*1.4+i*1.9)*math.sin(math.pi*u));loc.y+=.09*math.sin(i+u*10)*math.sin(math.pi*u);loc+=outward*(.66*egress*taper)
 endz=h0[0]+.019;loc.z=start.z*(1-u**1.60)+endz*u**1.60+.84*math.sin(math.pi*u)*math.exp(-2.3*u)+.09*math.sin(u*12+i)*math.sin(math.pi*u)+outward.z*(.66*egress*taper)
 ease=smooth(max(0,(u-.11)/.89));q=q0.slerp(qfinal,ease);wave=math.sin(math.pi*u)*smooth((age-5)/10)
 q=Q((1,0,0),math.radians(41*math.sin(u*14+i*1.3)*wave))@Q((0,1,0),math.radians(27*math.sin(u*18+i*.8)*wave))@q
 if u>=.999999:loc=V((target.x,target.y,endz));q=qfinal
 # Real geometry support correction across the whole sheet, including all corners/edge and face samples.
 root=Matrix.Translation(loc)@q.to_matrix().to_4x4()@Matrix.Diagonal((*sc,1))
 lift=0.;nearest=None
 for v in mesh_samples[i]:
  p=root@v;result=top(p.x,p.y)
  if result:
   want=result[0]+.003-p.z
   if nearest is None or result[0]>nearest[0]:nearest=result
   lift=max(lift,want)
 loc.z+=lift
 if u>=.999999:
  # Find exact low surface support at intended endpoint including oriented sheet thickness.
  root=Matrix.Translation(loc)@q.to_matrix().to_4x4()@Matrix.Diagonal((*sc,1));gaps=[]
  for v in mesh_samples[i]:
   p=root@v;su=top(p.x,p.y)
   if su:gaps.append(p.z-su[0])
  if gaps:loc.z-=max(0,min(gaps)-.003)
 return Matrix.Translation(loc)@q.to_matrix().to_4x4()@Matrix.Diagonal((*sc,1)),lift
TRAJ=O/'paper_native_collision_solved.json'
if mode not in ('solve','supportpatch') and not TRAJ.is_file():
 raise FileNotFoundError('Current published R5 trajectory file must be copied into selected output variant before native replay')
BASE_TRAJ=D/'scene05_r4/paper_native_collision_solved.json';ORIG=json.loads(BASE_TRAJ.read_text()) if mode=='supportpatch' else None;SOLVED={} if mode=='solve' else (ORIG['frames'] if mode=='supportpatch' else (json.loads(TRAJ.read_text())['frames'] if TRAJ.exists() else {}))
prev_corr={};prior_m={};proof=[]
local_solid=[]
for ob in sheets:
 ev=ob.evaluated_get(b.context.evaluated_depsgraph_get());me=ev.to_mesh();local_solid.append(([v.co.copy() for v in me.vertices],[tuple(p.vertices) for p in me.polygons]));ev.to_mesh_clear()
def proxy(i,M):
 v,polys=local_solid[i];o=Solid.__new__(Solid);o.name=sheets[i].name;o.ob=sheets[i];o.v=[M@q for q in v];o.b=[(min(x[k] for x in o.v),max(x[k] for x in o.v)) for k in range(3)];o.tree=BVHTree.FromPolygons(o.v,polys,epsilon=0);return o
def collision(a,others):
 for o in others:
  if a.overlap(o) and a.tree.overlap(o.tree):return o.name
  if enclosed(a,o):return o.name+' contained'
 return None
def gap_for(i,M):
 values=[]
 for q in mesh_samples[i]:
  p=M@q;z=top(p.x,p.y)
  if z:values.append(p.z-z[0])
 return min(values) if values else None
def correct_support(i,M):
 g=gap_for(i,M)
 if g is not None and g<.003:M.translation=M.translation+V((0,0,.003-g))
 return M
def solve_frame(f):
 if f<min(RELEASE):return
 parts=[Solid(b.data.objects['Davis | '+k]) for k in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')]
 props=[Solid(o,ev=True) for o in phone.children_recursive if o.type=='MESH' and o.name!='Phone authored original incoming caller screen'];other=parts+props+STATIC
 held=[Solid(o,ev=True) for i,o in enumerate(sheets) if f<RELEASE[i]];placed=list(held);rows={};evidence=[]
 # Latest releases are prioritized exactly at their actual cap transform. Earlier sheets bend their own trajectories, never the actor.
 for i in reversed(range(len(sheets))):
  if f<RELEASE[i]:continue
  ob=sheets[i];B=ob.matrix_world.copy();a=f-RELEASE[i];land=f>=LAND[i];prev=prev_corr.get(i,V());M=None;chosen=None;block=None
  if a==0:
   M=B.copy();assert collision(proxy(i,M),other+placed) is None,(f,i,'exact release already intersecting',collision(proxy(i,M),other+placed));chosen=V()
  else:
   if land:
    # Actual landed target, keep an unchanged real support pose once solved. Only tiny rise to clear true stair edge is allowed.
    if i in prior_m and f>LAND[i]:M=prior_m[i].copy();assert collision(proxy(i,M),other+placed) is None,(f,i,'landed sheet hit by newly released one');chosen=M.translation-B.translation
    else:
     for zz in (0,.002,.004,.006,.008,.012,.018,.025,.032):
      q=B.copy();q.translation=q.translation+V((0,0,zz));q=correct_support(i,q)
      if collision(proxy(i,q),other+placed) is None:
       M=q;chosen=q.translation-B.translation;break
   else:
    # Follow the authored base motion, smoothly decay earlier free-page displacement. Near-cap clearance is solved against true evaluated body, stack and other page triangles.
    center=prev*.82;dirs=[V((0,0,1)),V((-1,0,0)),V((0,-1,0)),V((1,0,0)),V((0,1,0)),V((0,0,-1)),V((-1,0,.7)).normalized(),V((-1,-.75,.3)).normalized(),V((-.3,-1,.75)).normalized(),V((0,-1,.9)).normalized(),V((1,0,.7)).normalized(),V((0,1,.7)).normalized(),V((1,-.7,.3)).normalized(),V((-.7,.6,.6)).normalized(),V((0,-1,-.6)).normalized()]
    if a<14:dirs.insert(0,(starts[i][1]@V((0,-1,0))).normalized())
    cands=[center,prev,V()]
    for radius in (.018,.038,.065,.10,.145,.20,.29,.40,.55,.73,.95,1.24):
     cands.extend(center+d*radius for d in dirs)
    # Preserve actual page visibility/source-like movement; closest physically feasible correction first.
    cands.sort(key=lambda v:(v-center).length+.10*v.length)
    for off in cands:
     q=B.copy();q.translation=q.translation+off;q=correct_support(i,q);pr=proxy(i,q);bad=collision(pr,other+placed)
     if not bad:M=q;chosen=q.translation-B.translation;break
     block=bad
  assert M is not None,(f,i,'no collision-free actual paper candidate',block)
  s=proxy(i,M);assert collision(s,other+placed) is None;placed.append(s);ob.matrix_world=M;prev_corr[i]=chosen.copy();prior_m[i]=M.copy()
  rows[str(i)]=[list(r) for r in M];evidence.append({'index':i,'ownership':'landed' if land else 'released','actual_collision_correction':list(chosen),'actual_support_gap':gap_for(i,M),'native_displacement_correction_change':float((chosen-prev).length),'same_original_world_scale':list(M.to_scale())})
 SOLVED[str(f)]=rows;proof.append({'f':f,'pages':evidence});b.context.view_layer.update()
# Bounded late-only support correction; actual first/second sheet and every prior source-wide state untouched.
PATCH_START=1030;PATCHED={k:v for k,v in SOLVED.items()} if mode=='supportpatch' else {};PATCH_PROOF=[];LAND_NEW={};QYAW=(-7,5,-4,7,-6,4,-5)
def build_stable_landings():
 for i in range(2,9):
  old=Matrix(ORIG['frames']['1102'][str(i)]);loc0,rot0,sc=old.decompose();x=loc0.x;y0=loc0.y
  if i==8:
   y=-9.10;target_tread='Lower physical stairwell landing floor';rot=Q((0,0,1),math.radians(QYAW[i-2]))@q_land
  else:
   k=math.ceil((-.56-y0)/.70);back=-.56-.70*(k-1);front=back-.70;rot=Q((1,0,0),math.radians(-.85))@Q((0,0,1),math.radians(QYAW[i-2]))@q_land;hy=max((rot@V((q.x*sc.x,q.y*sc.y,q.z*sc.z))).y for q in mesh_samples[i]);y=back-hy-.027;assert front+.03<y<back,(i,k,hy,y,front);target_tread=f'Gray physical stair tread {k:02d}'
  hit=top(x,y);assert hit is not None,(i,x,y);loc=V((x,y,hit[0]+.020));M=Matrix.Translation(loc)@rot.to_matrix().to_4x4()@Matrix.Diagonal((*sc,1));g=gap_for(i,M);assert g is not None;M.translation=M.translation+V((0,0,.003-g));LAND_NEW[i]=(M,target_tread)
  # Actual geometric COM support is treated as a hard requirement: near actual true surface, not a one-corner tangent.
  cp=M@V((0,max(v.co.y for v in sheets[i].data.vertices),0));z0=top(cp.x,cp.y);assert z0 is not None and -.001<=cp.z-z0[0]<=.024,(i,'center gap',cp.z-z0[0]);print('Stable physical target',i,target_tread,'center gap',cp.z-z0[0],flush=True)
def patch_support_frame(f):
 if f<PATCH_START:return
 if not LAND_NEW:build_stable_landings()
 body=[Solid(b.data.objects['Davis | '+k]) for k in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')];props=[Solid(o,ev=True) for o in phone.children_recursive if o.type=='MESH' and o.name!='Phone authored original incoming caller screen'];oth=body+props+STATIC
 Mats={i:Matrix(ORIG['frames'][str(f)][str(i)]) for i in range(9)};fixed={}
 # Two truly stable original floor sheets remain exact at every native frame (including source first A); other landed poses held fixed.
 for i in (0,1):fixed[i]=proxy(i,Mats[i])
 moving=[]
 for i in range(2,9):
  if f>=LAND[i]:
   M,target_tread=LAND_NEW[i];Mats[i]=M.copy();pr=proxy(i,M);assert collision(pr,oth+list(fixed.values())) is None,(f,i,'new actual stable rest overlaps',collision(pr,oth+list(fixed.values())));fixed[i]=pr
  else:moving.append(i)
 rows={};proof=[]
 for i in reversed(moving):
  old=Mats[i].copy();N,target_tread=LAND_NEW[i];endold=Matrix(ORIG['frames']['1102'][str(i)]);start=LAND[i]-18;u=smooth((f-start)/18);l,q,sc=old.decompose();_,qn,_=N.decompose();d=N.translation-endold.translation;chosen=None
  remain=[proxy(j,Mats[j]) for j in moving if j!=i and j not in fixed];avoid=oth+list(fixed.values())+remain
  # Preserve source flutter while gradually steering into actual tread instead of keeping an unstable high-edge contact.
  for alpha in (1.0,.82,.62,.42,.24,.12,0.0):
   k=u*alpha;loc=l+d*k;rot=q.slerp(qn,k);M=Matrix.Translation(loc)@rot.to_matrix().to_4x4()@Matrix.Diagonal((*sc,1));M=correct_support(i,M);a=proxy(i,M)
   if collision(a,avoid) is None:chosen=M;break
  if chosen is None:
   for z0 in (.02,.05,.10,.18,.26,.38,.52):
    for dx,dy in ((0,0),(-.08,0),(.08,0),(0,-.10),(0,.10)):
     loc=l+d*u+V((dx,dy,z0));M=Matrix.Translation(loc)@q.slerp(qn,u).to_matrix().to_4x4()@Matrix.Diagonal((*sc,1));M=correct_support(i,M);a=proxy(i,M)
     if collision(a,avoid) is None:chosen=M;break
    if chosen is not None:break
  assert chosen is not None,(f,i,'actual late support path no clear candidate');Mats[i]=chosen;fixed[i]=proxy(i,chosen)
 for i,M in Mats.items():
  sheets[i].matrix_world=M;rows[str(i)]=[list(r) for r in M];g=gap_for(i,M);proof.append({'i':i,'original_sheet_id':sheets[i]['prop_id'],'same_original_scale':list(M.to_scale()),'landed':f>=LAND[i],'minimum_true_support_gap':g,'exact_first_two_original':i in (0,1)})
 for i,M in Mats.items():assert collision(proxy(i,M),oth+[proxy(j,z) for j,z in Mats.items() if j!=i]) is None,(f,i,'late actual complete collisions')
 for i in (0,1):assert rows[str(i)]==ORIG['frames'][str(f)][str(i)]
 PATCHED[str(f)]=rows;PATCH_PROOF.append({'f':f,'pages':proof});b.context.view_layer.update()
def frame(f):
 # Restore actual attached stack before setting native pose; no duplicate sheets.
 for ob in sheets:
  ob.parent=stack;ob.matrix_local=locals0[ob.name]
 set_actor(f)
 states=[]
 for i,ob in enumerate(sheets):
  if f>=RELEASE[i]:
   M,lift=page_matrix(i,f);ob.parent=None;ob.matrix_world=M;state='landed' if f>=LAND[i] else 'released'
  else:lift=0.;state='held'
  ob['s05_ownership_state']=state;states.append((ob.name,state,lift))
 b.context.view_layer.update()
 if mode=='solve':solve_frame(f)
 elif f>=min(RELEASE) and SOLVED:
  for i,M in SOLVED[str(f)].items():sheets[int(i)].matrix_world=Matrix(M)
  b.context.view_layer.update()
  if mode=='supportpatch':patch_support_frame(f)
 show(grade,f>=1065)
 k=smooth((f-1065)/10);grade.scale=(max(.001,k),1,max(.001,k))
 b.context.view_layer.update()
 L=ctr(h)
 if f<847:
  u=smooth((f-781)/65);E=V((-2.05,-9.40,6.80)).lerp(V((-1.80,-9.08,6.53)),u);look(E,L,(376,500+8*u),28.0-.10*u)
 elif f<901:
  u=smooth((f-847)/53);E=V((3.90,-8.0,5.95)).lerp(V((3.75,-7.92,5.86)),u);look(E,L,(275,421+5*u),28.50+.18*u)
 elif f<968:
  u=smooth((f-901)/66);E=V((-.20,-9.0,6.25)).lerp(V((-.60,-8.0,6.05)),u);look(E,L,(311,425+25*u),28.8+.70*u)
 elif f<1028:
  u=smooth((f-968)/59);look(V((1.50,-12.20,2.0)).lerp(V((1.42,-12.13,2.02)),u),L,(302,145),15.80+.10*u)
 else:
  use_fitted_camera(1038,1102,smooth((f-1028)/74))
 b.context.view_layer.update()
 return states
STATIC=[Solid(o,ev=True) for o in G.children_recursive if o.type=='MESH' and any(k in o.name.lower() for k in ('wall','stair','floor','landing','ceiling','window','handrail'))]
def guard(f,states):
 parts={k:Solid(b.data.objects['Davis | '+k]) for k in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')};bad=[];selfx=[];pagebody=[];pageenv=[];pagepage=[];cam=[];gaps=[]
 for k,a in parts.items():
  for c in STATIC:
   if a.overlap(c) and a.tree.overlap(c.tree):bad.append([a.name,c.name])
   elif enclosed(a,c):bad.append([a.name,c.name,'containment'])
 for a,k in [('Left Arm','Torso'),('Left Arm','Head'),('Right Arm','Torso'),('Right Arm','Head'),('Left Arm','Right Arm')]:
  aa,cc=parts[a],parts[k]
  if aa.overlap(cc) and aa.tree.overlap(cc.tree):selfx.append([a,k,aa.depth(cc),cc.depth(aa)])
 pages=[Solid(o,ev=True) for o in sheets]
 for i,a in enumerate(pages):
  for k,c in parts.items():
   if a.overlap(c) and a.tree.overlap(c.tree):pagebody.append([i,k,a.depth(c),c.depth(a)])
   elif enclosed(a,c):pagebody.append([i,k,'containment'])
  for c in STATIC:
   if a.overlap(c) and a.tree.overlap(c.tree):pageenv.append([i,c.name,a.depth(c),c.depth(a)])
  for k,c in enumerate(pages[i+1:],i+1):
   if a.overlap(c) and a.tree.overlap(c.tree):pagepage.append([i,k,a.depth(c),c.depth(a)])
  if f>=RELEASE[i]:
   gg=[]
   for v in mesh_samples[i]:
    vv=sheets[i].matrix_world@v;u=top(vv.x,vv.y)
    if u:gg.append(vv.z-u[0])
   gaps.append({'sheet':i,'min_actual_support_gap':min(gg) if gg else None,'landed':f>=LAND[i]})
 for q in STATIC:
  if all(bb[0]+.001<C.location[i]<bb[1]-.001 for i,bb in enumerate(q.b)) and inside(q.tree,C.location):cam.append(q.name)
 return {'f':f,'body_environment':bad,'stock_self_body':selfx,'page_body':pagebody,'page_environment':pageenv,'page_page':pagepage,'camera_inside_actual_solid':cam,'support':gaps,'states':[n for ob,n,lift in states],'actual_floor_clearance':min(parts[k].b[2][0]-PAT for k in ('Left Leg','Right Leg')),'grade_visible':not grade.hide_render,'first_landing_source_f':LAND[0],'paper_release_frames':RELEASE}
if mode=='camtest':
 frame(968);opts=[((.60,-12.20,2.0),17.6),((-1.40,-11.0,1.70),16.3),((-1.70,-11.80,3.45),17.50),((.45,-10.80,1.15),16.5)]
 for i,(e,lens) in enumerate(opts):
  look(V(e),ctr(h),(302,145),lens);b.context.view_layer.update();S.render.filepath=str(O/f'camtest_{i}.png');b.ops.render.render(write_still=True)
 print('Four actual physical camera-only diagnostics',flush=True);sys.exit(0)
frames=range(781,1103) if mode in ('full','guard','fullsnap') else range(PATCH_START,1103) if mode in ('supportpatch','patchfullsnap') else range(976,1103) if mode in ('releaseguard','solve') else [781,816,847,901,941,968,982,990,1005,1015,1027,1028,1034,1038,1058,1066,1075,1102] if mode!='snap' else [781,847,901,968,981,982,1005,1008,1027,1038,1066,1102]
rec=[];gg=[]
for f in frames:
 states=frame(f);rec.append({'f':f,'source_pts':f/60,'camera':list(C.location),'lens':C.data.lens,'paper_states':states,'grade':not grade.hide_render})
 if mode in ('guard','releaseguard'):gg.append(guard(f,states))
 elif mode in ('solve','supportpatch'):
  if f%10==0:print('Native',mode,f,flush=True)
 elif mode in ('snap','fullsnap','patchfullsnap'):
  if mode=='snap' or f in (781,847,901,968,981,982,1005,1008,1027,1038,1066,1102):
   for im in b.data.images:
    if not im.packed_file and im.has_data and im.type not in ('RENDER_RESULT','COMPOSITING'):
     try:im.pack()
     except RuntimeError:pass
   dst=O/'snapshots';dst.mkdir(exist_ok=True);S.render.filepath='//S05_paper_native.png';b.ops.wm.save_as_mainfile(filepath=str(dst/f'S05_Paper_{f:04d}.blend'),compress=True)
  if mode in ('fullsnap','patchfullsnap'):S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
 else:
  S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
(O/f'paper_{mode}_poses.json').write_text(json.dumps(rec,indent=2))
if mode=='supportpatch':
 # The actual original stable first two trajectories, and every earlier source-wide native trajectory, remain exactly stored bytes.
 for f in ORIG['frames']:
  if int(f)<PATCH_START:assert PATCHED[f]==ORIG['frames'][f]
  for i in ('0','1'):
   if i in ORIG['frames'][f]:assert PATCHED[f][i]==ORIG['frames'][f][i]
 TRAJ.write_text(json.dumps({'scope':'bounded source late landing correction of 7 actual unstable sheets only; exact first two and entire F781–1029 native motion retained; real support under centers','frames':PATCHED,'actual_late_support_patch':PATCH_PROOF},indent=2))
if mode=='solve':TRAJ.write_text(json.dumps({'scope':'same original pages, exact release ownership; native real geometry collision-free authored trajectory corrections','frames':SOLVED,'evidence':proof},indent=2))
if mode in ('guard','releaseguard'):(O/'paper_guard.json').write_text(json.dumps(gg,indent=2))
print('S05 whole paper narrative',mode,len(list(frames)),flush=True)
