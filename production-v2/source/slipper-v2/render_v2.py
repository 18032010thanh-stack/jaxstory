"""Native Slipper V2 procedural camera/acting pass. Run with Blender 4.3.2.
Stage is a local source runtime rehydrated from exact V1 + authorized originals.
The source-clock is 60, output 30. Extra beats use newly evaluated camera/action,
not reusing or compositing any reference/V1 pixels."""
from pathlib import Path
import argparse,hashlib,json,math,os,sys
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
A=argparse.ArgumentParser()
A.add_argument('--run',type=Path,required=True);A.add_argument('--out',type=Path,required=True)
A.add_argument('--component',required=True);A.add_argument('--sample',type=int,nargs='+')
A.add_argument('--width',type=int,default=1080); A.add_argument('--aa',choices=('source','FXAA','5','8','11'),default='source'); A.add_argument('--original-camera',action='store_true')
a=A.parse_args(sys.argv[sys.argv.index('--')+1:]); R=a.run.resolve(); out=a.out.resolve();root=R/'merged'
out.mkdir(exist_ok=False,parents=True); P=json.loads((R/'v1_plan.json').read_text())
p=next(v for v in P['parts'] if v['tag']==a.component);src=root/p['source']
env=json.loads((R/'env_local.json').read_text());os.environ.update(env)
os.environ[p['environment_tag']+'_OUT']=str(out)
os.environ['SLIPPER_CURRENT_OUTPUT']=str(out)
sys.argv=['blender','--','motion']
g={'__file__':str(src),'__name__':'slipper_V2_native'}; exec(compile(src.read_text().split("\nif __name__=='__main__':",1)[0],str(src),'exec'),g)
if a.component=='01':g['d']['holdpars'](json.loads((root/'audit/palmfit_J_selected.json').read_text())['params'])
S=g['S']; W=a.width; H=round(W*16/9); S.render.resolution_x=W;S.render.resolution_y=H;S.render.resolution_percentage=100;S.render.image_settings.compression=17
S.render.fps=30;S.render.fps_base=1.
if a.aa!='source':S.display.render_aa=a.aa
if S.render.engine=='BLENDER_WORKBENCH':
 sh=S.display.shading
 sh.show_cavity=True;sh.cavity_type='BOTH';sh.cavity_ridge_factor=.48;sh.cavity_valley_factor=1.22
 sh.curvature_ridge_factor=.48;sh.curvature_valley_factor=.84;sh.show_shadows=True;sh.shadow_intensity=.43
 sh.show_specular_highlight=True
 try:S.display.light_direction=(-.44,-.33,.83)
 except (ValueError,AttributeError):pass

# The chapter beats are intentionally not a uniform slowdown.
# New cues happen on these actual V2 ordinals, with unchanged canonical pose identities.
EXTRA={54:(42,'wary'),1100:(24,'phone'),1128:(39,'caller'),2182:(63,'mud'),2728:(105,'relief')}
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def val(seq,u):
 t=max(0,min(1,u));a=t*(len(seq)-1);i=min(len(seq)-2,int(a));return seq[i]+(seq[i+1]-seq[i])*ease(a-i)
def hidden(o):return o.hide_render or any(q.hide_render for q in ancestor(o))
def ancestor(o):
 while o.parent is not None:
  o=o.parent;yield o
def show(o):return o and not hidden(o)
def rp(o):
 return o.matrix_world.translation.copy()
def midpoint(o):
 # mesh bounding center only when needed; actual translation for joints.
 if o.type=='MESH':
  return o.matrix_world @ (sum((Vector(v) for v in o.bound_box),Vector())*.125)
 return rp(o)
def update():bpy.context.view_layer.update()
def angle(o,amt,axis=0):
 if not o:return
 if o.rotation_mode=='QUATERNION':
  from mathutils import Quaternion
  ax=Vector((1,0,0) if axis==0 else (0,1,0) if axis==1 else (0,0,1))
  o.rotation_quaternion=o.rotation_quaternion@Quaternion(ax,math.radians(amt))
 else:o.rotation_euler[axis]+=math.radians(amt)
def look(cam,eye,target):
 cam.location=eye;cam.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler()
def v3(x):return [float(v) for v in x]
def read_uv(cam,pt):
 q=world_to_camera_view(S,cam,pt);return [float(q.x),float(q.y),float(q.z)]
def scene_objects():
 return S.objects
def distinct(q):
 r=[]; seen=set()
 for v in q:
  if v and v.name not in seen:
   r.append(v);seen.add(v.name)
 return r
