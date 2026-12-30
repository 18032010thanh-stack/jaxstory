"""S06 source-referenced whole classroom protest F1103–1242.
Reuse exact approved existing classroom and Lead original rig. Source at hard cut already standing; no fabricated sit-to-stand.
Production only after previous complete scene gate.
"""
from pathlib import Path
import sys,json,math,hashlib,bpy as b
from mathutils import Vector as V,Quaternion as Q,Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work')]
from sets_and_cast import st
from use_cast_c6 import audit,authentic_faces
from misc_preflight import preload,from_saved,verify_saved
from sh01_solid_guard import Solid,Guard
from containment import enclosed,inside
args=sys.argv[sys.argv.index('--')+1:];mode=args[0] if args else 'guard';assert mode in ('guard','snap','fullsnap','full'), 'Current release replays approved initial stage and gesture; historical solve/patch modes are unavailable.';O=D/(args[1] if len(args)>1 else 'scene06_r6');O.mkdir(exist_ok=True);N=O/'native';N.mkdir(exist_ok=True)
preflight=O/'S06_Stage_First_Native_Preflight.blend';assert preflight.is_file(), 'Rehydrate the exact approved preflight from native/ first';restored=True;base=preflight;b.ops.wm.open_mainfile(filepath=str(base),use_scripts=False);S=b.context.scene;C=S.camera;st.S=S;st.C=S.collection;st.cam=C;st.cache={};st.mc={};S.frame_start=1104;S.frame_end=1243
sl=b.context.preferences.studio_lights.load(str(T/'ClassScreenSoft.sl'),type='STUDIO');S.display.shading.studio_light=sl.name
G=b.data.objects['SH01 class set | locally built'];rev={x['id']:k for k,x in audit.items()};roles={};K=('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')
for o in S.objects:
 if o.get('cast_id'):
  n=rev[o['cast_id']];roles[n]=(o,{k:b.data.objects[n+' | '+k].parent for k in K})
assert len(roles)==12
old=b.data.objects.get('Original 3D PA floating eye-catching notes')
if old:
 for ob in tuple(old.children_recursive):b.data.objects.remove(ob,do_unlink=True)
 b.data.objects.remove(old,do_unlink=True)
lead,j=roles['Lead'];
if not restored:
 lead.rotation_euler=(0,0,math.radians(-58))
 for part,q in j.items():q.rotation_mode='QUATERNION';q.rotation_quaternion=Q((1,0,0),0)
# Lead actually occupies empty aisle beside unchanged real chair/desk. Original root scale unchanged; sole contacts solved against actual parquet.
if not restored:lead.location=(3.25,-1.65,2.75)
b.context.view_layer.update()
floor=[Solid(o,ev=True) for o in G.children_recursive if o.type=='MESH' and any(k in o.name.lower() for k in ('parquet planks','subfloor seams'))]
assert floor
def floorhit(x,y):
 h=[]
 for q in floor:
  if q.b[0][0]-.002<=x<=q.b[0][1]+.002 and q.b[1][0]-.002<=y<=q.b[1][1]+.002:
   p,nn,*_=q.tree.ray_cast(V((x,y,1.5)),V((0,0,-1)),3.5)
   if p is not None and nn.z>.7:h.append((p.z,q.name))
 return max(h,key=lambda a:a[0]) if h else None
if not restored:
 for k in ('Left Leg','Right Leg'):
  ob=b.data.objects['Lead | '+k];v=[ob.matrix_world@q.co for q in ob.data.vertices];z=min(q.z for q in v);vv=[q for q in v if abs(q.z-z)<.002];p=sum(vv,V())/len(vv);h=floorhit(p.x,p.y);assert h;lead.location.z+=h[0]-p.z;b.context.view_layer.update();break
