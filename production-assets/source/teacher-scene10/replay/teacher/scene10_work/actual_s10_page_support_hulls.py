"""Read-only actual final original worksheet footprint and COM support hull; exact current packed scene."""
from pathlib import Path
import bpy as b,json,sys,math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;P=D/(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'scene10_r3');b.ops.wm.open_mainfile(filepath=str(P/'snapshots/S10_Hall_2153.blend'),use_scripts=False);b.context.view_layer.update();G=b.data.objects['Westview real second-floor stair landing']
def tree(o):e=o.evaluated_get(b.context.evaluated_depsgraph_get());m=e.to_mesh();t=BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);e.to_mesh_clear();return t
surfaces=[(o.name,tree(o)) for o in G.children_recursive if o.type=='MESH' and any(q in o.name.lower() for q in ('gray physical stair tread','yellow physical stair leading','yellow landing actual','school second floor gray landing slab','lower physical stairwell landing floor','yellow lower landing strip'))]
def support(q):
 hits=[]
 for n,t in surfaces:
  h,normal,*_=t.ray_cast(q+V((0,0,2.5)),V((0,0,-1)),4.5)
  if h is not None and normal is not None and normal.z>.6:hits.append((h.z,n))
 if not hits:return None
 z,n=max(hits,key=lambda x:x[0]);return q.z-z,n
def cross(o,a,z):return (a[0]-o[0])*(z[1]-o[1])-(a[1]-o[1])*(z[0]-o[0])
def hull(p):
 a=sorted(set(p));lower=[];upper=[]
 for q in a:
  while len(lower)>=2 and cross(lower[-2],lower[-1],q)<=0:lower.pop()
  lower.append(q)
 for q in reversed(a):
  while len(upper)>=2 and cross(upper[-2],upper[-1],q)<=0:upper.pop()
  upper.append(q)
 return lower[:-1]+upper[:-1]
def insidehull(q,h,tol=.025):
 if len(h)<3:return False
 for a,z in zip(h,h[1:]+h[:1]):
  L=math.hypot(z[0]-a[0],z[1]-a[1]);
  if L and cross(a,z,q)<-tol*L:return False
 return True
out=[]
for j in reversed(range(9)):
 o=b.data.objects[f'Individual paper stack sheet {j:02d}'];assert o['s05_ownership_state']=='landed';xs=[v.co.x for v in o.data.vertices];ys=[v.co.y for v in o.data.vertices];zs=[v.co.z for v in o.data.vertices];M=o.matrix_world;center=M@V(((min(xs)+max(xs))/2,max(ys),(min(zs)+max(zs))/2));sup=[]
 for a in range(41):
  for bb in range(41):
   q=M@V((min(xs)+(max(xs)-min(xs))*a/40,max(ys),min(zs)+(max(zs)-min(zs))*bb/40));h=support(q)
   if h is not None:sup.append((q,h[0],h[1]))
 cc=[(round(q.x,6),round(q.y,6)) for q,g,n in sup if -.001<=g<=.025];hu=hull(cc);gc=support(center);out.append({'sheet':j,'sheet_id':o['prop_id'],'center_floor_gap':gc[0] if gc else None,'center_floor':gc[1] if gc else None,'contact_samples':len(cc),'total_samples':len(sup),'actual_support_hull_vertices':hu,'center_within_actual_close_support_hull':insidehull((center.x,center.y),hu),'center_xy':list(center[:2]),'stable':bool(gc and gc[0]<=.025 and insidehull((center.x,center.y),hu))})
(P/'actual_S10_all_nine_grade_paper_support_hulls.json').write_text(json.dumps(out,indent=2));print([(r['sheet'],round(r['center_floor_gap'],3),r['contact_samples'],r['center_within_actual_close_support_hull'],r['stable']) for r in out])
