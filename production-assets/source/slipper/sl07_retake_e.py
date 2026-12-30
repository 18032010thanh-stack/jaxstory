"""SL07 real Mom puts on exact owner-approved sunglasses F382–423.
Same immutable heads/wardrobe/roles, original stock shoulder, exact f404
plot visibility switch, same physical doorway and carried slipper elsewhere."""
from pathlib import Path
import os,sys,json,math,hashlib
BASE=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
MODE=args[0] if args else 'keys';FARGS=[int(x) for x in args[1:] if x.isdigit()]
OUT=BASE/os.environ.get('SL07_OUT','render/SL07-RET-E');OUT.mkdir(exist_ok=True,parents=True)
lock=json.loads((BASE/'locked/SL06-RETAKE-D/APPROVAL.json').read_text());assert lock['status']=='SHOT_INTERNAL_PASS'
src=BASE/'sl06_retake_d.py';assert hashlib.sha256(src.read_bytes()).hexdigest()==lock['code_sha256']
os.environ['SL06_OUT']='audit/.SL07_D_predecessor'
p={'__file__':str(src),'__name__':'locked_predecessor_sl06'}
exec(compile(src.read_text().split("\nif __name__=='__main__':",1)[0],str(src),'exec'),p)
b=p['b'];st=p['st'];S=p['S'];cam=p['cam'];V=p['V'];Q=p['Q'];M=p['M'];e=p['e'];rad=p['rad'];land=p['land'];setcam=p['setcam'];np=p['np'];toL=p['toL'];toW=p['toW'];home=p['home'];pivot=p['pivot'];A=p['A'];P=p['P'];B=p['B'];J=p['J'];Jm=p['Jm'];JB=p['JB'];shoe=p['shoe'];GRIP=p['GRIP'];pin_now=p['pin_now'];real=p['real'];sole=p['sole'];strap=p['strap'];door=p['door'];H=p['H']
p['pose6'](381);p['camera6'](381);b.context.view_layer.update()
prev=json.loads((BASE/'locked/SL06-RETAKE-D/outgoing_377_381.json').read_text())['frames'][-1]
def dm(x,y):return max(abs(x[i][j]-y[i][j]) for i in range(4) for j in range(4))
assert dm(A.matrix_world,prev['root'])<1e-6 and dm(shoe.matrix_world,prev['prop_world'])<1e-6 and dm(B.matrix_world,prev['brother_root'])<1e-6 and dm(P.matrix_world,prev['mom_world'])<1e-6 and dm(door.matrix_world,prev['door_world'])<1e-6
for n,o in Jm.items():assert dm(o.matrix_world,prev['mom_joints'][n])<1e-6
base_root=A.matrix_world.copy();base_brother=B.matrix_world.copy();base_sole=shoe.matrix_world.copy();mom_root=P.matrix_world.copy();mom_basis=P.matrix_basis.copy();base_mom_joints={k:o.matrix_basis.copy() for k,o in Jm.items()}
# One authentic original face texture and approved wearable. No extracted
# source imagery or substitute facial decal.
setmisc=p['p']['setmisc'];mom_misc=setmisc('Mom',24)
anchor=b.data.objects['Mom | blue sunglasses plot variation'];glasses=[anchor,*anchor.children_recursive]
assert sum(o.type=='MESH' for o in glasses)>=6
def wear(f):
 state=f>=404
 for o in glasses:o.hide_render=not state;o.hide_viewport=not state
mom_left=Jm['Left Arm']
route=json.loads((BASE/'audit/sl07_arm_route_cap2.json').read_text());assert route['collision_checked']
way=[Q(q) for q in route['path']];lens=[0.]
for aa,bb in zip(way,way[1:]):lens.append(lens[-1]+2*math.acos(min(1,abs(aa.dot(bb)))))
def shoulder_path(t):
 d=lens[-1]*t
 for i in range(len(way)-1):
  if d<=lens[i+1]+1e-9:return way[i].slerp(way[i+1],max(0,min(1,(d-lens[i])/(lens[i+1]-lens[i]))))
 return way[-1]

def pose7(f):
 P.matrix_basis=mom_basis
 for k,o in Jm.items():o.matrix_basis=base_mom_joints[k]
 t=e(f,389,398)*(1-e(f,414,423))
 # Outward half-circle at the stock shoulder, never use joint translation,
 # scalp morph, scale or detached face. Reach near the ready head accessory.
 mom_left.rotation_mode='QUATERNION'
 mom_left.rotation_quaternion=shoulder_path(t)
 mom_misc[0].image=mom_misc[1];wear(f);b.context.view_layer.update()
def camera7(f):
 eye=toW((1.455,4.75,2.16));aim=toW((-.76,4.75,1.99))
 setcam(eye,aim,11.8);cam.data.shift_x=-.036;b.context.view_layer.update()
def meta(f):
 t=e(f,389,398)*(1-e(f,414,423));head=Jm['Head'].matrix_world@V((0,-.54,.48));palm=mom_left.matrix_world@V((-.5,0,-1.43));return dict(source_frame=f,pts=f/60,actor_ids=[A['SL_actor_id'],P['SL_actor_id'],B['SL_actor_id']],actual_visible_story_role=P['SL_actor_id'],active_misc=24,approved_sunglasses_visible=all(not o.hide_render for o in glasses),visible_sunglass_meshes=sum(o.type=='MESH' and not o.hide_render for o in glasses),arm_raised_route_fraction=t,mom_root_delta=dm(P.matrix_world,mom_root),same_son_plot_state='SON_MOM',carrier='SL.CH.SON original Left Arm',prop_pin_error=(shoe.matrix_world@GRIP-pin_now()).length,first_prop_world_delta=(shoe.matrix_world.translation-base_sole.translation).length,first_prop_quaternion_delta_rad=shoe.matrix_world.to_quaternion().rotation_difference(base_sole.to_quaternion()).angle,root_max_matrix_delta=dm(A.matrix_world,base_root),brother_root_delta=dm(B.matrix_world,base_brother),screen_mom_eye=land(head),screen_mom_palm=land(palm),door_world=[list(x) for x in door.matrix_world],door_state='same hinged open door unchanged')
if __name__=='__main__':
 ff=list(range(382,424)) if MODE=='motion' else FARGS or [382,393,398,404,414,423]
 rr=[]
 for f in ff:
  pose7(f);camera7(f);rr.append(meta(f))
  S.render.filepath=str(OUT/f'f{f:05d}.png');b.ops.render.render(write_still=True)
  if f==404 and MODE=='motion':
   for im in b.data.images:
    if im.users and not im.packed_file and im.size[0]>0 and im.name not in ('Render Result','Viewer Node'):
     try:im.pack()
     except RuntimeError:pass
   S.render.filepath='//diagnostic.png';b.ops.wm.save_as_mainfile(filepath=str(OUT/'SL07_F404_reopen.blend'),compress=True)
 (OUT/'camera_contact.json').write_text(json.dumps(dict(previous_shot_approved=lock['actual_sha256'],frames=rr,approved_sunglasses_objects=[o.name for o in glasses]),indent=2))
