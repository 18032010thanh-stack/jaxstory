"""SL02 from *approved physical* SL01 R only, exact source f98–152.
Same actor IDs/use of approved packed E; same set; no scale or detached faces."""
from pathlib import Path
import os,sys,json,math,hashlib
BASE=Path(__file__).resolve().parent
ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
MODE=ARGS[0] if ARGS else 'keys';FARGS=[int(x) for x in ARGS[1:] if x.isdigit()]
OUT=BASE/os.environ.get('SL02_OUT','render/SL02-RET-C');OUT.mkdir(exist_ok=True,parents=True)
rlock=json.loads((BASE/'locked/SL01-RETAKE-R/APPROVAL.json').read_text());assert rlock['status']=='SHOT_INTERNAL_PASS'
pr=BASE/'opening_retake_r.py';assert hashlib.sha256(pr.read_bytes()).hexdigest()==rlock['code_sha256']
os.environ['SL01_OUT']='audit/.SL02_R_predecessor'
p={'__file__':str(pr),'__name__':'predecessor_frozen'}
exec(compile(pr.read_text().split("\nif __name__=='__main__':")[0],str(pr),'exec'),p)
b=p['b'];st=p['st'];S=p['S'];cam=p['cam'];V=p['V'];Q=p['Q'];M=p['M'];rad=math.radians;e=p['e'];land=p['land'];setcam=p['setcam'];pose_xyz=p['pose_xyz']
A=p['A'];P=p['P'];J=p['J'];Jm=p['Jm'];H=p['H'];toW=p['toW'];toL=p['toL'];pivot=p['pivot'];home=p['home'];shoe=p['shoe'];GRIP=p['GRIP'];armvec=p['armvec'];pin_now=p['pin_now'];np=p['np']
p['pose_floor'](97);p['camera_mode'](97);b.context.view_layer.update()
prev=json.loads((BASE/'locked/SL01-RETAKE-R/outgoing_93_97.json').read_text())['frames'][-1]
def delta(m,ref):return max(abs(m[i][j]-ref[i][j]) for i in range(4) for j in range(4))
assert delta(A.matrix_world,prev['root'])<1e-6 and delta(shoe.matrix_world,prev['prop_world'])<1e-6
for name,obj in J.items():assert delta(obj.matrix_world,prev['joints_world'][name])<1e-6,name
base_root=A.location.copy();base_root_l=toL(A.location)
base_yaw=A.rotation_euler.z;base_joints={k:o.matrix_basis.copy() for k,o in J.items()}
base_arm=J['Left Arm'].rotation_quaternion.copy();base_sole=shoe.matrix_world.copy()
base_leftq=J['Left Arm'].matrix_world.to_quaternion()
base_relative=base_leftq.inverted()@base_sole.to_quaternion()
# Add only the self-built opposite entry wall, as the reverse shot reveals it.
# Physical room pieces already built in SL01 remain intact at identical world transforms.
def box(name,loc,size,c,r=.0):
 o=st.part(home,toW(loc),size,c,r,name=name);o.rotation_euler.z=rad(22);return o
box('Opposite entry warm wall', (4,-6.65,3.1),(31,.25,10.4),'f3ecd7')
box('Opposite wall skirting',(4,-6.48,-1.59),(31,.10,.35),'f8f4e9')
def picture():
 # Hand-authored landscape flat card backing: blue sky, green field and warm sun.
 box('Landscape frame',(4.72,-6.47,5.95),(3.35,.12,2.60),'51331d',.02)
 box('Landscape sky',(4.72,-6.38,5.95),(3.10,.035,2.35),'a9d4e0',.006)
 box('Landscape grass',(4.72,-6.35,5.31),(3.10,.027,1.04),'9cca47',.003)
 ob=st.disc(home,toW((4.11,-6.31,6.57)),.28,.028,'f4d342',90)
 ob.rotation_euler=Q((0,0,1),rad(22)).to_euler();ob.rotation_euler.x=math.pi/2
