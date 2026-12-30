"""SL06 exact approved Mom reaction at shared actual red doorway.
Same physical Son and Brother (no transfer), same room and door; opens
original slab about hinge and adds only actual self-built outdoor blue home."""
from pathlib import Path
import os,sys,json,math,hashlib
BASE=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
MODE=args[0] if args else 'keys';FARGS=[int(x) for x in args[1:] if x.isdigit()]
OUT=BASE/os.environ.get('SL06_OUT','render/SL06-RET-D');OUT.mkdir(exist_ok=True,parents=True)
lock=json.loads((BASE/'locked/SL05-RETAKE-I/APPROVAL.json').read_text());assert lock['status']=='SHOT_INTERNAL_PASS'
src=BASE/'sl05_retake_i.py';assert hashlib.sha256(src.read_bytes()).hexdigest()==lock['code_sha256']
os.environ['SL05_OUT']='audit/.SL06_I_predecessor'
p={'__file__':str(src),'__name__':'locked_predecessor_sl05'}
exec(compile(src.read_text().split("\nif __name__=='__main__':",1)[0],str(src),'exec'),p)
b=p['b'];st=p['st'];S=p['S'];cam=p['cam'];V=p['V'];Q=p['Q'];M=p['M'];e=p['e'];rad=p['rad'];land=p['land'];setcam=p['setcam'];np=p['np'];toL=p['toL'];toW=p['toW'];home=p['home'];pivot=p['pivot'];A=p['A'];P=p['P'];B=p['B'];J=p['J'];Jm=p['Jm'];JB=p['JB'];shoe=p['shoe'];GRIP=p['GRIP'];pin_now=p['pin_now'];real=p['real'];sole=p['sole'];strap=p['strap'];door=p['door'];H=p['H']
p['pose5'](342);p['camera5'](342);b.context.view_layer.update()
prev=json.loads((BASE/'locked/SL05-RETAKE-I/outgoing_338_342.json').read_text())['frames'][-1]
def dm(x,y):return max(abs(x[i][j]-y[i][j]) for i in range(4) for j in range(4))
assert dm(A.matrix_world,prev['root'])<1e-6 and dm(shoe.matrix_world,prev['prop_world'])<1e-6 and dm(B.matrix_world,prev['brother_root'])<1e-6
for n,o in J.items():assert dm(o.matrix_world,prev['joints_world'][n])<1e-6
for n,o in JB.items():assert dm(o.matrix_world,prev['brother_joints'][n])<1e-6
base_root=A.matrix_world.copy();base_brother=B.matrix_world.copy();base_sole=shoe.matrix_world.copy()
# Exact same door leaf and handle, actual hinge at left jamb. Opens outward
# into the exterior rather than clipping body, hair or interior stair.
hinge=toW((-p['door_y'],p['door_x']-1.36,p['ground_l']))
rot=M.Translation(hinge)@Q((0,0,1),rad(94)).to_matrix().to_4x4()@M.Translation(-hinge)
door_parts=[door,b.data.objects['Entrance handle backplate'],b.data.objects['Entrance handle lever']]
door_ref={o.name:o.matrix_world.copy() for o in door_parts}
for o in door_parts:o.matrix_world=rot@door_ref[o.name]
# Real self-built daytime exterior seen through the doorway. Nothing from
# source clip pixels, and no remote model downloads.
entrybox=p['entrybox'];ground_l=p['ground_l']
entrybox('Exterior green small yard',(5.0,5.65,ground_l-.013),(10.0,7.4,.038),'81b64d',0)
entrybox('Exterior pale walkway',(4.75,4.0,ground_l+.005),(3.02,4.05,.046),'ddd2ac',0)
entrybox('Neighbor blue house facade',(4.75,6.30,ground_l+4.03),(10.6,.25,8.06),'339cc8',0)
entrybox('Neighbor white base',(4.75,6.14,ground_l+.18),(10.6,.085,.36),'e9e7d6',0)
for yc in (2.22,6.9):
 entrybox('Neighbor dark glazed window '+str(yc),(yc,6.14,ground_l+3.80),(2.04,.085,3.35),'91c5d6')
 entrybox('Neighbor window dark lintel '+str(yc),(yc,6.10,ground_l+5.61),(2.43,.19,.39),'563829')
 entrybox('Neighbor window wood awning '+str(yc),(yc,5.81,ground_l+5.80),(2.59,.71,.24),'513321')
 entrybox('Neighbor glass center mullion '+str(yc),(yc,6.08,ground_l+3.80),(.095,.10,3.36),'d3e2db')
