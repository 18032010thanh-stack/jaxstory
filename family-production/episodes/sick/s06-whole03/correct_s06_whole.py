"""Whole 166-pose SICK S06 visual staging fix after the actual GitHub pair. Keep canonical characters, their meshes and the two real sign/bell grips. Only eligible source-held foreground/wardrobe art is modified. This is pure data authoring, never a renderer."""
import bpy as b,sys,math,json
from pathlib import Path
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view as proj
s=b.context.scene;o=s.objects;dg=b.context.evaluated_depsgraph_get();vl=b.context.view_layer;c=s.camera;D=Path(sys.argv[-1]).resolve();D.mkdir(exist_ok=True,parents=True);s.frame_set(1)
def key(z,n,f,x):setattr(z,n,x);z.keyframe_insert(n,frame=f)
def geo(z):
 ob=z.evaluated_get(dg);m=ob.to_mesh();v=[ob.matrix_world@q.co for q in m.vertices];ff=[tuple(q.vertices)for q in m.polygons];ob.to_mesh_clear();return v,ff
def camray(x,y):
 q=c.data.view_frame(scene=s);xs=[p.x for p in q];ys=[p.y for p in q];dr=Vector((min(xs)+x*(max(xs)-min(xs)),max(ys)-y*(max(ys)-min(ys)),q[0].z));return (c.matrix_world.to_quaternion()@dr).normalized()
def ua(v):
 q=proj(s,c,v);return (q.x,1-q.y)
def lin(n):v=n/255;return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def pigment(m,color,balance):
 # Lift only original self-built scenery/own prop colors, not any protected cast material.
 m.use_nodes=True;t=m.node_tree;out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL'and n.is_active_output);pri=t.nodes.get('Principled BSDF')
 if not pri or not out.inputs['Surface'].is_linked:return
 old=out.inputs['Surface'].links[0].from_socket; emit=t.nodes.new('ShaderNodeEmission');emit.name='SICK original source room diffuse tint';co=tuple(lin(x)for x in color)+(1,);emit.inputs['Color'].default_value=co;emit.inputs['Strength'].default_value=.96;pri.inputs['Base Color'].default_value=co;mix=t.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=balance;t.links.new(old,mix.inputs[1]);t.links.new(emit.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],out.inputs['Surface'])
keyLight=o['living key'];keyLight.data.energy=330;keyLight.data.size=8;keyLight.location=(26,-5.1,10);keyLight.rotation_euler=(Vector((31,1.8,5))-keyLight.location).to_track_quat('-Z','Y').to_euler();g=o['garden daylight'];g.data.energy=460;g.data.size=8
new=b.data.lights.new('Front portrait source softbox','AREA');new.energy=625;new.shape='DISK';new.size=8.5;light=b.data.objects.new('Front portrait source softbox',new);s.collection.objects.link(light);light.location=(31,-14.2,8.8);light.rotation_euler=(Vector((31,-2.3,4.9))-light.location).to_track_quat('-Z','Y').to_euler()
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.80,.85,.86,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.72
# Reuse and recolor actual original individual room materials; no full-screen color plane.
done=set()
def tint(obj,col,mix):
 for slot in obj.material_slots:
  m=slot.material
  if m and m not in done:pigment(m,col,mix);done.add(m)
for z in o:
 n=z.name.lower()
 if z.type!='MESH':continue
 if n.startswith(('green living','living high header','living side return','living wall extension','mint panel','above original window','living back wall')):tint(z,(207,226,156),.83)
 if n.startswith(('pale blue far backyard','garden wall')):tint(z,(226,236,207),.80)
 if n.startswith(('curtain fold','curtain rod')):tint(z,(247,182,49),.48)
 if n=='soft ice bottle on dad':tint(z,(118,180,229),.48)
 if n=='ice bottle cork':tint(z,(142,201,237),.44)
 if n=='pink felt upper':tint(z,(240,124,174),.60)
