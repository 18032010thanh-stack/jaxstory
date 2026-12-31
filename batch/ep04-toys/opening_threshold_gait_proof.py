"""Direct actual grounded transition and real same-material toe witness, not a rendered QA claim."""
import bpy as b,sys,json,hashlib,math,statistics as st
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
S=b.context.scene;P=Path(b.data.filepath);out={'native_sha256':hashlib.sha256(P.read_bytes()).hexdigest(),'frames':[]};O=b.data.objects
names=('Left Leg | sculpt','Right Leg | sculpt')
# Real scene ground meshes found by actual ray not chosen by arbitrary Z. Build structural support transformed meshes; no actors or props.
fl=[o for o in S.objects if o.type=='MESH' and any(k in o.name.lower() for k in ('floor','grass','yard','walk','path','threshold','porch','rug'))]
print('ground allowlist', [x.name for x in fl],flush=True)
last={}
for f in range(1,45):
 S.frame_set(f);d=b.context.evaluated_depsgraph_get();tree={};row={'f':f-1,'camera':S.camera.name,'dadroot':list(O['DAD | R6'].matrix_world.translation),'legs':{}}
 if f==1:print('data',[(o.name,o.hide_render)for o in fl],flush=True)
 for o in fl:
  e=o.evaluated_get(d)
  if e.hide_render:continue
  m=e.to_mesh()
  try:
   pts=[e.matrix_world@x.co for x in m.vertices];faces=[tuple(p.vertices)for p in m.polygons];tree[o.name]=BVHTree.FromPolygons(pts,faces)
  finally:e.to_mesh_clear()
 for n in names:
  e=O[n].evaluated_get(d);m=e.to_mesh()
  try:v=[e.matrix_world@x.co for x in m.vertices]
  finally:e.to_mesh_clear()
  zmin=min(x.z for x in v);low={i for i,q in enumerate(v)if q.z<zmin+.05};common=low&last[n][1] if n in last else set();slides=[math.hypot(v[i].x-last[n][0][i].x,v[i].y-last[n][0][i].y)for i in common]if n in last else []
  cen=[st.mean(v[i][k]for i in low)for k in range(3)];old=last.get(n);pts=[v[i]for i in low];gaps=[]
  for u in pts[::max(1,len(pts)//20)]:
   origin=V((u.x,u.y,u.z+.5));h=[(t[0].z,a)for a,bb in tree.items()if (t:=bb.ray_cast(origin,V((0,0,-1)),3))[0]is not None]
   if h:
    z,src=max(h);gaps.append([u.z-z,src])
  row['legs'][n]={'zmin':zmin,'low_count':len(low),'low_center':cen,'common_count':len(common),'median_same_vertex_xy_delta':st.median(slides)if slides else None,'lowcenter_delta':(V(cen)-V(old[2])).length if old else None,'actual_downward_support_gaps':sorted(gaps)[:3]};last[n]=(v,low,cen)
 out['frames'].append(row)
hard=[]
for row in out['frames']:
 i=row['f']; pl='Left Leg | sculpt' if i<12 or i>=27 else 'Right Leg | sculpt'
 sw='Right Leg | sculpt' if pl=='Left Leg | sculpt' else 'Left Leg | sculpt'
 yr=row['legs']; support=yr[pl]['actual_downward_support_gaps']
 if not support or not (-.002<=support[0][0]<=.018):
  hard.append([i,'actual planned stance does not exist on real doorway ground',pl,support])
 for n,p in yr.items():
  gaps=p['actual_downward_support_gaps']
  if not gaps or gaps[0][0]<-.002:
   hard.append([i,n,'actual floor penetration or absent support projection',gaps])
 if i in (12,27):
  for n,p in yr.items():
   if p['median_same_vertex_xy_delta'] is None or p['median_same_vertex_xy_delta']>.025:
    hard.append([i,n,'true plant handoff velocity pop',p])
 if i==43 and (yr[sw]['median_same_vertex_xy_delta'] is None or yr[sw]['median_same_vertex_xy_delta']>.12):
  hard.append([i,'actual final correct landing before source cut jumps'])
for a,z,n in [(0,11,names[1]),(12,26,names[0]),(27,43,names[1])]:
 middle=out['frames'][a+3:z-2]
 if sum(1 for r in middle if r['legs'][n]['zmin']>.035)<int(len(middle)*.72):
  hard.append([a,z,n,'native tracked swing remained near ground looking like a foot glide'])
out['scope_exact_original_source_ordinals']=[0,86];out['scope_exact_output_ordinals']=[0,43]
out['known_original_asymmetry']='Locked stance rolls around one actual sole contact while airborne foot follows supported temporal sequence; intended source keyframe pose and original wardrobe never modified.'
out['hard_failures']=hard
Path(sys.argv[-1]).write_text(json.dumps(out,indent=2)+'\n')
if hard:raise SystemExit(hard)

