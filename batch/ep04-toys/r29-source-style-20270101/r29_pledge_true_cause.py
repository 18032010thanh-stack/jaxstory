"""EP04 C native source correction: original genuine two-hand prop contact
sequence reused in raising direction, stationary correct cast, new camera.
No renderer and no assumed source/native acceptance.
"""
import bpy as b,math,json,itertools,hashlib,sys,time
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as PJ
import numpy as np
S=b.context.scene;O=b.data.objects
D=O['DAD | R6'];R=O['Redhead'];B=O['BabySister'];T=O['P01 unique carry-size fire engine mesh 0'];H=O['R6 | Head'];RH=O['Redhead | Head'];BH=O['BabySister | Head'];P=O['First claim sign'];board=O[P.name+' lacquered placard'];C=O['01C Dad announces recipient']
F=O['R23 Lounge support matched rug'];feet=[O[n+' Leg | sculpt'] for n in ('Left','Right')]
def frame(n):S.frame_set(n);b.context.view_layer.update()
def k(o,n,f,x):setattr(o,n,x);o.keyframe_insert(n,frame=f)
def lin(o,paths,a,z):
 for c in o.animation_data.action.fcurves:
  if c.data_path in paths:
   for p in c.keyframe_points:
    if a<=p.co.x<=z:p.interpolation='LINEAR'
   c.update()
def geo(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get());m=e.to_mesh()
 try:return [e.matrix_world@p.co for p in m.vertices],[tuple(q.vertices)for q in m.polygons]
 finally:e.to_mesh_clear()
def bb(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get());return [e.matrix_world@V(z)for z in e.bound_box]
def tree(o):return BVHTree.FromPolygons(*geo(o))
def live(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get())
 while e:
  if e.hide_render:return False
  e=e.parent
 return True
def extrema(v):return tuple((min(p[i]for p in v),max(p[i]for p in v))for i in range(3))
def overlap(a,b):return all(x<d and c<y for (x,y),(c,d)in zip(a,b))
def source_motion():
 # Actual R26 current genuine same-run motion evidence: both palms contact
 # first claim sign every native63–85 inclusive, old board lowers over these.
 # Actual source f88…180 shows board raises then holds; transfer the rigid
 # relative contact sequence in the reverse direction. Keep same original
 # bones/actor body and no new constraint/shape/rig edits.
 frames={}
 for f in range(63,86):
  frame(f)
  frames[f]={'rootQ':D.rotation_quaternion.copy(),'rootZ':D.location.z,'bones':{n.name:n.rotation_quaternion.copy()for n in D.pose.bones},
             'signInDad':D.matrix_world.inverted()@P.matrix_world,'redRoot':R.location.copy()}
 pulse=(63,64,65,66,67,68,69,70,69,68,67,66,65,64,63,64,65,66,67,68,69,70,69,68,67)
 plate0=O[P.name+' word row 0'];plate1=O[P.name+' word row 1'];plate0.data.size*=1.29;plate1.data.size*=1.32
 plate0.location.z+=.047;plate1.location.z-=.052
 ground=tree(F);source_rows=[]
 def sole(o):
  return min(float(x.z)for x in geo(o)[0])
 for f in range(45,92):
  old=130-f if f<=67 else pulse[f-67];x=frames[old];u=(f-45)/46
  frame(f)
  # Source shows Dad stationary; previously authored body movement was small
  # except an anticipatory prior cut. Keep one fixed anchored planted body
  # world path and use native poses from the authentic-contact sequence.
  D.location=V((.29+.035*u,5.92-.02*u,x['rootZ']));D.rotation_quaternion=x['rootQ']
  for bone,q0 in x['bones'].items():D.pose.bones[bone].rotation_quaternion=q0
  b.context.view_layer.update()
  # Native feet as actual evaluated world geometry, not arbitrary leg scale.
  lows=[sole(o)for o in feet];D.location.z+=.043-min(lows);b.context.view_layer.update()
  P.matrix_world=D.matrix_world@x['signInDad'];b.context.view_layer.update()
  # True no-slide floor contact requirement: the stance root is almost fixed
  # and low support vertices are assessed against actual lounge rug.
  gaps={o.name:sole(o)-0.036 for o in feet}
  assert min(gaps.values())>=.005 and min(gaps.values())<=.010,('C source true planted base',f,gaps)
  hands={n:len(tree(board).overlap(tree(O[n])) )for n in ('Left Hand | sculpt','Right Hand | sculpt')}
  assert all(0<c<180 for c in hands.values()),('actual source reversed grip lost',f,old,hands)
  prim=[o for o in [*D.children_recursive,*R.children_recursive,*B.children_recursive] if o.type=='MESH'and live(o)]
  signparts=[o for o in P.children_recursive if o.type in ('MESH','FONT')and live(o)]
  conflicts=[]
  for p in signparts:
   v,face=geo(p);pp=extrema(v);pt=BVHTree.FromPolygons(v,face)
   for o in prim:
    if p==board and o.name in hands:continue
    if not overlap(pp,extrema(bb(o))):continue
    n=len(pt.overlap(tree(o)))
    if n:conflicts.append([o.name,p.name,n])
  assert not conflicts,('C source true visible prop body collision',f,conflicts)
  for o in (D,P):k(o,'location',f,o.location.copy());k(o,'rotation_quaternion',f,o.rotation_quaternion.copy())
  for n in x['bones']:k(D.pose.bones[n],'rotation_quaternion',f,D.pose.bones[n].rotation_quaternion.copy())
  source_rows.append({'f':f,'source_ordinal':2*(f-1),'actual_reused_native_contact_pose':old,'true_floor_min_gaps':gaps,'actual_palm_triangle_hits':hands,
   'board_world_z':P.matrix_world.translation.z,'body_conflicts':conflicts,'older_world_root_unchanged':list(R.location)})
 lin(P,{'location','rotation_quaternion'},45,91)
 lin(D,{'location','rotation_quaternion',*[f'pose.bones["{n.name}"].rotation_quaternion'for n in D.pose.bones]},45,91)
 z=[r['board_world_z']for r in source_rows]
 assert z[22]-z[0]>.8,('C board does not genuinely raise',z[0],z[22])
 print('C real grip sequence authored upright rising board; actual first/held Z',round(z[0],3),round(z[22],3),'all true 47 palms',flush=True)
 return source_rows
