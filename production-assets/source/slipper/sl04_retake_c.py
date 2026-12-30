"""SL04 F210–271 transformation, only approved E Son cosmetic state.
Reuses exact physical architecture and joint/held state from locked SL03."""
from pathlib import Path
import os,sys,json,math,hashlib
BASE=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
MODE=args[0] if args else 'keys';FARGS=[int(x) for x in args[1:] if x.isdigit()]
OUT=BASE/os.environ.get('SL04_OUT','render/SL04-RET-C');OUT.mkdir(exist_ok=True,parents=True)
lock=json.loads((BASE/'locked/SL03-RETAKE-A/APPROVAL.json').read_text());assert lock['status']=='SHOT_INTERNAL_PASS'
src=BASE/'sl03_retake_a.py';assert hashlib.sha256(src.read_bytes()).hexdigest()==lock['code_sha256']
os.environ['SL03_OUT']='audit/.SL04_A_predecessor'
p={'__file__':str(src),'__name__':'locked_predecessor_sl03'}
exec(compile(src.read_text().split("\nif __name__=='__main__':",1)[0],str(src),'exec'),p)
b=p['b'];st=p['st'];S=p['S'];cam=p['cam'];V=p['V'];Q=p['Q'];M=p['M'];e=p['e'];rad=p['rad'];land=p['land'];setcam=p['setcam'];np=p['np'];toL=p['toL'];toW=p['toW'];home=p['home'];pivot=p['pivot'];A=p['A'];P=p['P'];J=p['J'];Jm=p['Jm'];shoe=p['shoe'];GRIP=p['GRIP'];pin_now=p['pin_now']
real=p['real']
p['pose3'](209);p['camera3'](209);b.context.view_layer.update()
prev=json.loads((BASE/'locked/SL03-RETAKE-A/outgoing_205_209.json').read_text())['frames'][-1]
def dm(x,y):return max(abs(x[i][j]-y[i][j]) for i in range(4) for j in range(4))
assert dm(A.matrix_world,prev['root'])<1e-6 and dm(shoe.matrix_world,prev['prop_world'])<1e-6
for n,o in J.items():assert dm(o.matrix_world,prev['joints_world'][n])<1e-6,n
base_root=A.matrix_basis.copy();base_root_world=A.matrix_world.copy();base_pose={n:o.matrix_basis.copy() for n,o in J.items()};base_arm=J['Left Arm'].rotation_quaternion.copy();base_sole=shoe.matrix_world.copy();sole=p['sole'];strap=p['strap'];rim=p['rim']
# Authentic Misc17, same layer/rig, source uses this tired side-looking face.
node=real['misc']['Son',5][0];idx=17
srcimg=b.data.images.load(real['url'][idx],check_existing=False);srcimg.scale(384,384);rgb=np.empty(384*384*4,dtype=np.float32);srcimg.pixels.foreach_get(rgb);b.data.images.remove(srcimg)
rgba=rgb.reshape((-1,4));alpha=rgba[:,3:4].copy();skin=np.array(b.data.objects['Son | Head'].active_material.diffuse_color[:3],dtype=np.float32);rgba[:,:3]=rgba[:,:3]*alpha+skin*(1-alpha);rgba[:,3]=1
im=b.data.images.new('Son Authentic Misc 17',384,384,float_buffer=True);im.pixels.foreach_set(rgba.ravel());im.update();im.pack();real['misc']['Son',17]=(node,im)
# Immutable owner-approved E cosmetics come from the SAME imported Son root.
basehair=[o for o in A.children_recursive if o.name=='Son hair' or o.name.startswith('Son / curved asymmetric black lock')]
swapanchors=[b.data.objects['Son | transformation platinum hair and square frames'],b.data.objects['Son | transformation pearl necklace']]
swapobjects=[o for a in swapanchors for o in [a,*a.children_recursive]]
assert len(basehair)==6 and len(swapobjects)>25
def look(f):
 state=f>=221
 for o in basehair:o.hide_render=state;o.hide_viewport=state
 for o in swapobjects:o.hide_render=not state;o.hide_viewport=not state
 # All costume, core head, body, original limb pivot and actor ID are untouched.
real['se'](17,59)
# White comic puffs are non-physical VFX of the source transformation. They
# intentionally conceal cosmetic visibility switch but are NOT furniture/roof,
# strict size bounds keep them below roof. No external visual assets.
puffs=[]
spec=[
(213,-.12,.78,.00,.59),(213,.35,-.13,.00,.58),(216,-.43,.49,-.03,.55),
(218,.57,.31,-.07,.63),(222,-.68,.83,-.09,.52),(224,.57,.88,.02,.56),(228,-.77,.15,.19,.47),
(230,.87,.16,.20,.46),(233,.15,1.00,.13,.45)]
for i,r in enumerate(spec):
 o=st.oval(None,(0,0,0),(1,1,1),('fdfbf4','f7f5e9','faf8ee')[i%3]);o.name=f'SL04 nonphysical transformation puff {i:02d}';o['VFX_only']=True;puffs.append(o);o.hide_render=True;o.hide_viewport=True