def getjoints():
 H=[]
 for o in scene_objects():
  if o.type not in ('EMPTY','BONE') or not o.name.endswith(' Head') or ' | ' in o.name:continue
  if show(o) and o.parent and show(o.parent):H.append(o)
 return H
def apply_acting(f,u,beat):
 # Add key-shaped eyeline/shoulder reactions only to joints with no grip.
 if beat=='wary':
  h=g['J']['Head']; free=g['J']['Right Arm']
  angle(h,val([0,-7,-8,3,0],u),0)
  angle(h,val([0,23,29,7,0],u),2)
  angle(free,val([0,-6,-13,-5,0],u),0)
 elif beat=='caller':
  h=next((o for o in getjoints() if any(t in o.name.lower() for t in ('bully','school bully'))),None)
  angle(h,val([0,5,18,22,0],u),0); angle(h,val([0,-1,-10,2,0],u),2)
 elif beat=='mud':
  # Dad is the original canonical armature, not one of the empty-joint actors.
  if 'head_pose' in g:g['head_pose'](val([0,1,6,-3,0],u),val([0,-8,-21,-25,0],u))
  if 'wrist_raise' in g:g['wrist_raise']('Right',val([-3,-6,-15,-8,-3],u),-5,0)
 elif beat=='relief':
  son=next((o for o in getjoints() if o.name.lower().startswith('son ')),None)
  mom=next((o for o in getjoints() if o.name.lower().startswith('mom ')),None)
  angle(son,val([0,-8,-12,0,0],u),0);angle(son,val([0,12,21,2,0],u),2)
  angle(mom,val([0,0,6,-3,0],u),0)
  # Actual same stock Son forearm: small relieved gesture, no sole contact.
  if 'J' in g:angle(g['J'].get('Right Arm'),val([0,0,-11,-4,0],u),0)
  for i,o in enumerate(g.get('hearts',[])):
   o.location.z+=.18*math.sin(math.tau*u+i*.8)-.18*math.sin(i*.8)
   o.scale*=.9+.1*math.cos(math.tau*u)
 update()

def opening_camera(cam,f,u,beat):
 # Object-first floor POV, then step-side medium shot using same ground.
 prop=g['shoe']; stern=g['J']['Torso']; head=g['J']['Head']
 face=head.matrix_world@Vector((0,-.54,.49)); chest=rp(stern); sole=midpoint(prop)
 ol=cam.location.copy(); d=face-ol
 # New lower, off-axis look; enough distance to read face and blue sole together.
 world_right=cam.matrix_world.to_quaternion()@Vector((1,0,0))
 if f<29:
  s=ease(f/29)
  eye=ol + world_right*(-.55+.86*s) + Vector((0,0,-1.0+.30*s))
  target=sole.lerp(face,.24+.20*s)
  lens=cam.data.lens*(.98+.03*s)
 elif beat=='wary':
  eye=ol+world_right*(-.39-.19*ease(u))+Vector((0,0,-.60+.30*ease(u)))
  target=sole.lerp(face,.59+.07*math.sin(math.pi*u))
  lens=cam.data.lens*.83
 else:
  s=ease((f-29)/68)
  eye=ol+world_right*(-.31+.16*s)+Vector((0,0,-.69+.41*s))
  target=sole.lerp(face,.49+.11*s)
  lens=cam.data.lens*(.82+.05*s)
 cam.data.shift_x=0;cam.data.shift_y=0;cam.data.lens=lens
 look(cam,eye,target)
 update(); return {'focus':v3(target),'sole_uv':read_uv(cam,sole),'face_uv':read_uv(cam,face)}
# Syntax-simple camera controls use per-component angle, dolly and height
# determined by the story action/physical staging rather than cropping pixels.
VIEWS={
 '02':(-.31,.24,1.02),'03':(.44,.39,.87),'04':(.42,.28,.88),
 '05':(-.56,.30,.89),'06':(.39,.38,.91),'07':(-.42,.24,.95),
 '08':(.25,.43,.88),'09':(-.41,.25,.91),'10':(.39,.33,.96),
 '11':(-.35,.28,.89),'12':(.34,.29,.90),'13':(-.37,.25,.89),
 '14':(.40,.41,.86),'15':(-.44,.24,.90),'16':(.37,.30,.88)
}
def pose_focus(cam):
 # Prefer the world eye currently framed by the original action; target then
 # reblocked by physical shot architecture. Skip hidden alternates.
 eye=cam.location.copy();q=cam.matrix_world.to_quaternion()
 v=q@Vector((0,0,-1));heads=[]
 for h in getjoints():
  pt=rp(h); xy=read_uv(cam,pt)
  if 0.08<xy[0]<.92 and .15<xy[1]<.94 and xy[2]>.10:
   rank=(abs(xy[0]-.5)*1.3+abs(xy[1]-.66)*1.2+xy[2]*.004)
   heads.append((rank,h,pt,xy))
 heads.sort(key=lambda i:i[0]); anchor=heads[0][2] if heads else eye+v*6.
 dist=max(1.5,(anchor-eye).dot(v));return eye+v*dist,heads
