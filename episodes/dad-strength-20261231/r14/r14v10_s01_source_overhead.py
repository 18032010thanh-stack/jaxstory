import bpy as B, math,json,os
from pathlib import Path
from mathutils import Vector as V, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;D=B.data.objects['DAD | R6'];C=s.camera;gr=B.data.objects['DS.fridge grip'];brush=B.data.objects['DS.brush handle'];L=B.data.objects['R14.weak sculpt Left Hand'];R=B.data.objects['R14.weak sculpt Right Hand'];sg=B.data.objects['DS.help sign'];pb=D.pose.bones
cm={}
for o in (L,R,brush,gr):cm[o.name]=sum((v.co for v in o.data.vertices),V((0,0,0)))/len(o.data.vertices)
def centre(o):return o.matrix_world@cm[o.name]
def update():B.context.view_layer.update()
def rotate(b,world_axis,a):
 if abs(a)<1e-6:return
 axis=D.matrix_world.to_quaternion().inverted()@V(world_axis);p=b.head.copy();b.matrix=Matrix.Translation(p)@Matrix.Rotation(a,4,axis)@Matrix.Translation(-p)@b.matrix;update()
def aim(b,o,t):
 inv=D.matrix_world.inverted();p=b.head.copy();a=inv@centre(o)-p;d=inv@V(t)-p
 if a.length>.0001 and d.length>.0001:b.matrix=Matrix.Translation(p)@a.rotation_difference(d).to_matrix().to_4x4()@Matrix.Translation(-p)@b.matrix;update()
def direction(b,w):
 a=b.tail-b.head;d=D.matrix_world.to_quaternion().inverted()@V(w)
 if a.length>.001 and d.length>.001:
  p=b.head.copy();b.matrix=Matrix.Translation(p)@a.rotation_difference(d).to_matrix().to_4x4()@Matrix.Translation(-p)@b.matrix;update()
def shoulder(n):return D.matrix_world@pb[n+' Arm'].head
legs=[B.data.objects['R14.weak slim Left leg display'],B.data.objects['R14.weak slim Right leg display']]
def physical_parts(allbody=False):return [o for o in D.children_recursive if o.type=='MESH' and not o.hide_render] if allbody else legs
def floor(allbody=False):
 z=10000
 for o in physical_parts(allbody):
  m=o.matrix_world;z=min(z,min((m@v.co).z for v in o.data.vertices))
 D.location.z+=.025-z;update();return z
def smooth(u):u=min(1,max(0,u));return u*u*(3-2*u)
def start(f,loc,yaw,rootpitch=0,torlean=0,headlean=0):
 s.frame_set(f+1);D.location=loc;D.rotation_euler=(rootpitch,0,yaw)
 for n in ('Root','Torso','Head','Left Arm','Right Arm','Left Hand','Right Hand','Left Leg','Right Leg'):
  pb[n].rotation_quaternion=(1,0,0,0)
 update();fw=D.matrix_world.to_quaternion()@V((0,-1,0));flat=V((fw.x,fw.y,0)).normalized();axis=V((0,0,1)).cross(flat).normalized()
 if torlean:rotate(pb['Torso'],axis,torlean)
 if headlean:rotate(pb['Head'],axis,headlean)
 return flat,axis
def key():
 D.keyframe_insert('location',frame=s.frame_current);D.keyframe_insert('rotation_euler',frame=s.frame_current)
 for n in ('Root','Torso','Head','Left Arm','Right Arm','Left Hand','Right Hand','Left Leg','Right Leg'):
  pb[n].keyframe_insert('rotation_quaternion',frame=s.frame_current)
def exact(o):
 e=o.evaluated_get(B.context.evaluated_depsgraph_get());m=e.to_mesh();a=[e.matrix_world@v.co for v in m.vertices];f=[p.vertices[:] for p in m.polygons];e.to_mesh_clear();return a,f
def surface(a,b):
 v,_=exact(a);q,f=exact(b);tree=BVHTree.FromPolygons(q,f);return min(tree.find_nearest(p)[3] for p in v)
