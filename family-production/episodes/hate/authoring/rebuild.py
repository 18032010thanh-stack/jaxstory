"""Private, immutable-source optical revision. True native authoring only; no RGB/render calls."""
from pathlib import Path
import bpy as b,numpy as np,os,json,math,hashlib
from mathutils import Vector as V, Quaternion as Q, Matrix as M
q=Path(__import__('os').environ['FAMILY_EPISODE_WORK']).resolve();s=b.context.scene;dg=b.context.evaluated_depsgraph_get();ds=q/'S01';auth=json.loads((ds/'inventory.json').read_bytes());prev=hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest();assert {'Dad','Redhead'}==set(auth['actors']) and len(s.timeline_markers)==5 and s.frame_end==191 and all(s.objects.get(n) for n in ['DAD | R6','Right Hand | sculpt','R6 | Head','Redhead | Torso','Dad chair support cushion','Anonymous profile display'])
def stu(n):
 return s.objects[n]
def material(n,color):
 m=b.data.materials.new(n);m.diffuse_color=(*color,1);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*color,1);return m
def reg(o,asset,cat,actual):
 auth['art'][o.name]={'asset_id':asset,'category':cat,'collision_check':actual}
 if not actual:auth['art'][o.name]['noncontact_reason']='Face of a native physical display, animated graphic plate, or nonstructural decoration, not a support/collider.'
 return o
def mesh(n,v,t,mt,asset,cat,actual):
 me=b.data.meshes.new(n);me.from_pydata(v,[],t);me.update();o=b.data.objects.new(n,me);s.collection.objects.link(o);me.materials.append(mt);return reg(o,asset,cat,actual)
def box(n,pos,size,mt,asset='home-shell',cat='set',act=True):
 x,y,z=[u/2 for u in size];o=mesh(n,[(i*x,j*y,k*z)for k in(-1,1)for j in(-1,1)for i in(-1,1)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],mt,asset,cat,act);o.location=pos;return o
def visible(o,a,e):
 for ff,v in [(1,a!=1),(a,False),(e+1,True)]:
  o.hide_render=v;o.keyframe_insert('hide_render',frame=ff)
 for fc in o.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
RED=material('R9 tomato',(.8,.036,.014));ORG=material('R9 orange',(.94,.209,.007));PUR=material('R9 purple',(.33,.02,.43));CRE=material('R9 real plaster',(.91,.83,.70));MINT=material('R9 south mint',(.37,.57,.44));WH=material('R9 true cream',(.98,.94,.86));GOLD=material('R9 gold',(.96,.66,.075));BLACK=material('R9 profile ink',(.046,.075,.134));SL=material('R9 profile slate',(.22,.29,.38))
box('Continuous cream ceiling',(0,-14,11.48),(90,89,.22),CRE);box('South reverse wall',(0,-47,5.65),(89,.32,11.45),MINT);box('Additional western wall',(-34,-12,5.65),(.3,71,11.45),MINT);box('Additional eastern wall',(34,-12,5.65),(.3,71,11.45),MINT);box('Underfloor margin',(0,-15,-.55),(89,90,.34),stu('Oak floor under family').active_material);box('Distant northern close wall',(0,21,5.66),(89,.26,11.45),MINT)
# Genuinely seated father; the exact original nine-bone rig, hands, skin and garment are never scaled.
a=stu('DAD | R6');s.frame_set(1)
for n,ry in [('Left Leg',-3),('Right Leg',4)]:
 pb=a.pose.bones[n];u=pb.bone.matrix_local.to_quaternion();rest=u.inverted()@Q((0,1,0),math.radians(ry))@Q((1,0,0),math.radians(-70))@u
 fs={1,191}|{int(k.co[0])for fc in a.animation_data.action.fcurves if 'pose.bones["'+n+'"]' in fc.data_path for k in fc.keyframe_points}
 for f in fs:pb.rotation_mode='QUATERNION';pb.rotation_quaternion=rest;pb.keyframe_insert('rotation_quaternion',frame=f)
s.frame_set(1);b.context.view_layer.update();right=stu('Right Leg | sculpt').evaluated_get(dg);h=min((right.matrix_world@v.co).z for v in right.data.vertices);assert 1.7<h<1.95,h;a.location.z-=h
seat=stu('Dad chair support cushion');seat.location.z-=h;stu('Chair curved back').location.z-=h
for o in s.objects:
 if o.name.startswith('Chair ash leg'):
  o.scale.z*=((seat.location.z-.17)/(seat.location.z+h-.17));o.location.z=(seat.location.z-.17)/2.
drop=.70
for n in ['Desk actual desktop','Tracked monitor','Tracked anonymous-profile','Tracked keyboard']:stu(n).location.z-=drop
for o in s.objects:
 if o.name.startswith('Desk support'):
  H=o.dimensions.z-drop;o.scale.z*=H/o.dimensions.z;o.location.z=H/2
