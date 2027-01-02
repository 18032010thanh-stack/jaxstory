"""Exact camera metadata: native visible 3D surface classes and coverage on the two source-selected frames. Not a render and not a visual signoff."""
import bpy as b,sys,json,hashlib,collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
J=Path(b.data.filepath).parent;dst=Path(sys.argv[-1]);s=b.context.scene;g=b.context.evaluated_depsgraph_get();o=s.objects;c=s.camera;roles={n:w for w,ls in json.loads((J/'members.json').read_text()).items() for n in ls};r={}
for k in [46,120]:
 s.frame_set(k+1);v=[];ff=[];names=[]
 for z in o:
  if z.hide_render or z.type not in {'MESH','FONT','CURVE'}:continue
  ob=z.evaluated_get(g);m=ob.to_mesh()
  if not m:continue
  start=len(v);v.extend([ob.matrix_world@p.co for p in m.vertices]);ff.extend([tuple(start+i for i in p.vertices)for p in m.polygons]);names.extend([z.name]*len(m.polygons));ob.to_mesh_clear()
 tree=BVHTree.FromPolygons(v,ff);f=c.data.view_frame(scene=s);lo,hi=min(a.x for a in f),max(a.x for a in f);bot,top=min(a.y for a in f),max(a.y for a in f);qt=c.matrix_world.to_quaternion();p=c.matrix_world.translation;D=collections.defaultdict(list);W,H=72,128
 for y in range(H):
  for x in range(W):
   ray=qt@Vector((lo+(hi-lo)*(x+.5)/W,top-(top-bot)*(y+.5)/H,f[0].z));rr=tree.ray_cast(p,ray.normalized(),90);n=names[rr[2]]if rr[2]is not None else '<<world>>';D[n].append((x,y))
 r[k]={n:[len(a),[round((min(x[i]for x in a)+.5)/d,4) for i,d in [(0,W),(1,H)]]+[round((max(x[i]for x in a)+.5)/d,4)for i,d in [(0,W),(1,H)]]]for n,a in D.items()}
dst.write_text(json.dumps({'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'grid':[72,128],'staged_frames':r},separators=(',',':')))
