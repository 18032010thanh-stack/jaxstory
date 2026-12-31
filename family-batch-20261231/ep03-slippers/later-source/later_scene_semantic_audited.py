"""Whole later-scene selected causal evidence from loaded actual geometry, no visual grade or renderer."""
import bpy as b,sys,math,json
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as camview
S=b.context.scene;O=S.objects;U=2.6;out=Path(sys.argv[-1])
assert S.frame_end==1180
def st(f):S.frame_set(f);b.context.view_layer.update()
def mesh(o):
 d=b.context.evaluated_depsgraph_get();e=o.evaluated_get(d);me=e.to_mesh()
 try:return [e.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]
 finally:e.to_mesh_clear()
def pts(o):return [v for ob in [o,*o.children_recursive] if ob.type in ('MESH','FONT','CURVE','SURFACE') and not ob.hide_render for v in mesh(ob)[0]]
def near(v,p,p2,pf):
 tr=BVHTree.FromPolygons(p2,pf);tt=BVHTree.FromPolygons(v,p)
 return min(min((q[3] for q in [tr.find_nearest(x) for x in v] if q[0] is not None),default=1e9),min((q[3] for q in [tt.find_nearest(x) for x in p2] if q[0] is not None),default=1e9))/U
def palm(role,side='Right'):return O[role+' '+side+' Arm'].matrix_world@V((.5 if side=='Right' else -.5,0,-1.437))
def measure(ob):
 v=pts(ob)
 if not v:return {'active':False}
 c=S.camera;mid=sum(v,V((0,0,0)))/len(v)
 q=camview(S,c,mid);qq=[camview(S,c,x) for x in v]
 # A center point inside own prop bounds is not a claim of actual surface visibility.
 return {'active':True,'center_ndc':list(q),'bbox_ndc':[min(x.x for x in qq),min(x.y for x in qq),max(x.x for x in qq),max(x.y for x in qq)],'points_inside_view':sum(0<=x.x<=1 and 0<=x.y<=1 and x.z>0 for x in qq),'vertices':len(v),'zmin_m':min(x.z for x in v)/U,'zmax_m':max(x.z for x in v)/U}
rows=[];issues=[]
for role,prop,fa,last,release in [('Mom','Mint knit scarf Mom folds',164,190,184),('Grandma','Grandma knit socks in actual hand',191,230,222),('Brother','Brother unexpected real sandwich',231,264,256)]:
 root=O[prop];a=O[role+' actual gift-wrap parcel'];arm=O[role+' | Right Arm']
 for f in range(fa,last+1):
  st(f);m=measure(root);m.update({'frame':f,'role':role,'prop':prop,'phase':'held' if f<=release else 'released'})
  if not m['active'] or not m['points_inside_view']:issues.append([f,role,'gift subject not camera visible'])
  if f in (fa,(fa+release)//2,release):
   m['palm_pivot_gap_m']=(root.matrix_world.translation-palm(role)).length/U
   if role=='Brother' and f<=247:
    # Actual source half sandwich held by its near edge during eating, not root center.
    gaps=[]
    for ob in root.children_recursive:
     if ob.type=='MESH' and not ob.hide_render:
      v,face=mesh(ob);t=BVHTree.FromPolygons(v,face);gap=t.find_nearest(palm(role))[3];gaps.append(gap/U)
    m['actual_source_bite_palm_to_original_surface_m']=min(gaps,default=None)
    if not gaps or min(gaps)>.15/U:issues.append([f,role,'source authentic sandwich edge grip detached'])
   elif m['palm_pivot_gap_m']>.006:issues.append([f,role,'actual held pivot drift'])
  if f==last:
   v=pts(root);base=O[role+' gift physical base board'];board=pts(base);wall=pts(O[role+' gift box right']);inner=O[role+' gift-box lid hinge']
   m['item_support_gap_m']=(min(x.z for x in v)-max(x.z for x in board))/U
   if not (-.006<=m['item_support_gap_m']<=.012):issues.append([f,role,'stored prop lacks bottom support'])
  rows.append(m)
for f in (340,346,349,350,351,352,353):
 st(f);q=O['Closet cabinet pull'];normal=q.parent.matrix_world.to_quaternion()@V((0,-1,0));t=q.matrix_world.translation+normal*.106*U
 rows.append({'frame':f,'prop':'cabinet exterior handle','palm_target_gap':(palm('Mom')-t).length/U})
for f in (726,732,739,765):
 st(f);r=O['Mom first returned pink pair'];m=measure(r);m.update({'frame':f,'prop':'first returned pink pair','palm_pivot_gap_m':(r.matrix_world.translation-palm('Mom')).length/U});rows.append(m)
 if f in (732,739) and (not m['active'] or not m['points_inside_view']):issues.append([f,'Mom','returned slipper offscreen'])
for f in (1051,1058,1066,1073,1079,1082,1083,1088):
 st(f);arm=O['Mom | Right Arm'];wall=O['Wrapped Dad left'];p,poly=mesh(arm);q,qp=mesh(wall)
 rows.append({'frame':f,'prop':'wrapped Dad rising left panel','actual_arm_panel_nearest_gap_m':near(p,poly,q,qp)})
for f in (1083,1104,1124):
 st(f);s=measure(O['Near-front date typography']);s.update({'frame':f,'prop':'December 31 tag text geometry'});rows.append(s)
 if not s['active'] or not s['points_inside_view']:issues.append([f,'Dad','date typography offscreen'])
out.write_text(json.dumps({'status':'producer actual native semantics diagnostics; none of these substitute for external scene pixels/whole motion review','issues':issues,'observations':rows},indent=2)+'\n')
print('Semantic diagnostic rows',len(rows),'issues',len(issues));print(issues[:60])