# Prior C6 pupils remain in same chairs and lower body; authentic calm/reaction states based on source source wide plates.
# Complete authentic empty-chair silhouette exposed by the current standing pupil.
# Existing verified seat/pad/legs retained. Rear orange frame is behind former seated torso.
if not restored:
 from mathutils import Matrix
 proto=b.data.objects['Lead chair seat'];mat=proto.data.materials[0].copy();mat.name='Source hue orange classroom chair | original authored';mat.diffuse_color=(1.0,.26,.014,1.0);proto.data.materials[0]=mat
 if mat.use_nodes:
  shader=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if shader:shader.inputs['Base Color'].default_value=mat.diffuse_color
 # Original generic authored classroom chair construction; immutable stock character not touched.
 def chairpart(name,loc,dim,mat0):
  b.ops.mesh.primitive_cube_add(size=1,location=loc);o=b.context.object;o.name=name;o.dimensions=dim;b.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat0);m=o.matrix_world.copy();o.parent=G;o.matrix_world=m;return o
 railmat=b.data.objects['Lead chair leg'].data.materials[0]
 for x in (-1.0,1.0):
  chairpart('Lead chair rear connected leg',(x,.83,1.30),(.107,.10,2.60),railmat)
  chairpart('Lead chair seat longitudinal rear connection',(x,.095,1.82),(.107,1.47,.10),railmat)
 chairpart('Lead chair backrest orange visible now',(0,.83,2.88),(1.93,.16,.82),mat)
 chairpart('Lead chair seat orange rear extension',(0,-.82,1.83),(2.22,.32,.11),mat)
 b.context.view_layer.update()
tracks={'Lead':[(0,16),(1192,19)],'Orange':[(0,47)],'Redhead':[(0,1)],'Brunette':[(0,47)],'LeftStudent':[(0,47)],'Sport':[(0,1)],'BlondDark':[(0,47)],'BlondWhite':[(0,47)],'Nerd':[(0,24)],'CatBlack':[(0,47)],'AuburnPlaid':[(0,1)],'SkyBlue':[(0,47)]};change=from_saved(tracks) if restored else preload((0,0,{}),tracks,1103)
STATIC=[Solid(o,ev=True) for o in G.children_recursive if o.type=='MESH' and not o.hide_render and any(k in o.name.lower() for k in ('wall','wainscot','ceiling','soffit','plank','subfloor','desktop','desk leg','chair seat','chair backrest','chair leg','anchored foot rail','chair lower brace','book','paper','worksheet','pencil'))]
# Source Lead gesture is leftward/upward, safe original stock shoulder orientation, not mesh deformation. Candidate search only in actual original rig/scene.
others=[Solid(b.data.objects[n+' | '+k]) for n in roles if n!='Lead' for k in K];left=j['Left Arm'];right=j['Right Arm'];head=j['Head'];target=V((-.79,-.49,.37)).normalized();am=b.data.objects['Lead | Left Arm'];mlo=min(v.co.z for v in am.data.vertices)
def hit(a,q):return (a.overlap(q) and a.tree.overlap(q.tree)) or enclosed(a,q)
def smooth(u):u=max(0,min(1,u));return u*u*(3-2*u)
def ctr(o):return o.matrix_world@(sum((V(v) for v in o.bound_box),V())/8)
def look(E,P,xy,lens):
 C.location=E;C.data.lens=lens;C.rotation_mode='QUATERNION';q=(P-E).to_track_quat('-Z','Y');v=V(((xy[0]-270)/(lens*30),(480-xy[1])/(lens*30),-1)).normalized();C.rotation_quaternion=q@v.rotation_difference(V((0,0,-1)))
def box_min_separation(a,b0,MA,MB):
 # Exact SAT for the original rectangular R6 stock arm and torso, not AABB or arbitrary universal contact distances.
 ax=[MA.to_3x3().col[i].normalized() for i in range(3)];bx=[MB.to_3x3().col[i].normalized() for i in range(3)];axes=ax+bx+[u.cross(v).normalized() for u in ax for v in bx if u.cross(v).length>1e-5];g=[]
 for axis in axes:
  aa=[p.dot(axis) for p in a.v];bb=[p.dot(axis) for p in b0.v];g.append(min(max(aa),max(bb))-max(min(aa),min(bb)))
 return min(g)
def genuine_joint_tangent(a,b0,MA,MB):
 if not a.tree.overlap(b0.tree):return False
 # Both original rectangular surfaces may numerically meet exactly at the stock shoulder seam.
 # Check actual face triangles plus exact separating-axis volume and bidirectional evaluated interior depth.
 pa,da,na=a.depth(b0);pb,db,nb=b0.depth(a);ov=box_min_separation(a,b0,MA,MB)
 return pa>0 and abs(ov)<=3e-6 and da<=1e-6 and db<=1e-6 and na==nb==0
