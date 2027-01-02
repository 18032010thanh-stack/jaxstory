"""Source-specific R2 S06 house boundaries, REAL blanket coverage at chin height, and separate focal source views. No rendering."""
import bpy as b,sys,math,json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as camproj
from pathlib import Path
s=b.context.scene;o=s.objects;t=b.context.view_layer;c=s.camera;J=Path(sys.argv[-1]);J.mkdir(exist_ok=True,parents=True)
def key(n,i,f,v):setattr(n,i,v);n.keyframe_insert(i,frame=f)
def box(n,center,sz,m):
 v=[tuple(q*D*.5 for q,D in zip((a,yy,z),sz))for a in[-1,1] for yy in [-1,1] for z in [-1,1]];me=b.data.meshes.new(n+'mesh');me.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);me.update();z=b.data.objects.new(n,me);s.collection.objects.link(z);z.location=center;me.materials.append(b.data.materials[m]);return z
# The source is an actual living room, with pale upper green wall and differently lit outdoor window beyond parents. No black world holes or fake background plates.
# Existing large rear window cutout remains open from head to sill so four genuine neighbors can still be seen.
box('continuous living upper green field',(31,7.80,13.5),(28,.34,8.0),'mint')
box('living-room pale ceiling',(31,-8.5,17.48),(28.2,34.,.26),'cream')
for x in [17.1,44.9]:box('living side return '+str(x),(x,-8.2,8.75),(.25,32.5,17.5),'mint')
for x in [19.1,42.9]:box('living side rear seam '+str(x),(x,7.8,5.25),(4.5,.34,10.5),'mint')
box('living full connected plinth',(31,-8.3,-.20),(28.5,34.4,.24),'oak')
box('pale blue far backyard',(31,16.10,9.50),(40,.30,19.4),'sky');box('lit garden lower siding',(31,15.8,2.20),(40,.09,4.4),'mint')
# Fit top blanket over Dad's large canonical bare torso while preserving head, wrist and ringing cue. Color/textures stay from original authorized scene kit.
stack=o['Dad couch stack ANCHOR'];stack.scale.z=1.74;stack.scale.x=1.16;stack.scale.y=1.17
# Source board is genuinely hand held, but not cut in half at its left side. It is left of Dad while his face is at right.
def shift(f,target,uv):
 t.update();base=c.data.shift_x,c.data.shift_y;c.data.shift_x=0;c.data.shift_y=0;t.update();a=camproj(s,c,target);c.data.shift_x=.025;c.data.shift_y=.025;t.update();b0=camproj(s,c,target);key(c.data,'shift_x',f,(uv[0]-a.x)*.025/(b0.x-a.x));key(c.data,'shift_y',f,(1-uv[1]-a.y)*.025/(b0.y-a.y))
for n in range(1041,1207):
 f=n-1040;s.frame_set(f)
 if 1117<=n<1201:
  z=o['Dad sign hand anchor'];e=z.rotation_euler.copy();e.y=math.radians(-8 if n<1147 else -6);key(z,'rotation_euler',f,e)
 if 1117<=n<1147:
  p=o['R6 | Head'].matrix_world.translation.copy();shift(f,p,(.705,.552))
 elif 1147<=n<1201:
  for nm in ['Redhead','Mom']:
   z=o[nm];p=z.location.copy();p.y-=4.15;p.x=31.+(p.x-31.)*.71;key(z,'location',f,p)
  t.update();h=o['Mom | Head'].matrix_world.translation.copy();shift(f,h,(.80,.64))
 elif n<1117:
  h=o['R6 | Head'].matrix_world.translation.copy();shift(f,h,(.49,.469))
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(J/'native.blend'),compress=True)
