"""Resolve the measured widest neighboring observer arm/hair contact along true camera depth while retaining both identities, the real same foot support, timing, and reference row order."""
import bpy as b,sys,json
from pathlib import Path
from mathutils import Vector
s=b.context.scene;ob=s.objects;d=b.context.evaluated_depsgraph_get();dest=Path(sys.argv[-1]).resolve();dest.mkdir(exist_ok=True,parents=True);p=ob['PolkaNeighbor'];father=ob['NightStripeFather'];deck=ob['window porch level for NightStripeFather']
def descendants(z):
 return [o for o in z.children_recursive if o.type=='MESH']
def ys(z):
 ev=z.evaluated_get(d);m=ev.to_mesh();a=[(ev.matrix_world@v.co).y for v in m.vertices];ev.to_mesh_clear();return a
pa=descendants(p);na=descendants(father);assert len(pa)>7 and len(na)>7
rows=[];coords={}
for k in range(1075,1201):
 f=k-1040;s.frame_set(f);coords[k]=father.location.copy()
 a=max(max(ys(o))for o in pa if not o.hide_render);v=min(min(ys(o))for o in na if not o.hide_render);rows.append((k,a,v,a-v))
shift=max(0.,max(r[3]for r in rows)+.028);assert 0<shift<2.,('unexpected separation',shift)
deck.location.y+=shift
for k,v in coords.items():s.frame_set(k-1040);father.location=v+Vector((0,shift,0));father.keyframe_insert('location',frame=k-1040)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(dest/'native.blend'),compress=True);(dest/'private-observer-separation.json').write_text(json.dumps({'y_shift':shift,'minimum_actor_surface_gap':min(v-a+shift for k,a,v,w in rows),'true_render_bounds':rows},separators=(',',':')))