# Actual compact plush fruit-like source slipper (pink front, cream lower rim, and hand behind). Make pantofle length follow X (across mother's chest).
sole=o['cream felt sole'];upp=o['pink felt upper'];sole.scale=(.53,.37,.10);upp.scale=(.48,.34,.265);upp.location=(.015,-.10,.238)
arm=o['DAD | R6'];lb=arm.pose.bones['Left Arm'];H=o['Left Hand | sculpt'];cap=o['Dad ice relief band'];sl=o['Mom holds familiar slipper'];head=o['Mom Head'];living=o['Dad couch stack ANCHOR'];guard={}
for k in range(1041,1201):
 f=k-1040;s.frame_set(f);guard[k]={'cam':c.location.copy(),'lens':c.data.lens,'sxy':(c.data.shift_x,c.data.shift_y),'stack':living.location.copy(),'arc':cap.location.copy(),'head':head.rotation_euler.copy(),'R':lb.matrix_basis.copy(),'shoe_p':sl.location.copy()}
summ=[]
for k in range(1041,1201):
 f=k-1040;s.frame_set(f);z=guard[k];zoom=k<1117
 # Increase physical camera distance over entire opening segment to reduce enormous hands, but preserve source tracking/center.
 if zoom:
  pos=z['cam'].copy();pos.y-=2.8;key(c,'location',f,pos);key(c.data,'lens',f,z['lens']*1.06);vl.update();p=o['R6 | Head'].matrix_world.translation;u,v=ua(p);kx=c.data.shift_x;ky=c.data.shift_y;c.data.shift_x=kx+.02;c.data.shift_y=ky+.02;vl.update();nu,nv=ua(p);key(c.data,'shift_x',f,kx+(.49-u)*.02/(nu-u));key(c.data,'shift_y',f,ky+(.472-v)*.02/(nv-v));vl.update()
  lb.matrix_basis=z['R'];vl.update();rw=arm.matrix_world;old=rw@lb.matrix;sh=old.translation;vx,_=geo(H);hc=sum(vx,Vector())/len(vx);v=hc-sh;eye=c.matrix_world.translation;line=camray(.035,.525);along=(sh-eye).dot(line);off=(eye+line*along-sh).length;sd=math.sqrt(max(0,v.length_squared-off*off));goal=eye+line*(along+sd*.30);q=v.rotation_difference(goal-sh);lb.matrix=rw.inverted()@Matrix.Translation(sh)@q.to_matrix().to_4x4()@Matrix.Translation(-sh)@old;lb.keyframe_insert('rotation_quaternion',frame=f);vl.update()
 # Pull the stack forward over the real foot ends, physically separating the body and front fold instead of deleting feet or overlaying an image.
 key(living,'location',f,z['stack']+Vector((0,-1.30,0)))
 # Place cold bag forward on the tilted hairline, larger fabric body; keep bottle bottom genuinely resting on the upper/front hairline.
 key(cap,'location',f,z['arc']+Vector((-.13,-.57,.37)));key(cap,'scale',f,(1.43,1.33,1.52))
 if k>=1147:
  E=z['head'].copy();E.x-=math.radians(13);E.z+=math.radians(10);key(head,'rotation_euler',f,E)
  # Surface normal toward camera + up and actual foot extends horizontally. Keep attach point close to near inner face of the original arm.
  parentM=sl.parent.matrix_world;wn=Vector((0,-.78,.62)).normalized();worldQ=wn.to_track_quat('Z','Y');sl.rotation_mode='QUATERNION';key(sl,'rotation_quaternion',f,parentM.to_quaternion().inverted()@worldQ);key(sl,'location',f,z['shoe_p']+Vector((.48,-.04,.16)))
 vl.update();summ.append([k,list(ua(o['R6 | Head'].matrix_world.translation))])
# Keep all changed values separated at source cut into independently authored dust tag.
s.frame_set(161);s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(D/'native.blend'),compress=True);(D/'whole-source-changes.json').write_text(json.dumps({'range':[1041,1206],'scene_native_work_only':True,'opening':summ,'reason':'New actual source mismatches in old GitHub pair. No image approval from these changes.'},separators=(',',':')))