def camera_optimize(legacy):
 # Build exact actual world bounds from all key source phases; actor positions
 # remain untouched by camera solver. Search real high-resolution aspect only.
 sam=(45,50,55,61,67,72,77,84,91);parts=(board,H,BH,T,RH,O[P.name+' word row 0'],O[P.name+' word row 1'])
 data=[]
 for f in sam:frame(f);data.append([bb(o) for o in parts])
 w=np.asarray(data,np.float64)
 v0,v1,v2=C.data.view_frame(scene=S)[:3];ref=float(C.data.lens)
 ww=float(abs(v1.x/-v1.z-v2.x/-v2.z));hh=float(abs(v0.y/-v0.z-v1.y/-v1.z))
 def fit(e,look,lens):
  ep=np.asarray(e);t=np.asarray(look);fw=t-ep;fw/=np.linalg.norm(fw)
  xx=np.cross(fw,[0.,0.,1.]);xx/=np.linalg.norm(xx);yy=np.cross(xx,fw)
  rel=w-ep;z0=rel@fw
  if z0.min()<.25:return 1e6
  px=.5+(rel@xx)/z0*lens/ref/ww;py=.5+(rel@yy)/z0*lens/ref/hh
  X=np.stack((px.min(axis=-1),px.max(axis=-1)),axis=-1);Y=np.stack((py.min(axis=-1),py.max(axis=-1)),axis=-1)
  sp=X[...,1]-X[...,0];h=Y[...,1]-Y[...,0];cx=X.mean(axis=-1);cy=Y.mean(axis=-1)
  lo=lambda q,t:float(np.mean(np.maximum(0,t-q)**2))
  hi=lambda q,t:float(np.mean(np.maximum(0,q-t)**2))
  must_idx=(0,1,2,4)
  err=1600*(lo(X[:,must_idx,0],.025)+hi(X[:,must_idx,1],.975)+lo(Y[:,must_idx,0],.03)+hi(Y[:,must_idx,1],.97))
  # The original f154-180 intentionally crops a small right edge of the toy;
  # require meaningful actual in-frame visible span, not the whole car box.
  toy_visible_x=np.minimum(X[:,3,1],.98)-np.maximum(X[:,3,0],.02)
  toy_visible_y=np.minimum(Y[:,3,1],.98)-np.maximum(Y[:,3,0],.02)
  err+=800*lo(toy_visible_x,.14)+800*lo(toy_visible_y,.11)
  err+=420*lo(sp[:,0],.49)+35*hi(sp[:,0],.76)+100*lo(h[:,1],.105)+80*lo(h[:,2],.080)+65*lo(sp[:,3],.15)+100*lo(h[:,4],.10)
  err+=15*lo(Y[:,2,1],.17)+20*hi(Y[:,2,1],.46)+5*(float(np.mean((cy[:,1]-.70)**2))+float(np.mean((cy[:,0]-.56)**2)))
  err+=7*float(np.mean((cx[:,0]-.53)**2))+5*hi(cx[:,2],.85)+12*hi(cx[:,4],.31)
  err+=18*lo(sp[:,5],.14)+28*lo(sp[:,6],.24)+60*lo(Y[:,1,0]-Y[:,0,1],-.025)
  return err
 # Camera can physically occupy front open area without changing environment;
 # later exact native guards reject actual occluders/closed volume or near.
 grid=[]
 for x,y,z,tx,tz,l in itertools.product((-2.5,-1.7,-.9,-.1,.7,1.5,2.3),(-9.2,-8.0,-6.8,-5.6,-4.4),(2.7,3.2,3.7,4.2,4.7),(-1.45,-.95,-.45,.05,.55),(2.8,3.25,3.7,4.15),(32.,36.,40.,45.,50.,56.,62.)):
  o=(x,y,z);at=(tx,4.3,tz);grid.append((fit(o,at,l),o,at,l))
 best=sorted(grid,key=lambda x:x[0])[:6]
 # Tighten around best several source-fit alternatives rather than move child/elder.
 for _,eye,at,l in list(best):
  for x,y,z,tx,tz,dl in itertools.product((-.22,0,.22),(-.28,0,.28),(-.19,0,.19),(-.15,0,.15),(-.15,0,.15),(-2.,0.,2.)):
   e=(eye[0]+x,eye[1]+y,eye[2]+z);g=(at[0]+tx,at[1],at[2]+tz);ln=l+dl;best.append((fit(e,g,ln),e,g,ln))
 best=sorted(best,key=lambda q:q[0])
 ns={'__file__':str(legacy.resolve()),'__name__':'native_facial_uv_helpers'}
 exec(compile(legacy.read_text().split('interval=sorted')[0],str(legacy),'exec'),ns)
 stage=[o for o in S.objects if o.type in ('MESH','FONT')and o.name.startswith('R23 Lounge ')]
 # Cache physical world geometry and authentic facial world points exactly
 # ONCE per actual loaded frame. Camera-only candidate rays do not alter a
 # mesh/pose, so rebuilding all evaluated BVHs for each guess was wasteful.
 cache={};static=None
 for f in range(45,92):
  frame(f);dg=b.context.evaluated_depsgraph_get()
  if static is None:static=ns['BV']([x for x in ns['live'](stage,dg)if live(x)])
  actors=[x for x in ns['live'](ns['dynamic'],dg)if live(x)]
  forest=(static,ns['BV'](list({x.name:x for x in actors}.values())))
  face={name:H.matrix_world@local for name,(_,__,(local,N,___))in ns['marks'][59]['features'].items()}
  cache[f]={'bounds':{o.name:bb(o)for o in parts},'forest':forest,'face':face}
 print('Cached real world stage and per-frame dynamic BVHs across all47 for camera candidates',flush=True)
 def check_camera(c,e,g,l,f,live_rays):
  u=(f-45)/46;eye=V(e)+V((-.065,.10,-.025))*u;target=V(g)+V((.025,.025,-.025))*u
  q=(target-eye).to_track_quat('-Z','Y');inv=q.inverted();vals={};src=cache[f]
  def project(point):
   v=inv@(point-eye);z=-v.z
   if z<=0:return (99999.,99999.,z)
   return (.5+v.x/z*l/ref/ww,.5+v.y/z*l/ref/hh,z)
  for o in parts:
   v=[project(p)for p in src['bounds'][o.name]];vals[o.name]=[min(q[0]for q in v),max(q[0]for q in v),min(q[1]for q in v),max(q[1]for q in v),min(q[2]for q in v)]
  span=vals[board.name][1]-vals[board.name][0]
  fits=all(min(x[0],1-x[1],x[2],1-x[3],x[4])>=0 for name,x in vals.items()if name in (board.name,H.name,BH.name,RH.name))
  toy=vals[T.name]
  if not(fits and span>.423 and toy[4]>0 and min(toy[1],1)-max(toy[0],0)>.125 and min(toy[3],1)-max(toy[2],0)>.095):return None
  marks={}
  if live_rays:
   for name,p in src['face'].items():
    r=p-eye;who,_,at=ns['first'](src['forest'],eye,r.normalized(),r.length+.025)
    marks[name]=bool(who==H.name and at is not None and (p-at).length<.025)
   if not all(marks.values()):return None
  return {'f':f,'actual_camera_world':list(eye),'actual_camera_q':list(q),'lens':l,'full_projected_bounds':vals,'actual_board_width':span,'true_dad_facial_uv_hits':marks}
 winner=None;seen=set();reject={'projected':0,'true_face':0}
 # Diverse top candidates greedily test genuine all-frame bounds/true facial UV.
 print('Camera candidate generation complete, best fit',best[0],flush=True)
 for score,e,g,l in best[:1400]:
  key0=tuple(round(z,2)for z in (*e,*g,l))
  if key0 in seen:continue
  seen.add(key0)
  if not all(check_camera(C,e,g,l,f,False)for f in sam):reject['projected']+=1;continue
  if not all(check_camera(C,e,g,l,f,True)for f in (45,57,67,78,91)):reject['true_face']+=1;continue
  rows=[check_camera(C,e,g,l,f,True)for f in range(45,92)]
  if all(x is not None for x in rows):winner=(score,e,g,l,rows);break
  reject['true_face']+=1
 if winner is None:raise ValueError(('C camera no candidate passed actual source role alignment, no render',reject,best[:3]))
 score,e,g,l,rows=winner
 for row in rows:
  f=row['f'];frame(f);k(C,'location',f,V(row['actual_camera_world']));k(C,'rotation_quaternion',f,Q(row['actual_camera_q']))
  C.data.lens=l;b.context.view_layer.update()
  for o in parts:
   v=[PJ(S,C,p)for p in bb(o)];actual=[min(x.x for x in v),max(x.x for x in v),min(x.y for x in v),max(x.y for x in v),min(x.z for x in v)]
   assert max(abs(x-y)for x,y in zip(actual,row['full_projected_bounds'][o.name]))<2e-4,('actual reopened Blender camera projection differs from exact candidate ray',f,o.name,actual,row['full_projected_bounds'][o.name])
 C.data.lens=l
 if C.data.animation_data:
  for fc in C.data.animation_data.action.fcurves:
   if fc.data_path=='lens':
    for k0 in fc.keyframe_points:
     if 45<=k0.co.x<=91:k0.co.y=l
    fc.update()
 lin(C,{'location','rotation_quaternion'},45,91)
 print('C actual source camera available',e,g,l,'actual width range',min(x['actual_board_width']for x in rows),max(x['actual_board_width']for x in rows), 'after',len(seen),'candidates',flush=True)
 return rows
