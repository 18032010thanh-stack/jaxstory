"""Numeric visibility of actual cabin collision surface candidates, never a waiver."""
import bpy as b,sys,json,math,hashlib
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as uv
s=b.context.scene;driver=s.objects['KarenDriver'];truck=s.objects['Karen pickup']
actors=[o for o in driver.children_recursive if o.type=='MESH' and not o.hide_render]
cab=[o for o in truck.children_recursive if o.type=='MESH' and o not in driver.children_recursive and not o.hide_render and
 o.name.startswith(('Karen pickup mesh Body','Dark dashboard','White cab pillar','Rear frame pillar','Cab top pearl frame','Upper cab windshield','Cab lower sill'))]
def mesh(o,d):
 e=o.evaluated_get(d);m=e.to_mesh()
 try:
  v=[e.matrix_world@q.co for q in m.vertices];p=[tuple(q.vertices)for q in m.polygons]
  return v,p,BVHTree.FromPolygons(v,p) if len(p) else None
 finally:e.to_mesh_clear()
def check(x,cam,d,name):
 P=uv(s,cam,x);O=cam.matrix_world.translation
 if not(P.z>.03 and .025<P.x<.975 and .025<P.y<.975):return ['outside',None]
 h,q,_,_,o,_=s.ray_cast(d,O,(x-O).normalized(),distance=(x-O).length+.055)
 if not h:return ['no_hit',None]
 dist=(x-q).length
 if o.name==name and dist<.057:return ['near_actor_surface_visible',o.name]
 return ['occluded_by_actual_scene_surface',o.name]
native_rows=[]
for f in range(260,296):
 s.frame_set(f);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();cam=s.camera
 AA={a.name:mesh(a,d)for a in actors};BB={a.name:mesh(a,d)for a in cab};defs=[]
 for ar,(verts,faces,box)in AA.items():
  if box is None:continue
  for cn,(_,_,cbox) in BB.items():
   if cbox is None:continue
   hh=box.overlap(cbox)
   if not hh:continue
   rows=[]
   for i in sorted({f for f,_ in hh}):
    pts=[verts[k]for k in faces[i]]+[sum((verts[k]for k in faces[i]),V())/len(faces[i])]
    for pt in pts:
     loc,_,_,D=cbox.find_nearest(pt)
     if D>.042:continue
     state,first=check(pt,cam,d,ar)
     rows.append({'state':state,'first_hit':first,'nearest_cab_surface_distance':round(D,6)})
   defs.append({'actor_part':ar,'cab_part':cn,'physical_pair_triangles':len(hh),'isolated_sampled_near_surface_points':rows})
 native_rows.append({'f':f,'cam':cam.name,'collision_candidate_visibility':defs})
path=Path(sys.argv[-1]);path.write_text(json.dumps({'native_sha256':hashlib.file_digest(Path(b.data.filepath).open('rb'),'sha256').hexdigest(),
 'native_quality':'PHYSICAL_CANDIDATES_REMAIN; reported actual signed sample, not whole render or clearance approval','frames':native_rows},indent=2)+'\n')
