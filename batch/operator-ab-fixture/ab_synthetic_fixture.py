"""Public primitive-only animation A/B fixture creation. Does not render."""
import bpy as b, json,sys
from pathlib import Path
from mathutils import Vector as V
p=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert p.name=='fixture.blend' and not p.exists()
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;r=s.render
s.name='Public fixture: two camera states and transparent card'
s.frame_start=5;s.frame_end=20;s.frame_step=1
r.engine='CYCLES';r.resolution_x=96;r.resolution_y=160;r.resolution_percentage=100
r.fps=30;r.fps_base=1;r.use_border=False;r.use_multiview=False;r.film_transparent=False;r.use_persistent_data=True
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.compression=60
s.cycles.device='CPU';s.cycles.samples=5;s.cycles.use_denoising=True;s.cycles.seed=2195;s.cycles.use_animated_seed=False
s.cycles.transparent_max_bounces=5
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.world=b.data.worlds.new('Synthetic world');s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.32,.52,.78,1)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.56
def phong(n,c,rough):
 m=b.data.materials.new(n);m.use_nodes=True;z=m.node_tree.nodes.get('Principled BSDF');z.inputs['Base Color'].default_value=(*c,1.0);z.inputs['Roughness'].default_value=rough;return m
def apply(o,m,n):
 o.data.materials.append(m);o.name=n;return o
def anim(o,channel,name,records):
 for f,x in records:
  setattr(o,channel,x);o.keyframe_insert(data_path=channel,frame=f)
 for j in o.animation_data.action.fcurves:
  for k in j.keyframe_points:k.interpolation=name
b.ops.mesh.primitive_plane_add(size=13);apply(b.context.object,phong('Plain warm floor',(.58,.36,.20),.58),'Original plane')
b.ops.mesh.primitive_cube_add(size=1.3,location=(-.75,.65,.65))
cube=apply(b.context.object,phong('Copper cube',(.71,.12,.045),.43),'Original rounded cube')
m=cube.modifiers.new('Bounded synthetic bevel','BEVEL');m.width=.12;m.segments=3
anim(cube,'rotation_euler','LINEAR',[(5,(0,0,-.42)),(20,(0,0,.54))])
b.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10,radius=.53,location=(.72,.46,.57))
ball=apply(b.context.object,phong('Sea green ball',(.041,.44,.31),.31),'Original colored sphere')
for f,v in [(5,(.70,.52,.57)),(10,(.44,.60,.81)),(17,(.73,.42,.61)),(20,(.98,.52,.57))]:
 ball.location=v;ball.keyframe_insert(data_path='location',frame=f)
# Genuine alpha mixed toward a visible colored shader, with texture-driven
# opacity holes and exactly timed stepped material state. No external images.
b.ops.mesh.primitive_plane_add(size=1.63,location=(.22,-.48,.91),rotation=(1.44,0,.22))
panel=b.context.object
m=b.data.materials.new('Native synthetic patterned alpha panel');m.use_nodes=True
t=m.node_tree;t.nodes.clear()
out=t.nodes.new('ShaderNodeOutputMaterial');clear=t.nodes.new('ShaderNodeBsdfTransparent')
color=t.nodes.new('ShaderNodeBsdfPrincipled');color.inputs['Base Color'].default_value=(.99,.77,.19,1);color.inputs['Roughness'].default_value=.36
mix=t.nodes.new('ShaderNodeMixShader');checker=t.nodes.new('ShaderNodeTexChecker');checker.inputs['Scale'].default_value=5.5
coords=t.nodes.new('ShaderNodeTexCoord');threshold=t.nodes.new('ShaderNodeMath');threshold.operation='MULTIPLY'
t.links.new(coords.outputs['Generated'],checker.inputs['Vector']);t.links.new(checker.outputs['Fac'],threshold.inputs[0])
t.links.new(threshold.outputs[0],mix.inputs[0]);t.links.new(clear.outputs[0],mix.inputs[1]);t.links.new(color.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],out.inputs['Surface'])
for f,v in [(5,.25),(11,.78),(17,.48)]:
 threshold.inputs[1].default_value=v;threshold.inputs[1].keyframe_insert('default_value',frame=f)
for j in t.animation_data.action.fcurves:
 for q in j.keyframe_points:q.interpolation='CONSTANT'
apply(panel,m,'Original exposed transparency panel')
def target(o,a):o.rotation_euler=(V(a)-o.location).to_track_quat('-Z','Y').to_euler()
def cam(n,p0,p1,point,f1,f2):
 c=b.data.cameras.new(n);c.lens=38;c.clip_start=.04;c.clip_end=60
 o=b.data.objects.new(n,c);s.collection.objects.link(o)
 for f,p in ((f1,p0),(f2,p1)):
  o.location=V(p);target(o,point);o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
 s.timeline_markers.new(n,frame=f1).camera=o;return o
a=cam('CAM WIDE',(-4.4,-6.5,3.2),(-3.85,-6.13,3.05),(0,0,.62),5,12)
cam('CAM CLOSE',(3.22,-5.94,2.64),(2.86,-5.69,2.80),(0,0,.67),13,20)
s.camera=a
for name,pos,energy,size,col in [('Warm Key',(-3,-4,5),640,3,(1,.88,.65)),('Azure Fill',(3,-1,4),240,2.5,(.55,.72,1))]:
 d=b.data.lights.new(name,'AREA');d.energy=energy;d.size=size;d.color=col
 o=b.data.objects.new(name,d);s.collection.objects.link(o);o.location=pos;target(o,(0,0,.5))
s.frame_set(5);b.context.view_layer.update()
assert not b.data.images or all(i.source in ('GENERATED','VIEWER')for i in b.data.images)
assert set(o.name for o in s.objects if o.type=='CAMERA')=={'CAM WIDE','CAM CLOSE'} and len(b.data.sounds)==0
b.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