for o in p['p']['rays']:o.hide_render=True;o.hide_viewport=True
# Actual blue held shoe returns after the plot trigger, then arm lowers to
# the already established source-like horizontal held pose.
lower_arm=p['p']['target_arm'];lower_world=p['p']['goal_world']
def pose4(f):
 A.matrix_basis=base_root
 for n,o in J.items():o.matrix_basis=base_pose[n]
 # The source's newly visible free arm relaxes beside hip under the wide
 # framing. Keep frame210 exact before easing only the stock Right Arm.
 free=J['Right Arm'];q0=base_pose['Right Arm'].to_quaternion()
 neutral=Q((1,0,0),rad(-1))@Q((0,1,0),rad(-2))@Q((0,0,1),rad(1))
 free.rotation_mode='QUATERNION';free.rotation_quaternion=q0.slerp(neutral,e(f,211,219))
 if f<=267:
  shoe.matrix_world=base_sole
 else:
  t=e(f,267,271);a=J['Left Arm'];a.rotation_mode='QUATERNION';a.rotation_quaternion=base_arm.slerp(lower_arm,t);b.context.view_layer.update()
  w=base_sole.to_quaternion().slerp(lower_world,t);shoe.location=pin_now()-w@GRIP;shoe.rotation_euler=w.to_euler()
 real['se'](17,59);look(f)
 active=f<237;sole.data.materials[0]=p['mint'] if active else p['BLUE'];strap.data.materials[0]=p['mint_strap'] if active else p['STRAP'];rim.hide_render=not active;rim.hide_viewport=not active
 b.context.view_layer.update()
def camera4(f):
 k=e(f,210,214);loc=toL(A.location)
 eye=toW((loc.x+.03,loc.y+6.28-.26*k,2.53-.06*k))
 face=J['Head'].matrix_world@V((0,-.39,.49))
 setcam(eye,face,16.0+3.15*k);b.context.view_layer.update()
 x,y,_=land(face);cam.data.shift_x=(x-.505)*.5625;cam.data.shift_y=(.429-.035*k)-y;b.context.view_layer.update()
 # VFX in world head-relative space, camera-facing but not fixed to screen pixels.
 c=J['Head'].matrix_world@V((0,0,.46));cm=cam.matrix_world.to_quaternion();right=cm@V((1,0,0));up=V((0,0,1));front=(cam.location-c).normalized()
 for i,(birth,xo,zo,fo,rad0) in enumerate(spec):
  o=puffs[i];active=f>=birth and f<247
  if not active:o.hide_render=True;o.hide_viewport=True;continue
  g=e(f,birth-1,birth+3);fade=1-e(f,237,247);sz=max(0,rad0*(.65+.35*g)*fade)
  active=sz>.035
  o.hide_render=not active;o.hide_viewport=not active
  drift=e(f,birth,246)
  # Two initial puffs obscure the actual accessory switch, then separate
  # outward/up so the approved new glasses, necklace and eyes are visible
  # while the source-like cloud still frames the head.
  split=e(f,221,225);side=1 if xo>=0 else -1
  if zo>=.48:
   xo+=side*.19*split;zo+=.43*split
  elif side>0:
   xo+=.75*split;zo+=.12*split
  else:
   xo-=.16*split;zo+=.78*split
  sz*=1-.09*split
  o.location=c+front*(.88+fo+.02*drift)+right*(xo*(1+.48*drift))+up*(zo+.23*drift)
  o.scale=(2*sz,2*sz,2*sz)
  # No puff penetrates roof actual bounding top, even if camera crop hides it.
  assert o.location.z+sz<9.38,(f,o.name)
 b.context.view_layer.update()
def meta(f):
 w=shoe.matrix_world.to_quaternion();state='SON_MOM' if f>=221 else 'SON_BASE'
 return dict(source_frame=f,pts=f/60,actor_ids=[A['SL_actor_id'],P['SL_actor_id']],carrier='SL.CH.SON original Left Arm',
  active_misc=17,actor_plot_state=state,base_hair_visible_count=sum(not o.hide_render for o in basehair),
  transformed_visible_count=sum(o.type=='MESH' and not o.hide_render for o in swapobjects),prop_pin_error=(shoe.location+w@GRIP-pin_now()).length,
  active_puffs=sum(not o.hide_render for o in puffs),first_prop_world_delta=(shoe.matrix_world.translation-base_sole.translation).length,
  first_prop_quaternion_delta_rad=w.rotation_difference(base_sole.to_quaternion()).angle,root_max_matrix_delta=dm(A.matrix_world,base_root_world),
  visible_sole_state='mint' if f<237 else 'blue',world_prop=list(shoe.location),screen_prop=land(shoe.location),camera=list(cam.location),screen_eyes=land(J['Head'].matrix_world@V((0,-.54,.48))))
if __name__=='__main__':
 ff=list(range(210,272)) if MODE=='motion' else FARGS or [210,213,218,221,223,234,237,247,265,271]
 rr=[]
 for f in ff:
  pose4(f);camera4(f);rr.append(meta(f))
  S.render.filepath=str(OUT/f'f{f:05d}.png');b.ops.render.render(write_still=True)
  if f==250 and MODE=='motion':
   for im in b.data.images:
    if im.users and not im.packed_file and im.size[0]>0 and im.name not in ('Render Result','Viewer Node'):
     try:im.pack()
     except RuntimeError:pass
   S.render.filepath='//diagnostic.png';b.ops.wm.save_as_mainfile(filepath=str(OUT/'SL04_F250_reopen.blend'),compress=True)
 (OUT/'camera_contact.json').write_text(json.dumps(dict(previous_shot_approved=lock['actual_sha256'],frames=rr,immutable_son_base_accessories=[o.name for o in basehair],approved_son_mom_cosmetics=[o.name for o in swapobjects],exact_actor_id=A['SL_actor_id']),indent=2))
