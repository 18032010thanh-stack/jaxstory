"""Apply to a reopened actual native. Always write a NEW edit element; never alter the frozen full-scene source."""
import bpy as b,os,math,json
from pathlib import Path as P
from mathutils import Vector as V,Euler
s=b.context.scene;kind=os.environ['RETAKE'];v=int(s.name.split()[2][1:]);root=P(b.data.filepath).parent;truth=lambda n:s.objects[n]
def clean(o,paths):
 a=o.animation_data.action if o.animation_data else None
 if a:
  for fc in list(a.fcurves):
   if fc.data_path in paths:a.fcurves.remove(fc)
def k(o,f,path,val):
 setattr(o,path,val);o.keyframe_insert(path,frame=f)
 a=o.animation_data.action
 for fc in a.fcurves:
  if fc.data_path==path:
   for p in fc.keyframe_points:
    if abs(p.co.x-f)<.01:p.interpolation='LINEAR'
def camdata(c):clean(c,['location','rotation_euler']);clean(c.data,['lens'])
def shot(c,f,target,offset,mm):
 t=V(target);q=t+V(offset);k(c,f,'location',q);k(c,f,'rotation_euler',(t-q).to_track_quat('-Z','Y').to_euler());k(c.data,f,'lens',mm)
def actorj(label,j):return next(x for x in s.objects if x.name.startswith(label+' ::') and x.name.endswith(' '+j) and x.type=='EMPTY')
def rr(o,f,ang):
 q=Euler(tuple(math.radians(x) for x in ang),'XYZ');path='rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler';k(o,f,path,q.to_quaternion() if path=='rotation_quaternion' else q)
if kind=='F-memory':
 assert s.name.split()[1]=='F'
 for label in ('Lead','Classmate'):
  for o in truth('Episode placement '+label).children_recursive:
   if o.type=='MESH':o.hide_render=True;o.hide_set(True)
 j=truth('Episode placement Pupil');t=truth('Episode placement Tyler')
 for o in (j,t):clean(o,['location','rotation_euler','rotation_quaternion'])
 for f,x,y,ang in [(146,3.17,-2.2,56),(176,3.19,-2.2,59),(214,3.08,-2.17,60),(247,3.05,-2.15,62),(275,3.00,-2.17,58)]:
  k(j,f,'location',(x,y,.14));rr(j,f,(0,0,ang))
 for f,x,y,ang in [(146,5.48,-2.0,-59),(177,5.46,-2.03,-62),(212,5.37,-2.01,-70),(249,5.30,-2.02,-65),(275,5.31,-2.05,-65)]:
  k(t,f,'location',(x,y,.14));rr(t,f,(0,0,ang))
 for label,name,poses in [('Pupil','Head',[(146,(-4,0,-3)),(175,(-13,1,6)),(208,(11,2,-14)),(245,(9,3,-19)),(275,(-2,0,5))]),('Pupil','Left Arm',[(146,(-22,6,2)),(177,(-39,-3,-3)),(208,(-74,-9,0)),(244,(-69,-14,0)),(275,(-45,-8,4))]),('Tyler','Right Arm',[(146,(-28,6,0)),(177,(-73,-8,-3)),(202,(-96,-7,-9)),(232,(-87,3,-4)),(275,(-73,6,2))]),('Tyler','Head',[(146,(5,0,7)),(181,(17,2,2)),(213,(10,1,9)),(249,(21,1,-3)),(275,(13,0,6))])]:
  jo=actorj(label,name);clean(jo,['rotation_quaternion','rotation_euler'])
  for f,aa in poses:rr(jo,f,aa)
 marks=sorted(s.timeline_markers,key=lambda m:m.frame);targets=[(4.28,-2.10,1.60),(4.47,-2.03,1.75),(3.72,-2.12,1.79),(4.56,-2.02,1.74)];offs=[(.23,-8.65,1.02),(-.61,-8.25,.68),(.95,-7.25,.37),(-.45,-7.50,.50)] if v==1 else [(-.82,-7.88,.30),(.56,-7.58,.40),(-.80,-6.95,.34),(.56,-7.70,.43)]
 for i,(f0,f1) in enumerate([(146,234),(235,248),(249,262),(263,275)]):
  c=marks[i+2].camera;camdata(c);tg=V(targets[i]);off=V(offs[i])
  shot(c,f0,tg,off,33 if i!=2 else 37);shot(c,f1,tg+V((.05,0,.035)),off+V((-.14,.13,.04)),34 if i!=2 else 38)
 # In the actual render this short, two-person memory receives its own native compositor treatment, not a source image.
 s.use_nodes=True;n=s.node_tree.nodes;n.clear();l=s.node_tree.links;src=n.new('CompositorNodeRLayers');sat=n.new('CompositorNodeHueSat');sat.inputs['Saturation'].default_value=.34
 warm=n.new('CompositorNodeMixRGB');warm.blend_type='MULTIPLY';warm.inputs[0].default_value=.65;warm.inputs[2].default_value=(1,.84,.64,1);dst=n.new('CompositorNodeComposite');l.new(src.outputs['Image'],sat.inputs['Image']);l.new(sat.outputs['Image'],warm.inputs[1]);l.new(warm.outputs[0],dst.inputs[0]);s['scope']='Use native 146-275 ONLY. Source ordinals 1608–1737. Two actors during the childhood memory. Outside this range use original R9 F, including physical lift, flag and giant.';basename=f'F-memory-V{v}.blend'
elif kind=='G-arrival':
 assert s.name.split()[1]=='G' and v==2
 c=sorted(s.timeline_markers,key=lambda m:m.frame)[0].camera;camdata(c)
 # V1 proved the silhouette from the driver's-right side. In V2 dolly low from near the front-right fender around to its edge, then resume the original reverse camera at the cut.
 shot(c,1,(3.28,4.04,1.13),(9.6,-8.70,3.50),34);shot(c,25,(3.28,4.04,1.29),(8.44,-8.32,3.72),34);shot(c,45,(3.29,4.03,1.38),(7.74,-8.16,3.96),35);shot(c,65,(3.30,4.04,1.25),(7.72,-8.60,3.62),35);s['scope']='Use native 1-65 only (global 2255–2319); keep original reverse angle through physical compression and owner who turns flat.';basename='G-arrival-V2.blend'
else:raise ValueError(kind)
s.frame_set(1 if kind=='G-arrival' else 177);b.context.view_layer.update();target=root/'bounded';target.mkdir(exist_ok=True);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(target/basename),compress=True);print('BOUNDED_RETAKE_SAVED',s['scope'],target/basename)
