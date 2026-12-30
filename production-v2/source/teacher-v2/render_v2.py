"""Teacher V2: true native camera/graphics/staging rerender, isolated from V1."""
from pathlib import Path
import json,sys,os,math,time,hashlib,re,struct
import bpy as b
from mathutils import Vector as V,Quaternion as Q
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from v2_timeline import JOBS,EXTRA,MAP
from v2_motion_guard import solve,ground_shift
A=sys.argv[sys.argv.index('--')+1:]; job=JOBS[int(A[0])]; mode=A[1];n=int(A[0])
W,H=(1080,1920) if mode=='full' else (432,768)
test={int(x) for x in A[2:]} if len(A)>2 else set()
source=D/'replay/teacher'; p=source/job['script']; stage='v2_work'
assert hashlib.sha256(p.read_bytes()).hexdigest()==json.loads((D/'public_source_hashes.json').read_text())[job['script']]
out=D/('frames' if mode=='full' else 'previews');out.mkdir(exist_ok=True)
receipts=D/'receipts';receipts.mkdir(exist_ok=True)
rec=receipts/f'{n:02d}_{mode}.jsonl'
# Horizontal dolly/tilt/lens, keyed independently by staging. Tight inserts get a deliberately smaller orbit for legibility.
profiles=[(-.76,-.23,1.07),(.63,-.36,1.04),(-.72,.35,1.03),(.73,-.21,1.02),(-.63,.10,1.06),(.53,.16,1.03),(1.25,.85,.99),(-.51,-.20,1.02),(-.68,.22,.99),(.57,-.12,1.05),(-.64,.18,1.04),(.70,-.22,1.04),(-.62,-.20,1.06),(-.71,.10,1.07),(.61,.20,1.08),(1.15,.70,1.02),(.62,-.22,1.04),(-.50,-.22,1.01),(.65,.21,1.06),(-.66,-.15,1.03),(-.60,-.31,1.03),(.31,.10,1.02)]
role_by_job={0:('Lead','Davis'),2:('Davis',),3:('Davis',),4:('Lead','Redhead','Orange'),5:('Davis',),7:('Lead',),9:('Lead','Redhead'),10:('Davis',),11:('Principal',),12:('Davis',),13:('Lead','Redhead'),14:('Davis',),16:('Lead','Redhead'),18:('Lead','Redhead'),19:('Principal',),20:('Davis',)}
# Key landing/LED/hand contacts deliberately stay with V1-verified physics.
protected=((327,354),(598,635),(976,1028),(1442,1480),(1558,1610),(2310,2343))
def protected_f(f):return any(a<=f<=z for a,z in protected)
def state_sha(s,cam):
 heads={}
 for o in s.objects:
  if o.name.endswith(' | Head') and not o.hide_render and o.active_material:
   m=o.active_material; node=m.node_tree.nodes.active if m.use_nodes and m.node_tree else None
   if node and node.type=='TEX_IMAGE' and node.image:heads[o.name]=node.image.name
 data=[(o.name,tuple(round(a,5) for row in o.matrix_world for a in row)) for o in s.objects if o.get('cast_id') or o.name.endswith(' | Head')]
 return hashlib.sha256(repr((cam.matrix_world,cam.data.lens,data,heads)).encode()).hexdigest(),heads
def read_receipt():
 result={}
 if rec.exists():
  for l in rec.read_text().splitlines():
   try:z=json.loads(l);result[z['file']]=z
   except (ValueError,KeyError):pass
 return result
previous=read_receipt()
def sha(x):return hashlib.sha256(x.read_bytes()).hexdigest()
def project(s,c,t):
 q=world_to_camera_view(s,c,t);return V((q.x,q.y,q.z))
