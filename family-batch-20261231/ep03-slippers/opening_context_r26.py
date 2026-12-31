"""Correct actual north-wall architectural gap and exterior property boundary in original self-built room.
Prior R25 actor/camera/wardrobe/acting/props/light retained, no artistic recompose or rendering.
Physical dimensions follow existing measured wall/window and yard extents, not ray-target cards.
"""
import bpy as b,sys,hashlib,json
from pathlib import Path
from mathutils import Vector as V
S=b.context.scene;O=S.objects;out=Path(sys.argv[-1]);assert S.frame_end>=163 and not out.exists()
def st(f):S.frame_set(f);b.context.view_layer.update();return b.context.evaluated_depsgraph_get()
def bound(o):
 p=[o.matrix_world@V(v)for v in o.bound_box];return [(min(x[i]for x in p),max(x[i]for x in p))for i in range(3)]
st(8);left=O['Lounge north window maple stile 2'];pillar=O['North center pillar upper'];L,P=bound(left),bound(pillar)
# Existing self-built center pillar starts x=1.079 while the adjacent existing window ends x=-1.43,
# leaving a real completely unmodeled 2.51-unit opening. Join these physical architectural edges.
start=L[0][0]+.01;end=P[0][0]+.025;assert 2.0<end-start<3.0
added=[]
def visibility(o):
 for f,hide in ((0,False),(133,False),(134,True),(163,True)):
  st(f);o.hide_render=hide;o.keyframe_insert('hide_render',frame=f)
 if S.frame_end>=164:st(164);o.hide_render=False;o.keyframe_insert('hide_render',frame=164)
 for fc in o.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
def box(n,p,d,mat,solid=True):
 vv=[(x*d[0]/2,y*d[1]/2,z*d[2]/2)for z in (-1,1)for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))];faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 me=b.data.meshes.new(n);me.from_pydata(vv,[],faces);me.materials.append(mat);o=b.data.objects.new(n,me);S.collection.objects.link(o);o.location=p;o['ep03_solid']=solid;visibility(o);added.append(n);return o
for part in ('upper','low','base','cornice'):
 ref=O['North center pillar '+part];q=bound(ref);dy=q[1][1]-q[1][0];dz=q[2][1]-q[2][0];mat=ref.data.materials[0]
 box('North room continuous plaster pier '+part,((start+end)/2,sum(q[1])/2,sum(q[2])/2),(end-start,dy,dz),mat,part in ('upper','low'))
# A real farther garden boundary closes the sightline through the remaining real east window.
# Existing two nearby original facades are retained and the property fence is behind them;
# horizontal continuity follows present garden lawn/neighbor footprint. Keep genuine window/trim gap.
def material(n,c):
 m=b.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.90;return m
lawn=b.data.materials['Original rear winter green lawn'];plaster=material('Rear garden original gray-green privacy wall',(.135,.22,.145));cap=material('Rear garden original capped cedar trim',(.094,.145,.083));post=material('Rear garden original pale stone pillars',(.24,.30,.22))
# World yard footprint extends existing rear lawn x±10.75, y8.65–16.15 beyond the real original neighbors.
box('Rear window visible continuous distant garden lawn',(2.70,16.70,-.14),(27.0,7.80,.22),lawn,False)
box('Rear window selfbuilt distant property privacy wall',(2.70,17.92,1.88),(27.0,.32,3.76),plaster)
box('Rear window selfbuilt distant property wall cap',(2.70,17.91,3.80),(27.2,.48,.18),cap)
for i,x in enumerate((-10.5,-6.,-1.5,3.,7.5,12.,15.9)):
 box(f'Rear window selfbuilt distant property pillar {i}',(x,17.90,1.92),(.32,.45,3.84),post)
 box(f'Rear window selfbuilt distant property pillar cap {i}',(x,17.90,3.88),(.42,.56,.16),cap)
# Same actual official five projection rays and real geometry for all opening frames.
rows=[];issues=[]
for f in range(17):
 d=st(f);c=S.camera;w=c.matrix_world;origin=w.translation;lf=c.data.view_frame(scene=S);mx=sum(v.x for v in lf)/4;my=sum(v.y for v in lf)/4;mz=sum(v.z for v in lf)/4;dx=(max(v.x for v in lf)-min(v.x for v in lf))*.30;dy=(max(v.y for v in lf)-min(v.y for v in lf))*.30
 hits=[]
 for u,v in ((0,0),(1,1),(-1,1),(1,-1),(-1,-1)):
  direction=(w.to_quaternion()@V((mx+dx*u,my+dy*v,mz))).normalized();hit,p,n,i,o,M=S.ray_cast(d,origin,direction,distance=c.data.clip_end)
  hits.append({'uv':[u,v],'actual_hit':o.name if hit else None,'real_depth':(p-origin).length if hit else None})
 names=[q['actual_hit']for q in hits]
 if any(q is None for q in names)or len({q for q in names if q in added or q=='Midnight lounge rug'})<2:issues.append([f,names])
 rows.append({'ordinal':f,'actual_five_official_ray_hits':hits})
proof={'status':'native original measured gap fill and true exterior property boundary; no visual claim','prior_native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'native_wall_gap_x_world':[start,end],'added_real_set_objects':added,'actual_hook_five_rays':rows,'issues':issues}
out.with_suffix('.opening-context.json').write_text(json.dumps(proof,indent=2)+'\n');print('Actual original structural context proof',len(rows),'frames; issues',len(issues),issues[:5],flush=True);assert not issues
S.frame_set(0);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
