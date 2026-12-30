"""SL11 F582–637 actual Brother unused-brush grin, source side reverse and held same prop."""
from pathlib import Path
import os,sys,json,math,hashlib
BASE=Path(__file__).resolve().parent;args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];MODE=args[0] if args else 'keys';FARGS=[int(x) for x in args[1:] if x.isdigit()];OUT=BASE/os.environ.get('SL11_OUT','render/SL11-RET-G');OUT.mkdir(parents=True,exist_ok=True)
lock=json.loads((BASE/'locked/SL10-RETAKE-F/APPROVAL.json').read_text());assert lock['status']=='SHOT_INTERNAL_PASS';src=BASE/'sl10_retake_f.py';assert hashlib.sha256(src.read_bytes()).hexdigest()==lock['code_sha256'];os.environ['SL10_OUT']='audit/.SL11_F_prev';p={'__file__':str(src),'__name__':'locked_sl10_f'};exec(compile(src.read_text().split("\nif __name__=='__main__':",1)[0],str(src),'exec'),p)
b=p['b'];st=p['st'];S=p['S'];cam=p['cam'];V=p['V'];Q=p['Q'];M=p['M'];e=p['e'];rad=p['rad'];land=p['land'];setcam=p['setcam'];np=p['np'];home=p['home'];pivot=p['pivot'];A=p['A'];P=p['P'];B=p['B'];J=p['J'];Jm=p['Jm'];JB=p['JB'];shoe=p['shoe'];GRIP=p['GRIP'];pin_now=p['pin_now'];sole=p['sole'];strap=p['strap'];drink=p['drink'];drink_geometry=p['drink_geometry'];lounge=p['lounge'];ws=p['ws'];rel=p['rel'];brush=p['brush'];brush_geometry=p['brush_geometry'];BGRIP=p['BGRIP'];brush_pin=p['brush_pin'];barm=p['barm'];dm=p['dm'];p['pose10'](581);p['camera10'](581);b.context.view_layer.update();prev=json.loads((BASE/'locked/SL10-RETAKE-F/outgoing_577_581.json').read_text())['frames'][-1];assert all(dm(o.matrix_world,prev[k])<2e-6 for o,k in [(A,'root'),(B,'brother_root'),(P,'mom_world'),(shoe,'prop_world'),(drink,'drink_world'),(brush,'brush_world')]);base_shoe_rot=shoe.matrix_world.to_quaternion();base_brush_rot=brush.matrix_world.to_quaternion();base_son_arm=J['Left Arm'].rotation_quaternion.copy();base_barm=barm.rotation_quaternion.copy();base_free=JB['Left Arm'].rotation_quaternion.copy();base_bhead=JB['Head'].rotation_quaternion.copy()
# Genuine authorized Misc88 big teeth grin from original source. Preserve identical owner-approved head and actor.
real=p['p']['real'];setmisc=p['p']['setmisc'];real['url'][88]=str(next((BASE/'Misc').rglob('texture.0088.png')));sm88=setmisc('Brother',88)
# Extend previously off-camera side of same physical lounge, no change to already approved set/town/couch.
# Source reverse camera sees a real kitchen opening in the prior off-camera
# right wall; replace the off-camera solid with stable architectural jambs
# and lintel, not a render-hidden object. Prior visible lounge geometry fixed.
def box(n,loc,dim,col,r=.015):return st.part(lounge,loc,dim,col,r,name=n)
wood=p['p']['wood'];old=b.data.objects['Living warm right return'];assert old.parent==lounge and abs(old.location.x-7.3)<1e-4;b.data.objects.remove(old,do_unlink=True)
# Existing outer wall runs Y -5.75..5.75; source opening Y1.55..5.35.
box('Living right return long solid',(7.3,-2.10,4.65),(.25,7.30,9.3),'efe8d8',0)
box('Living right return far jamb solid',(7.3,5.55,4.65),(.25,.40,9.3),'efe8d8',0)
box('Living right source door lintel',(7.3,3.45,6.96),(.25,3.80,4.68),'f3eee2',0)
box('Living right white jamb near',(7.24,1.55,2.32),(.34,.13,4.64),'fcfaf2',0)
box('Living right white jamb far',(7.24,5.35,2.32),(.34,.13,4.64),'fcfaf2',0)
box('Living right white doorway top',(7.24,3.45,4.68),(.34,3.80,.14),'fcfaf2',0)
box('Living rear warm solid wall',(0,-5.80,4.65),(14.7,.25,9.3),'f4efe3',0)
# One communicating dining room. Wood desk/table and cream walls authored.
wood('Kitchen connected extension oak floor',(10.30,3.45,-.12),(6.35,4.8,.22),.012)
box('Kitchen far ivory wall',(13.48,3.45,4.65),(.23,4.8,9.3),'f8f4e8',0)
box('Kitchen warm near return',(10.3,1.03,4.65),(6.35,.22,9.3),'f6f2e8',0)
box('Kitchen warm far return',(10.3,5.88,4.65),(6.35,.22,9.3),'f6f2e8',0)
box('Kitchen cream lower cabinet',(12.76,3.45,.87),(.92,4.3,1.74),'fcfaf1',.02)
box('Kitchen dark counter strip',(12.76,3.45,1.78),(1.1,4.45,.13),'303b41',.01)
for y in (1.85,3.02,4.19,5.36):box('Kitchen cabinet seam '+str(y),(12.28,y,.85),(.02,.025,1.5),'ddd8ce',0)
box('Kitchen source white window surround',(13.34,4.65,3.85),(.08,2.2,2.18),'fafaf3',0)
box('Kitchen source blue inner window',(13.282,4.65,3.85),(.025,2.03,2.00),'7eb7d4',0)
wood('Kitchen dining table top',(10.3,4.45,1.65),(1.7,3.1,.17),.035)
for x in (9.66,10.94):
 for y in (3.18,5.72):wood('Kitchen dining table leg '+str(x)+' '+str(y),(x,y,.78),(.17,.17,1.52),.014)
