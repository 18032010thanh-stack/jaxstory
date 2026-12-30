"""S07 F final bounded exterior camera correction. No production scene/pose
or character/prop/material/structure edits. Exact E original full scene
construction and behavior; 53 exterior camera natives plus source-safe
three-frame original airborne root clearance correction."""
from pathlib import Path
import hashlib,json
BASE=Path(__file__).resolve().parent;E_SOURCE=BASE/'scene07_dad.py';assert hashlib.sha256(E_SOURCE.read_bytes()).hexdigest()=='371eab0a8b2ff61d2520bb0458eeb83b5620f5e9e202f4614ed5eb25de9bd7f5'
exec(compile(E_SOURCE.read_text().split("\nif __name__=='__main__':",1)[0],str(E_SOURCE),'exec'),globals())
E_CAMERA=camera_scene
E_FLIGHT=flight_dad
def flight_dad(f):
 q=E_FLIGHT(f)
 if 2322<=f<=2324:
  dz=.14 if f==2323 else .07;DAD.location.z-=dz;b.context.view_layer.update();q['actual_min_world_z']=min((o.matrix_world@v.co).z for o in DADPART for v in o.data.vertices);q['source_world_root']=list(DAD.location);q['source_safe_airborne_header_clearance_dip']=dz
 return q
def camera_scene(f):
 if 2312<=f<=2364:
  # Fixed physical source-camera fit to actual original Tank head+feet
  # plus real door/aperture source landmarks. Keep exact same rigid actor.
  cv(H,(9.82906703,27.14560485,4.0),(9.44961055,.31854718,2.71713699),18.54890785,49,False,(.30,.63,.94));b.context.view_layer.update()
 else:E_CAMERA(f)