dt=stu('Desk actual desktop');vx=dt.data.vertices;mn=min(v.co.x for v in vx);my=min(v.co.y for v in vx)
for v in vx:
 if abs(v.co.x-mn)<.00001:v.co.x-=1.55/dt.scale.x
 elif v.co.x>0:v.co.x+=2.35/dt.scale.x
 if abs(v.co.y-my)<.00001:v.co.y-=5.34/dt.scale.y
stu('Tracked keyboard').location.x+=.86
for x in (-1.49,7.72):box('Front desk foot '+str(x),(x,-10.30,(4.02-drop)/2),(.22,.23,4.02-drop),stu('Desk support').active_material,'workdesk','prop',True)
kid=stu('Redhead');kid.location+=V((.42,-4.35,0));b.context.view_layer.update()
# Rotate a true licensed monitor on its stand. Mesh, deliberate front display and three lines share the same rotation.
piv=V((5.15,-4.55,4.25-drop));T=M.Translation(piv)@M.Rotation(.76,4,'Z')@M.Diagonal(V((1.30,1.13,1.30,1)))@M.Translation(-piv)
for n in ['Kenney monitor','Anonymous profile display']:
 o=stu(n);o.matrix_world=T@o.matrix_world
for o in s.objects:
 if o.name.startswith(('Heckle','Profile line')):
  o.animation_data_clear();o.hide_render=True;o.hide_viewport=True
# Real pointing from the father on the reverse, protected outside the shot.
for n in ['Right Arm','Right Hand']:
 pb=a.pose.bones[n];qs={}
 for f in [55,87]:s.frame_set(f);qs[f]=pb.rotation_quaternion.copy()
 for f in [55,87]:pb.rotation_quaternion=qs[f];pb.keyframe_insert('rotation_quaternion',frame=f)
for f,dd in [(56,0),(64,-3),(77,1),(86,0)]:
 for n,angle in [('Right Arm',(-79+dd,22,14)),('Right Hand',(-7,12,19))]:
  pb=a.pose.bones[n];u=pb.bone.matrix_local.to_quaternion();x,y,z=map(math.radians,angle);pb.rotation_quaternion=u.inverted()@Q((0,0,1),z)@Q((0,1,0),y)@Q((1,0,0),x)@u;pb.keyframe_insert('rotation_quaternion',frame=f)
poses=[(1.34,-22.42,6.5,-.126,-.094,39),(-10.85,3.08,6.5,2.01,-.105,63),(6.2,-3.60,9.2,-.90,-.60,18),(-3.16,-10.16,7.3,.177,-.2,32),(-2.27,-11.56,5.0,.088,-.01,63)]
if (q/'camera-poses.json').is_file():poses=json.loads((q/'camera-poses.json').read_bytes())
marks=sorted(s.timeline_markers,key=lambda m:m.frame);ends=[m.frame for m in marks[1:]]+[192]
for ci,(mark,pp)in enumerate(zip(marks,poses)):
 cx,cy,cz,yaw,pitch,L=pp;cam=mark.camera;cam.animation_data_clear();cam.data.lens=L
 for f,u in [(mark.frame,-.5),(ends[ci]-1,.5)]:
  ya=yaw+.004*u;pa=pitch+.004*u;cam.location=(cx+.12*u,cy+.15*u,cz+.025*u);fw=V((math.sin(ya)*math.cos(pa),math.cos(ya)*math.cos(pa),math.sin(pa)));cam.rotation_mode='QUATERNION';cam.rotation_quaternion=fw.to_track_quat('-Z','Y');cam.keyframe_insert('rotation_quaternion',frame=f);cam.keyframe_insert('location',frame=f)
fontpath=Path(__file__).resolve().parents[1]/'props'/'DejaVuSans-Bold.ttf'
font_sha='a4c5bc453ca281d90ea079e596da7ae0dfeb5777497c29ec254e76d97ff6f890'
assert fontpath.stat().st_size==708920 and hashlib.sha256(fontpath.read_bytes()).hexdigest()==font_sha,'portable shaping font changed'
fnt=b.data.fonts.load(str(fontpath),check_existing=False);fnt.pack()
assert fnt.packed_file and hashlib.sha256(bytes(fnt.packed_file.data)).hexdigest()==font_sha,'native font loader read different bytes'
def ink(n,txt,mat):
 c=b.data.curves.new(n,'FONT');c.body=txt;c.font=fnt;c.align_x='CENTER';c.align_y='CENTER';c.resolution_u=8;c.fill_mode='BOTH';ob=b.data.objects.new(n+' shaping',c);s.collection.objects.link(ob);b.context.view_layer.update();e=ob.evaluated_get(dg);m=b.data.meshes.new_from_object(e,depsgraph=dg);assert len(m.vertices)>0 and len(m.polygons)>0,n
 for v in m.vertices:pass
 bb=np.array([tuple(v.co)for v in m.vertices]);C=(bb.max(0)+bb.min(0))*.5
 for v in m.vertices:v.co-=V(C)
 o=b.data.objects.new(n,m);s.collection.objects.link(o);o.data.materials.append(mat);o['story_text']=txt;b.data.objects.remove(ob,do_unlink=True);return reg(o,'comment-ui','effect',False)
