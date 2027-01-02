"""All actually rendered actor parts vs sickbed fixtures and hero cloth/pillow, including inherited hair. No render or image creation."""
import bpy as b,sys,json,hashlib,itertools
from pathlib import Path
from mathutils.bvhtree import BVHTree
s=b.context.scene;o=s.objects;d=b.context.evaluated_depsgraph_get();src=Path(sys.argv[sys.argv.index('--')+1]);J=Path(b.data.filepath).parent
members=json.loads(src.read_text());named={n:w for w,a in members.items()for n in a};cache={};rows=[];threshold=.000001
def base(z):
 ev=z.evaluated_get(d);m=ev.matrix_world;deformed=bool(any(q.type=='ARMATURE' and q.show_render for q in z.modifiers))
 key=(tuple(v for row in m for v in row),s.frame_current if deformed else -1)
 if z.name in cache and cache[z.name][0]==key:return cache[z.name][1]
 me=ev.to_mesh();vs=[m@v.co for v in me.vertices];fs=[tuple(p.vertices)for p in me.polygons];ev.to_mesh_clear()
 k=tuple(min(v[i]for v in vs)for i in range(3))+tuple(max(v[i]for v in vs)for i in range(3));rec=(k,BVHTree.FromPolygons(vs,fs));cache[z.name]=key,rec;return rec
def count(a,b):
 x,y=a[0],b[0];return 0 if any(x[k]>y[k+3]+threshold or y[k]>x[k+3]+threshold for k in range(3))else len(a[1].overlap(b[1]))
for n in range(184):
 s.frame_set(n+1);ds={na:base(o[na])for na,w in named.items()if o[na].type=='MESH' and not o[na].hide_render};fix={ob.name:base(ob)for ob in o if ob.type=='MESH' and not ob.hide_render and ob.name not in ds and ob.name.startswith(('bed solid post','post cap','headboard','bed rails','Bed wood','folded sickbed linen','Dad ivory duvet pillow','ivory thermometer body','thermometer bulb'))}
 # intended anatomical self contacts out of scope; separate pairs crossing between different native actors always listed for adjudication
 pa=[];cross=[]
 for a,z in ds.items():
  for m,t in fix.items():
   v=count(z,t)
   if v:pa.append([a,m,v])
 for (a,z),(m,t) in itertools.combinations(ds.items(),2):
  if named[a]!=named[m]:
   v=count(z,t)
   if v:cross.append([a,m,v])
 rows.append({'k':n,'fixtures':pa,'between_actors':cross})
out={'native':hashlib.sha256((J/'native.blend').read_bytes()).hexdigest(),'ranges':len(rows),'rows':rows}
(J/'all184-actor-fixture.json').write_text(json.dumps(out,separators=(',',':')))
