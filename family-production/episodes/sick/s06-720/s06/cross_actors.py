"""Data-only early candidate contact inventory, not a second style collector. Enumerate true whole mesh contacts to prepare public-provider rulings, including hidden and zero-scale shapes without treating them as a visible collision."""
import bpy as b,sys,json,hashlib,itertools
from pathlib import Path
from mathutils.bvhtree import BVHTree
s=b.context.scene;d=b.context.evaluated_depsgraph_get();args=sys.argv[sys.argv.index('--')+1:];M=json.loads(Path(args[0]).read_text());roles={n:who for who,ns in M.items()for n in ns};obs=s.objects;props={};env={};rows=[];cache={}
for z in s.objects:
 if z.type!='MESH' or z.name in roles:continue
 n=z.name.lower();isprop=any(v in n for v in ('bell','sign','thermo','ice pack','cold pack','stopper','temperature','mercury','blanket','comforter','pillow','folded linen','dust puff'));(props if isprop else env)[z.name]=z
def mesh(z):
 e=z.evaluated_get(d);m=e.matrix_world;key=(tuple(v for a in m for v in a),s.frame_current if any(q.type=='ARMATURE'and q.show_render for q in z.modifiers)else None);nm=z.name
 if nm in cache and cache[nm][0]==key:return cache[nm][1]
 me=e.to_mesh();vs=[m@v.co for v in me.vertices];fs=[tuple(p.vertices)for p in me.polygons];e.to_mesh_clear()
 rec=None if not fs else (tuple(min(v[i]for v in vs)for i in range(3))+tuple(max(v[i]for v in vs)for i in range(3)),BVHTree.FromPolygons(vs,fs));cache[nm]=key,rec;return rec
def narrow(a,b):
 if a is None or b is None:return 0
 x,y=a[0],b[0]
 if any(x[i+3]<y[i] or y[i+3]<x[i]for i in range(3)):return 0
 return len(a[1].overlap(b[1]))
nb={n:obs[n]for n in roles if obs[n].type=='MESH'};taken={}
for f in range(1,167):
 s.frame_set(f);bm={n:mesh(z)for n,z in nb.items() if not z.hide_render}
 by={w:[n for n in bm if roles[n]==w] for w in M};ge={}
 for w,nn in by.items():
  if nn: ge[w]=tuple(min(bm[n][0][i]for n in nn)for i in range(3))+tuple(max(bm[n][0][i+3]for n in nn)for i in range(3))
 for i,w in enumerate(ge):
  a=ge[w]
  for ww in list(ge)[i+1:]:
   h=ge[ww]
   if any(a[k+3]<h[k]or h[k+3]<a[k]for k in range(3)):continue
   for n in by[w]:
    for m in by[ww]:
     z=narrow(bm[n],bm[m])
     if z:
      b0=taken.setdefault(w+' / '+ww,{});b0.setdefault(n+' / '+m,[]).append([1040+f,z])
Path(args[1]).write_text(json.dumps({'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'ranges':[1041,1206],'between_actors':taken},separators=(',',':')))