# Whole-scene QA V8 froze preceding motion and U outro. Only actual dark-copper hair, bath floor L, and HELP beat retake.
m=B.data.materials['SL.CH.DAD_TANK | existing Pal Hair source textile'];nt=m.node_tree;n=nt.nodes['Principled BSDF'];link=n.inputs['Base Color'].links[0];src=link.from_socket;nt.links.remove(link)
mix=nt.nodes.new('ShaderNodeMixRGB');mix.name='R14V9 source dark copper textile only';mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.47,.24,.05,1);nt.links.new(src,mix.inputs[1]);nt.links.new(mix.outputs[0],n.inputs['Base Color']);n.inputs['Roughness'].default_value=.52;n.inputs['Specular IOR Level'].default_value=.055
# Preserve already accepted wall/skin/wardrobe light. Correct ONLY actual bathroom floor material, source Y212 not 251 clipping.
o=B.data.objects['DS.floor.001'];m=o.data.materials[0].copy();m.name='R14V9 source neutral bathroom floor local';o.data.materials[0]=m;nt=m.node_tree;n=nt.nodes['Principled BSDF'];old=list(n.inputs['Base Color'].links)
mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.68,.68,.74,1)
if old:q=old[0].from_socket;nt.links.remove(old[0]);nt.links.new(q,mix.inputs[1])
else:mix.inputs[1].default_value=n.inputs['Base Color'].default_value[:]
nt.links.new(mix.outputs[0],n.inputs['Base Color']);n.inputs['Specular IOR Level'].default_value=.045;n.inputs['Roughness'].default_value=.82
# Source HELP pole on screen-left and large sign extends over main actor. Face sits in front of its actual pole.
face=B.data.objects['DS.help sign face'];letters=B.data.objects['DS.help sign letters'];face.location.x=1.33;letters.location.x=1.33;face.scale.x*=1.34;letters.scale*=1.22
tor=B.data.objects['R14.weak sculpt Torso'];fixes=[(n,B.data.objects['R14.weak sculpt '+n+' Arm'],B.data.objects['DS.weak cloth shoulder '+n+' Arm']) for n in ['Left','Right']]
def tree(o):
 v,f=exact(o);return BVHTree.FromPolygons(v,f)
def reattach(f):
 T=tree(tor)
 for n,arm,o in fixes:
  A=tree(arm);h=shoulder(n);p=A.find_nearest(h)[0];q=T.find_nearest(p)[0];delta=p-q;mid=(p+q)*.5
  if delta.length<.001:delta=V((1,0,0))
  o.matrix_world=Matrix.Translation(mid)@delta.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((.25,.25,delta.length*.5+.19,1));update();o.keyframe_insert('location',frame=f+1);o.keyframe_insert('rotation_euler',frame=f+1);o.keyframe_insert('scale',frame=f+1)
rec=[]
for f in range(168,236):
 s.frame_set(f+1);update();u=smooth((f-194)/16);legs_up=smooth((f-197)/11);raiseL=smooth((f-186)/12);raiseR=smooth((f-181)/17)
 if f>=194:
  # Source holds an angled upper back, hips/floor and lifted feet, not a flat body/sign on face.
  D.rotation_euler.x=math.radians(-65*u);update()
  for n,sgn in [('Left',-1),('Right',1)]:
   v=V((0,0,-1)).lerp(V((-.74+.06*sgn,-.46+.11*sgn,.50)),legs_up);direction(pb[n+' Leg'],v)
 # Actual left-side primary hand (source visible pole) begins lateral, then extends straight overhead.
 # Other native arm does its separate raised balancing action. No forced folded wrists at temples.
 shL,shR=shoulder('Left'),shoulder('Right')
 tL=shL+V((-3.10,-.12,.40)).lerp(V((-.12,-.04,3.80)),raiseL)
 tR=shR+V((.52,-.06,-3.16)).lerp(V((.14,-.06,3.80)),raiseR)
 if u>0:
  tL=shL+V((-.12,-.04,3.80)).lerp(V((-.10,-.35,3.80)),u);tR=shR+V((.14,-.06,3.80)).lerp(V((.10,-.35,3.80)),u)
 aim(pb['Left Arm'],L,tL);aim(pb['Right Arm'],R,tR);reattach(f)
 if f>=194:
  floor(True);update();reattach(f)
 # Source overhead sign turns almost edge-on, rotate towards the source camera horizon rather than onto the face.
 # One left palm remains exact actual pole contact (earlier source shot left-side pole); raised right arm remains separate.
 p=centre(L);g=1.23+2.0*raiseL;r=Euler((1.20*u,math.radians(-4*(1-u)),.03*u),'XYZ');sg.rotation_euler=r;sg.location=p-r.to_matrix()@V((0,0,g));sg.keyframe_insert('location',frame=f+1);sg.keyframe_insert('rotation_euler',frame=f+1);update();key()
 if f%2==0 or f in [197,235]:
  head=D.matrix_world@pb['Head'].head
  rec.append({'ordinal':f,'left_palm_pole_gap':(centre(L)-(sg.matrix_world@V((0,0,g)))).length,'left_wrist_over_head':centre(L).z-head.z,'right_wrist_over_head':centre(R).z-head.z,'feet_z':[min((o.matrix_world@v.co).z for v in o.data.vertices) for o in legs]})
 for i in range(4):
  o=B.data.objects['R14V source sweat drop '+str(i)];head=D.matrix_world@pb['Head'].head;o.location=head+V((-.47+.31*i,-.24+.10*(i%2),1.48+.45*(i%2)+.14*math.sin(f*.17+i)));o.keyframe_insert('location',frame=f+1)
s.frame_set(193);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14V10_S01.blend'),compress=True,relative_remap=False);(P/'qa/R14V10_S01_overhead_contact.json').write_text(json.dumps(rec,indent=2))