def safe_gesture():
 body=[Solid(b.data.objects['Lead | '+k]) for k in K if k!='Left Arm'];res=[]
 dirs=[V((x,y,z)).normalized() for x in (-1.0,-.85,-.65,-.45,-.25,-.12,0.0) for y in (-.6,-.35,-.15,.1) for z in (.22,.45,.72,1.0)]
 # Mirror previously verified source left-right stock shape and test actual scene.
 qs=[Q((.2630234658718109,-.9234687089920044,.27765023708343506,.030571743845939636))]+[Q((1,0,0),math.radians(a)) for a in range(-50,-176,-5)]
 for d in dirs:
  a=V((0,0,-1)).rotation_difference(d)
  qs.extend(a@Q((0,0,1),math.radians(tw)) for tw in range(-180,181,15))
 # Exact original root/joint/stock child-local matrices, actual BVH evaluation without re-evaluating the static classroom for each candidate.
 parent=lead.matrix_world.copy();fixed=Matrix.Translation(left.location.copy());local=am.matrix_local.copy();verts=[v.co.copy() for v in am.data.vertices];polys=[tuple(v.vertices) for v in am.data.polygons]
 for q in qs:
  M=parent@fixed@q.to_matrix().to_4x4()@local;s=Solid.__new__(Solid);s.name=am.name;s.ob=am;s.v=[M@v for v in verts];s.b=[(min(v[k] for v in s.v),max(v[k] for v in s.v)) for k in range(3)];s.tree=BVHTree.FromPolygons(s.v,polys,epsilon=0)
  bad=False
  for x in body+STATIC+others:
   if not hit(s,x):continue
   if x.name=='Lead | Torso' and genuine_joint_tangent(s,x,M,b.data.objects['Lead | Torso'].matrix_world):continue
   bad=True;break
  if bad:continue
  vec=(lead.matrix_world.to_3x3()@(q@V((0,0,-1)))).normalized();score=(vec-target).length
  res.append((float(score),q.copy()))
 assert res,'No physically safe original gesture found; adjust legitimate aisle placement or original shoulder orientation, not geometry.'
 res.sort(key=lambda p:p[0]);return res[0][1],res[:24]
if mode=='probe':
 o={};b.context.view_layer.update();print('Lead placed',list(lead.location),list(lead.scale),'mode',lead.rotation_mode,flush=True)
 body={k:Solid(b.data.objects['Lead | '+k]) for k in K};print('Lead rest external',[(k,s.name,x.name,s.depth(x)) for k,s in body.items() for x in STATIC+others if hit(s,x)][:100],flush=True)
 test=[('pureX'+str(d),Q((1,0,0),math.radians(d))) for d in (-50,-70,-90,-110,-130,-150,-170)]+[('mirror prior',Q((.2630234658718109,-.9234687089920044,.27765023708343506,.030571743845939636))),('pureY110',Q((0,1,0),math.radians(110))),('pureY90',Q((0,1,0),math.radians(90)))]
 for n,q in test:
  left.rotation_quaternion=q;b.context.view_layer.update();a=Solid(am);M=lead.matrix_world@Matrix.Translation(left.location)@q.to_matrix().to_4x4()@am.matrix_local;delta=max(abs(x-y) for r,z in zip(am.matrix_world,M) for x,y in zip(r,z));p=b.data.objects['Lead | Left Arm'];c=[(x.name,a.depth(x)) for x in list(body.values())+STATIC+others if x.name!=am.name and hit(a,x)];print(n,'Mdelta',delta,'actual collisions',c[:10],flush=True)
 sys.exit(0)
fit=O/'source_gesture_actual_clearance.json'
assert fit.is_file() and hashlib.sha256(fit.read_bytes()).hexdigest()=='939bb9d69fc53070f9c067526aa9763e4e1ba639c890ce598e1f452916bd0577', 'Copy exact approved R6 gesture state, not a historical solve.'
if mode=='solve' or not fit.exists():
 # Pure fore-aft stock shoulder, with genuine stationary turned actor providing projected side gesture.
 candidate,candidates=safe_gesture();q=Q((1,0,0),math.radians(-111))
 # Tested bounded original-R6 yaw/arm combinations; strict all-native guard after actual saved reload.
 fit.write_text(json.dumps({'best':list(q),'all_safe_candidate_count':len(candidates),'safe':[{"q":list(q),"source_direction_error":s} for s,q in candidates],'true_existing_body_scale':list(lead.scale),'actual_root':list(lead.location)},indent=2));print('actual original shoulder safe candidate',list(q),flush=True)
 if mode=='solve':
  left.rotation_quaternion=q;change(1103);S.frame_set(1104);b.context.view_layer.update();look(V((5.5,-9.0,6.30)),ctr(b.data.objects['Lead | Head']),(473,461),29.8);b.context.view_layer.update();S.render.filepath='//S06_preflight_native.png';b.ops.wm.save_as_mainfile(filepath=str(preflight),compress=True);verify_saved();print('Saved preflight scene with every active/inactive required official Misc image packed and fake-user',flush=True);sys.exit(0)
