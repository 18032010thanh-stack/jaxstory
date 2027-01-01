"""Recess all connected gallery back-wall finishes behind the runner's measured full rig; preserve original camera, acting and grounded floor."""
import bpy as b,sys,json,hashlib
from mathutils import Vector
from pathlib import Path
J=Path(sys.argv[sys.argv.index('--')+1]).resolve();s=b.context.scene;o=s.objects;d=b.context.evaluated_depsgraph_get();mem=J.parent/'s05-members.json';parts=([n for group in json.loads(mem.read_text())['actors'].values() for n in group] if mem.is_file() else [x['object'] for a in json.loads((J/'inventory.json').read_text())['actors'].values() for x in a['parts']])
def bound(z,ax,k):
 obj=z.evaluated_get(d);me=obj.to_mesh()
 try:return k((obj.matrix_world@p.co)[ax] for p in me.vertices)
 finally:obj.to_mesh_clear()
vals=[]
for f in range(103,135):
 s.frame_set(f)
 arr=[(bound(o[n],1,max),n) for n in parts if o[n].type=='MESH' and not o[n].evaluated_get(d).hide_render]
 vals.append((f,*max(arr)))
s.frame_set(103)
back=[z for z in o if z.name in {'green gallery wall','gallery upper continuous wall','gallery left infill','gallery right infill','gallery skirting'} or z.name.startswith(('gallery frame ','gallery mat ','gallery image ','square print hall '))]
assert len(back)>=14 and all(z.parent is None for z in back)
orig_min=min(bound(z,1,min) for z in back)
dy=max(0,max(v[1] for v in vals)+.28-orig_min);assert 0<dy<6.,dy
for z in back:z.location.y+=dy
# Extend returns, floor and roof as real continuous geometry to meet back plane. Move farther positive-Y vertices; no topology, standing surfaces, poses or texture files replaced.
for name in ['gallery side return -1','gallery side return 1','gallery house ceiling','gallery extended subfloor','passage floor']:
 z=o[name];pivot=(min(v.co.y for v in z.data.vertices)+max(v.co.y for v in z.data.vertices))*.5
 for v in z.data.vertices:
  if v.co.y>pivot:v.co.y+=dy/z.scale.y
 z.data.update()
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(J/'native.blend'),compress=True)
(J/'physical-gallery-recess.json').write_text(json.dumps({'run_local_range':[103,134],'source_F':[2018,2080],'world_recess_y':dy,'nearest_fixture_y_before':orig_min,'runner_far_edge_per_frame':vals,'required_true_clearance_y':.28,'moved':sorted(z.name for z in back),'scope':'static connected wall and returns only; no revision to poses, attire, source timing or camera.'},indent=1))
