"""Apply actual new blocking, physical-prop camera language and Workbench look.
Retain stock joints/mesh/MISC. Never pack original facial data into handoff.
"""
import bpy as b,sys,json,hashlib,math,os,runpy,time
from pathlib import Path
from mathutils import Vector,Quaternion, Euler
S=b.context.scene
args=sys.argv[sys.argv.index('--')+1:]
D=Path(args[0]); d=json.loads((D/'edit_plan.json').read_text()); job=next(j for j in d['jobs'] if j['name']==args[1]); misc=Path(args[2]); out=Path(args[3]); out.mkdir(parents=True,exist_ok=True)
pre=args[4] if len(args)>4 else ''
rows=[r for r in d['frames'] if r['name']==job['name']]; sect=job['name']
native_test=pre.startswith('native:')
if native_test:pre=pre.removeprefix('native:')
if pre and pre!='probe':
 wants=[round(float(x),3) for x in pre.split(',')]
 rows=list({r['out']:r for r in (min(rows,key=lambda r:abs(r['src']-w)) for w in wants)}.values())
assert hashlib.file_digest(open(b.data.filepath,'rb'),'sha256').hexdigest()==job['sha256']
relink=Path(b.data.filepath).parent.parent/'scripts'/'relink_project_misc.py'
if not sect.startswith('S07_FLASH'):
 runpy.run_path(str(relink))['restore'](misc)
assert not [x.name for x in b.data.objects if x.library]
assert not [im.name for im in b.data.images if im.users and im.source=='FILE' and not im.packed_file]
assert S.render.fps==60
S.render.threads_mode='FIXED'; S.render.threads=int(os.environ.get('PICK_DAD_BLENDER_THREADS','1'))
S.render.resolution_x=1000 if job['photo'] else 1080
S.render.resolution_y=1460 if job['photo'] else 1920
S.render.resolution_percentage=50 if pre and not native_test else 100
S.render.image_settings.file_format='PNG'
S.render.image_settings.color_mode='RGB'
S.render.image_settings.compression=14
sh=S.display.shading
if not sect.startswith('S07_FLASH'):
 sh.light='STUDIO'
 sh.studio_light='paint.sl' if sect in ('S04_FOREST','S06_FIELD_G') else 'studio.sl'
 sh.use_studiolight_view_rotation=True
 sh.studiolight_rotate_z=math.radians(-25 if sect in ('S04_FOREST','S06_FIELD_G') else 28)
 sh.show_shadows=True
 sh.shadow_intensity=.28 if sect in ('S04_FOREST','S06_FIELD_G') else .18
 sh.show_cavity=True; sh.cavity_type='BOTH'
 sh.cavity_ridge_factor=1.04; sh.cavity_valley_factor=.8; sh.curvature_ridge_factor=.73; sh.curvature_valley_factor=.72
 sh.show_specular_highlight=False
 S.view_settings.exposure=.44
 S.view_settings.gamma=1.02
S.display.render_aa='FXAA'
if sect in ('S07_COURT_F','S07_PAYOFF_D'):
 # Build actual tapered warm-metal 3D glints around the existing animation
 # pivot instead of retaining 8 fat graphic yellow spokes.
 wh=b.data.materials.new('V2 scalp glint warm ivory');wh.diffuse_color=(1.,.85,.4,1.)
 for o in list(b.data.objects):
  if o.type!='MESH' or not o.name.startswith('S07 own bright scalp shine ray '):continue
  bb=o.bound_box
  mins=[min(q[i] for q in bb) for i in range(3)]; maxs=[max(q[i] for q in bb) for i in range(3)]
  x,y,z=[(a+z)/2 for a,z in zip(mins,maxs)]
  dx=(maxs[0]-mins[0])*.4;dy=(maxs[1]-mins[1])*.48;dz=(maxs[2]-mins[2])*.42
  vn=[(x-dx,y,z),(x,y-dy,z),(x+dx,y,z),(x,y+dy,z),(x,y,z-dz),(x,y,z+dz)]
  fc=[(a,b,c) for a,b in ((0,1),(1,2),(2,3),(3,0)) for c in (4,5)]
  mesh=b.data.meshes.new('V2 tapered true glint');mesh.from_pydata(vn,[],fc);mesh.update();o.data=mesh;mesh.materials.append(wh)
 sh.show_specular_highlight=True

