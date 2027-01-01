"""Secondary independently reviewable native-ground/clearance diagnostics.
Does not replace the deployed collector or issue any QA/raster approval."""
import bpy as b, hashlib, json, sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=b.context.scene
out=Path(sys.argv[sys.argv.index('--')+1])
V=Vector
def contents(o,d):
 q=o.evaluated_get(d);m=q.to_mesh()
 try:
  u=[q.matrix_world@a.co for a in m.vertices]
  p=[list(x.vertices) for x in m.polygons]
 finally:q.to_mesh_clear()
 if not u:return [],[],None
 return u,p,([min(v[k] for v in u) for k in range(3)],[max(v[k] for v in u) for k in range(3)])
def intersect(x,y):return all(x[0][k]<=y[1][k]+1e-8 and y[0][k]<=x[1][k]+1e-8 for k in range(3))
def tree(v):return BVHTree.FromPolygons(v[0],v[1],all_triangles=False)
def group_meshes(n):return [x for x in b.data.objects[n].children_recursive if x.type=='MESH' and not x.hide_render]
red, dad, baby, toy=[group_meshes(n) for n in ('Redhead','DAD | R6','BabySister','TOY | bubble coupe root')]
ears=set(red+dad+baby)
toys=set(o for o in toy if o not in ears)
env=[]
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if any(o.name.startswith(p) for p in ['Blue sedan mesh','R20 actual glass','R20 source parking lantern','Parked car body','Parked shaded','Parked headlight','Parked wheel','Store curb','Store walk','Concrete island','Style-matched crown cluster','Shade tree bark','Store front','Tall storefront','Market building','Market window','Shop','Window vertical mullion','Basket market','BASKET MARKET original built shell','Front fascia BASKET MARKET','Parapet coping BASKET MARKET','Store soffit BASKET MARKET','Mullion panel','Glazed display','Upper glass ribbon','Glass lower kick plate']):env.append(o)
side=S.objects['Store walk'];d0=None
maxz={}
pairs={}; supporting=[]
foot_names=set(['Redhead | Left Leg','Redhead | Right Leg','Left Leg | sculpt','Right Leg | sculpt'])
scene_f=[]
for f in range(1,148):
 S.frame_set(f);deps=b.context.evaluated_depsgraph_get()
 actual={}
 checks=[o for o in red+dad+baby if o.type=='MESH']+list(toys)+env
 for o in set(checks): actual[o]=contents(o,deps)
 def bottom(names):return min(actual[b.data.objects[n]][2][0][2] for n in names)
 support=[bottom(('Redhead | Left Leg','Redhead | Right Leg')),bottom(('Left Leg | sculpt','Right Leg | sculpt')),
          min(actual[o][2][0][2] for o in toys if o.name.startswith('Toy actual rubber wheel'))]
 scene_f.append({'frame':f,'red_ground_gap':round(support[0],7),'dad_deck_gap':round(support[1]-.09,7),'toy_deck_gap':round(support[2]-.09,7)})
 trees={}
 for o in ears:
  a=actual[o]
  if not a[2]:continue
  for q in toys|set(env):
   if q==o or o.name in foot_names and q==side:continue # audited separately with true triangle-evaluated ground min
   z=actual[q]
   if not z[2] or not intersect(a[2],z[2]):continue
   if o not in trees:trees[o]=tree(a)
   if q not in trees:trees[q]=tree(z)
   n=len(trees[o].overlap(trees[q]))
   if n:
    k=o.name+' | '+q.name
    r=pairs.setdefault(k,[]);r.append([f,n])
maxima={p:[min(t[p] for t in scene_f),max(t[p] for t in scene_f)] for p in ['red_ground_gap','dad_deck_gap','toy_deck_gap']}
out.write_text(json.dumps({'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),
  'scope':'S01 only actual gates supplement, not render or approval','frames':scene_f,'ground_gap_minmax':maxima,
  'pairs':{k:{'first':v[0][0],'last':v[-1][0],'frames':len(v),'max_overlap':max(j for _,j in v),'actual_frame_samples':v} for k,v in sorted(pairs.items())}},indent=2)+'\n')
allowed={'BabySister | Left Arm | Toy horn column','BabySister | Torso | Toy baby seat'}
allowed.update(k for k in pairs if k.startswith(('Plate.001 | Toy front steering wheel circle','BabySister | Right Arm | Toy front steering wheel circle')))
bad=[k for k in sorted(pairs) if k not in allowed]
assert not bad,('FAM02-S01-DAD-TOYCLEARANCE-001 additive actual sweep found candidate(s), HOLD for A5/Root',bad)
assert all(lo>=-.007 and hi<=.012 for lo,hi in maxima.values()),('Actual evaluated ground clearance failed S01 preflight',maxima)
print('ACTUAL 147-frame support/overlap targeted preflight; independent A5/Root review required',maxima,len(pairs),flush=True)
