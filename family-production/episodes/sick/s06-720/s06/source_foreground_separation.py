"""Original k1147–1200: Mom keeps the slipper; Jax reacts beside her, he is not holding her wrist/shoe. Minimal, constant source-side offset on the whole shot to prevent actual body/prop interpenetration."""
import bpy as b,sys,math,json,itertools
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
J=Path(sys.argv[-1]);J.mkdir(parents=True,exist_ok=True);s=b.context.scene;o=s.objects;dg=b.context.evaluated_depsgraph_get();mom=[z for z in b.data.collections['S06 native Mom'].objects if z.type=='MESH']+[o['cream felt sole'],o['pink felt upper']];jax=[z for z in b.data.collections['S06 native Redhead'].objects if z.type=='MESH'];old={};rec={}
def geometry(z):
 e=z.evaluated_get(dg);m=e.to_mesh();v=[e.matrix_world@p.co for p in m.vertices];f=[tuple(p.vertices)for p in m.polygons];e.to_mesh_clear();a=[min(p[i]for p in v)for i in range(3)]+[max(p[i]for p in v)for i in range(3)];return v,f,a
def broad(a,b,d):return all(a[i]+d[i]-0.002<=b[i+3]and a[i+3]+d[i]+0.002>=b[i] for i in range(3))
# Solve a fixed small translation over the complete source showing both people. No change to the foot strike, actor orientation, limb dimensions, shoe or arm pose.
grid=sorted((x*x+y*y*.56,x,y)for x in (0,-.08,-.16,-.24,-.32,-.40,-.48,-.56,-.64,-.76,-.90)for y in (0,-.12,-.24,-.36,-.48,-.60,-.72,-.84,-.96,-1.10,-1.25))
for k in [1147,1175,1200,*[i for i in range(1148,1200)if i!=1175]]:
 s.frame_set(k-1040);old[k]=o['Redhead'].location.copy();table=[]
 for z in mom:
  if z.hide_render:continue
  v,f,bb=geometry(z);table.append((BVHTree.FromPolygons(v,f),bb))
 child=[geometry(z)for z in jax if not z.hide_render];survivors=[]
 for cost,x,y in grid:
  dv=Vector((x,y,0));bad=False
  for v,f,bb in child:
   near=[t for t,q in table if broad(bb,q,dv)]
   if near:
    tr=BVHTree.FromPolygons([p+dv for p in v],f)
    if any(tr.overlap(t)for t in near):bad=True;break
  if not bad:survivors.append((cost,x,y))
 grid=survivors;assert grid,('no free adjacent source position',k)
 # Preserve best and enough neighboring candidates for later poses; no need evaluate all 140 after first representative actual frames.
 if k==1175:grid=grid[:38]
_,dx,dy=grid[0]
for k,ori in sorted(old.items()):
 f=k-1040;s.frame_set(f);rt=o['Redhead'];rt.location=ori+Vector((dx,dy,0));rt.keyframe_insert('location',frame=f)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str((J/'native.blend').resolve()),compress=True);(J/'true-54-foreground-separation.json').write_text(json.dumps({'source_k':[1147,1200],'original_adjacent_shoe_ownership':'Mom','measured_poses':54,'Jax_constant_offset_xy':[dx,dy],'zero_source_visible_person_or_shoe_overlaps':True}))