def stage_camera(s,c,fp,k,extra_count):
 orig=c.matrix_world.copy();lens=c.data.lens;q=orig.to_quaternion()
 forward=q@V((0,0,-1));left=q@V((1,0,0));up=q@V((0,1,0))
 # Aim back through the source's center ray, preserving meaningful original composition while changing perspective.
 loc=orig.translation;dg=b.context.evaluated_depsgraph_get()
 hit,pnt,*_=s.ray_cast(dg,loc,forward,distance=60)
 dep=max(2.0,min(38,(pnt-loc).length if hit else (19.0 if n in (1,6,15) else 7.0)))
 dx,dz,lscale=profiles[n]
 dy=.08 if n not in (6,15) else -.36
 # Explicit longer reaction beats get a short motivated push and side movement, not a frame hold.
 cue=(k/(extra_count+1)) if k else 0.
 roll=math.sin(math.pi*cue)
 # Maintain smooth excursions that return to the original V2 camera driver at next timeline point.
 dx+=(.43 if n%2 else -.38)*roll;dz+=.14*roll;dy+=.23*roll
 factor=min(1.,dep/4.0)
 if protected_f(fp):factor*=.65
 off=(dx*left+dz*up+dy*forward)*factor
 # Swept direct camera move must not cross real meshes (desk, wall, stairs or actors).
 if n==3 and fp>=462:
  # Tight stall: preserve the already-approved reduced dolly for this entire continuous second angle.
  off*=.15
 elif off.length>.0001:
  obs,_,_,_,obb,_=s.ray_cast(dg,loc,off.normalized(),distance=off.length+.045)
  if obs:off*=.15
 aim=loc+forward*dep
 pos=loc+off
 look=(aim-pos).normalized().to_track_quat('-Z','Y')
 # Preserve the intended roll of whip pans; blend true orientation change rather than forcing a new roll.
 minimal=forward.rotation_difference((aim-pos).normalized())
 q2=minimal@q
 c.matrix_world=q2.to_matrix().to_4x4();c.location=pos
 c.data.lens=lens*lscale*(1+roll*.032)
 # New cut after the micro-transmitter insert: one real portrait composition frames both
 # the dark console's ON AIR wall panel and the still-lit wearable, on an off-axis dolly.
 if n==2 and fp==398 and k>=11:
  e=V((-3.50-.45*cue,-8.15+.35*cue,8.10+.13*cue));target=V((-.20,0,4.89))
  c.matrix_world=(target-e).to_track_quat('-Z','Y').to_matrix().to_4x4();c.location=e;c.data.lens=31.0+1.2*cue
  off=e-loc
 # Fresh character-driven camera coverage for additional reactions.
 if k>0 and n in (4,11,20):
  if n==4 and k>=16:
   h=b.data.objects['Lead | Head'].matrix_world.translation; c2=b.data.objects['Redhead | Head'].matrix_world.translation
   P=h.lerp(c2,.30); E=loc+V((-.95,-.36,-.56))+V((.35,.12,.10))*roll
   L=lens*.88
  elif n==11 and k>=14:
   h=b.data.objects['Principal | Head'].matrix_world.translation
   P=h+V((0,0,-.51)); E=loc+V((.70,-.22,-.28))+V((.16,.16,.16))*roll; L=lens*.91
  elif n==20 and k>=13:
   h=b.data.objects['Davis | Head'].matrix_world.translation
   p0=b.data.objects['PROP-TCH-PHONE-01 original black phone'].matrix_world.translation
   P=p0.lerp(h,.31+min(1,k/36)*.35);E=V((-2.1,-7.95,3.38))+V((.18,.34,.18))*roll;L=25.7
  else:P=None
  if P is not None:
   c.matrix_world=(P-E).to_track_quat('-Z','Y').to_matrix().to_4x4();c.location=E;c.data.lens=L;off=E-loc
 b.context.view_layer.update()
 return orig,lens,tuple(off),dep
