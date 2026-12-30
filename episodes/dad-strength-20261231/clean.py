import bpy as b,json,sys,os
from pathlib import Path
p=Path('out');s=b.context.scene
print([(im.name,tuple(im.size),bool(im.packed_file),im.filepath[:30]) for im in b.data.images if im.users and im.source=='FILE' and (not im.packed_file or list(im.size)==[0,0])]);dang=[(im.name,im.filepath) for im in b.data.images if im.users and im.source=='FILE' and (not im.packed_file or list(im.size)==[0,0])]
arm=b.data.objects['DAD | R6'];allf=[]
for f in [1,22,51,79,150,211,281,466,779,1320,1534,1680,1720,1780,1854,2441,2561,2621,2710,2790]:
 s.frame_set(f);g=b.context.evaluated_depsgraph_get(); dad=arm.evaluated_get(g);pts={}
 for n in ['Left Arm','Right Arm','Head','Left Leg','Right Leg','Torso']:pts[n]=[round(c,4) for c in dad.matrix_world@dad.pose.bones[n].tail]
 allf.append((f,pts))
report={'path':Path(b.data.filepath).name,'engine':s.render.engine,'frames':s.frame_end,'images_error':dang,'evaluated_native_landmarks':allf,'flags':'Evidence, not visual or contact PASS'};Path('qa/'+os.getenv('DAD_VER','V1')+'-reopen.json').write_text(json.dumps(report));print('Clean',len(dang),len(allf))