picture()
# Source authentic Misc 102 on same head; no geometry/decal proxies.
node=p['misc']['Son',5][0]
url=p['url'][102];src=b.data.images.load(url,check_existing=False);src.scale(384,384)
rgb=np.empty(384*384*4,dtype=np.float32);src.pixels.foreach_get(rgb);b.data.images.remove(src)
rgba=rgb.reshape((-1,4));alpha=rgba[:,3:4].copy();skin=np.array(b.data.objects['Son | Head'].active_material.diffuse_color[:3],dtype=np.float32);rgba[:,:3]=rgba[:,:3]*alpha+skin*(1-alpha);rgba[:,3]=1
im=b.data.images.new('Son Authentic Misc 102',384,384,float_buffer=True);im.pixels.foreach_set(rgba.ravel());im.update();im.pack();p['misc']['Son',102]=(node,im)
qend=Q((0,0,1),base_yaw-rad(178))
# Reach away from steps, toward camera, using only the original rigid shoulder.
target_arm=Q((-.25,-1.15,-.28),rad(15))@armvec.rotation_difference(V((-.25,-1.15,-.28)))
goal_world=Q((0,0,1),rad(-91))@Q((1,0,0),rad(5))@Q((0,1,0),rad(-2))
target_prop_relative=(qend@target_arm).inverted()@goal_world
rays=[];ray_specs=[(-172,.26,.62),(-144,.35,.67),(-116,.34,.54),(-87,.26,.7),(-58,.26,.58),(-31,.22,.72),(3,.29,.77),(38,.25,.72),(62,.29,.89),(108,.36,.76)]
for i in range(len(ray_specs)):
 o=st.mesh(f'SL02 | authored alarm ray {i:02}',[(0,0,0)]*4,[(0,1,2,3)]);o.parent=cam;o.data.materials.append(st.color('ffeb17'));rays.append(o)
def setray(f):
 frame=cam.data.view_frame(scene=S);x0=min(v.x for v in frame);x1=max(v.x for v in frame);y0=min(v.y for v in frame);y1=max(v.y for v in frame);Z=frame[0].z
 growth=e(f,102,113);decay=1-e(f,143,150)
 for i,(angle,start,end) in enumerate(ray_specs):
  o=rays[i]; yes=((growth*decay>.015 and f>=102+(i%4) and f<150-(i%2)) or (f==102 and i in (0,4)));o.hide_render=not yes;o.hide_viewport=not yes
  if not yes:continue
  t=rad(angle+3.6*math.sin((f-107)*.19+i*.37));cx=.43+.04*e(f,104,114);cy=.45
  s=start+.06*(i in (2,3,4))+.01*math.sin(f*.41+i);n=.016 if f==102 else end*(.14+.86*growth)*decay
  ux,uy=math.cos(t),math.sin(t);ratio=S.render.resolution_x/S.render.resolution_y
  bx,by=cx+ux*s,cy+uy*s*ratio;ex,ey=bx+ux*n,by+uy*n*ratio;w=(.013+.003*(i%3))*(.65+.35*growth);nx,ny=-uy*w,ux*w*ratio
  for v,(x,y) in zip(o.data.vertices,[(bx-nx,by-ny),(bx+nx,by+ny),(ex+.55*nx,ey+.55*ny),(ex-.55*nx,ey-.55*ny)]):
   v.co=(x0+(x1-x0)*x,y0+(y1-y0)*(1-y),Z)
  o.data.update()
def pose2(f):
 for k,o in J.items():o.matrix_basis=base_joints[k]
 A.location=base_root;A.rotation_euler.z=base_yaw
 if f==98:
  shoe.matrix_world=base_sole;p['se'](5,59);b.context.view_layer.update();return
 # Actual quick weight transfer, backwards outside the tread envelope,
 # begins before the broad shoulder turn; finish with feet planted.
 recoil=e(f,99,106);turn=e(f,100,113)
 A.location=toW(base_root_l+V((0,1.02*recoil,0)))
 pose_xyz(A,(0,0,math.degrees(base_yaw)-178*turn))
 h=J['Head'];r=base_joints['Head'].to_euler();lead=e(f,99,103)*(1-e(f,105,113))
 pose_xyz(h,(math.degrees(r.x)-8.5*e(f,104,112),math.degrees(r.y),math.degrees(r.z)-20*lead+3.0*e(f,111,117)))
 swing=math.sin(recoil*math.pi)
 for k,s in [('Left Leg',-1),('Right Leg',1)]:
  r=base_joints[k].to_euler();pose_xyz(J[k],(math.degrees(r.x)+s*15*swing,math.degrees(r.y),math.degrees(r.z)+s*7*swing))
 r=base_joints['Right Arm'].to_euler();t=e(f,104,113)
 pose_xyz(J['Right Arm'],(math.degrees(r.x)-9*t,math.degrees(r.y)+6*t,math.degrees(r.z)-7*t))
 left=J['Left Arm'];left.rotation_mode='QUATERNION';left.rotation_quaternion=base_arm.slerp(target_arm,e(f,102,113))
 p['support'](A,'Son');p['se'](5 if f<106 else 102,59);b.context.view_layer.update()
 q=left.matrix_world.to_quaternion();rel=base_relative.slerp(target_prop_relative,e(f,104,113));w=q@rel
 shoe.location=pin_now()-w@GRIP;shoe.rotation_euler=w.to_euler()
 b.context.view_layer.update()
