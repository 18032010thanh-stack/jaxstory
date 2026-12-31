import bpy as b,json,math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
V=Vector;s=b.context.scene
names={'red':'Redhead | Head','dad':'R6 | Head','baby':'BabySister | Head','driver':'KarenDriver | Head'}
cases=[(17,'baby'),(106,'baby,red,dad'),(316,'baby'),(378,'driver'),(411,'baby'),(457,'red'),(566,'driver'),(665,'baby'),(739,'driver'),(940,'baby'),(1030,'driver'),(1202,'baby'),(1220,'baby'),(1270,'red'),(1293,'driver'),(1324,'baby'),(1367,'baby,red')]
for frame,role in cases:
 s.frame_set(frame);b.context.view_layer.update();deps=b.context.evaluated_depsgraph_get()
 c=s.camera;cam=c.matrix_world.translation
 report=[]
 for label in role.split(','):
  o=b.data.objects[names[label]].evaluated_get(deps)
  a=o.matrix_world.translation;front=o.matrix_world.to_quaternion()@V((0,-1,0))
  targets=[]
  for off in [(-.12,-.50,.05),(.12,-.50,.05),(0,-.50,-.14)]:
   w=o.matrix_world@V(off);d=w-cam
   hit,pos,norm,i,obj,F=s.ray_cast(deps,cam,d.normalized(),distance=d.length+.05)
   uv=world_to_camera_view(s,c,w)
   targets.append([obj.name if hit else None,[round(q,3) for q in uv]])
  report.append([label,round(front.dot((cam-a).normalized()),3),targets])
 print(frame,c.name,report)