def plate(n,w,h,mt):
 r=min(w*.13,h*.32);v=[]
 for x,y,ang in [(w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)]:
  for i in range(9):
   a=math.radians(ang+90*i/8);v.append((x+r*math.cos(a),y+r*math.sin(a),0))
 return mesh(n,v,[list(range(len(v)))],mt,'comment-ui','effect',False)
face=T@M.Translation((5.15,-4.025,5.835-drop))@M.Rotation(math.pi,4,'Z')@M.Rotation(math.pi/2,4,'X')
for n,st,zz,mt in [('name','NAME: ???',.43,WH),('face','FACE: ???',-.02,WH),('friends','FRIENDS: 0',-.46,GOLD)]:
 o=ink('Profile actual '+n,st,mt);bb=np.array([v.co[:]for v in o.data.vertices]);w,h0=np.ptp(bb,axis=0)[:2];sf=min(1.91/w,.25/h0);o.matrix_world=face@M.Translation((.60,zz,.012))@M.Diagonal(V((sf,sf,sf,1)));visible(o,56,86)
for n,xx,zz,rx,rz,de,mt in [('disk',-.94,0,.55,.55,.009,SL),('head',-.94,.15,.177,.201,.014,BLACK),('shoulders',-.94,-.185,.34,.21,.016,BLACK)]:
 o=mesh('Anonymous silhouette '+n,[(rx*math.cos(i*2*math.pi/48),rz*math.sin(i*2*math.pi/48),0)for i in range(48)],[list(range(48))],mt,'comment-ui','effect',False);o.matrix_world=face@M.Translation((xx,zz,de));visible(o,56,86)
def bub(n,ci,st,x,y,sw,sh,ang,mt,a,e):
 cam=marks[ci].camera;dep=.86;ww=18*dep/cam.data.lens;hh=32*dep/cam.data.lens;W,H=sw*ww,sh*hh;xy=V(((x-.5)*ww,(.5-y)*hh,-dep));o=plate(n+' bubble',W,H,mt);o2=ink(n+' words',st,WH);bb=np.array([v.co[:]for v in o2.data.vertices]);wd,ht=np.ptp(bb,axis=0)[:2];o2.scale=(W*.86/wd,H*.50/ht,1);o3=mesh(n+' tail',[(-W*.14,-H*.47,0),(W*.025,-H*.47,0),(-W*.085,-H*.79,0)],[(0,1,2)],mt,'comment-ui','effect',False)
 for ob,z in [(o,0),(o2,.00028),(o3,.00005)]:
  ob.parent=cam;ob.location=xy+V((0,0,z));ob.rotation_euler.z=math.radians(ang);visible(ob,a,e)
for d0 in [('Opening orange',0,'SO FAKE',.80,.22,.48,.091,-44,ORG,5,55),('Opening boo',0,'BOOO!',.80,.36,.27,.066,26,RED,13,55),('Opening side',0,'LOL',1.025,.36,.22,.066,17,PUR,18,55),('Reaction left',2,'LOL',.08,.424,.21,.078,1,PUR,87,118),('Reaction middle',2,'BOOO!',.441,.297,.47,.095,-12,RED,87,118),('Reaction right',2,'HA HA HA',.85,.210,.64,.105,-54,RED,87,118),('Real allegation',3,'PILLOWS',.435,.478,.87,.178,-5,RED,121,151)]:bub(*d0)
s.frame_set(1);b.context.view_layer.update();e=stu('Right Leg | sculpt').evaluated_get(dg);c=min((e.matrix_world@v.co for v in e.data.vertices),key=lambda pp:pp.z);c.z+=.0001;local=e.matrix_world.inverted()@c
for pr in auth['support_probes']:
 if pr['id']=='dad-r':pr['local_point']=list(local)
(ds/'inventory.json').write_text(json.dumps(auth,ensure_ascii=False,indent=1));b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(ds/'native.blend'),compress=True,relative_remap=False);print('Native authoring only; actor',list(kid.location),'seat drop',h,'newsha',hashlib.sha256((ds/'native.blend').read_bytes()).hexdigest())