def camera2(f):
 t=e(f,104,116); root=toL(A.location)
 # Real reverse viewpoint around the same stair geometry, frontal by end.
 eye=toW((root.x-.22+.20*t,root.y+5.70+.1*t,2.50+.06*t))
 face=J['Head'].matrix_world@V((0,0,.47))
 setcam(eye,face,23.0+1.6*t+.60*e(f,143,152))
 b.context.view_layer.update()
 x,y,_=land(face);cam.data.shift_x=(x-(.48+.02*t))*.5625;cam.data.shift_y=(.35+.018*t)-y
 b.context.view_layer.update();setray(f)
# Fit one real settled wrist using original shoulder sphere and physical
# source framing. It remains the identical wrist and carries the same grip.
pose2(113);camera2(113);b.context.view_layer.update()
sh=J['Left Arm'].matrix_world.translation; eye=cam.matrix_world.translation
vs=cam.data.view_frame(scene=S);x0=min(v.x for v in vs);x1=max(v.x for v in vs);y0=min(v.y for v in vs);y1=max(v.y for v in vs)
direction=(cam.matrix_world.to_quaternion()@V((x0+(x1-x0)*.228,y1-(y1-y0)*.447,vs[0].z))).normalized()
off=eye-sh; a=direction.dot(off);disc=a*a-off.dot(off)+armvec.length**2
target=eye+direction*(-a-.82*math.sqrt(max(0,disc)))
local=qend.inverted()@(target-sh)
target_arm=Q(local.normalized(),rad(10))@armvec.rotation_difference(local)
# Source shows the same blue slipper as a readable low horizontal rounded
# sole, not an edge. Use the proven flat palm-space orientation principle
# from R in this opposite real camera, transferring continuously.
b.context.view_layer.update()
vv=(cam.location-(sh+qend@(target_arm@armvec))).normalized()
zz=(vv*.10+V((0,0,.72))).normalized();xx=V((0,0,1)).cross(vv).normalized();yy=zz.cross(xx).normalized();zz=xx.cross(yy).normalized()
goal_world=M((tuple(xx),tuple(yy),tuple(zz))).transposed().to_quaternion()@Q((0,0,1),rad(84))
target_prop_relative=(qend@target_arm).inverted()@goal_world
pose2(98);camera2(98)
def meta(f):
 pin=pin_now();w=shoe.matrix_world.to_quaternion()
 return dict(source_frame=f,pts=f/60,actor_ids=[A['SL_actor_id'],P['SL_actor_id']],carrier='SL.CH.SON_LEFT_ARM',
  active_misc=5 if f<106 else 102,prop_pin_error=(shoe.location+w@GRIP-pin).length,
  root_delta_from_F97=delta(A.matrix_world,prev['root']),world_prop_matrix_delta_from_F97=delta(shoe.matrix_world,prev['prop_world']),
  same_pose_cut=(f==98 and delta(A.matrix_world,prev['root'])<1e-6 and delta(shoe.matrix_world,prev['prop_world'])<1e-6),
  root_local=list(toL(A.location)),world_prop=list(shoe.location),screen_prop=land(shoe.location),screen_eyes=land(J['Head'].matrix_world@V((0,-.54,.48))),active_rays=sum(not o.hide_render for o in rays))
if __name__=='__main__':
 frames=list(range(98,153)) if MODE=='motion' else FARGS or [98,99,100,101,102,106,110,113,122,144,150,152]
 rows=[]
 for f in frames:
  pose2(f);camera2(f);rows.append(meta(f))
  S.render.filepath=str(OUT/f'f{f:05d}.png');b.ops.render.render(write_still=True)
  if f==113 and MODE=='motion':
   for im in b.data.images:
    if im.users and not im.packed_file and im.size[0]>0 and im.name not in ('Render Result','Viewer Node'):
     try:im.pack()
     except RuntimeError:pass
   S.render.filepath='//diagnostic.png';b.ops.wm.save_as_mainfile(filepath=str(OUT/'SL02_F113_reopen.blend'),compress=True)
 (OUT/'seam_camera_contact.json').write_text(json.dumps(dict(predecessor_actual_sha=rlock['actual_sha256'],frames=rows),indent=2))
