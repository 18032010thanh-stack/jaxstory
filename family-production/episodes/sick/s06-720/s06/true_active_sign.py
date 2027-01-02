import bpy as b,json,sys,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as proj
from pathlib import Path
s=b.context.scene;o=s.objects;d=b.context.evaluated_depsgraph_get();r=[]
def g(n):
 ev=o[n].evaluated_get(d);m=ev.to_mesh();v=[ev.matrix_world@a.co for a in m.vertices];f=[tuple(x.vertices)for x in m.polygons];ev.to_mesh_clear();return BVHTree.FromPolygons(v,f),v
actors=['NightStripeFather | Left Arm','NightStripeFather | Left Leg','Left Hand | sculpt','Left Arm | sculpt','R6 | Head','Torso | sculpt','Pal Hair | 63690008','Right Hand | sculpt'];art=['cough sign wood stick','sign oak frame','sign ivory board','green living left return','sash','handbell wood handle','bell flared brass','window porch level for NightStripeFather']; 
for k in range(1041,1207):
 s.frame_set(k-1040);z={n:g(n)for n in actors+art};tr=lambda a,b:len(z[a][0].overlap(z[b][0]));row={'k':k,'bell':tr('Right Hand | sculpt','handbell wood handle'),'brass':tr('Right Hand | sculpt','bell flared brass'),'sign':tr('Left Hand | sculpt','cough sign wood stick'),'wrong':sum(tr(n,na) for n in ['Left Arm | sculpt','R6 | Head','Torso | sculpt','Pal Hair | 63690008','Right Hand | sculpt'] for na in art[:3]),'left_arm_window':sum(tr(actors[0],na)for na in art[3:5]),'sign_pos':list(o['Dad sign hand anchor'].location)}
 if k in [1086,1119,1150,1184,1200]:
  for name in ['sign oak frame','R6 | Head','Left Hand | sculpt']:
   uv=[proj(s,s.camera,x)for x in z[name][1]];row[name]=[[round(min(v[i]for v in uv),4),round(max(v[i]for v in uv),4)] for i in (0,1)]
 r.append(row)
out=Path(sys.argv[-1]);out.write_text(json.dumps({'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'rows':r},separators=(',',':')))
