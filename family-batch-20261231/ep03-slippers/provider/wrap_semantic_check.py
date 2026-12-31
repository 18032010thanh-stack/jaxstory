"""Source-critical wrap prop relation, all S01 ordinals. Not AI approval."""
import bpy as b,sys,json
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
s=b.context.scene;U=2.6;out=Path(sys.argv[-1])
expected=range(37,62)
def bounds(o):
 pts=[o.matrix_world@V(k) for k in o.bound_box]
 return [min(p[d] for p in pts) for d in range(3)],[max(p[d] for p in pts) for d in range(3)]
def center(o):return sum((o.matrix_world@V(v) for v in o.bound_box),V((0,0,0)))/8
def tree(o,d):
 ev=o.evaluated_get(d);me=ev.to_mesh()
 try:return BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons])
 finally:ev.to_mesh_clear()
rows=[];issues=[]
for f in expected:
 s.frame_set(f);b.context.view_layer.update()
 d=b.context.evaluated_depsgraph_get()
 table=s.objects['Family wrapping table top'];box=s.objects['Narrator gift carton actual red box'];roll=s.objects['Cream patterned outer gift wrapping roll']
 t0,t1=bounds(table);ref=box.matrix_world.translation;items=[box,roll]
 points={}
 for o in items:
  lo,hi=bounds(o);pt=world_to_camera_view(s,s.camera,center(o))
  sample={'center_ndc':[float(v) for v in pt],'hidden':bool(o.hide_render),'support_distance_m':(lo[2]-t1[2])/U,'footprint_on_actual_table':all(lo[i]>=t0[i]-.007 and hi[i]<=t1[i]+.007 for i in (0,1))}
  points[o.name]=sample
  if o.hide_render or not (.05<pt.x<.95 and .035<pt.y<.96 and pt.z>0):issues.append([f,o.name,'semantic prop missing or center poorly framed'])
  if not sample['footprint_on_actual_table'] or abs(sample['support_distance_m'])>.024:issues.append([f,o.name,'not actually supported by wrapping table'])
 gift=tree(box,d);rolltree=tree(roll,d)
 if gift.overlap(rolltree):issues.append([f,'gift and roll','mutually intersect'])
 for j in ('Head','Torso','Left Leg','Right Leg','Left Arm','Right Arm'):
  p=s.objects['Redhead | '+j];body=tree(p,d)
  g=len(body.overlap(gift));r=len(body.overlap(rolltree));points[j]={'box_candidate_pairs':g,'paper_candidate_pairs':r}
  if j not in ('Left Arm','Right Arm') and (g or r):issues.append([f,j,'body crosses wrap prop',g,r])
  elif r:issues.append([f,j,'arm intersects distinct grounded paper roll',r])
 if not (points['Left Arm']['box_candidate_pairs'] or points['Right Arm']['box_candidate_pairs']):
  # The box is the action subject; verify alternate legitimate true palm-to-side touch if
  # native mesh triangles do not intersect. Do not require artificial penetration.
  p=s.objects['Redhead Right Arm'].matrix_world@V((.5,0,-1.437))
  near=gift.find_nearest(p)
  dist=near[3]/U if near[0] is not None else None
  if dist is None or dist>.102:issues.append([f,'gift contact','right palm more than .102m from parcel'])
 rows.append({'frame':f,'actual_checked':points})
out.write_text(json.dumps({'mode':'actual loaded native source-critical prop/hand support and frame diagnostics, not independent PASS','ordinals':list(expected),'issues':issues,'witnesses':rows},indent=2)+'\n')
print('Wrapping beat actual native frames/diagnostic findings:',len(rows),len(issues))
for d in issues[:30]:print(d)
