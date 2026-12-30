"""SL10 F552–581 source hard side-angle question, actual Brother red package."""
from pathlib import Path
import json,os,sys,math,hashlib
BASE=Path(__file__).resolve().parent;args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];MODE=args[0] if args else 'keys';FARGS=[int(x) for x in args[1:] if x.isdigit()];OUT=BASE/os.environ.get('SL10_OUT','render/SL10-RET-F');OUT.mkdir(parents=True,exist_ok=True)
lock=json.loads((BASE/'locked/SL09-RETAKE-H/APPROVAL.json').read_text());assert lock['status']=='SHOT_INTERNAL_PASS'
src=BASE/'sl09_retake_hfinalcheck.py';assert hashlib.sha256(src.read_bytes()).hexdigest()==lock['code_sha256'];os.environ['SL09_OUT']='audit/.SL10_H_prev';p={'__file__':str(src),'__name__':'locked_sl09_h'};exec(compile(src.read_text().split("\nif __name__=='__main__':",1)[0],str(src),'exec'),p)
b=p['b'];st=p['st'];S=p['S'];cam=p['cam'];V=p['V'];Q=p['Q'];M=p['M'];e=p['e'];rad=p['rad'];land=p['land'];setcam=p['setcam'];np=p['np'];home=p['home'];pivot=p['pivot'];A=p['A'];P=p['P'];B=p['B'];J=p['J'];Jm=p['Jm'];JB=p['JB'];shoe=p['shoe'];GRIP=p['GRIP'];pin_now=p['pin_now'];sole=p['sole'];strap=p['strap'];drink=p['drink'];drink_geometry=p['drink_geometry'];lounge=p['lounge'];ws=p['ws'];rel=p['rel'];p['pose9'](551);p['camera9'](551);b.context.view_layer.update();prev=json.loads((BASE/'locked/SL09-RETAKE-H/outgoing_547_551.json').read_text())['frames'][-1];dm=p['dm']
assert all(dm(o.matrix_world,prev[k])<2e-6 for o,k in [(A,'root'),(B,'brother_root'),(P,'mom_world'),(shoe,'prop_world'),(drink,'drink_world')])
# Single actual targeted licensed red manual toothbrush, rigid FBX geometry
# and original packed palette. Do not import new actor or scene.
asset=BASE/'assets/special/toothbrush/3toothbrushes.fbx';assert hashlib.sha256(asset.read_bytes()).hexdigest()=='c22e451586808d8462aff6f5e933bb54f57fc23a16cb0cc27fd31329d4f569fd';before=set(b.data.objects);b.ops.import_scene.fbx(filepath=str(asset),use_image_search=False);added=set(b.data.objects)-before;red=next(o for o in added if o.name.startswith('ToothbrushRed') and o.type=='MESH');me=red.data.copy();mw=red.matrix_world.copy();verts=[mw@v.co for v in me.vertices];cx=(min(v.x for v in verts)+max(v.x for v in verts))*.5;ym=max(v.y for v in verts);zm=max(v.z for v in verts);length=zm-min(v.z for v in verts);s=2.42/length
# Rigid proper rotation about Y 180deg, original source uniform scale, actual bristles down.
for v,w in zip(me.vertices,verts):v.co=V((-.20-(w.x-cx)*s,-.06+(w.y-ym)*s,.15+(zm-w.z)*s))
me.update();brush=st.empty('SL.PROP.BROTHER_NEW_BRUSH_PACKAGE');brush['asset_source']='Hoplite Game Dev CC0 original red FBX, single mesh';brush['SL_prop_id']='SL.PROP.BROTHER_NEW_BRUSH';brush.rotation_mode='QUATERNION';handle=b.data.objects.new('Licensed red manual toothbrush | Hoplite CC0',me);S.collection.objects.link(handle);handle.parent=brush;handle.location=(0,0,0);brush_geometry=[handle]
for o in list(added):b.data.objects.remove(o,do_unlink=True)
for im in b.data.images:
 if im.name.startswith('Gradient') and im.size[0]>0:
  im.pack()
  for m in me.materials:
   if m and m.use_nodes:
    tx=next((n for n in m.node_tree.nodes if n.type=='TEX_IMAGE'),None)
    if tx:tx.image=im;m.node_tree.nodes.active=tx