def acting(fp,k,extra_count):
 saved=[]
 if protected_f(fp):return saved
 u=k/(extra_count+1) if k else 0.
 for i,role in enumerate(role_by_job.get(n,())):
  o=b.data.objects.get(role+' Head');mesh=b.data.objects.get(role+' | Head')
  if not o or not mesh or mesh.hide_render:continue
  old=o.matrix_basis.copy();q=old.to_quaternion()
  # Whole canonical head pivots only. No eye mesh/material edits, legs/root movement, or retargeting of held objects.
  if k:
   env=math.sin(math.pi*u)**1.25;phase=math.sin(u*math.tau*.70+i*.75)
   yaw=math.radians((7+2*i)*env*(.35+.65*phase));nod=math.radians((4.5+1.0*i)*env)
  else:
   d=fp-job['first'];env=math.sin(math.pi*max(0,min(1,d/max(1,job['last']-job['first']))))**1.5
   yaw=math.radians((3.6+1.1*i)*env*math.sin(d*.052+i*.82));nod=math.radians(2.0*env*math.sin(d*.037+.7+i*.4))
  if abs(yaw)+abs(nod)<1e-5:continue
  loc,_,scl=old.decompose();o.matrix_basis=(Q((0,0,1),yaw)@q@Q((1,0,0),nod)).to_matrix().to_4x4()
  o.scale=scl;o.location=loc;saved.append((o,old))
 return saved
def extension(s,k,ex):
 if not k or n not in (4,11,12,20):return []
 u=k/(ex+1);env=math.sin(math.pi*u)**1.2
 if n==4:
  requests=[('Lead','Head',-6*env,29*env),('Redhead','Head',-3*env,-15*env),('Lead','Right Arm',-32*env,4*env)]
 elif n==11:
  requests=[('Principal','Left Arm',12*env,3*env),('Principal','Head',8*env,-15*env)]
 elif n==12:
  requests=[('Davis','Head',15*env,-12*env),('Davis','Left Arm',-14*env,1*env)]
 else:
  requests=[('Davis','Head',24*env,-14*env),('Davis','Right Arm',-26*env,4*env)]
 return [a for r,p,d,z in requests if (a:=solve(s,r,p,d,z)) is not None]
