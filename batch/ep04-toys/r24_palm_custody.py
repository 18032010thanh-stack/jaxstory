"""Actual staged R24 physical underside palm support of the same licensed rigid toy."""
import bpy as b
from mathutils import Vector as V,Quaternion as Q
from math import radians
def apply():
 S=b.context.scene; O=b.data.objects; D=O['DAD | R6']; T=O['P01 unique carry-size fire engine']; W=D.pose.bones['Right Hand']; P=O['Right Hand | sculpt']
 def key(o,p,f,v):
  setattr(o,p,v);o.keyframe_insert(p,frame=f)
 def hand():
  e=P.evaluated_get(b.context.evaluated_depsgraph_get());m=e.to_mesh()
  try:return [e.matrix_world@v.co for v in m.vertices]
  finally:e.to_mesh_clear()
 rows=[]
 base={}
 # Source 248->250 is an explicit cut after the toy exits upward from the baby reaction.
 for f in range(126,172):
  S.frame_set(f);base[f]=(T.location.copy(),T.rotation_quaternion.copy(),W.rotation_quaternion.copy())
 for f in range(126,172):
  S.frame_set(f);old,qt,q=base[f];u=1.0
  wb=(D.matrix_world@W.parent.matrix@W.parent.bone.matrix_local.inverted()@W.bone.matrix_local).to_quaternion()
  key(W,'rotation_quaternion',f,wb.inverted()@Q((1,0,0),radians(-30*u))@wb@q);b.context.view_layer.update()
  pts=hand();v=sorted(x.z for x in pts);selection=[x for x in pts if x.z>=v[int(.65*len(v))]]; h=sum(selection,V())/len(selection)
  held=h+V((0,.04,-.05)); out=old.lerp(held,u)
  key(T,'location',f,out);key(T,'rotation_quaternion',f,qt)
  rows.append({'frame':f,'u':u,'desired_world_vertical_support_fraction':.5,'prop_world_location':list(out)})
 for o,keypath in [(D,{'pose.bones["Right Hand"].rotation_quaternion'}),(T,{'location','rotation_quaternion'})]:
  for c in o.animation_data.action.fcurves:
   if c.data_path in keypath:
    for point in c.keyframe_points:
     if 126<=point.co.x<=171:point.interpolation='LINEAR'
    c.update()
 return rows
