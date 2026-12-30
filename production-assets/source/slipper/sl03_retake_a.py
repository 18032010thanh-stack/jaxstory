"""SL03 exact native rule reveal from newly approved SL02-RET-C only."""
from pathlib import Path
import os,sys,json,math,hashlib
BASE=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];MODE=args[0] if args else 'keys';FARGS=[int(x) for x in args[1:] if x.isdigit()]
OUT=BASE/os.environ.get('SL03_OUT','render/SL03-RET-A');OUT.mkdir(exist_ok=True,parents=True)
lock=json.loads((BASE/'locked/SL02-RETAKE-C/APPROVAL.json').read_text());assert lock['status']=='SHOT_INTERNAL_PASS'
src=BASE/'sl02_retake_c.py';assert hashlib.sha256(src.read_bytes()).hexdigest()==lock['code_sha256']
os.environ['SL02_OUT']='audit/.SL03_C_predecessor'
p={'__file__':str(src),'__name__':'predecessor_c'}
exec(compile(src.read_text().split("\nif __name__=='__main__':",1)[0],str(src),'exec'),p)
real=p['p'];b=p['b'];st=p['st'];S=p['S'];cam=p['cam'];V=p['V'];Q=p['Q'];M=p['M'];e=p['e'];rad=p['rad'];land=p['land'];setcam=p['setcam'];np=p['np'];toL=p['toL'];toW=p['toW'];home=p['home'];pivot=p['pivot'];A=p['A'];P=p['P'];J=p['J'];Jm=p['Jm'];shoe=p['shoe'];GRIP=p['GRIP'];armvec=p['armvec'];pin_now=p['pin_now']
p['pose2'](152);p['camera2'](152);b.context.view_layer.update()
prev=json.loads((BASE/'locked/SL02-RETAKE-C/outgoing_148_152.json').read_text())['frames'][-1]
def dm(x,y):return max(abs(x[i][j]-y[i][j]) for i in range(4) for j in range(4))
assert dm(A.matrix_world,prev['root'])<1e-6 and dm(shoe.matrix_world,prev['prop_world'])<1e-6
for n,o in J.items():assert dm(o.matrix_world,prev['joints_world'][n])<1e-6,n
base_mw=shoe.matrix_world.copy();base_pose={n:o.matrix_basis.copy() for n,o in J.items()};base_root=A.matrix_basis.copy();base_root_world=A.matrix_world.copy()
base_arm=J['Left Arm'].rotation_quaternion.copy();qA=A.matrix_world.to_quaternion()
for o in p['rays']:o.hide_render=True;o.hide_viewport=True
# Genuine new Misc19 on the same head, pre-existing approved projection.
node=real['misc']['Son',5][0];srcimg=b.data.images.load(real['url'][19],check_existing=False);srcimg.scale(384,384)
rgb=np.empty(384*384*4,dtype=np.float32);srcimg.pixels.foreach_get(rgb);b.data.images.remove(srcimg)
rgba=rgb.reshape((-1,4));alpha=rgba[:,3:4].copy();skin=np.array(b.data.objects['Son | Head'].active_material.diffuse_color[:3],dtype=np.float32);rgba[:,:3]=rgba[:,:3]*alpha+skin*(1-alpha);rgba[:,3]=1
im=b.data.images.new('Son Authentic Misc 19',384,384,float_buffer=True);im.pixels.foreach_set(rgba.ravel());im.update();im.pack();real['misc']['Son',19]=(node,im)
sole=next(o for o in shoe.children if o.name=='Slipper sole');strap=next(o for o in shoe.children if o.name=='Slipper strap')
BLUE=sole.data.materials[0];STRAP=strap.data.materials[0]
mint=st.color('9adad1');mint_strap=st.color('a8dbd0');rim=real['d']['glow'];rim.data.materials[0]=st.color('f4e8ae')
for o in real['d']['magic_print']:o.hide_render=True;o.hide_viewport=True
target_arm=base_arm;target_world=base_mw.to_quaternion()
def camera3(f):
 k=e(f,153,169);slow=e(f,172,209);loc=toL(A.location)
 # True hard camera cut to negative space, then small controlled optical push.
 eye=toW((loc.x+.12+.09*k,loc.y+5.65-.08*k-.10*slow,2.62+.10*k))
 face=J['Head'].matrix_world@V((0,-.39,.49))
 setcam(eye,face,23.4+2.45*k+1.28*slow);b.context.view_layer.update()
 x,y,_=land(face);cam.data.shift_x=(x-(.624+.012*k+.014*slow))*.5625;cam.data.shift_y=(.51+.063*k+.009*slow)-y;b.context.view_layer.update()
