"""Correspondence diagnostic, not an approval. Whole 184 sampled output poses on reopened native."""
import bpy as b,json,math,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as pr
s=b.context.scene;o=s.objects;w=Path(b.data.filepath).parent
def bvh(obj,d):
 e=obj.evaluated_get(d);m=e.to_mesh();vs=[e.matrix_world@v.co for v in m.vertices]
 try:return BVHTree.FromPolygons(vs,[tuple(f.vertices) for f in m.polygons]),vs
 finally:e.to_mesh_clear()
def ray(d,C,target):
 origin=C.matrix_world.translation.copy();dr=(target-origin).normalized()
 for _ in range(25):
  dist=(target-origin).dot(dr)+.2
  if dist<=0:return None
  yes,pt,_,_,hit,_=s.ray_cast(d,origin,dr,distance=dist)
  if not yes:return None
  if not hit.evaluated_get(d).hide_render:return hit.name
  origin=pt+dr*.001
 return None
rows=[];roles=('Mom','Dad','Redhead','Brother','Grandpa','BabySister')
for n in range(184):
 f=n+1;s.frame_set(f);d=b.context.evaluated_depsgraph_get();C=s.camera.evaluated_get(d);r={'ordinal':n,'heads':{},'pillow':{},'camera':list(C.matrix_world.translation)}
 for a in roles:
  h=o['R6 | Head' if a=='Dad' else a+' | Head'].evaluated_get(d);pt=h.matrix_world.translation;v=pr(s,C,pt);r['heads'][a]=[round(q,4) for q in v]+[ray(d,C,pt)]
 if 61<=n<=140:
  t,vs=bvh(o['Dad ivory duvet pillow'],d)
  for a in ['Left','Right']:
   x,p=bvh(o[a+' Arm | sculpt'],d);r['pillow'][a]=[len(x.overlap(t)),min(x.find_nearest(v)[3] for v in vs)]
 if n<32:
  b1,_=bvh(o['S1 soft cream sole'],d);g,_=bvh(o['germ body'],d);l,_=bvh(o['Mom | Left Arm'],d);up,_=bvh(o['S1 pink upper'],d);r['germ']=[len(b1.overlap(g)),len(l.overlap(up))]
 if n>=141:
  fe=[x for x in o if x.name.startswith('Pillow feather') and not x.hide_render];v=[pr(s,C,x.matrix_world.translation) for x in fe];r['feathers_projected']=sum(0<=q.x<=1 and 0<=q.y<=1 and q.z>0 for q in v)
 rows.append(r)
(w/'screen-and-custody.json').write_text(json.dumps({'native_sha256':hashlib.sha256((w/'native.blend').read_bytes()).hexdigest(),'rows':rows},separators=(',',':')));print('Reopened and sampled all 184 poses; no rendered images.')
