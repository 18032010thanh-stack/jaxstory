import bpy as b,json,sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as pr
from pathlib import Path
s=b.context.scene;o=s.objects;d=b.context.evaluated_depsgraph_get();r={}
for k in [1050,1086,1119,1150,1184,1206]:
 s.frame_set(k-1040);p=s.camera.matrix_world.translation;rows={}
 for n in ['bell flared brass','handbell wood handle','R6 | Head','NightStripeFather | Head','PolkaNeighbor | Head','StripeNeighborKid | Head','OldStarNeighbor | Head']:
  x=o[n].evaluated_get(d);m=x.to_mesh();v=[x.matrix_world@z.co for z in m.vertices];x.to_mesh_clear();ctr=sum(v,Vector())/len(v);bb=[min(z[i]for z in v) for i in range(3)]+[max(z[i]for z in v) for i in range(3)];pbox=[pr(s,s.camera,z)for z in v];hits={}
  for a in [(0,0),(-.25,.25),(.25,.25),(-.25,-.25),(.25,-.25)]:
   c=ctr+Vector((a[0]*(bb[3]-bb[0]),0,a[1]*(bb[5]-bb[2])));hit,loc,_,_,ob,_=s.ray_cast(d,p,(c-p).normalized(),distance=(c-p).length+.04)
   nm=ob.name if hit else 'None';hits[nm]=hits.get(nm,0)+1
  rows[n]=dict(center=[round(j,2)for j in ctr], bounds=[round(min(z.x for z in pbox),3),round(1-max(z.y for z in pbox),3),round(max(z.x for z in pbox),3),round(1-min(z.y for z in pbox),3)],first=hits)
 r[k]=rows
Path(sys.argv[-1]).write_text(json.dumps(r,indent=1))