orig=S.camera
optics=orig.data.copy()
if not sect.startswith('S01'): optics.animation_data_clear()
C=b.data.objects.new('V2 independent camera',optics)
S.collection.objects.link(C)
def v(x):return [round(float(z),6) for z in x]
def anchor(name,offs=(0,0,0)):
 o=b.data.objects.get(name)
 return o.matrix_world.translation+Vector(offs) if o else None
def arc(u):return math.sin(math.pi*min(1,max(0,u)))**2
def pulse(f,a,z):return arc((f-a)/max(1,z-a))
# Preserve footwear, clothes, props and head attachments on original stock joints;
# expressive additions only during plausible planted/reaction beats.
changes={}
def set_prop(o,prop,val):
 k=(o.name,prop)
 if k not in changes: changes[k]=getattr(o,prop).copy()
 setattr(o,prop,val)
def restore():
 for (n,prop),val in changes.items():setattr(b.data.objects[n],prop,val)
 changes.clear()
def head(name,x,y,z,amp):
 o=b.data.objects.get(name)
 if not o or o.rotation_mode!='QUATERNION' or not amp:return
 q=o.rotation_quaternion.copy()
 set_prop(o,'rotation_quaternion',q@Euler(tuple(math.radians(amp*a) for a in (x,y,z))).to_quaternion())
def shift(name,delta):
 o=b.data.objects.get(name)
 if not o or not any(delta):return
 po=o.parent.matrix_world.to_3x3().inverted_safe() if o.parent else None
 set_prop(o,'location',o.location+(po@Vector(delta) if po else Vector(delta)))
def acting(f,p):
 if sect in ('S02_07','S03_08','S03_09','S03_10'):
  # Shared relocated acting mark across entry, boast, and exit. No pop at cut.
  shift('Applicant 2',(-.18,.12,0))
 if sect=='S01_01' and f<58:
  head('Mom Head',-5,4,7,pulse(f,14,55))
 elif sect=='S01_03':
  head('Lead Head',-5,-1,11,pulse(f,172,205))
 elif sect=='S02_04':
  head('Applicant 1 Head',-7,4,9,pulse(f,275,331))
 elif sect=='S02_05':
  head('Lead Head',-8,0,-13,pulse(f,343,381))
 elif sect=='S03_09':
  head('Applicant 2 Head',-5,-5,15,pulse(f,535,579))

 elif sect=='S03_10':
  head('Lead Head',9,3,-9,pulse(f,630,673))
 elif sect=='S04_COURT_H2':
  head('Applicant 3 Head',4,5,-16,pulse(f,873,903))
  head('Applicant 3 Left Arm',3,-5,6,pulse(f,870,904)) # same palm-bound photo
  head('Lead Head',6,0,11,pulse(f,991,1045))
 elif sect=='S05_H4b':
  head('Applicant 4 Head',3,0,-13,pulse(f,1372,1406))
  head('Applicant 4 Left Arm',-2,-4,5,pulse(f,1340,1356)) # actual rigid keypad follows native grip
 elif sect=='S06_COURT_F':
  head('Mom Head',-8,3,14,pulse(f,1745,1772))
 elif sect=='S07_COURT_F':
  head('Applicant 6 Head',-7,0,10,pulse(f,1908,1984))
  head('Lead Head',8,-1,12,pulse(f,2074,2119))
 elif sect=='S07_PAYOFF_D':
  # Parallel fixed displacement of makeup partners. Preserve planted feet,
  # lip/palm/cap contact and scalp-to-Mom geometry as one pair.
  for n in ('Applicant 6','Mom'): shift(n,(.24,.17,0))
  head('Applicant 6 Head',0,0,6,pulse(f,2238,2255))