def camera_v2(cam,f,u,beat):
 if a.component=='01':return opening_camera(cam,f,u,beat)
 if a.component=='16' and (2647<=f<2677 or f>=2700):
  # Two-character contract: camera arcs from black-clad borrower to real
  # Mint Mom while audience can track the sole/award in same world.
  son=g['J']['Head'].matrix_world@Vector((0,-.49,.40)); mom=g['Jm']['Head'].matrix_world@Vector((0,-.49,.40))
  sole=midpoint(g['shoe']);d=mom-son;mid=son.lerp(mom,.54)
  h=g['H']; safe=g['old']['stagepos'] if 'stagepos' in g['old'] else (lambda parent,xyz:g['w7'](xyz))
  if f<2677:
   # Each door/ceiling is real geometry. Stay within the proven house
   # corridor, not behind the foreground wall inferred from projection.
   tt=ease((f-2647)/30); eye=safe(h,(-.60+.82*tt,-14.13,4.72+.28*tt))
   lens=10.25+.42*tt; focus=mid.lerp(sole,.12)+Vector((0,0,-.38))
  else:
   # Both characters visible for the first relief, then favor Mom's
   # hand and face at the complete steady final frame.
   tt=ease((u-.58)/.42) if beat=='relief' else (ease((f-2728)/30) if f>2728 else 0.)
   eye=safe(h,(-.42,-14.13,4.70)).lerp(safe(h,(4.24,-10.72,4.06)),tt)
   lens=10.45+9.9*tt
   focus=(mid.lerp(sole,.19)+Vector((0,0,-.45))).lerp(mom.lerp(sole,.42),tt)
  cam.data.lens=lens;cam.data.shift_x=0;cam.data.shift_y=0
  look(cam,eye,focus);update()
  if f<2677 or tt<.68:
   # Center projected heads, not the arithmetic world midpoint (depths differ).
   q0,q1=read_uv(cam,mom),read_uv(cam,son)
   spread=abs(q0[0]-q1[0])
   if spread>.65:
    cam.data.lens*=.65/spread;update();q0,q1=read_uv(cam,mom),read_uv(cam,son)
   sw=.5625 if cam.data.sensor_fit=='VERTICAL' else 1.
   cam.data.shift_x=((q0[0]+q1[0])/2-.5)*sw
   cam.data.shift_y=((q0[1]+q1[1])/2-.63)*(1 if cam.data.sensor_fit=='VERTICAL' else 16/9)
   update()
  return {'real_mom_uv':read_uv(cam,mom),'borrower_uv':read_uv(cam,son),'same_sole_uv':read_uv(cam,sole),'focus':v3(focus)}
 if a.component=='15' and beat=='mud' and .41<u<.91:
  # Reverse reaction: the broad doorway hero looks small now after
  # the audience has seen the marks. Root stays physically grounded.
  h=g['headworld']()@Vector((0,0,.32));H0=g['H'];local=H0.matrix_world.inverted_safe()@g['DAD'].location
  eye=g['stagepos'](H0,(local.x-6.7+1.2*ease(u),local.y-3.4,6.44))
  cam.data.lens=20.5;cam.data.shift_x=0;cam.data.shift_y=0
  target=h+Vector((0,0,-.56));look(cam,eye,target);update()
  return {'dad_eye_uv':read_uv(cam,h),'focus':v3(target)}
 side,z,lens=VIEWS[a.component]
 eye=cam.location.copy(); lens0=cam.data.lens
 qr=cam.matrix_world.to_quaternion();right=qr@Vector((1,0,0))
 aim,heads=pose_focus(cam); oldshift=(cam.data.shift_x,cam.data.shift_y)
 # Relative move chosen in scene meters, board per section verified after render.
 push=ease((f-p['first_native'])/max(1,p['last_native']-p['first_native']))
 eye2=eye + right*(side*(.66+.34*push)) + Vector((0,0,z))
 target=aim + right*(side*.22)+Vector((0,0,z*.14))
 if beat=='caller':
  eye2+=right*(.50*(.35+ease(u)));target+=right*.14;lens*=.9
 elif beat=='mud':
  eye2+=Vector((0,0,-.64*math.sin(math.pi*u)));target+=Vector((0,0,-.28*math.sin(math.pi*u)))
 elif beat=='relief':
  son=next((h for _,h,_,_ in heads if h.name.lower().startswith('son ')),None)
  mom=next((h for _,h,_,_ in heads if h.name.lower().startswith('mom ')),None)
  if son and mom:target=rp(son).lerp(rp(mom),.55)+Vector((0,0,-.32))
  eye2+=right*(.6*ease(u));lens*=.91
 cam.data.lens=lens0*lens
 cam.data.shift_x=oldshift[0]*.83; cam.data.shift_y=oldshift[1]*.88
 look(cam,eye2,target);update()
 return {'focus':v3(target),'visible_eye_before':[{'name':h.name,'uv':xy} for _,h,_,xy in heads[:4]],'visible_eye_after':[{'name':h.name,'uv':read_uv(cam,rp(h))} for _,h,_,_ in heads[:4]]}

