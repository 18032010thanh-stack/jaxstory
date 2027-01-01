"""Match source: visible germ in the left third before/through the swat, then rotates and exits upward left.
True 3D contact at local f51/52 (source F1914/16), clear final follower by F1920; avoid all visible hair meshes.
Never render, no source image inputs/no third-party assets."""
import bpy as b,math,sys,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
s=b.context.scene;o=s.objects;c=s.camera;d=b.context.evaluated_depsgraph_get();t=b.context.view_layer;J=Path(sys.argv[sys.argv.index('--')+1]);J.mkdir(parents=True,exist_ok=True)
def ray(x,y):
 bb=c.data.view_frame(scene=s);xl=min(v.x for v in bb);dx=max(v.x for v in bb)-xl;Y=max(v.y for v in bb);dy=Y-min(v.y for v in bb);return (c.matrix_world.to_quaternion()@Vector((xl+dx*x,Y-dy*y,bb[0].z))).normalized()
def shape(ns,off=None):
 vv=[];fs=[]
 for n in ns:
  ob=o[n].evaluated_get(d);me=ob.to_mesh();k=len(vv);vv.extend(ob.matrix_world@p.co for p in me.vertices);fs.extend(tuple(k+i for i in f.vertices) for f in me.polygons);ob.to_mesh_clear()
 if off is not None:vv=[v-off for v in vv]
 return vv,fs
g=o['sick.germ.callback'];parts=[q.name for q in o if q.name.startswith('germ ')];body=['germ round body'];hair=[q.name for q in o if q.name.startswith('Mom hair /') and q.type=='MESH' and not q.hide_render];non=[q.name for q in o if q.name.startswith(('stair tread cap','stair riser'))]+['continuous pale stair stringer','Mom | Left Arm','Mom | Right Arm','Mom | Torso','Mom | Head']+hair
# approximate true face origins measured in frame, not green silhouette centroid
xx={47:.153,48:.149,49:.149,50:.150,51:.153,52:.164,53:.168,54:.17,55:.180,56:.17,57:.067,58:-.072,59:-.201,60:-.34}
yy={47:.481,48:.479,49:.473,50:.472,51:.478,52:.482,53:.487,54:.492,55:.506,56:.489,57:.451,58:.415,59:.379,60:.34};prev=None;report=[]
for f in range(47,71):
 s.frame_set(f);hitmode=f in (51,52)
 # Face readable in the first fourteen source frames: no backwards pre-impact spin. Recoil starts F1923.
 spin=max(0,f-55);g.rotation_euler=(0,-math.radians(spin*16),.025+min(1,spin/4)*.1);g.keyframe_insert('rotation_euler',frame=f);t.update()
 if f>60:
  u=f-60;g.location=c.matrix_world.translation+ray(-.34-.14*u,.34-.033*u)*10.18;g.keyframe_insert('location',frame=f);continue
 base=g.matrix_world.translation.copy();allv,allf=shape(parts,base);bodv,bodf=shape(body,base);actor=BVHTree.FromPolygons(*shape(non));sole=BVHTree.FromPolygons(*shape(['cream felt sole']));upper=BVHTree.FromPolygons(*shape(['pink felt upper']))
 origin=c.matrix_world.translation.copy();gaze=ray(xx[f],yy[f]);shoe_pos=o['cream felt sole'].matrix_world.translation.copy();sd=(shoe_pos-origin).dot(gaze)
 # Search depth + very small screen deviations while preserving source-frontal shape. Score smooth depth and projection.
 es=[]
 for dx in [0,-.017,.017,-.033,.033,-.050,.050,-.075,.075]:
  for dy in [0,-.014,.014,-.029,.029,-.045,.045]:
   v=ray(xx[f]+dx,yy[f]+dy)
   # germ is generally in front of the hand; original source doesn't uniquely determine depth
   for k in range(35):
    depth=sd-2.+k*.10
    if depth<6.9 or depth>14.2:continue
    cost=abs(dx)*5+abs(dy)*6+abs(depth-10.18)*.075 + (0 if prev is None else min(3,abs(depth-prev))*.055)
    es.append((cost,dx,dy,depth))
 best=None;attempt=0
 for cost,dx,dy,depth in sorted(es):
  if best is not None and cost>=best[0]:break
  at=origin+ray(xx[f]+dx,yy[f]+dy)*depth;coarse=BVHTree.FromPolygons([v+at for v in bodv],bodf);oc=len(coarse.overlap(sole))
  if coarse.overlap(actor):continue
  if hitmode and not oc:continue
  if not hitmode and (oc or coarse.overlap(upper)):continue
  tree=BVHTree.FromPolygons([v+at for v in allv],allf);attempt+=1
  if tree.overlap(actor):continue
  solec=len(tree.overlap(sole));upc=len(tree.overlap(upper))
  if not hitmode and (solec or upc):continue
  if hitmode and (oc>60 or solec>150):continue
  score=cost+(solec*.0002+upc*.0004 if hitmode else 0)
  if best is None or score<best[0]:best=(score,at,depth,dx,dy,oc,solec,upc)
 if best is None:
  print('IMPOSSIBLE',f,hitmode,'candidates',len(es),'tested full',attempt,flush=True);raise ValueError('No physically legitimate source-compatible position')
 _,at,depth,dx,dy,oc,sc,uc=best;g.location=at;g.keyframe_insert('location',frame=f);prev=depth;report.append(dict(f=f,screen=[xx[f]+dx,yy[f]+dy],depth=depth,body_sole=oc,total_sole=sc,total_upper=uc,source=(f+906)*2));print('source-swiper',report[-1],flush=True)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(J/'native.blend'),compress=True);(J/'source-registered-germ.json').write_text(json.dumps(report,indent=1))
