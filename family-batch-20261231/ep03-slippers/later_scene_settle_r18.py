"""Settle actual evaluated vertices on ordinary box base after actual source gift release only."""
import bpy as b,sys,json
from pathlib import Path
from mathutils import Vector as V
S=b.context.scene;O=S.objects;U=2.6;out=Path(sys.argv[-1]);assert not out.exists() and S.frame_end==1180
def st(f):S.frame_set(f);b.context.view_layer.update()
def vertices(o):
 d=b.context.evaluated_depsgraph_get();vs=[]
 for x in [o,*o.children_recursive]:
  if x.type!='MESH' or x.hide_render:continue
  e=x.evaluated_get(d);m=e.to_mesh()
  try:vs.extend(e.matrix_world@v.co for v in m.vertices)
  finally:e.to_mesh_clear()
 return vs
report=[]
for role,name,release,land,final in [('Mom','Mint knit scarf Mom folds',184,187,190),('Grandma','Grandma knit socks in actual hand',222,225,230),('Brother','Brother unexpected real sandwich',256,259,264)]:
 st(final);o=O[name];base=O[role+' gift physical base board'];bottom=min(v.z for v in vertices(o));top=max(v.z for v in vertices(base));shift=top+.0008*U-bottom
 for f in range(release+1,final+1):
  st(f);r=min(1,(f-release)/(land-release));p=o.location.copy();p.z+=shift*r*r;o.location=p;o.keyframe_insert('location',frame=f)
 st(final);after=(min(v.z for v in vertices(o))-max(v.z for v in vertices(base)))/U
 report.append({'actor':role,'frame':final,'before_gap_m':(bottom-top)/U,'after_gap_m':after})
S.frame_set(0);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
out.with_suffix('.support.json').write_text(json.dumps(report,indent=2)+'\n')
