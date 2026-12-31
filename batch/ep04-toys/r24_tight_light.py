"""Retained R24 authored camera/acting, with only R25 calibrated practical energies."""
import bpy as b
from mathutils import Vector as V, Quaternion as Q
from math import radians
# R25 source-authored room calibration; actual R23 and R24 endpoints bracketed via
# native AgX transfer and direct UV/shoulder ray coverage. Only these watts changed.
R25_WATTS = {
 'R24 lounge warm window key': 80.0,
 'R24 lounge wall bounce soft fill': 29.0,
 'R24 warm hall ceiling complex bounce': 37.0,
 'R24 hall frontal diffuse face fill': 60.0,
}
def apply():
 S=b.context.scene;O=b.data.objects
 def key(o,p,f,v):
  setattr(o,p,v);o.keyframe_insert(p,frame=f)
 def lens(n,spec):
  name,focal,rows=spec
  o=O[name];o.animation_data_clear();o.data.lens=focal
  for f,l,t in rows:
   key(o,'location',f,l);key(o,'rotation_quaternion',f,(V(t)-V(l)).to_track_quat('-Z','Y'))
  for fc in o.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='LINEAR'
 def practical(name,position,target,color,size,a,z):
  l=b.data.lights.new(name,'AREA');l.shape='DISK';l.size=size;l.color=color
  energy=R25_WATTS[name]
  o=b.data.objects.new(name,l);S.collection.objects.link(o);o.location=position
  o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
  for f,w in [(1,0),(a,energy),(z+1,0)]:key(l,'energy',f,w)
  for fc in l.animation_data.action.fcurves:
   for q in fc.keyframe_points:q.interpolation='CONSTANT'
  o['source_scene_justification']='Diffuse diegetic window/ceiling bounce below the room ceiling, active only for the intended room interval.'
  return o
 # The R23 physical ceiling blocked the original z10 key. These explicitly below-ceiling broad practical fills solve that.
 # Entrance stays byte-semantic identical at f17: zero power on each added practical before the lounge edit.
 practical('R24 lounge warm window key',(-2.7,-1.9,7.95),(.0,3.48,4.28),(1.0,.88,.72),5.6,45,171)
 practical('R24 lounge wall bounce soft fill',(3.45,-4.60,6.35),(.18,3.22,3.8),(.88,.92,1.0),6.4,45,171)
 practical('R24 warm hall ceiling complex bounce',(-2.2,-2.85,6.85),(-.12,-1.33,2.03),(1.0,.87,.7),5.3,172,220)
 practical('R24 hall frontal diffuse face fill',(1.42,-6.72,2.18),(-.73,-1.80,1.5),(1.0,.94,.87),5.0,172,220)
 lens('E',('01E Excuse sign and lifted toy',39,[(126,(-1.05,-8.30,4.26),(-.40,3.12,3.83)),(171,(-.83,-7.99,4.22),(-.35,3.05,3.76))]))
 lens('F',('01F Prone push below eye level',31,[(172,(1.76,-9.78,2.88),(.20,-2.42,2.03)),(220,(1.65,-9.64,2.81),(.22,-2.53,1.97))]))
 # Actual Misc59 feature surface had strongly downward normals. Lift the original neck just
 # enough for eyes and teeth to face the lower observer and real room bounce, on the same rig.
 D=O['DAD | R6'];head=D.pose.bones['Head'];space=Q((1,0,0),radians(-25))
 for f in range(172,221):
  S.frame_set(f)
  m=D.matrix_world@head.parent.matrix@head.parent.bone.matrix_local.inverted()@head.bone.matrix_local
  q=m.to_quaternion();old=head.rotation_quaternion.normalized()
  key(head,'rotation_quaternion',f,q.inverted()@space@q@old)
 # The former under-torso dip hid the true grin in the last third of the push. Keep the same
 # short source-cued head travel by bridging two genuinely camera-facing native pose anchors.
 S.frame_set(205);a=head.rotation_quaternion.normalized()
 S.frame_set(216);z=head.rotation_quaternion.normalized()
 for f in range(206,216):
  t=(f-205)/11;S.frame_set(f);key(head,'rotation_quaternion',f,a.slerp(z,t))
 for c in D.animation_data.action.fcurves:
  if c.data_path=='pose.bones["Head"].rotation_quaternion':
   for k in c.keyframe_points:
    if 172<=k.co.x<=220:k.interpolation='LINEAR'
   c.update()
 S['R24 lighting policy']='Targeted lounge/hall readable frontal visible light; actual source stills 143/196 pending independent QA. Entrance not retaken.'
