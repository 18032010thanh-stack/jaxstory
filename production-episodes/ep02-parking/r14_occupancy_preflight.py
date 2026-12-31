"""Check parking slot readability AND future right-bay clearance, non-render.
Source story action/semantics aren't asserted from a pretty high-angle still.
"""
import bpy as b,hashlib,json,math,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
s=b.context.scene
out=Path(sys.argv[sys.argv.index('--')+1])
parked=[o for o in s.objects if o.type=='EMPTY' and o.name.startswith('Occupied bay supporting car')]
right,=[o for o in parked if abs(o.location.x-.675)<.001 and abs(o.location.y-12.18)<.001]
sources=(s.objects['Blue sedan'],s.objects['Karen pickup'],s.objects['TOY | bubble coupe root'],s.objects['Redhead'],s.objects['DAD | R6'])
def mesh_group(r):return [x for x in r.children_recursive if x.type=='MESH' and not x.hide_render]
def ext(x,d):
 o=x.evaluated_get(d)
 v=[o.matrix_world@Vector(w) for w in o.bound_box]
 return [min(a[k] for a in v) for k in range(3)],[max(a[k] for a in v) for k in range(3)]
def overlap(a,z,axes=range(3)):return all(a[0][i]<=z[1][i] and z[0][i]<=a[1][i] for i in axes)
def bv(x,d):
 o=x.evaluated_get(d); m=o.to_mesh()
 try:
  v=[o.matrix_world@p.co for p in m.vertices]
  f=[list(z.vertices) for z in m.polygons]
  return BVHTree.FromPolygons(v,f) if v else None
 finally:o.to_mesh_clear()
s.frame_set(106);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get()
boxes=[ext(o,d) for o in s.objects if o.name.startswith('Pedestrian crosswalk')]
assert len(boxes)==14
cross=[o.name for r in parked for o in mesh_group(r) if any(overlap(ext(o,d),b,range(2)) for b in boxes)]
assert not cross,('Actual zebra crossing occupied',cross)
hatches=[o for o in s.objects if o.name.startswith('Reserved access aisle diagonal hatch')]
assert {round(o.location.x,2) for o in hatches}=={-12.,-8.} and len(hatches)==14
def in_frame(o):
 row=world_to_camera_view(s,s.camera,o.matrix_world.translation)
 return row.z>0 and .0<row.x<1 and .01<row.y<.99
count={str(x):sum(in_frame(o) for o in hatches if o.location.x==x) for x in (-12.,-8.)}
assert all(v>=4 for v in count.values()),('Plaza view does not establish unavailable reserved bays',count)
assert in_frame(right),('Physically filled right bay not visible in establishing camera',right.name)
assert abs(s.objects['Blue sedan'].matrix_world.translation.x+4.02)<.001
rmesh=mesh_group(right)
rrow=[(o,ext(o,d),bv(o,d)) for o in rmesh]
# Run actual full clock of the candidate. Cheap transform/point bounds narrow
# slow triangle tests. No hidden collider removals, no thresholding overlaps.
maybe=[];allpair={}
for f in range(1,1387):
 s.frame_set(f)
 d=b.context.evaluated_depsgraph_get()
 b1={}
 for root in sources:
  rr=root.evaluated_get(d)
  center=rr.matrix_world.translation
  rroot=right.matrix_world.translation
  broad=9 if root.name=='Karen pickup' else 7
  if math.hypot(center.x-rroot.x,center.y-rroot.y)>broad:continue
  for ob in mesh_group(root):
   a=ext(ob,d);possible=[(o,t) for o,q,t in rrow if overlap(a,q)]
   if not possible:continue
   m=b1.get(ob)
   if m is None:m=b1[ob]=bv(ob,d)
   for p,n in possible:
    if m is None or n is None:continue
    hits=len(m.overlap(n))
    if hits:allpair.setdefault((ob.name,p.name),[]).append([f,hits])
known=[{'moving':k[0],'parked':k[1],'first':x[0][0],'last':x[-1][0],'samples':x} for k,x in sorted(allpair.items())]
out.write_text(json.dumps({'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'scope':'Actual 1386-frame right-bay physical guard, f106 geography, no image approval',
 'current_right_bay':right.name,'intended_exact_blue_bay':s.objects['PARK | original stall center'].name,
 'crosswalk_static_geometry_pairs':cross,'projected_unavailable_left_aisle_hatches_at_f106':count,'vehicle_right_bay_future_clearance_candidates':known},indent=2)+'\n')
assert not known,('Right bay additional parked vehicle hits actual future choreography; HOLD',[(p['moving'],p['parked'],p['first'],p['last']) for p in known])
print('Actual full 1386 right parking asset clear, outlined access aisles visible and zebra entirely unoccupied.')
