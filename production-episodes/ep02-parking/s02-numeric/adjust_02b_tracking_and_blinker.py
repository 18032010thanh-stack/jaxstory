"""S02 numeric-only candidate camera authored around true toy anchor, no render."""
import bpy as b,sys,json,math
from pathlib import Path
from mathutils import Vector as V
s=b.context.scene; p=Path(b.data.filepath)
assert (s.frame_start,s.frame_end,s.render.fps)==(1,1386,30)
cam=s.objects['02B Little driver signals first']; toy=s.objects['TOY | bubble coupe root']
assert cam.type=='CAMERA'
cams=[c.name for c in s.objects if c.type=='CAMERA']; lens=cam.data.lens
cam.animation_data_clear()
# This angle targets the tiny driver's signaling front, but follows the actual
# vehicle instead of nudging toward its final X throughout the hold.
cam.data.lens=39
for f in range(186,228):
 s.frame_set(f);b.context.view_layer.update()
 m=toy.matrix_world.copy();u=(f-186)/41
 eye=m@V((.65-.08*u,-7.75+.58*u,1.09+.11*u))
 target=m@V((-.09,-.79,1.07+.09*u))
 cam.location=eye;cam.rotation_quaternion=(target-eye).to_track_quat('-Z','Y')
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f)
for fc in cam.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
s['numeric_only_s02_02b_tracking']='S02 only, tracking actual car and amber LED evidence. No S01 approval, no render.'
meta=p.with_suffix('.native.json')
d=json.loads(meta.read_text())
assert [x['frames'] for x in d['cameras'] if x['id']==cam.name]==[[186,227]]
for x in d['cameras']:
 if x['id']==cam.name:x['mm']=39.0
meta.write_text(json.dumps(d,indent=2)+'\n')
s.frame_set(1);b.context.view_layer.update();b.context.preferences.filepaths.save_version=0
assert sorted(cams)==sorted(c.name for c in s.objects if c.type=='CAMERA')
b.ops.wm.save_as_mainfile(filepath=str(p),compress=True,relative_remap=False)
print('rebuilt only 02B camera actual anchored view; old focal length',lens,'new',cam.data.lens)
