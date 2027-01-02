import bpy as b,sys,json
from pathlib import Path
from mathutils import Vector
s=b.context.scene;o=s.objects;C=s.camera;best={int(n):q['params'] for n,q in json.loads((Path(b.data.filepath).parent/'source-fit.json').read_text()).items()};dest=Path(sys.argv[sys.argv.index('--')+1]);dest.mkdir(exist_ok=True,parents=True)
assert C.rotation_mode=='QUATERNION'
for n in range(32,184):
 f=n+1;s.frame_set(f);k=40 if n<61 else 78 if n<103 else 120 if n<132 else 145 if n<163 else 177
 if 103<=n<163:
  t=max(0,min(1,(n-120)/25));vec=[(1-t)*a+t*q for a,q in zip(best[120],best[145])]
 else:vec=best[k]
 x,y,z,gx,gz,l=vec;y+=.008*(n-k);p=Vector((x,y,z));g=Vector((gx,1,gz));C.rotation_quaternion=(g-p).to_track_quat('-Z','Y');C.keyframe_insert('rotation_quaternion',frame=f)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(dest/'native.blend'),compress=True)
