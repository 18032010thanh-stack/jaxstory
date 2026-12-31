"""Independent actual loaded native camera evidence, not rendered or approved."""
import bpy as b,sys,json,hashlib
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as uv
s=b.context.scene;car=s.objects['Karen pickup'];driver=s.objects['KarenDriver']
truckparts=[o for o in car.children_recursive if o.type=='MESH' and o not in driver.children_recursive and o.name.startswith(('Karen pickup mesh Body','Cab top pearl','Beveled truck tire','Front headlamp housing'))]
dp=[o for o in driver.children_recursive if o.type=='MESH']
head=s.objects['KarenDriver | Head'];thy=s.objects['KarenDriver | Left Arm']
def sample(ob):
 e=ob.evaluated_get(d); m=e.matrix_world
 return [m@V(v)for v in e.bound_box]
def vis(B):
 return B[4]>.03 and B[0]<.98 and B[1]>.02 and B[2]<.98 and B[3]>.02
def bound(ps):
 px=[uv(s,cam,q)for q in ps]
 return [round(fn(q[i]for q in px),7)for i in range(3)for fn in(min,max)]
def hit(p):
 t=p-Z;g=s.ray_cast(d,Z,t.normalized(),distance=t.length+.1)
 return g[4].name if g[0] else None
const=[]
for f in range(148,296):
 s.frame_set(f);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();cam=s.camera;Z=cam.matrix_world.translation
 bb=bound([q for o in truckparts if not o.hide_render for q in sample(o)])
 hb=bound(sample(head));mb=bound([q for o in dp if not o.hide_render for q in sample(o)])
 fn=cam.matrix_world.to_quaternion().normalized()
 witnesses={o.name for o in truckparts if not o.hide_render}
 def report(pts,names):
  row=[]
  for g in pts:
   c=uv(s,cam,g)
   if c.z<.03 or not(.02<c.x<.98 and .02<c.y<.98):continue
   e=hit(g)
   row.append({'first_hit':e,'actual_witness_near_expected':e in names})
  return row
 h=head.matrix_world
 arm=sample(thy)
 he=[h@V(t)for t in ((0,0,0),(-.10,-.50,.06),(.10,-.50,.06),(0,-.50,-.13))]
 fore=(car.matrix_world@V((0,-3.6,2.0)));fw=[]
 for x in (-1.23,-.7,0,.7,1.23):
  for z in (1.55,1.95,2.30,2.65):
   fw.append(car.matrix_world@V((x,-3.63,z)))
 const.append({'blender_frame':f,'n':f-1,'cam':cam.name,'truck_center':list(car.matrix_world.translation),
   'truck_projected_bbox_visible_margin':bb,'truck_aabb_intersects_frame':vis(bb),'truck_front_live_rays':report(fw,witnesses),
   'driver_any_geometry_AABB_hits_frame':vis(mb),'driver_any_head_BBox_hits_frame':vis(hb),'driver_head_projected':hb,
   'actual_driver_head_visibility':report(he,{o.name for o in dp}),
   'actual_left_arm_box_candidate_visibility':report(arm,{o.name for o in dp})})
out=Path(sys.argv[-1]);out.write_text(json.dumps({'scope':'actual native camera only, cannot claim rendered visibility or clear physical intersection',
  'native_sha256':hashlib.file_digest(Path(b.data.filepath).open('rb'),'sha256').hexdigest(),'frames':const},indent=2)+'\n')
for n in [147,163,226,246,259,272,277,283,294]:
 r=next(x for x in const if x['n']==n);print(n,r['cam'],r['truck_projected_bbox_visible_margin'],r['driver_any_geometry_AABB_hits_frame'],r['driver_head_projected'],len(r['truck_front_live_rays']))
