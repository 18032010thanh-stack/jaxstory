"""Exact native S02 sweep of cast/vehicles/active nearby hard geometry; source-clock look only."""
import bpy as b,json,hashlib,sys
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
S=b.context.scene;dest=Path(sys.argv[sys.argv.index('--')+1]);groups={}
for key,name in [('red','Redhead'),('dad','DAD | R6'),('baby','BabySister'),('driver','KarenDriver'),('toy','TOY | bubble coupe root'),('sedan','Blue sedan'),('truck','Karen pickup')]:
 groups[key]=[x for x in S.objects[name].children_recursive if x.type=='MESH']
groups['toy']=[x for x in groups['toy'] if x not in groups['baby']]
groups['truck']=[x for x in groups['truck'] if x not in groups['driver']]
groups['arch']=[o for o in S.objects if o.type=='MESH' and any(o.name.startswith(p) for p in ('Store curb','Store walk','Parked car body','Parked shaded windshield','Parked wheel','Style-matched crown cluster','Shade tree bark'))]
work=[('red','toy'),('red','sedan'),('dad','toy'),('dad','sedan'),('toy','sedan'),('toy','truck'),('sedan','truck'),('red','truck'),('dad','truck'),('red','arch'),('dad','arch'),('driver','truck')]
pairs={};frames=[]
def contents(obj,dg):
 o=obj.evaluated_get(dg);m=o.to_mesh()
 try:
  pts=[o.matrix_world@v.co for v in m.vertices]
  fs=[list(f.vertices) for f in m.polygons]
 finally:o.to_mesh_clear()
 return pts,fs,([min(p[k] for p in pts) for k in range(3)],[max(p[k] for p in pts) for k in range(3)]) if pts else None
def overlap(a,z):
 return all(a[0][k]<=z[1][k]+1e-8 and z[0][k]<=a[1][k]+1e-8 for k in range(3))
for f in range(148,296):
 S.frame_set(f);d=b.context.evaluated_depsgraph_get()
 keep={x for u in groups.values() for x in u if not x.hide_render}
 cache={x:contents(x,d) for x in keep};trees={}
 for h,k in work:
  for a in groups[h]:
   if a not in cache or cache[a][2] is None:continue
   for z in groups[k]:
    if z not in cache or cache[z][2] is None or a==z:continue
    if not overlap(cache[a][2],cache[z][2]):continue
    for o in (a,z):
     if o not in trees:trees[o]=BVHTree.FromPolygons(cache[o][0],cache[o][1],all_triangles=False)
    n=len(trees[a].overlap(trees[z]))
    if n:pairs.setdefault((h,k,a.name,z.name),[]).append([f,n])
 frow={'blender_frame':f,'camera':S.camera.name}
 for k in ('red','dad','baby','toy','sedan','truck'):
  root=b.data.objects[{'red':'Redhead','dad':'DAD | R6','baby':'BabySister','toy':'TOY | bubble coupe root','sedan':'Blue sedan','truck':'Karen pickup'}[k]]
  frow[k+'_pos']=list(root.matrix_world.translation)
 frames.append(frow)
res={'scope':'S02 current exact cab-fit actual native proof exploratory only','native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'frames':frames,
 'pairs':[{'groups':[h,k],'names':[a,z],'first':r[0][0],'last':r[-1][0],'frames':len(r),'count_max':max(q for _,q in r)} for (h,k,a,z),r in sorted(pairs.items())]}
dest.write_text(json.dumps(res,indent=2)+'\n');print('S02 current exact cab-fit actual collisions and terrain candidates',len(pairs))
