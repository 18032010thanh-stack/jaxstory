"""Two source-timed 02D camera beats only: visible leaving Blue, then huge white pickup."""
import bpy as b,json,sys
from pathlib import Path
from mathutils import Vector as V
s=b.context.scene;p=Path(b.data.filepath)
assert s.frame_start==1 and s.frame_end==1386
blue=s.objects['Blue sedan'];truck=s.objects['Karen pickup']
old=s.objects['02D Open space / pickup rushes in']
assert old.type=='CAMERA'
old.animation_data_clear()
fresh_name='02D2 Low giant pickup after blue clears'
assert fresh_name not in s.objects
D=old.data.copy();D.name=fresh_name
new=b.data.objects.new(fresh_name,D);s.collection.objects.link(new)
new.rotation_mode='QUATERNION'
s.timeline_markers.new(fresh_name,frame=271).camera=new
bluekeys=(260,270);truckkeys=(271,295)
def tracking(cam,root,lo,hi,lens,target,eye):
 cam.data.lens=lens
 for f in range(lo,hi+1):
  s.frame_set(f);b.context.view_layer.update();u=(f-lo)/(hi-lo)
  M=root.matrix_world.copy()
  P=M@V(eye(u));H=M@V(target(u))
  cam.location=P;cam.rotation_quaternion=(H-P).to_track_quat('-Z','Y')
  cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f)
 for fc in cam.animation_data.action.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
# Actual source switches from blue sedan to low raised pickup between
# source ordinal538 and540, i.e. output ordinal270 / Blender f271.
tracking(old,blue,*bluekeys,22,lambda u:(.45,-.12+.44*u,1.02),lambda u:(-5.11-.95*u,-6.35-1.27*u,2.34))
tracking(new,truck,*truckkeys,24,lambda u:(-.08,-2.44,1.98),lambda u:(1.88-.55*u,-10.66+.69*u,.66-.08*u))
meta=p.with_suffix('.native.json');d=json.loads(meta.read_text())
for i,q in enumerate(d['cameras']):
 if q['id']==old.name:
  assert q['frames']==[260,295];q['mm']=22.;q['frames']=[*bluekeys]
  d['cameras'].insert(i+1,{'id':fresh_name,'frames':[*truckkeys],'mm':24.});break
else:raise ValueError('Original bounded 02D camera not found')
d['numeric_02d_only']='Keep actual authored car/truck tracks. Match original blue departing then source-timed giant low axle cut; cameras only.'
meta.write_text(json.dumps(d,indent=2)+'\n')
s.frame_set(1);b.context.view_layer.update();b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(p),compress=True,relative_remap=False)