def pose3(f):
 A.matrix_basis=base_root
 for n,o in J.items():o.matrix_basis=base_pose[n]
 if f<=154:
  shoe.matrix_world=base_mw
 else:
  t=e(f,155,169);left=J['Left Arm'];left.rotation_mode='QUATERNION';left.rotation_quaternion=base_arm.slerp(target_arm,t)
  N=J['Head'];h=base_pose['Head'].to_euler();p['pose_xyz'](N,(math.degrees(h.x)-1.7*e(f,156,164),math.degrees(h.y),math.degrees(h.z)+2.0*e(f,156,170)))
  b.context.view_layer.update()
  w=base_mw.to_quaternion().slerp(target_world,t)
  shoe.location=pin_now()-w@GRIP;shoe.rotation_euler=w.to_euler()
 real['se'](19,59)
 active=f>=155;sole.data.materials[0]=mint if active else BLUE;strap.data.materials[0]=mint_strap if active else STRAP
 # Same sole material switch; outline accessory only faintly shows behind
 # the real geometry. Never introduce a separate replacement hero shoe.
 rim.hide_render=not active;rim.hide_viewport=not active
 b.context.view_layer.update()
# Fit raised wrist using the original left shoulder's rigid physical radius.
pose3(169);camera3(169);b.context.view_layer.update()
sh=J['Left Arm'].matrix_world.translation;m=cam.matrix_world;frame=cam.data.view_frame(scene=S)
x0=min(v.x for v in frame);x1=max(v.x for v in frame);y0=min(v.y for v in frame);y1=max(v.y for v in frame)
ray=(m.to_quaternion()@V((x0+(x1-x0)*.329,y1-(y1-y0)*.533,frame[0].z))).normalized()
of=m.translation-sh;aa=ray.dot(of);dis=aa*aa-of.dot(of)+armvec.length**2
point=m.translation+ray*(-aa-.08*math.sqrt(max(0,dis)))
local=qA.inverted()@(point-sh)
drot=(base_arm@armvec).rotation_difference(local)
target_arm=Q(local.normalized(),rad(-33))@drot@base_arm
# In the source, the mint toe rises above palm. Keep its long axis downward
# so the wide toe appears above the retained strap contact, normal toward viewer.
v=(m.translation-point).normalized();ux=V((.11,.03,-.993)).normalized();zz=(v-ux*v.dot(ux)).normalized();uy=zz.cross(ux).normalized();zz=ux.cross(uy).normalized()
target_world=M((tuple(ux),tuple(uy),tuple(zz))).transposed().to_quaternion()@Q((0,0,1),rad(12))
pose3(153);camera3(153)
def meta(f):
 w=shoe.matrix_world.to_quaternion()
 return dict(source_frame=f,pts=f/60,carrier='SL.CH.SON original Left Arm',active_misc=19,actor_ids=[A['SL_actor_id'],P['SL_actor_id']],prop_pin_error=(shoe.location+w@GRIP-pin_now()).length,
             first_prop_world_delta=(shoe.matrix_world.translation-base_mw.translation).length,
             first_prop_quaternion_delta_rad=w.rotation_difference(base_mw.to_quaternion()).angle,
             root_max_matrix_delta=dm(A.matrix_world,base_root_world),world_prop=list(shoe.location),world_grip=list(pin_now()),visible_sole_state='mint' if f>=155 else 'blue',source_eyelines=land(J['Head'].matrix_world@V((0,-.54,.48))),screen_prop=land(shoe.location),camera_loc=list(cam.location),camera_mm=cam.data.lens)
if __name__=='__main__':
 frames=list(range(153,210)) if MODE=='motion' else FARGS or [153,155,158,162,169,184,199,209]
 res=[]
 for f in frames:
  pose3(f);camera3(f);res.append(meta(f))
  S.render.filepath=str(OUT/f'f{f:05d}.png');b.ops.render.render(write_still=True)
  if f==169 and MODE=='motion':
   for im in b.data.images:
    if im.users and not im.packed_file and im.size[0]>0 and im.name not in ('Render Result','Viewer Node'):
     try:im.pack()
     except RuntimeError:pass
   S.render.filepath='//diagnostic.png';b.ops.wm.save_as_mainfile(filepath=str(OUT/'SL03_F169_reopen.blend'),compress=True)
 (OUT/'camera_contact.json').write_text(json.dumps(dict(previous_shot_approved=lock['actual_sha256'],frames=res),indent=2))
