"""Only the S02A high-wide setup camera, on a separate non-render candidate."""
import bpy as b,json,sys
from pathlib import Path
from mathutils import Vector as V
p=Path(b.data.filepath);s=b.context.scene;c=s.objects['02A The bay, the rack and the queue']
assert c.type=='CAMERA' and s.frame_end==1386
c.animation_data_clear()
c.data.lens=22.
p0=V((3.,-20.5,27.));q0=V((-2.5,8.5,1.1))
for f,frac in [(148,0.),(185,1.)]:
 pos=p0+frac*V((1.15,.95,-.4));aim=q0+frac*V((.35,.28,.01))
 c.location=pos;c.rotation_quaternion=(aim-pos).to_track_quat('-Z','Y')
 c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_quaternion',frame=f)
for fc in c.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
meta=p.with_suffix('.native.json');x=json.loads(meta.read_text())
for g in x['cameras']:
 if g['id']==c.name:
  assert g['frames']==[148,185];g['mm']=22.
x['numeric_precise_camera_02A_only']='full authored family, tiny toy, painted Blue target, occupied slots and real foreground nested cart rack; no original rig or gait change'
meta.write_text(json.dumps(x,indent=2)+'\n')
s.frame_set(1);b.context.view_layer.update();b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(p),compress=True,relative_remap=False)
