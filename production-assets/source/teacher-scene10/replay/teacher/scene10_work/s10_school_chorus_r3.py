"""S10 source second whole-school response; same previously verified actual school, originally authored real birds/puffs/shaded materials."""
from pathlib import Path
import sys,json,math,bpy as b
from mathutils import Vector as V
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work')]
args=sys.argv[sys.argv.index('--')+1:];mode=args[0];assert mode in ('guard','snap','full'),'Current approved saved stage only; historical preflight/alternate engines disabled';O=D/(args[1] if len(args)>1 else 'scene10_r3');O.mkdir(exist_ok=True);N=O/'native';N.mkdir(exist_ok=True)
P=O/'S10_School_Stage_First.blend';assert P.is_file(),'Restore exact approved saved school stage first';base=P
b.ops.wm.open_mainfile(filepath=str(base),use_scripts=False);S=b.context.scene;C=S.camera;G=b.data.objects['S01 Westview hand-built exterior'];assert not any(o.get('cast_id') for o in S.objects);S.frame_start=2001;S.frame_end=2154
M=json.loads((T/'scene01_work/yard_fit_solution_level.json').read_text())['physical'];BX=M['school_x'];BY=M['school_y'];ROOF=M['roof']
birds=sorted([o for o in G.children if o.name.startswith(('School roof bird graphic','Original school roof small bird extra'))],key=lambda q:q.location.x)
FX=b.data.objects['Original school reaction puff visual effect'];puffs=sorted(FX.children,key=lambda o:o.location.x);assert len(puffs)==15 and len(birds)>=8
starts=[(o,o.location.copy(),[(x,x.rotation_euler.copy()) for x in o.children if 'wing' in x.name.lower()]) for o in birds]
def show(o,k):
 o.hide_render=not k
 for q in o.children_recursive:q.hide_render=not k
def smooth(u):u=max(0,min(1,u));return u*u*(3-2*u)
def look(E,P,xy,lens):
 C.location=E;C.data.lens=lens;C.rotation_mode='QUATERNION';q=(P-E).to_track_quat('-Z','Y');v=V(((xy[0]-270)/(lens*30),(480-xy[1])/(lens*30),-1)).normalized();C.rotation_quaternion=q@v.rotation_difference(V((0,0,-1)))
def frame(f):
 S.frame_set(f+1);u=smooth((f-2000)/58);E=V((3.2,-18.25,14.65)).lerp(V((3.8,-18.60,14.47)),u);look(E,V((BX,BY-.19,M['sign_top']-M['sign_h']/2)),(205-7*u,545-2*u),26.9+.8*u)
 for i,(o,loc,wings) in enumerate(starts):
  onset=2037+i%5*2;v=max(0,min(1,(f-onset)/max(1,2058-onset)))
  o.location=loc+V(((-1 if i%2 else 1)*v*v*(1.25+i*.13),-.4*v,.0 if v==0 else .18*math.sin(math.pi*v*.5)+v*v*1.60))
  o.rotation_euler.y=math.radians((-1)**i*3*math.sin((f-2000)*.10)+(-1 if i%2 else 1)*12*v)
  for j,(w,base) in enumerate(wings):
   w.rotation_euler=base.copy();w.rotation_euler.y+=math.radians((-1)**j*42*math.sin((f-onset)*1.3)*smooth((f-onset)/4))
 for i,o in enumerate(puffs):
  a=2036+i%4;v=max(0,min(1,(f-a)/max(1,2058-a)));show(o,f>=a);o.location=(BX-12+i*1.72+.20*math.sin(i+v*2),BY+.15-.22*v,ROOF+.24+v*(1.00+.13*math.sin(i*1.9)))
  k=(.46+.60*smooth(v))*(.88+.18*(i%4)/3);o.scale=(k*(1+.07*math.sin(i*2.1)),k,k*(.95+.10*math.sin(i+v*4)));o.rotation_euler.y=.17*v
 b.context.view_layer.update()
def guard(f):
 return {'f':f,'camera_outside_school':C.location.y<BY-1 and C.location.z>.5,'original_same_school_sign':b.data.objects.get('Westview blue marquee') is not None,'original_roof_bird_count':len(birds),'ordinary_school_no_cartoon_metaphor':not any(any(k in o.name.lower() for k in ('illustration cord','animated 3d tapered flame','cartoon silhouette group')) for o in S.objects),'original_birds_on_or_above_roof_min':min(o.location.z for o in birds),'roof_top':ROOF,'source_authored_puffs_visible':sum(not q.hide_render for q in puffs)}
if mode=='preflight':
 # Same actual preflight initial school save, before motion, original material/geometry preserved.
 S.render.filepath='//S10_school_native.png';b.ops.wm.save_as_mainfile(filepath=str(P),compress=True);sys.exit(0)
keys=(2000,2038,2048,2058);frames=range(2000,2059) if mode in ('full','snap','guard') else keys;rows=[]
for f in frames:
 frame(f);rows.append(guard(f))
 if mode=='guard' or (mode=='snap' and f not in keys):continue
 if mode in ('eevee','keys_eevee'):
  S.render.engine='BLENDER_EEVEE_NEXT';S.use_nodes=False;S.view_settings.exposure=-.25;S.eevee.taa_render_samples=16
 else:
  S.render.engine='CYCLES';S.cycles.samples=6;S.use_nodes=True;S.view_settings.exposure=-.25
 if f in keys and mode in ('full','snap'):
  snap=O/'snapshots';snap.mkdir(exist_ok=True);S.render.filepath='//S10_school_native.png';b.ops.wm.save_as_mainfile(filepath=str(snap/f'S10_School_{f:04d}.blend'),compress=True)
 S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
 if mode not in ('eevee','keys_eevee'):
  guides=O/'school_guides';guides.mkdir(exist_ok=True);S.render.engine='BLENDER_WORKBENCH';S.use_nodes=False;S.view_settings.exposure=-.07;S.render.filepath=str(guides/f'render_{f:04d}.png');b.ops.render.render(write_still=True);S.render.engine='CYCLES';S.cycles.samples=6;S.use_nodes=True;S.view_settings.exposure=-.25
(O/'s10_school_native_geometry_guard.json').write_text(json.dumps(rows,indent=2));print('S10 source whole school exterior actual',mode,len(rows),flush=True)
