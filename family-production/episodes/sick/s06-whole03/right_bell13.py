"""Source opening: carry the ACTUAL right-hand-held bell slightly outward, clearing the red-haired observer while retaining source partly obscured father at far right. Every timed bell quaternion/wobble remains as held in that palm."""
import bpy as b,math,sys,json
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
from bpy_extras.object_utils import world_to_camera_view as pr
D=Path(sys.argv[-1]).resolve();D.mkdir(parents=True,exist_ok=True);s=b.context.scene;o=s.objects;c=s.camera;rig=o['DAD | R6'];arm=rig.pose.bones['Right Arm'];bell=o['Dad left gold handbell'];shell=o['bell flared brass'];v=b.context.view_layer;d=b.context.evaluated_depsgraph_get()
def xyz(z):
 ev=z.evaluated_get(d);me=ev.to_mesh();vs=[ev.matrix_world@p.co for p in me.vertices];ev.to_mesh_clear();return sum(vs,Vector())/len(vs)
r={}
for f in range(1,77):
 s.frame_set(f);r[f]=[arm.matrix_basis.copy(),bell.matrix_world.copy(),xyz(shell)]
ss=[]
for f,(orig,obmat,bc)in r.items():
 s.frame_set(f);arm.matrix_basis=orig;v.update();rw=rig.matrix_world;old=rw@arm.matrix;sh=old.translation;want=pr(s,c,bc).x+.081;z=Vector((0,0,1));ops=[]
 for i in range(0,141):
  th=math.radians(i*.10);Q=Quaternion(z,th);pt=sh+Q@(bc-sh);new=pr(s,c,pt);ops.append((abs(new.x-want),Q,new.x,th))
 err,Q,u,th=min(ops,key=lambda a:a[0]);M=Matrix.Translation(sh)@Q.to_matrix().to_4x4()@Matrix.Translation(-sh);arm.matrix=rw.inverted()@M@old;arm.keyframe_insert('rotation_quaternion',frame=f);bell.matrix_world=M@obmat;bell.keyframe_insert('location',frame=f);bell.keyframe_insert('rotation_euler',frame=f);v.update();actual=pr(s,c,xyz(shell)).x;ss.append([1040+f,float(want),actual,float(err),math.degrees(th)])
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(D/'native.blend'),compress=True);(D/'opening-source-bell-offset.json').write_text(json.dumps(ss,separators=(',',':')))
