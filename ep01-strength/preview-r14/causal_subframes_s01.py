import bpy as b,numpy as np,json,sys,hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
S=b.context.scene;O=b.data.objects
def t(o,d):
 q=o.evaluated_get(d);m=q.to_mesh()
 try:return BVHTree.FromPolygons([q.matrix_world@v.co for v in m.vertices],[list(p.vertices) for p in m.polygons])
 finally:q.to_mesh_clear()
D=O['DAD | R6'];R=O['Redhead'];door=O['Fridge lower heavy steel door'];sign=O['One physical reversible family placard']
results={'door_samples':0,'board_samples':0,'door_collisions':[],'board_collisions':[],
         'exact_native_sha':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'processing':'read-only evaluated Blender subframes'}
for g in range(118*16,132*16):
 i,f=divmod(g,16); S.frame_set(i+1,subframe=f/16);results['door_samples']+=1
 d=b.context.evaluated_depsgraph_get(); q=t(door,d)
 res={a.name:n for a in R.children_recursive if a.type=='MESH' if (n:=len(t(a,d).overlap(q)))}
 if res:results['door_collisions'].append([i+f/16,res])
for g in range(98*4,118*4):
 i,f=divmod(g,4);S.frame_set(i+1,subframe=f/4);results['board_samples']+=1
 d=b.context.evaluated_depsgraph_get();sub=[t(a,d) for a in sign.children_recursive]
 check=lambda obs:{a.name:n for a in obs if (n:=sum(len(x.overlap(t(a,d))) for x in sub))}
 act=check([a for a in D.children_recursive if a.type=='MESH'])
 art=check([a for a in O if a.name.startswith('Living ') and a.type=='MESH'])
 if act or art:results['board_collisions'].append([i+f/4,act,art])

p=Path(sys.argv[sys.argv.index('--')+1]);p.write_text(json.dumps(results,indent=2)+'\n');print(results)