card=st.part(brush,(.06,.035,1.35),(.98,.07,2.70),'ffffff',.012,name='Self-built cream retail backing card');brush_geometry.append(card)
patch=st.part(brush,(.20,-.012,2.37),(.56,.024,.35),'3f9bd7',0,name='Self-built NEW blue print patch');brush_geometry.append(patch)
# Original simple package text, convert to real mesh for packing/geometry audit.
for label,loc,size,col in [('NEW!',(.20,-.031,2.37),.162,'ffffff'),('BRUSH',(.24,-.012,.17),.092,'d33d32')]:
 st.text(brush,loc,label,size,col);o=brush.children[-1] if brush.children[-1].type=='FONT' else b.data.objects.get(label);assert o and o.type=='FONT';b.ops.object.select_all(action='DESELECT');o.select_set(True);b.context.view_layer.objects.active=o;b.ops.object.convert(target='MESH');o=b.context.object;o.name='Self-built package print '+label;brush_geometry.append(o)
brush['carrier']='SL.CH.BROTHER original Right Arm';BGRIP=V((-.02,-.06,.32));barm=JB['Right Arm'];BPOINT=V((.5,0,-1.43))
def brush_pin():return barm.matrix_world@BPOINT
# Native timing: original face switches at hard camera cut; ask with slight
# head dip. Existing Brother brush is actually low out of shot until reveal.
camopts=json.loads((BASE/'audit/sl10_camera_fit.json').read_text());camera_option=int(os.environ.get('SL10_CAM','0'));cf=[0,[5.8,-.85,4.9],[-.3,1.9,3.5],39] if not os.environ.get('SL10_CAM') else camopts[camera_option]
startrot=Q((0,1,0),rad(-88))@Q((0,0,1),math.pi);endrot=Q((0,0,1),rad(220))@Q((0,1,0),rad(0));endarm=Q((1,0,0),rad(-80));outarm=Q((0,0,1),rad(25))@endarm
def pose10(f):
 p['pose9'](551);p['sm17'][0].image=p['sm17'][1]
 t=e(f,552,559);J['Head'].rotation_quaternion=Q((0,0,1),rad(28*t))@Q((1,0,0),rad(7*t))@J['Head'].rotation_quaternion
 v=e(f,564,572);base=barm.rotation_quaternion.copy();barm.rotation_quaternion=base.slerp(outarm,v) if f<=572 else outarm.slerp(endarm,e(f,572,575));b.context.view_layer.update();q=startrot.slerp(endrot,e(f,566,572));brush.rotation_quaternion=q;brush.location=brush_pin()-q@BGRIP;b.context.view_layer.update()
def camera10(f):
 u=e(f,552,560);eye=V(cf[1]);aim=V(cf[2]);setcam(ws(eye),ws(aim),cf[3]+3.5*u);b.context.view_layer.update()
def meta(f):
 return dict(source_frame=f,pts=f/60,actor_ids=[A['SL_actor_id'],P['SL_actor_id'],B['SL_actor_id']],active_misc=17,same_son_plot_state='SON_MOM',carrier='SL.CH.SON original Left Arm',prop_pin_error=(shoe.matrix_world@GRIP-pin_now()).length,first_prop_world_delta=dm(shoe.matrix_world,prev['prop_world']),son_root_delta=dm(A.matrix_world,prev['root']),brother_root_delta=dm(B.matrix_world,prev['brother_root']),mom_root_delta=dm(P.matrix_world,prev['mom_world']),mom_drink_delta=dm(drink.matrix_world,prev['drink_world']),brush_carrier='SL.CH.BROTHER original Right Arm',brush_pin_error=(brush.matrix_world@BGRIP-brush_pin()).length,screen_son_eye=land(J['Head'].matrix_world@V((0,-.54,.48))),screen_sole=land(shoe.location),screen_brush_bottom=land(brush.matrix_world@V((0,0,0))),screen_brush_top=land(brush.matrix_world@V((0,0,2.70))))
if __name__=='__main__':
 ff=list(range(552,582)) if MODE=='motion' else FARGS or [552,560,573,574,579,581];rr=[]
 for f in ff:
  pose10(f);camera10(f);rr.append(meta(f));S.render.filepath=str(OUT/f'f{f:05d}.png');b.ops.render.render(write_still=True)
  if f==579 and MODE=='motion':
   for im in b.data.images:
    if im.users and not im.packed_file and im.size[0]>0 and im.name not in ('Render Result','Viewer Node'):
     try:im.pack()
     except RuntimeError:pass
   S.render.filepath='//diagnostic.png';b.ops.wm.save_as_mainfile(filepath=str(OUT/'SL10_F579_reopen.blend'),compress=True)
 (OUT/'camera_contact.json').write_text(json.dumps(dict(previous_shot_approved=lock['actual_sha256'],frames=rr),indent=2))
