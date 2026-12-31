import bpy as b,math,time,os
from pathlib import Path as P
from mathutils import Vector as V
D=P(os.environ['FIDELITY_D']);S=b.context.scene;b.context.preferences.filepaths.save_version=0;C=b.data.collections.get('Fidelity R12 / separately authored episode overlays')
def box(n,p,d,m):
 x,y,z=[q/2 for q in d];vs=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)];f=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)];mesh=b.data.meshes.new(n);mesh.from_pydata(vs,[],f);mesh.materials.append(m);mesh.update();o=b.data.objects.new(n,mesh);C.objects.link(o);o.location=p;return o
def marker_between(a,l):
 m=next(m for m in S.timeline_markers if a<=m.frame<=l and m.camera);return m.camera
def fix(cam,loc,aim,lens,shift=(0,0)):
 cam.animation_data_clear();cam.data.animation_data_clear();cam.location=loc;cam.rotation_mode='XYZ';cam.rotation_euler=(V(aim)-V(loc)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.shift_x,cam.data.shift_y=shift
asphalt=next(m for m in b.data.materials if m.name.startswith('R12 / Blue-gray aggregate road'));yellow=b.data.materials.new('R12 visible golden road stripe');yellow.diffuse_color=(.88,.65,.03,1)
box('R12 foreground paved source street section',(0,-16.5,.13),(45,17.0,.10),asphalt);box('R12 road marking source foreground',(2.0,-16.4,.191),(3.4,.105,.014),yellow)
car=b.data.objects['R12 White sedan parked on road'];car.location=(-1.55,-8.0,.14);car.rotation_euler.z=math.pi/2
lamp=b.data.objects['R12 Street lamp'];lamp.location=(.25,-7.4,.14);lamp.scale=(1.68,)*3
fix(marker_between(45,88),(-.20,-15.80,.85),(.15,5.90,5.35),21.0)
# Keep exact previous native camera (f89-163) but move its projected composition up, restoring source upper half occupancy.
cp=marker_between(89,163)
if cp.data.animation_data:
 for fc in cp.data.animation_data.action.fcurves:
  if fc.data_path=='shift_y':
   for k in fc.keyframe_points:k.co.y-=.065;k.handle_left.y-=.065;k.handle_right.y-=.065
fix(marker_between(164,241),(.35,-6.9,3.02),(-.2,5.90,7.00),14.2)
S.frame_set(1);S.camera=min(S.timeline_markers,key=lambda m:m.frame).camera
out=D/'native-r12i';out.mkdir(exist_ok=True);b.ops.wm.save_as_mainfile(filepath=str(out/'TALL_A_V1_R12.blend'),compress=True)
print('Bounded camera correction source road, exact source ord53/99/172; no other native movement altered',flush=True)
