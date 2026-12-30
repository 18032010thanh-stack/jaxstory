"""S07 G physical foreground lawn continuation only. Exact F camera, body,
original rig, prop/custody, lighting, pose/animation and room states.
Actual prior nearby Spa remains physically separate; new ground fills the
source-facing camera ray footprint, no covering or hiding earlier set."""
from pathlib import Path
import hashlib
BASE=Path(__file__).resolve().parent;F_SOURCE=BASE/'scene07_dad_F.py';assert hashlib.sha256(F_SOURCE.read_bytes()).hexdigest()=='e1a076c2bfb285d83dad16e3568a73b90f852c46fcae4b73c66db71bacde193f'
exec(compile(F_SOURCE.read_text().split("\nif __name__=='__main__':",1)[0],str(F_SOURCE),'exec'),globals())
# Actual F camera lower rays meet ground y22.93, x7.18..12.33 H-local.
# Adjacent continuation begins exactly at previous lawn y22.00; x>=6.95
# clears prior physical Spa's maximum x6.90 in same H-relative coordinate.
old_lawn=grass[-1]
ground_extension=tiled(H,'S07 true visible foreground lawn continuation',(9.975,23.60,-.10),(6.05,3.20,.19),grassmat,(2.2,2.2))
uv=ground_extension.data.uv_layers.active
for poly in ground_extension.data.polygons:
 if abs(poly.normal.z)>.50:
  for i in poly.loop_indices:uv.data[i].uv.x+=(9.975-3.5)/2.2;uv.data[i].uv.y+=(23.60-15.2)/2.2
grass.append(ground_extension);b.context.view_layer.update()