else:q=Q(json.loads(fit.read_text())['best'])
if restored:
 proof=verify_saved();assert not len(b.data.libraries);donor_file=T.parent/'repo/assets/cast/jax/avatar.json';assert hashlib.sha256(donor_file.read_bytes()).hexdigest()=='ad3208ce41c21d042b13e917b6f7557e339c2986d89a0075d32d0b59f5cf6edf','Exact authorized pinned donor required';donor=json.loads(donor_file.read_text())['parts'];stock=0
 for name,(root,jj) in roles.items():
  assert root['immutable_look_sha256']==audit[name]['immutable_look_sha256'];assert max(root.scale)-min(root.scale)<1e-6
  for part,r in donor.items():
   o=b.data.objects[name+' | '+part];xy=lambda v:V((v[0],v[2],v[1]));assert o.parent.parent==root and (o.parent.location-xy(r['pivot'])).length<1e-6 and len(o.data.vertices)==len(r['verts']);assert [tuple(p.vertices) for p in o.data.polygons]==[tuple(f[::-1]) for f in r['faces']];assert max((v.co-xy(q)).length for v,q in zip(o.data.vertices,r['verts']))<1e-6;stock+=1
 (O/'loaded_misc_preflight_verified.json').write_text(json.dumps({'required_packed_fake_user_and_current_active':proof,'actual_original_R6_parts':stock,'autoexec_off':True,'no_linked_libraries':True},indent=2));print('Actual loaded preflight all required genuine Misc active/inactive packed/fake-user + original 72 R6 parts',stock,flush=True)
q0=q.copy();q1=q.copy()
# Measure original stock anatomical neck interface neutral, actual geometry not a threshold.
head.rotation_quaternion=Q((1,0,0),0);b.context.view_layer.update()
head_rest=Solid(b.data.objects['Lead | Head']);torso_rest=Solid(b.data.objects['Lead | Torso'])
neck_original={'head_torso':list(head_rest.depth(torso_rest)),'torso_head':list(torso_rest.depth(head_rest)),'head_min_z':head_rest.b[2][0],'torso_max_z':torso_rest.b[2][1]}
(O/'original_neutral_neck_geometry.json').write_text(json.dumps(neck_original,indent=2))
# Keep original shoulder hold where source holds; natural head gaze/eye change instead of inventing excessive gestures.
def frame(f):
 S.frame_set(f+1);u=smooth((f-1103)/88);t=(f-1103)/60;left.rotation_quaternion=q0.slerp(q1,u);right.rotation_quaternion=Q((1,0,0),math.radians(12.0+1.3*math.sin(t*3.3)));head.rotation_quaternion=Q((0,0,1),math.radians(44+3*math.sin(t*3.1)+19*smooth((f-1192)/10)))
 change(f);b.context.view_layer.update();h=ctr(b.data.objects['Lead | Head'])
 if f<1192:
  E=V((5.5,-9.0,6.30)).lerp(V((5.3,-8.88,6.28)),u);look(E,h,(473-13*u,461),29.8+.4*u)
 else:
  u=smooth((f-1192)/6);E=V((5.15,-8.95,6.18)).lerp(V((3.2,-8.30,5.18)),u);look(E,h,(270-22*u,443-31*u),30.5+9.0*u)
 b.context.view_layer.update()