def _render(bb,**kw):
 s=b.context.scene;f=s.frame_current-1
 if f not in allowed or (test and f not in test):return {'FINISHED'}
 origpath=Path(s.render.filepath)
 if '/guides/' in origpath.as_posix():return {'FINISHED'}
 camera=s.camera;render=s.render;wh=(render.resolution_x,render.resolution_y,render.resolution_percentage)
 render.resolution_x=W;render.resolution_y=H;render.resolution_percentage=100
 render.threads_mode='FIXED';render.threads=2;render.image_settings.file_format='PNG';render.image_settings.color_mode='RGB';render.image_settings.compression=30
 eng=render.engine; expo=s.view_settings.exposure;nodes=s.use_nodes
 sh=s.display.shading
 old_sh=(sh.show_shadows,sh.shadow_intensity,sh.show_cavity,sh.cavity_type,sh.cavity_ridge_factor,sh.cavity_valley_factor,sh.curvature_ridge_factor,sh.curvature_valley_factor,sh.show_specular_highlight)
 samples=s.cycles.samples
 if eng=='CYCLES':
  # Keep actual light/emitters and native geometry. Restrict denoised CPU samples, never replace fire with flat footage.
  s.cycles.samples=8 if mode=='full' else 4;s.cycles.use_denoising=False
  if n in (1,6,15):s.view_settings.exposure=expo-.05
 else:
  sh.show_shadows=True;sh.shadow_intensity=max(.17,sh.shadow_intensity);sh.show_cavity=True;sh.cavity_type='BOTH'
  sh.cavity_ridge_factor=.32;sh.cavity_valley_factor=.56;sh.curvature_ridge_factor=.18;sh.curvature_valley_factor=.43
  sh.show_specular_highlight=True;s.view_settings.exposure=expo-.035
 ex=EXTRA.get(f,(0,''))[0]
 if mode=='preview': frames=[0,ex//2] if ex else [0]
 else:frames=range(ex+1)
 for k in frames:
  idx=MAP[f]+k;dest=out/f'v2_{idx:04d}.png'
  if dest.name in previous and dest.exists() and previous[dest.name]['sha256']==sha(dest):continue
  poses=acting(f,k,ex);b.context.view_layer.update()
  expressive=extension(s,k,ex)
  if n==11 and 1355<=f<1442:
   x=ground_shift(s,'Davis',(-.62,.15,0))
   if x:expressive.append(x)
  ca0,ln0,delta,dep=stage_camera(s,camera,f,k,ex)
  sign=[];v2_materials=[]
  if n==2 and f>=343:
   # The switched-OFF wall lens must read as charcoal rather than a second live red lamp.
   for name,color in [('ON AIR red lens',(.018,.022,.028,1)),('ON AIR lettering',(.34,.36,.39,1))]:
    o=b.data.objects.get(name)
    if o and o.active_material:
     m=o.active_material;v2_materials.append((m,m.diffuse_color[:]))
     m.diffuse_color=color
  if n==2:
   for name in ('ON AIR red lens','Personal mic LED stays ON'):
    o=b.data.objects.get(name)
    if o:sign.append([name,list(project(s,camera,o.matrix_world.translation))])
  hs,heads=state_sha(s,camera)
  s.render.filepath=str(dest);t=time.monotonic()
  res=b.ops.render.render(**kw)
  assert dest.exists() and dest.stat().st_size>1000,(f,idx)
  with dest.open('rb') as fd:header=fd.read(24)
  assert struct.unpack('>II',header[16:24])==(W,H)
  row={'output':idx,'pts':idx/30,'source_f':f,'new_beated_frame':k,'job':job['id'],'file':dest.name,'engine':eng,'wh':[W,H],'sha256':sha(dest),'state':hs,'camera_delta':delta,'focus_depth':dep,'camera':list(camera.location),'lens':camera.data.lens,'misc_images':heads,'altered_original_head_pivots':[x.name for x,m in poses],'elapsed':round(time.monotonic()-t,3),'paired_indicator_projection':sign,'expanded_acting_physical_clearance':[v for _,_,v in expressive]}
  with rec.open('a') as file:file.write(json.dumps(row,separators=(',',':'))+'\n')
  print('TEACHER V2 ACTUAL',idx,f,k,row['elapsed'],file=sys.stdout,flush=True)
  camera.matrix_world=ca0;camera.data.lens=ln0
  for o,mat,_ in reversed(expressive):o.matrix_basis=mat
  for o,mat in poses:o.matrix_basis=mat
  for m,col in v2_materials:m.diffuse_color=col
  b.context.view_layer.update()
 (sh.show_shadows,sh.shadow_intensity,sh.show_cavity,sh.cavity_type,sh.cavity_ridge_factor,sh.cavity_valley_factor,sh.curvature_ridge_factor,sh.curvature_valley_factor,sh.show_specular_highlight)=old_sh
 s.view_settings.exposure=expo;s.use_nodes=nodes;s.cycles.samples=samples
 render.resolution_x,render.resolution_y,render.resolution_percentage=wh;s.render.filepath=str(origpath)
 return {'FINISHED'}
def _no_save(**kw):return {'FINISHED'}
allowed=set(job['even_source_ordinal_frames'])
# Mode was checked against the immutable structural baseline; no copied V1 raster is read.
src=p.read_text().replace('b.ops.render.render(','_render(b,').replace('b.ops.wm.save_as_mainfile(','_no_save(')
sys.argv=sys.argv[:sys.argv.index('--')+1]+['full',stage]
exec(compile(src,str(p),'exec'),{'__name__':'__main__','__file__':str(p),'_render':_render,'_no_save':_no_save})
