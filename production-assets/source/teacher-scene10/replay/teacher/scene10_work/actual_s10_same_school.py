from pathlib import Path
import sys,bpy as b,json,hashlib
from mathutils import Vector as V
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work')]
from sh01_solid_guard import Solid
O=D/sys.argv[sys.argv.index('--')+1]
def op(p):b.ops.wm.open_mainfile(filepath=str(p),use_scripts=False);b.context.view_layer.update();return b.context.scene
def md(o):return [list(r) for r in o.matrix_world]
def state():
 G=b.data.objects['S01 Westview hand-built exterior'];fx=set()
 for r in G.children:
  if r.name.startswith(('School roof bird graphic','Original school roof small bird extra','Original school reaction puff visual effect')):
   fx.update(o.name for o in r.children_recursive);fx.add(r.name)
 return {o.name:{'world':md(o),'mesh':hashlib.sha256(repr((tuple(tuple(v.co) for v in o.data.vertices),tuple(tuple(p.vertices) for p in o.data.polygons))).encode()).hexdigest()} for o in G.children_recursive if o.type=='MESH' and o.name not in fx}
op(T/'scene04_work/scene04_r4/snapshots/S04_School_0672.blend');orig=state();rows=[]
for p in sorted((O/'snapshots').glob('S10_School_*.blend')):
 f=int(p.stem[-4:]);S=op(p);now=state();assert now==orig,(f,[n for n in now if now[n]!=orig.get(n)][:8])
 G=b.data.objects['S01 Westview hand-built exterior'];birds=[r for r in G.children if r.name.startswith(('School roof bird graphic','Original school roof small bird extra'))];roofs=[Solid(o,ev=True) for o in G.children_recursive if o.type=='MESH' and 'roof' in o.name.lower() and not any(k in o.name.lower() for k in ('bird','wing','beak','head','body','tail','puff'))];steps=[]
 for ob in G.children_recursive:
  if ob.type=='MESH' and ob.name.startswith('School ordinary connected entrance concrete tread'):
   a=Solid(ob,ev=True);q,n,*_=a.tree.ray_cast(V((ob.matrix_world.translation.x,ob.matrix_world.translation.y,a.b[2][1]+.1)),V((0,0,-1)),.3);assert q is not None;steps.append({'name':ob.name,'actual_step_top':q.z})
 assert len(steps)==3 and not any(o.get('cast_id') for o in S.objects)
 bp=[]
 for r in birds:
  parts=[Solid(x,ev=True) for x in r.children_recursive if x.type=='MESH'];z=min(a.b[2][0] for a in parts);pts=[q for a in parts for q in a.v if q.z<z+.035];hits=[]
  for q in pts:
   for a in roofs:
    p0,n,*_=a.tree.ray_cast(q+V((0,0,.15)),V((0,0,-1)),3.5)
    if p0 is not None and n.z>.65:hits.append((q.z-p0.z,a.name))
  bp.append({'bird':r.name,'min_actual_mesh_z':z,'real_roof_surface_closest_gap':min(hits,key=lambda p:abs(p[0])) if hits else None,'original_can_rise_in_source':f>=2037})
 rows.append({'f':f,'same_original_fixed_school_meshes':len(now),'ordinary_connected_real_steps':steps,'original_real_roof_bird_support_or_motion':bp,'original_visible_puff_count':sum(not q.hide_render for q in b.data.objects['Original school reaction puff visual effect'].children),'actual_camera':list(S.camera.location),'actual_engine':S.render.engine,'actual_cycles_samples':S.cycles.samples})
(O/'actual_s10_school_packed_continuity.json').write_text(json.dumps(rows,indent=2));print('S10 exact original architecture and authored school roof effects',len(rows),len(orig))
