"""S07 H bounded source causal framing correction: same original Dad stock
motion (subject to physical target audit) and MISC/cast/structure/props. Camera
for actual reach, withdrawal and genuine track marks only. The rest is exact G.
"""
from pathlib import Path
import hashlib,json
BASE=Path(__file__).resolve().parent;G_SOURCE=BASE/'scene07_dad_G.py';assert hashlib.sha256(G_SOURCE.read_bytes()).hexdigest()=='8e52d1c522c6de38ea043f2ee426956d60ccf063d8624acfe3f1bbf49834cfa2'
exec(compile(G_SOURCE.read_text().split("\nif __name__=='__main__':",1)[0],str(G_SOURCE),'exec'),globals())
G_CAMERA=camera_scene;G_POSE=pose_scene
H_CONFIG=BASE/'audit/S07_H_camera_config.json'
def camera_scene(f):
 if 2046<=f<2089 or 2089<=f<2137 or 2137<=f<2191:
  cfg=json.loads(H_CONFIG.read_text());x=cfg['wide'] if f<2089 else (cfg['close'] if f<2137 else cfg['mud']);cv(H,tuple(x[:3]),tuple(x[3:6]),x[6],28)
 else:G_CAMERA(f)
# Genuine original original-stock two-palm fold, now visibly compressing and
# lowering from F2474 to F2485, source held endpoint; not fake root motion.
G_LAUNDRY=laundry_pose
def laundry_pose(f):
 if f<2474:return G_LAUNDRY(f)
 stand_dad(stagepos(L,(0,.74,.9)),0);face('Dad',135);head_pose(0,-9);t=math.sin((f-2453)/42*math.tau);u=e(f,2474,2485);cfg=json.loads(H_CONFIG.read_text());inward=cfg['laundry'][0]*u;down=cfg['laundry'][1]*u
 wrist_raise('Left',-37+2*t+down,18+1.5*t+inward,12+2*t);wrist_raise('Right',-37-2*t+down,18-1.5*t+inward,-10-2*t);b.context.view_layer.update()
 a=palmD('Left');z=palmD('Right');iv=L.matrix_world.inverted();al=iv@a;zl=iv@z;NX=17;NY=11;hide(cloth,False)
 for j in range(NY):
  v=j/(NY-1)
  for i in range(NX):
   w=i/(NX-1);p=al.lerp(zl,w);p.y-=.68*v+.18*math.sin(math.pi*v)*math.sin(math.pi*w);p.y-=.20*u*math.sin(math.pi*w)**2*math.sin(math.pi*v);p.z-=1.18*v*(.70+.30*math.sin(math.pi*w));p.z+=.12*math.sin(math.pi*w)*math.sin(math.pi*v)*t
   if p.y<-.95:p.z=max(p.z,2.905)
   cloth.data.vertices[j*NX+i].co=L.matrix_world@p
 cloth.data.update();b.context.view_layer.update();return dict(cloth_two_palm_pins=[(cloth.matrix_world@cloth.data.vertices[0].co-a).length,(cloth.matrix_world@cloth.data.vertices[NX-1].co-z).length],actual_source_fold_phase=u,actual_palm_span=(a-z).length,actual_palm_mid_z=(a.z+z.z)/2)
