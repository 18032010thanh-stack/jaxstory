"""Native readback of focus-role landmark visibility at two immutable S01 times.
A genuine numeric prerequisite, not a rendered witness or an approval."""
import bpy as b, hashlib, json, sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=b.context.scene;V=Vector
out=Path(sys.argv[sys.argv.index('--')+1])
roles={'Redhead':'Redhead | Head','DadTank':'R6 | Head','BabySister':'BabySister | Head'}
assert s.frame_start==1 and s.frame_end==147
records=[]
errors=[]
for f in (17,106):
 s.frame_set(f);b.context.view_layer.update();dep=b.context.evaluated_depsgraph_get(); cam=s.camera
 for role,n in roles.items():
  o=b.data.objects[n].evaluated_get(dep);origin=cam.matrix_world.translation
  points=[]
  for delta in [(-.12,-.50,.05),(.12,-.50,.05),(0,-.50,-.14)]:
   p=o.matrix_world@V(delta);d=p-origin
   hit,_,_,_,obj,_=s.ray_cast(dep,origin,d.normalized(),distance=d.length+.05)
   q=world_to_camera_view(s,cam,p)
   found=obj.name if hit else None
   visible=found==n and .045<=q.x<=.955 and .045<=q.y<=.955
   points.append({'uv_depth':[round(k,6) for k in q],'first_hit':found,'expected':n,'target_visible':visible})
   if not visible:errors.append((f,role,found,[round(k,6) for k in q]))
  records.append({'blender_frame':f,'output_ordinal':f-1,'source_ordinal':2*(f-1),'camera':cam.name,'role':role,'landmarks':points})
out.write_text(json.dumps({'scope':'actual native ray/visibility, not rendered or approved','native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),
 'issue_id':'FAM02-S01-DAD-TOYCLEARANCE-001','observations':records,'issues':errors},indent=2)+'\n')
assert not errors,('S01 expected face sightline candidate; review, do not render',errors)
print('Both S01 witness-time actual native target rays are visible; image and stage QA still pending.')
