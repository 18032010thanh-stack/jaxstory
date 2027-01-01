"""Keep the PILLOWS allegation over Dad's chest, not his eyes. Frame the son's whole reaction."""
import bpy as b,os
from pathlib import Path
from mathutils import Vector as V
p=Path(os.environ['FAMILY_EPISODE_WORK']).resolve()/'S01';s=b.context.scene
for n in ['Heckle4 words','Heckle4 bubble']:s.objects[n].location+=V((-.1,-1.05,-1.65))
ca=s.objects['A03 wounded reaction'];points=[(87,(-1.27,1.,5.5)),(118,(-1.14,.95,5.68))]
for f,t in points:
 s.frame_set(f);ca.rotation_quaternion=(V(t)-ca.location).to_track_quat('-Z','Y');ca.keyframe_insert('rotation_quaternion',frame=f)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(p/'native.blend'),compress=True,relative_remap=False)