def layout(f,u):
 # Angle, elevation, lens, nominal subject depth, edit-intent.
 # Camera preserves source direction of action unless deliberately reassigned.
 wave=math.sin((u-.2)*math.pi)*2
 q={
 'S01_01':(-16 if f<60 else 16,.27,.88 if f<60 else 1.03,4.8,'Mom angle then surprise reverse'),
 'S01_02':(21,.36,.92,7.5,'oblique queued cast parallax'),
 'S01_03':(20,-.43,.96,6.3,'table edge judge angle'),
 'S02_04':(-16,-.8,.94,5.1,'low entrant at red X'),
 'S02_05':(21,-.26,1.02,6.9,'judge on table edge'),
 'S02_06':(-18,.47,.88,4.1,'clock-and-notice oblique cutaway'),
 'S02_07':(-16,.53,.93,5.6,'trapdoor diagonal angle'),
 'S03_08':(-16,.48,.96,6.5,'hatch overhead and queue'),
 'S03_09':(24,-.36,.94,5.9,'visible AP2 looks past lens'),
 'S03_10':(-18,-.4,1.01,6.2,'deadpan and aside reverses'),
 'S04_COURT_H2':(21,-.37,.94,6.1,'three-quarter photo handoff'),
 'S04_FOREST':(-22,-.55,.94,9.1,'teddy evidence angle over opposite shoulder'),
 'S05_H4b':(-21,-.5,.91,5.7,'futurist angle and genuine keypad macro'),
 'S06_COURT_F':(-18,-.34,.95,6.2,'oblique coach remark and Mom veto'),
 'S06_FIELD_G':(20,-.67,.94,11.2,'lower field reveal and team camera rail'),
 'S07_COURT_F':(19,-.3,.96,6.5,'principal courtroom counter-angle'),
 'S07_CLASSROOM_R2':(-18,.33,.96,7.1,'over-desk grade contact'),
 'S07_PAYOFF_D':(13,.13,.79,5.3,'new earned intimate makeup two-shot'),
 'S07_FLASH_R2':(0,0,1,8.,'short neutral optical punctuation')
 }[sect]
 a,h,lens,depth,label=q
 if sect=='S03_09' and f>589: a=-14; depth=7.5
 if sect=='S04_COURT_H2' and 980<=f<=1054:a=-19;h=-.42
 if sect=='S05_H4b' and 1334<=f<1358:a=-10;h=.10;depth=3.05;lens=1.02
 if sect=='S07_COURT_F' and 1960<f<2017:a=9;h=.06;depth=4.7
 if sect=='S07_COURT_F' and 2068<=f<2130:a=-19;h=-.28
 if sect=='S07_COURT_F' and f>2138:a=11;h=.41;depth=5.7
 if sect=='S07_FLASH_R2':wave=0
 return a+wave,h,lens,depth,label
solid_prefix=('West wall','Overhead door infill','Window top infill','Window under infill','Window right infill','Warm ceiling','White door lintel','Recessed white door','Outer white door jamb','Inner white door jamb','Red stained oak','SC07 own window wall','SC07 cream side wall','SC07 far cream witness wall','SC07 witness window white','SC03 Back cream wall','SC05 built adjoining cream wall','Built solid table top','Blue cloth / hanging front','Blue cloth / left side','Blue cloth / right side','Own red padded swivel chair back','Sofa hardwood base','Sofa tall frame','SC07 bookcase upright','SC07 bookcase shelf','SC07 bookcase rear wood','SC07 black lamp base','SC07 slim black lamp pole','SC07 warm lamp shade','S03 own right window wall','S03 own white window vertical rail','S03 real white window horizontal rail','SC07 own source window exterior foliage','Picket','Fence rail','Built out-facing adjacent house wall')
static=[]
for ob in S.objects:
 if ob.type=='MESH' and ob.name.startswith(solid_prefix) and not ob.hide_render:
  bounds=[(min(vv[i] for vv in ob.bound_box),max(vv[i] for vv in ob.bound_box)) for i in range(3)]
  if all(z-a>.005 for a,z in bounds):static.append((ob,ob.matrix_world.inverted_safe(),bounds))
def hit(pt):
 for ob,inv,bounds in static:
  if ob.animation_data or (ob.parent and ob.parent.animation_data):inv=ob.matrix_world.inverted_safe()
  pl=inv@pt
  if all(a+.0015 < pl[i] < z-.0015 for i,(a,z) in enumerate(bounds)):
   return ob.name
 return None