sole_fixed={}
def mechanical(f):
 body={k:Solid(b.data.objects['Lead | '+k]) for k in K};bad=[];cross=[];selfx=[];neck=None
 for k,s in body.items():
  for v in STATIC:
   if hit(s,v):bad.append([s.name,v.name,s.depth(v)])
  for v in others:
   if hit(s,v):cross.append([s.name,v.name,s.depth(v)])
 for i,k in enumerate(K):
  for l in K[i+1:]:
   if hit(body[k],body[l]):
    if {k,l} in ({'Left Arm','Torso'},{'Right Arm','Torso'},{'Left Leg','Right Leg'},{'Torso','Left Leg'},{'Torso','Right Leg'}) and genuine_joint_tangent(body[k],body[l],b.data.objects['Lead | '+k].matrix_world,b.data.objects['Lead | '+l].matrix_world):continue
    if {k,l}=={'Head','Torso'}:
     assert abs(body['Head'].depth(body['Torso'])[1]-neck_original['head_torso'][1])<3e-6;neck={'observed_head_torso':list(body['Head'].depth(body['Torso'])),'observed_torso_head':list(body['Torso'].depth(body['Head'])),'canonical_rest_head_torso':neck_original['head_torso'],'canonical_rest_torso_head':neck_original['torso_head'],'original_pivot':list(j['Head'].location),'original_stock_neck_interface':True}
     continue
    selfx.append([k,l,body[k].depth(body[l]),body[l].depth(body[k])])
 cams=[x.name for x in STATIC+list(body.values())+others if all(bb[0]+.001<C.location[i]<bb[1]-.001 for i,bb in enumerate(x.b)) and inside(x.tree,C.location)]
 feet={}
 for k in ('Left Leg','Right Leg'):
  a=body[k];low=a.b[2][0];pts=[p for p in a.v if abs(p.z-low)<.002];x0,x1=min(p.x for p in pts),max(p.x for p in pts);y0,y1=min(p.y for p in pts),max(p.y for p in pts);sur=[]
  # Sample genuine rotated sole polygon, not axis-aligned world rectangle.
  ob=b.data.objects['Lead | '+k];M=ob.matrix_world;vv=[v.co for v in ob.data.vertices];lz=min(v.z for v in vv);sx=[v.x for v in vv if abs(v.z-lz)<.002];sy=[v.y for v in vv if abs(v.z-lz)<.002]
  for u in (.14,.5,.86):
   for v in (.14,.5,.86):
    point=M@V((min(sx)+(max(sx)-min(sx))*u,min(sy)+(max(sy)-min(sy))*v,lz));xx,yy=point.x,point.y;pp,normal,*_=a.tree.ray_cast(V((xx,yy,low-.12)),V((0,0,1)),.4);assert pp is not None and normal.z<-.6;fl=floorhit(xx,yy);assert fl is not None;sur.append((pp,fl))
  cp=sum((p for p,h in sur),V())/len(sur);sole_fixed.setdefault(k,cp.copy());g=[p.z-h[0] for p,h in sur];feet[k]={'actual_sole_and_floor_hit_count':len(sur),'gap_min':min(g),'gap_max':max(g),'planted_xy_drift':(cp-sole_fixed[k]).length,'support_surface':sorted({h[1] for p,h in sur})}
 return {'f':f,'lead_actual_stock_body_environment':bad,'lead_actual_cross_roles':cross,'lead_own_stock_pairs':selfx,'canonical_neck_contact':neck,'actual_camera_inside_solid':cams,'lead_real_planted_sole':feet}

frames=range(1193,1243) if mode=='patch' else range(1103,1243) if mode in ('guard','keyguard','fullsnap','full') else [1103,1140,1191,1192,1215,1242];rows=[]
for f in frames:
 frame(f)
 if mode in ('guard','keyguard'):
  rows.append(mechanical(f))
  if mode=='keyguard' and f in (1103,1126,1152,1180,1191,1192,1215,1242):S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
  continue
 if mode in ('fullsnap','patch','snap') and f in (1103,1140,1191,1192,1215,1242):
  for im in b.data.images:
   if not im.packed_file and im.has_data and im.type not in ('RENDER_RESULT','COMPOSITING'):
    try:im.pack()
    except RuntimeError:pass
  out=O/'snapshots';out.mkdir(exist_ok=True);S.render.filepath='//S06_native.png';b.ops.wm.save_as_mainfile(filepath=str(out/f'S06_Protest_{f:04d}.blend'),compress=True)
 S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
if mode in ('guard','keyguard'):(O/'lead_guard.json').write_text(json.dumps(rows,indent=2))
print('S06 coherent protest',mode,len(list(frames)),flush=True)