# Every native predecessor state is evaluated monotonically; render samples
# have exact fresh Blender pixels (including added anticipations).
def timeline(f):
 v2=f//2+sum(n for ff,(n,_) in EXTRA.items() if ff<f)
 if f%2:return []
 rows=[(v2,0.,None)]
 if f in EXTRA:
  n,what=EXTRA[f]
  rows += [(v2+k,k/(n+1),what) for k in range(1,n+1)]
 return rows
records=[]; native_hold=None
for f in range(p['first_native'],p['last_native']+1):
 if a.sample and f not in a.sample:continue
 g[p['pose']](f);g[p['camera']](f);update()
 tl=timeline(f)
 if not tl:continue
 if a.sample and len(tl)>1:tl=[tl[0],tl[len(tl)//2],tl[-1]]
 for ii,(idx,u,beat) in enumerate(tl):
  if ii:
   g[p['pose']](f);g[p['camera']](f);update()
  cam=S.camera
  old={'world':v3(cam.location),'lens':cam.data.lens}
  if S.render.engine=='BLENDER_WORKBENCH' and a.component not in ('01','02','03','04'):
   sh=S.display.shading
   if a.component!='08':sh.show_shadows=True
   sh.shadow_intensity=.39 if a.component in ('13','14','16') else .45
   # Subtle soft edge contact cues. Preserve face texture and natural skin.
   sh.show_cavity=True;sh.cavity_type='WORLD';sh.cavity_ridge_factor=.37;sh.cavity_valley_factor=.89
  if beat:apply_acting(f,u,beat)
  ex={} if a.original_camera else camera_v2(cam,f,u,beat)
  dst=out/f'v{idx:05d}.png'
  if a.component=='08':
   g['fluid'].fluid_passes(bpy,S,g['water'],out,idx)
   names=[out/sub/f'f{idx:05d}.png' for sub in ('fluid_base','fluid_opaque','fluid_mask')]
  else:
   S.render.filepath=str(dst);bpy.ops.render.render(write_still=True);names=[dst]
  assert all(x.is_file() for x in names)
  rec={'output_frame':idx,'native_state':f,'extension':beat,'extension_u':u,'dimensions':[W,H],'render_aa':S.display.render_aa,'old_camera':old,'new_camera':{'world':v3(cam.location),'lens':cam.data.lens},'framing':ex,
    'visible_role_heads':[o.name for o in getjoints()],'files':[str(x.relative_to(out)) for x in names]}
  shoe=g.get('shoe');medal=g.get('medal');sole_meta={}
  if isinstance(shoe,bpy.types.Object):
   sole_meta={'same_sole_world':v3(midpoint(shoe)),'carrier':str(shoe.get('carrier',''))}
  if isinstance(medal,bpy.types.Object):sole_meta['same_award_world']=v3(midpoint(medal))
  rec.update(sole_meta)
  records.append(rec); (out/'actual_frame_rows.jsonl').open('a').write(json.dumps(rec)+'\n')
  print('V2_NATIVE_READY',a.component,idx,beat,flush=True)
print('V2_NATIVE_COMPONENT_COMPLETE',a.component,len(records),flush=True)