# Source uses actual body-supported seated Brother, same original brush front exposed by reverse camera.
# Default camera candidate source-facing actual B. Physical fitting/guard follows.
cf=json.loads((BASE/'audit/sl11_camera_fit_b.json').read_text())[0];startcam=V(cf[1]);aimcam=V(cf[2]);lens0=cf[3]
# Keep the exact existing package local grip at first frame. A small stock arm rise is source F592–598.
# Same Son original left blue shoe can lower into source left edge after F592, no duplicate.
end_son_arm=Q((1,0,0),rad(-90))@Q((0,0,1),rad(-10));end_barm=Q((1,0,0),rad(-110));end_free=Q((1,0,0),rad(-72));
def pose11(f):
 p['pose10'](581);sm88[0].image=sm88[1];t=e(f,582,589);u=e(f,589,598);v=e(f,589,605)
 JB['Left Arm'].rotation_quaternion=base_free.slerp(end_free,t);barm.rotation_quaternion=base_barm.slerp(end_barm,u);JB['Head'].rotation_quaternion=Q((0,0,1),rad(40-3*u))@base_bhead
 # The same card is kept upright, no reset/clone. Direct stock palm anchor.
 b.context.view_layer.update();brush.rotation_quaternion=base_brush_rot;brush.location=brush_pin()-base_brush_rot@BGRIP
 # Original Son arm/sole lowers from exact previous source pose in time for next throw setup.
 J['Left Arm'].rotation_quaternion=base_son_arm.slerp(end_son_arm,v);b.context.view_layer.update()
 q0=J['Left Arm'].matrix_world.to_quaternion()@rel;q=q0.slerp(base_shoe_rot,.38*(1-v)) if f>582 else base_shoe_rot
 if v==0:q=base_shoe_rot
 shoe.location=pin_now()-q@GRIP;shoe.rotation_euler=q.to_euler();b.context.view_layer.update()
def camera11(f):
 t=e(f,582,598);eye=startcam+V((0,0,.04*t));aim=aimcam+V((.10*t,0,.18*t));setcam(ws(eye),ws(aim),lens0+1.0*t);b.context.view_layer.update()
def meta(f):
 return dict(source_frame=f,pts=f/60,actor_ids=[A['SL_actor_id'],P['SL_actor_id'],B['SL_actor_id']],active_brother_misc=88,active_son_misc=17,same_son_plot_state='SON_MOM',carrier='SL.CH.SON original Left Arm',prop_pin_error=(shoe.matrix_world@GRIP-pin_now()).length,first_prop_world_delta=dm(shoe.matrix_world,prev['prop_world']),son_root_delta=dm(A.matrix_world,prev['root']),brother_root_delta=dm(B.matrix_world,prev['brother_root']),mom_root_delta=dm(P.matrix_world,prev['mom_world']),mom_drink_delta=dm(drink.matrix_world,prev['drink_world']),brush_carrier='SL.CH.BROTHER original Right Arm',brush_pin_error=(brush.matrix_world@BGRIP-brush_pin()).length,first_brush_world_delta=dm(brush.matrix_world,prev['brush_world']),screen_brother_eye=land(JB['Head'].matrix_world@V((0,-.54,.48))),screen_sole=land(shoe.location),screen_brush_bottom=land(brush.matrix_world@V((0,0,0))),screen_brush_top=land(brush.matrix_world@V((0,0,2.70))))
if __name__=='__main__':
 ff=list(range(582,638)) if MODE=='motion' else FARGS or [582,589,592,598,617,637];rr=[]
 for f in ff:
  pose11(f);camera11(f);rr.append(meta(f));S.render.filepath=str(OUT/f'f{f:05d}.png');b.ops.render.render(write_still=True)
  if f==617 and MODE=='motion':
   for im in b.data.images:
    if im.users and not im.packed_file and im.size[0]>0 and im.name not in ('Render Result','Viewer Node'):
     try:im.pack()
     except RuntimeError:pass
   S.render.filepath='//diagnostic.png';b.ops.wm.save_as_mainfile(filepath=str(OUT/'SL11_F617_reopen.blend'),compress=True)
 (OUT/'camera_contact.json').write_text(json.dumps(dict(previous_shot_approved=lock['actual_sha256'],frames=rr),indent=2))