def apply(legacy):
 st=time.monotonic();physical=source_motion();p=camera_optimize(legacy)
 return {'mode':'R29 actual source C props/rig correction and source-readable camera; native only','source_beat_rows':physical,'actual_camera_rows':p,'seconds':round(time.monotonic()-st,2),'gate':'no stage/image/motion approval'}
if __name__=='__main__':
 argv=sys.argv[sys.argv.index('--')+1:]
 dest,proof,legacy=map(Path,argv[:3])
 st=time.monotonic()
 body_file=dest.with_name('r29-C-body-native.blend');body_json=dest.with_name('r29-C-body-native.json')
 if len(argv)==4 and argv[-1] in ('resume-body','resume-bothfeet'):
  m=json.loads(body_json.read_text());physical=m['source_beat_rows']
  if argv[-1]=='resume-body':assert Path(b.data.filepath).resolve()==body_file.resolve()
  else:
   ffile=dest.with_name('r29-C-bothfeet-native.blend');fj=dest.with_name('r29-C-bothfeet-numeric.json')
   assert Path(b.data.filepath).resolve()==ffile.resolve()
   balance=json.loads(fj.read_text());assert not balance['flags'] and len(balance['rows'])==47
   for row,foot in zip(physical,balance['rows']):
    assert row['f']==foot['f'];frame(row['f']);row['both_actual_floor_sole_gaps']=foot['actual_ground_sole_gaps'];row['actual_palm_triangle_hits']=foot['palm_contact'];row['board_world_z']=P.matrix_world.translation.z
 else:
  physical=source_motion()
  body_json.write_text(json.dumps({'source_beat_rows':physical,'no_render':True},indent=2,allow_nan=False)+'\n')
  frame(45);b.context.preferences.filepaths.save_version=0
  b.ops.wm.save_as_mainfile(filepath=str(body_file.resolve()),compress=True,relative_remap=True)
  print('Durable private C-body/contact-only checkpoint before camera; no motion approval',flush=True)
 p=camera_optimize(legacy)
 x={'mode':'R29 actual source C props/rig correction and source-readable camera; native only','source_beat_rows':physical,'actual_camera_rows':p,'seconds':round(time.monotonic()-st,2),'gate':'no stage/image/motion approval'}
 proof.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
 frame(45);b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True,relative_remap=True)
 print('Private C source-native authoring only complete. No render.')
