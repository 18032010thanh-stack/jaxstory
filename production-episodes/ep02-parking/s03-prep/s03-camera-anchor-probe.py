"""S03 native preflight for scale and same marked bay; no render."""
import bpy as b,hashlib,json,math,sys
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as pv
s=b.context.scene
names={'toy':'TOY | bubble coupe root','truck':'Karen pickup','bay':'PARK | original stall center','baby':'BabySister | Head',
       'blue':'Blue sedan','Dad':'DAD | R6','lead':'Redhead'}
observations=[]
for f in (291,293,295,296,298,300,301,316,330,333,334,339,350,353,356,357,358,360,374):
 s.frame_set(f);b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get();cam=s.camera
 q={}
 for k,n in names.items():
  o=b.data.objects[n].evaluated_get(dg);p=o.matrix_world.translation
  z=pv(s,cam,p)
  h,_,_,_,first,_=s.ray_cast(dg,cam.matrix_world.translation,(p-cam.matrix_world.translation).normalized(),distance=(p-cam.matrix_world.translation).length+.04)
  q[k]={'world':list(p),'seen':list(z),'first_hit':first.name if h else None}
 # Occupied target throughout the scene: actual truck approaches the identical
 # fixed semantic original bay rather than an unrelated row.
 pp=q['truck']['world'];bb=q['bay']['world']
 q['actual_truck_distance_to_original_bay_xy']=math.hypot(pp[0]-bb[0],pp[1]-bb[1])
 observations.append({'frame':f,'camera':cam.name,'fields':q})
out=Path(sys.argv[sys.argv.index('--')+1])
out.write_text(json.dumps({'scope':'native measurements only, no rendered pixels or independent scene QA','sha':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'observations':observations},indent=2)+'\n')
for rec in observations:
 if rec['frame'] in [316,334,339,353,356,357]:
  d=rec['fields']
  print(rec['frame'], rec['camera'],'distance',round(d['actual_truck_distance_to_original_bay_xy'],3),'main UV',[(k,tuple(round(y,2)for y in d[k]['seen']),d[k]['first_hit']) for k in ('truck','baby','toy','bay')])
