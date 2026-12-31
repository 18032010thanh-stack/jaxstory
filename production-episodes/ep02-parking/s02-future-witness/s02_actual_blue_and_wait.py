"""Actual blue departure and wait clock physical/optical evidence. No pixel emit."""
import bpy as b, json, hashlib, sys
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as uv
s=b.context.scene
blue=s.objects['Blue sedan']
deck=[o for o in blue.children_recursive if o.type=='MESH' and not o.hide_render]
assert any(o.name=="Blue sedan mesh body" for o in deck)
rows=[]
def vv(d):
 return (round(d.x,7),round(d.y,7),round(d.z,7))
for f in range(260,271):
 s.frame_set(f);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get()
 c=s.camera
 assert c.name=='02D Open space / pickup rushes in'
 xyz=[uv(s,c,x.evaluated_get(d).matrix_world@V(t))for x in deck for t in x.bound_box]
 bounds=[round(fn(v[i]for v in xyz),7)for i in range(3)for fn in(min,max)]
 assert .03<min(bounds[:4]) and max(bounds[:4])<.97 and bounds[4]>0
 seen=0; names=[]
 for point in ((-.64,.12,.86),(.6,.10,.92),(0,-.25,1.20),(0,.37,.94),(.7,-1.0,.75),(-.8,-1.1,.88)):
  g=blue.matrix_world@V(point);v=g-c.matrix_world.translation; p=uv(s,c,g)
  hit,*_,o,_=s.ray_cast(d,c.matrix_world.translation,v.normalized(),distance=v.length+.3)
  if hit and o in deck and .02<p.x<.98 and .02<p.y<.98 and p.z>.03: seen+=1
  names.append(o.name if hit else None)
 assert seen>=2
 rows.append({'native_frame':f,'output_ordinal':f-1,'source_ordinal':2*(f-1),'bounds':bounds,'direct_blue_mesh_hits':seen,
              'first_hits':names,'position':vv(blue.evaluated_get(d).matrix_world.translation)})
assert (V(rows[-1]['position'])-V(rows[0]['position'])).length>.25
assert s.timeline_markers.get('02D2 Low giant pickup after blue clears').frame==271
p=Path(sys.argv[sys.argv.index('--')+1])
p.write_text(json.dumps({'native_sha256':hashlib.file_digest(Path(b.data.filepath).open('rb'),'sha256').hexdigest(),
 'scope':'Verified actual separate physical blue departure, will not claim visible rendered story before witness', 'frames':rows,
 'next_source_ordinal':540,'next_native_frame':271,'next_output_ordinal':270},indent=2)+'\n')
print('Actual direct separate Blue meshes in frame 11/11, next exact source cut.')
