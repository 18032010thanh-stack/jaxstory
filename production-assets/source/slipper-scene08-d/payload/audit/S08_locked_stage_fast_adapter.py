"""Optional production startup from an already QA-verified actual packed
S07-H retained F2520 source pose, proven same actual pixels/world as F2550.
No source pixels embedded, no canonical original body changes, no new
third-party assets. This avoids replaying all earlier scene construction.
"""
from pathlib import Path
import bpy as b,json,hashlib,math,importlib.util,numpy as np,os
from mathutils import Vector as V,Quaternion as Q,Matrix as M
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parents[1];lk=json.loads((P/'locked/SCENE07_APPROVAL.json').read_text());assert lk['status']=='INDEPENDENT_PROVISIONAL_SCENE_PICTURE_PHYSICS_PASS'
h=lambda x:hashlib.sha256(Path(x).read_bytes()).hexdigest();packed=Path(os.environ['SLIPPER_S07_OUTGOING_RUNTIME']);assert h(packed)==os.environ['SLIPPER_S07_OUTGOING_RUNTIME_SHA256'];proof=json.loads((P/'audit/H_OUTGOING_F2520_RUNTIME.json').read_text());assert proof['original_retained_G_packed_sha256']=='03f742ee14f4ea1e4c6c04d199c7285d391fe048b15cd368f056a70898ba878d' and proof['same_actual_RGB'] and os.environ['SLIPPER_S07_OUTGOING_RUNTIME_RGB_SHA256']==proof['accepted_H_F2520_RGB_sha256'];assert h(P/lk['outgoing_state'])==lk['outgoing_state_sha256'];outgoing=json.loads((P/lk['outgoing_state']).read_text())['frames'][-1]
b.ops.wm.open_mainfile(filepath=str(packed),load_ui=False,use_scripts=False);S=b.context.scene;cam=S.camera;C=S.collection;SL_FILE=P/'lighting/S07_balanced_daylight.sl';SL_NAME=SL_FILE.name;b.context.preferences.studio_lights.load(str(SL_FILE),'STUDIO');b.context.preferences.filepaths.save_version=0;assert not b.data.libraries
sp=importlib.util.spec_from_file_location('approved_stage',Path(os.environ['JAX_STORYTIME_REPO'])/'scripts/stage.py');st=importlib.util.module_from_spec(sp);sp.loader.exec_module(st);st.S=S;st.C=C;st.cam=cam;st.cache={};st.mc={m.name:m for m in b.data.materials if len(m.name)==6};st.A=b.data.objects['DAD | R6'];
H=b.data.objects['S07 actual main family home'];DX=4.4;FLOOR=-.005;SUP=-.003;A=b.data.objects['Son'];J={k:b.data.objects['Son '+k] for k in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')};shoe=b.data.objects['Hero blue slipper / one cleaned sourced primitive'];sole=b.data.objects['Slipper sole'];strap=b.data.objects['Slipper strap'];medal=b.data.objects['SL.PROP.REAL_RED_AWARD_MEDAL'];mg=b.data.objects['S06 actual licensed Mint loop/red-gold medal'];hinge=b.data.objects['S07 original wide main door actual inward hinge'];hingeR=b.data.objects['S07 exact right inward hinge of broad family entrance'];entry_floor=b.data.objects['S07 original style oak main entry floor'];porch=b.data.objects['S07 actual broad pale porch'];grass=[o for o in H.children_recursive if o.type=='MESH' and any(k in o.name for k in ('S07 self-built grassy verge','S07 actual front lawn','S07 true visible foreground lawn continuation'))];assert len(grass)==4;zero=Q((1,0,0),0);GRIP=V((.175,0,.142));rad=math.radians
mat=lambda o:[list(r) for r in o.matrix_world]
def md(a,z):return max(abs(a[i][j]-z[i][j]) for i in range(4) for j in range(4))
assert md(A.matrix_world,outgoing['son_world'])<1e-6 and md(shoe.matrix_world,outgoing['sole_world'])<1e-6 and md(medal.matrix_world,outgoing['medal_world'])<1e-6 and md(b.data.objects['DAD | R6'].matrix_world,outgoing['dad_world'])<1e-6;assert all(md(o.matrix_basis,outgoing['son_joints'][k])<1e-6 for k,o in J.items());assert all(md(o.matrix_basis,outgoing['dad_joints'][k])<1e-6 for k,o in b.data.objects['DAD | R6'].pose.bones.items());assert md(cam.matrix_world,outgoing['camera_world'])<1e-6 and abs(cam.data.lens-outgoing['camera_lens'])<1e-6
pin_local=J['Left Arm'].matrix_world.inverted_safe()@(shoe.matrix_world@GRIP);catchArm=J['Left Arm'].rotation_quaternion.copy();carryLocal=J['Left Arm'].matrix_world.to_quaternion().inverted()@shoe.matrix_world.to_quaternion();awardLocal=shoe.matrix_world.inverted_safe()@medal.matrix_world
assert shoe.parent is None and shoe['carrier']=='SL.CH.SON original Left Arm';blue=sole.data.materials[0];blues=strap.data.materials[0];mint=b.data.materials.get('9adad1') or st.color('9adad1');mints=b.data.materials.get('a8dbd0') or st.color('a8dbd0');real={'url':{}}
def geom_sig(o):return hashlib.sha256(json.dumps([o.name,o.parent.name if o.parent else '',o.parent_bone,[list(v.co) for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons],list(o.location),list(o.scale)],separators=(',',':')).encode()).hexdigest()
def setmisc(actor,k):
 hd=b.data.objects[actor+' | Head'];node=hd.active_material.node_tree.nodes.active;skin=np.array(hd.active_material.diffuse_color[:3],dtype=np.float32);src=b.data.images.load(real['url'][k],check_existing=False);src.scale(384,384);px=np.empty(384*384*4,dtype=np.float32);src.pixels.foreach_get(px);b.data.images.remove(src);rgba=px.reshape((-1,4));alpha=rgba[:,3:4].copy();rgba[:,:3]=rgba[:,:3]*alpha+skin*(1-alpha);rgba[:,3]=1;im=b.data.images.new(actor+' Authentic Misc '+str(k),384,384,float_buffer=True);im.pixels.foreach_set(rgba.ravel());im.update();im.pack();node.image=im;return node,im
def pin_now():return J['Left Arm'].matrix_world@pin_local
def arm(o,q):o.rotation_mode='QUATERNION';o.rotation_quaternion=q
def hide(o,v):o.hide_render=v;o.hide_viewport=v
def setshoe(pos,q):shoe.rotation_mode='XYZ';shoe.location=pos;shoe.rotation_euler=q.to_euler()
def hold_same():
 q=J['Left Arm'].matrix_world.to_quaternion()@carryLocal;setshoe(pin_now()-q@GRIP,q);shoe['carrier']='SL.CH.SON original Left Arm';b.context.view_layer.update();medal.matrix_world=shoe.matrix_world@awardLocal;medal['carrier']='same unique sole rigid red-gold medal link';b.context.view_layer.update()
def set_same(pos,q,carrier):
 setshoe(pos,q);shoe['carrier']=carrier;b.context.view_layer.update();medal.matrix_world=shoe.matrix_world@awardLocal;medal['carrier']='same unique sole rigid red-gold medal link';b.context.view_layer.update()
def e(f,a,z):u=max(0,min(1,(f-a)/(z-a)));return u*u*(3-2*u)
def land(p):a=world_to_camera_view(S,cam,V(p));return [round(float(a.x),5),round(1-float(a.y),5),round(float(a.z),5)]
def setcam(eye,aim,lens):cam.location=eye;cam.rotation_mode='XYZ';cam.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.shift_x=0;cam.data.shift_y=0
def w7(p):return H.matrix_world@V(p)
def cv(parent,eye,aim,lens,clip=30,shadows=False,color=(.78,.73,.62)):
 cam.data.clip_end=clip;S.display.shading.light='STUDIO';S.display.shading.show_cavity=True;S.display.shading.cavity_type='BOTH';S.display.shading.curvature_ridge_factor=.68;S.display.shading.curvature_valley_factor=.62;S.display.shading.studio_light=SL_NAME;S.display.shading.show_shadows=shadows;S.world.color=color;setcam(parent.matrix_world@V(eye),parent.matrix_world@V(aim),lens);b.context.view_layer.update()
def box(parent,n,p0,d,c,r=.018,style='box'):return st.part(parent,p0,d,c,r,style,n)
def place_rest(o,geo,parent,loc,rz=0,top=SUP):
 o.parent=parent;o.rotation_mode='QUATERNION';o.rotation_quaternion=Q((0,0,1),rz);o.location=loc;b.context.view_layer.update();mn=min((m.matrix_world@v.co).z for m in geo for v in m.data.vertices);o.location.z+=top-mn;b.context.view_layer.update()
shoes=[(b.data.objects[n],[o for o in b.data.objects[n].children_recursive if o.type=='MESH']) for n in ('SL.PROP.REMOVED_DAD_SHOE_L','SL.PROP.REMOVED_DAD_SHOE_R')];marks=[o for o in H.children_recursive if o.name.startswith('S07 actual muddy footprint from true support ')];removedMud=[o for o in H.children_recursive if o.name.startswith('S07 real brown mud oval under removed shoe ')];panels=[]
for iz in range(6):
 for ix in range(6):
  o=b.data.objects[f'S07 actual removable wall tile {ix} {iz}'];panels.append((o,o.location.copy(),ix,iz))
assert len(panels)==36 and len(marks)==3 and len(removedMud)==2
# Already loaded packed actual same F2550 world state; only accept that source
# endpoint. The full original S07-H recipe remains immutable replay source.
def pose_scene(f):assert f==2550
def camera_scene(f):assert f==2550
assert all(md(x.matrix_world,z)<1e-6 for x,z in ((shoe,outgoing['sole_world']),(medal,outgoing['medal_world'])))
print('S08 verified packed exact locked outgoing source world, same original Tank and Son rig, sole/award, full prior stage',h(packed),flush=True)
