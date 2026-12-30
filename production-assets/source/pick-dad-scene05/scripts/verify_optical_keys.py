"""Verify the five actual H4b local-to-world optical key values.
The final native H4b file already includes the correction; this is read-only.
"""
import json
from pathlib import Path
import bpy as b
from mathutils import Vector as V
S=b.context.scene;C=S.camera
keys=json.loads((Path(__file__).resolve().parent.parent/'recipes/optical_camera_scope.json').read_text())
S.frame_set(1);b.context.view_layer.update();H=next(o for o in S.objects if o.name.startswith('Shot01 · original built house'));hm=H.matrix_world.copy();hq=hm.to_quaternion()
for f,(loc,target,lens) in keys.items():
 f=int(f);S.frame_set(f-1179);b.context.view_layer.update()
 q=hq@(V(target)-V(loc)).to_track_quat('-Z','Y')
 assert (C.location-hm@V(loc)).length<1e-5 and abs(C.data.lens-lens)<1e-5
 # Quaternions q and -q denote identical orientation.
 assert abs(abs(C.rotation_quaternion.normalized().dot(q.normalized()))-1)<1e-6
 print(f,'actual exact current optical pose verified')