# Real Mom source reaction is separate from Son's Mom transformation. Old
# authored original hair/wardrobe kept, genuine Misc59 already packed.
mom_state=P.matrix_basis.copy()
mom_xy=V((-.76,4.75,ground_l+3*P.scale.x))
mom_yaw=rad(90)
momq=H.to_quaternion()@Q((0,0,1),mom_yaw)
def pose6(f):
 # Son's exact held object and Brother's returned state remain in scene.
 P.rotation_mode='QUATERNION';P.rotation_quaternion=momq;P.location=toW(mom_xy)
 for k,o in Jm.items():o.rotation_mode='QUATERNION';o.rotation_quaternion=Q((1,0,0),0)
 # Subtle slight head ease while smile stays identical; source deliberate hold.
 Jm['Head'].rotation_quaternion=Q((0,1,0),rad(-1.3*(1-e(f,343,352))))
 b.context.view_layer.update()
 low=min((b.data.objects['Mom | '+k].matrix_world@v.co).z for k in ('Left Leg','Right Leg') for v in b.data.objects['Mom | '+k].data.vertices)
 P.location.z+=-.005-low;b.context.view_layer.update()
def camera6(f):
 t=e(f,343,352)
 eye=toW((1.48-.025*t,4.75,2.16));aim=toW((-.76,4.75,1.70))
 setcam(eye,aim,9.8+1.6*t);b.context.view_layer.update()
def meta(f):
 head=Jm['Head'].matrix_world@V((0,-.54,.48))
 return dict(source_frame=f,pts=f/60,actor_ids=[A['SL_actor_id'],P['SL_actor_id'],B['SL_actor_id']],actual_visible_story_role=P['SL_actor_id'],active_misc=59,same_son_plot_state='SON_MOM',carrier='SL.CH.SON original Left Arm',prop_pin_error=(shoe.matrix_world@GRIP-pin_now()).length,first_prop_world_delta=(shoe.matrix_world.translation-base_sole.translation).length,first_prop_quaternion_delta_rad=shoe.matrix_world.to_quaternion().rotation_difference(base_sole.to_quaternion()).angle,root_max_matrix_delta=dm(A.matrix_world,base_root),brother_root_delta=dm(B.matrix_world,base_brother),screen_mom_eye=land(head),door_world=[list(x) for x in door.matrix_world],door_state='same slab opened outward on real hinge')
if __name__=='__main__':
 ff=list(range(343,382)) if MODE=='motion' else FARGS or [343,352,381]
 rr=[]
 for f in ff:
  pose6(f);camera6(f);rr.append(meta(f))
  S.render.filepath=str(OUT/f'f{f:05d}.png');b.ops.render.render(write_still=True)
  if f==360 and MODE=='motion':
   for im in b.data.images:
    if im.users and not im.packed_file and im.size[0]>0 and im.name not in ('Render Result','Viewer Node'):
     try:im.pack()
     except RuntimeError:pass
   S.render.filepath='//diagnostic.png';b.ops.wm.save_as_mainfile(filepath=str(OUT/'SL06_F360_reopen.blend'),compress=True)
 (OUT/'camera_contact.json').write_text(json.dumps(dict(previous_shot_approved=lock['actual_sha256'],frames=rr),indent=2))
