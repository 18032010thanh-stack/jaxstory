"""Evaluate Dad's actual seam joins at source beats; diagnostic only, no render."""
import bpy as b, math,sys,json
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
from pathlib import Path
from hashlib import sha256
S=b.context.scene;O=S.objects;D=O['DAD | R6']
def skin(o,d):
 a=o.evaluated_get(d);m=a.to_mesh()
 try: return ([a.matrix_world@v.co for v in m.vertices],[list(p.vertices) for p in m.polygons])
 finally: a.to_mesh_clear()
links=[('Torso | sculpt',q+' | sculpt') for q in ('Left Arm','Right Arm','Left Leg','Right Leg')]+[('Torso | sculpt','R6 | Head')]+[(q+' Arm | sculpt',q+' Hand | sculpt') for q in ('Left','Right')]
rows=[]
for f in [0,6,13,31,36,39,47,54,58,63,69,76,78,79,85,90,94,95,98,107,112,117]:
 S.frame_set(f+1);d=b.context.evaluated_depsgraph_get()
 world={k:skin(O[k],d) for k in sorted(set(p for r in links for p in r))}
 trees={k:BVHTree.FromPolygons(*pp,all_triangles=False) for k,pp in world.items()}
 a=[]
 for src,tgt in links:
  ob=O[tgt]; source=O[src]
  overlap=len(trees[src].overlap(trees[tgt]))
  if overlap:
   gap=0
  else:
   u=world[tgt][0];v=world[src][0]
   gap=min(min(trees[src].find_nearest(p)[3] for p in u),min(trees[tgt].find_nearest(p)[3] for p in v))
  a.append([src,tgt,overlap,gap])
 lower=min((min(p.z for p in points),name) for name,(points,_) in world.items())
 rows.append({'ordinal':f,'body_seam_intersections_and_gap':a,'visible_body_surfaces_lowest_world':lower,'actor_root_xyz':list(D.matrix_world.translation)})
print('max_gap_per_seam',[(a,b,max(r['body_seam_intersections_and_gap'][i][3] for r in rows)) for i,(a,b) in enumerate(links)])
assert all(all(x[2]>0 and x[3]==0 for x in r['body_seam_intersections_and_gap']) for r in rows), 'original skin/garment seam separated under weak-state contour'
p=Path(sys.argv[sys.argv.index('--')+1]);p.write_text(json.dumps({'basis_sha256':sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'rows':rows},indent=2)+'\n')
