import os
import bpy as B,json
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;g=B.data.objects['DS.fridge grip'];s.frame_set(237);B.context.view_layer.update();h=g.dimensions.z;g.location.z-=.165;g.scale.z*=(h+.33)/h
# The source lower vertical handle is physically longer; preserve exact upper end and previous grip surface, extend only bottom.
# No avatar root height, foot/applied mesh or original rig changes. Verify actual hand surface/triangle overlap.
def exact(o):
 e=o.evaluated_get(B.context.evaluated_depsgraph_get());m=e.to_mesh();a=[e.matrix_world@v.co for v in m.vertices];f=[p.vertices[:] for p in m.polygons];e.to_mesh_clear();return a,f
def test(f,arm):
 s.frame_set(f+1);B.context.view_layer.update();a,ff=exact(arm);v,q=exact(g);t=BVHTree.FromPolygons(v,q);return {'ordinal':f,'actual_surface_gap':min(t.find_nearest(p)[3] for p in a),'triangle_overlap':len(t.overlap(BVHTree.FromPolygons(a,ff)))}
rec={'Son':[],'Dad':[]}
for f in range(236,245):rec['Son'].append(test(f,B.data.objects['Son | Right Arm']))
for f in range(76):rec['Dad'].append(test(f,B.data.objects['R14.weak sculpt Right Hand']))
s.frame_set(277);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14S2.blend'),compress=True,relative_remap=False);(P/'qa/R14S2_grip.json').write_text(json.dumps(rec,indent=2))