def apply_camera(x,c):
 F=x['src'];u=x['progress']; loc=c.matrix_world.translation.copy()
 direction=c.matrix_world.to_quaternion()@Vector((0,0,-1))
 right=c.matrix_world.to_quaternion()@Vector((1,0,0))
 angle,h,mag,dep,label=layout(F,u)
 p=loc+direction*dep
 if sect=='S04_FOREST' and 939<=F<=979:
  eye=anchor('PD real stitched brown missing-eye disc')
  if eye is not None:
   e=max(0,min(1,(F-939)/19)); e=e*e*(3-2*e)
   p=p.lerp(eye,.77*e);angle=-21+(9*e)
 if sect=='S04_FOREST' and F>=1055:
  bear=anchor('PD Teddy Bear | independent true rigid prop',(0,.15,-.89))
  if bear is not None:
   p=p.lerp(bear,.74)
   angle=-14+2*u;mag=.86
 if sect=='S05_H4b' and 1334<=F<1358:
  tel=anchor('PD_PHONE_3310 actual thick navy polycarbonate body',(0,0,.06))
  if tel is not None:p=p.lerp(tel,.67)
 if sect=='S07_PAYOFF_D':
  mm=anchor('Mom Head',(0,0,.48)); aa=anchor('Applicant 6 Head',(0,0,.38))
  if mm is not None and aa is not None:
   midpoint=mm*.52+aa*.48
   # Keep two faces in new diagonal composition, easing toward lipstick reveal.
   p=(loc+direction*dep).lerp(midpoint,.44)
 if sect=='S06_FIELD_G' and F>=1688:
  players=[o.matrix_world.translation for o in b.data.objects if o.type=='EMPTY' and str(o.get('story_role_id','')).startswith('PD_BRO_')]
  for name in ('Lead',):
   a=anchor(name)
   if a is not None:players.append(a)
  if players:
   cent=sum(players,Vector((0,0,0)))/len(players)
   cent.z=2.42
   p=p.lerp(cent,.76)
   mag=.69
   angle=10+4*u
 if sect=='S02_06':
  clk=anchor('PD_CLOCK_1020',(0,0,-.78))
  if clk is not None:p=p.lerp(clk,.18)
 q=Quaternion((0,0,1),math.radians(angle))
 pos=p+q@(loc-p)+Vector((0,0,h))
 # A stationary subject does not become a raw freeze: true lens arc across original geometry.
 if sect!='S07_FLASH_R2':
  pos+=right*(.08*math.sin(math.pi*u))
 if sect=='S01_01' and F<60:
  p-=right*.64
  p.z+=.24
 blocked=hit(pos)
 if blocked:
  for w in (.72,.48,.24,0.):
   p2=loc.lerp(pos,w)
   if not hit(p2):pos=p2;angle*=w;break
 C.location=pos
 C.rotation_mode='QUATERNION'
 C.rotation_quaternion=(p-pos).to_track_quat('-Z','Y')
 C.data.lens=c.data.lens*mag
 C.data.shift_x=c.data.shift_x; C.data.shift_y=c.data.shift_y
 S.camera=C
 return label,p,loc,pos,angle,blocked,hit(pos)
if pre=='probe':rows=rows[:6]
for row in rows:
 restore(); S.camera=orig
 f=row['f']; base=math.floor(f); S.frame_set(base,subframe=f-base); b.context.view_layer.update()
 refcam=S.camera
 acting(row['src'],row['progress']); b.context.view_layer.update()
 label,p,loc,pos,a,adjusted,collision=apply_camera(row,refcam);b.context.view_layer.update()
 outp=out/f"F{row['out']:04d}.png"
 if outp.exists() and not pre:continue
 S.render.filepath=str(outp)
 t0=time.monotonic()
 b.ops.render.render(write_still=True)
 assert outp.is_file() and outp.stat().st_size>1000
 meta={'frame':row['out'],'source_native':row['src'],'source_local':row['f'],'scene':sect,'camera':v(pos),'target':v(p),'offset_degrees':a,'camera_guard_adjusted':adjusted,'camera_collision':collision,'relative_displacement':round((pos-loc).length,6),'lens':float(C.data.lens),'label':label,'seconds':time.monotonic()-t0,'native_dimensions':[int(S.render.resolution_x*S.render.resolution_percentage/100),int(S.render.resolution_y*S.render.resolution_percentage/100)]}
 with (out/f'{sect}.jsonl').open('a')as h:h.write(json.dumps(meta)+'\n')
 print('V2_RENDER',json.dumps(meta),flush=True)
restore()
