"""All152 sickbed poses, real visible textile occlusion and rigid arm/bed clearance. Actual current-basis data, not a visual verdict."""
import bpy as b,json,sys,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as proj
from pathlib import Path
s=b.context.scene;o=s.objects;d=b.context.evaluated_depsgraph_get();c=s.camera;rows=[]
def mesh(n):
 z=o[n].evaluated_get(d);m=z.to_mesh();v=[z.matrix_world@p.co for p in m.vertices];f=[tuple(t.vertices)for t in m.polygons];p=[z.matrix_world@t.center for t in m.polygons];z.to_mesh_clear();return v,p,BVHTree.FromPolygons(v,f)
q=mesh('apricot duvet')[2];M=['Mom | Left Arm','Mom | Right Arm','Mom | Head','Mom | Torso','Mom | Left Leg','Mom | Right Leg']
for k in range(32,184):
 s.frame_set(k+1);vs={n:mesh(n)for n in M};path=c.matrix_world.translation;miss={};allN=0
 for n in M[-2:]:
  bad=0;N=0
  for pt in vs[n][0]+vs[n][1]:
   uv=proj(s,c,pt)
   if not (0<uv.x<1 and 0<uv.y<1):continue
   delta=pt-path;ray=delta.normalized();stop=delta.length-.0005;N+=1
   if q.ray_cast(path,ray,stop)[2]is not None:continue
   if any(vs[aa][2].ray_cast(path,ray,stop)[2]is not None for aa in M[:4]):continue
   bad+=1
  allN+=N;miss[n]=bad
 rr={}
 for a,nn in [(M[0],M[1]),(M[0],M[2]),(M[1],M[2]),(M[0],M[3]),(M[1],M[3])]:
  rr[a+' / '+nn]=len(vs[a][2].overlap(vs[nn][2]))
 assert not o['apricot duvet'].hide_render
 rows.append({'ordinal':k,'leg_visual_samples_without_bedding_cover':miss,'total_leg_samples':allN,'arm_body_joins_or_wrong':rr,'arm_quilt':[len(vs[n][2].overlap(q))for n in M[:2]],'actual_legs_touching_top':[len(vs[n][2].overlap(q))for n in M[-2:]]})
Path(sys.argv[-1]).write_text(json.dumps({'native':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'rows':rows},separators=(',',':')))
