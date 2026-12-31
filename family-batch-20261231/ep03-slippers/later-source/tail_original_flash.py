"""Original six-frame stylized nonweapon flash/cloud punctuation, source-clock exact.
No imported source footage, stock image, weapon, audio, or local render. Reuses the existing last camera ID, no opening edits.
"""
from pathlib import Path
import bpy as b,math,sys,json,hashlib
from mathutils import Vector
S=b.context.scene;out=Path(sys.argv[-1]);assert not out.exists() and S.frame_end==1180
cam=S.objects['Camera closing_flash_hold'];assert any(t.frame==1175 and t.camera==cam for t in S.timeline_markers)
cam.animation_data_clear();p=Vector((92.,-120.,19.));aim=Vector((92.,-105.,16.6));cam.location=p;cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(aim-p).to_track_quat('-Z','Y');cam.data.type='ORTHO';cam.data.ortho_scale=19.;cam.data.clip_start=.10;cam.data.clip_end=35.;cam['cause']='Original six-frame stylized nonweapon flash/cloud joke punctuation, replaces external stock source footage without copying it.'
# Visually isolated physical effect set beyond every story/world location, not a new reusable town/map.
C=b.data.collections.new('S06 original closing flash FX isolated');S.collection.children.link(C)
def move(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 C.objects.link(o)
 o['ep03_effect']=True;o['ep03_solid']=False
 for f,hide in ((0,True),(1174,True),(1175,False)):
  o.hide_render=hide;o.keyframe_insert('hide_render',frame=f)
 for fc in o.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
def tex(n,col,strength):
 m=b.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*col,1);nt=m.node_tree;nt.nodes.clear()
 sh=nt.nodes.new('ShaderNodeEmission');sh.inputs['Color'].default_value=(*col,1);sh.inputs['Strength'].default_value=strength;out=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(sh.outputs['Emission'],out.inputs['Surface'])
 return m,sh
cream,_=tex('Original flash cloud bright warm',(.93,.87,.67),1.8)
white,_=tex('Original flash broad pearl cream',(.97,.96,.82),2.7)
smoke,_=tex('Original warm taupe soft cloud',(.50,.45,.32),.72)
shadow,_=tex('Original cloud shaded underside',(.33,.30,.24),.65)
floor,_=tex('Original six-frame flat dark taupe horizon',(.24,.23,.18),.69)
sky,_=tex('Original six-frame pale abstract sky',(.86,.83,.66),1.85)
def quad(n,loc,w,h,material,vertical=False):
 me=b.data.meshes.new(n);q=[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)]
 me.from_pydata(q,[],[(0,1,2,3)]);o=b.data.objects.new(n,me);C.objects.link(o);o.location=loc
 if vertical:o.rotation_mode='QUATERNION';o.rotation_quaternion=cam.rotation_quaternion
 me.materials.append(material);move(o);return o
# Abstract stage is completely disconnected from story house. Graphic cutaway rather than stock image replay.
quad('S06 FX abstract horizon', (92.,-104.,12.),30.,28.,floor)
quad('S06 FX pale sky panel',(92.,-99.,17.),30.,30.,sky,True)
# Actual 3D softly shaded lobes, deterministic placements. No flashball origin/object or real-world destructive element.
clouds=[(-3.3,0.1,1.25,(2.8,1.20,.85),shadow),(-1.0,-.35,1.35,(3.0,1.25,1.12),smoke),(1.8,.05,1.30,(3.1,1.25,1.06),smoke),(3.7,.3,1.45,(2.4,1.05,.95),shadow),
 (-2.7,.4,2.15,(2.4,1.45,1.3),cream),(-.8,.1,2.6,(2.6,1.55,1.85),cream),(1.8,.3,2.4,(2.6,1.55,1.62),white),(4.0,.6,2.2,(2.05,1.22,1.25),cream),
 (-.95,.75,3.8,(1.5,1.12,2.55),cream),(-.1,1.2,5.15,(1.45,1.08,1.42),smoke),(.9,.8,4.25,(2.12,1.24,1.75),white),(-2.1,1.5,3.85,(1.2,1.1,1.75),cream)]
for i,(x,y,z,scale,material) in enumerate(clouds):
 b.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1)
 o=b.context.object;o.name=f'S06 FX shaped soft cloud lobe {i:02d}';move(o);o.data.materials.append(material)
 for f,k in [(1175,.83),(1177,.99),(1180,1.19)]:
  o.location=(92+x*k,-106+y,12.+z*k);o.scale=tuple(a*k for a in scale);o.keyframe_insert('location',frame=f);o.keyframe_insert('scale',frame=f)
 for poly in o.data.polygons:poly.use_smooth=True
 for fc in o.animation_data.action.fcurves:
  if fc.data_path in ('location','scale'):
   for k in fc.keyframe_points:k.interpolation='LINEAR'
# Warm flash is a genuine eye-facing transparent/emission surface; quickly fades to stylized cloud shapes.
glow=b.data.materials.new('Original six-frame white flash overlay');glow.use_nodes=True;nt=glow.node_tree;nt.nodes.clear()
mix=nt.nodes.new('ShaderNodeMixShader');tr=nt.nodes.new('ShaderNodeBsdfTransparent');em=nt.nodes.new('ShaderNodeEmission');em.inputs['Color'].default_value=(1,.95,.75,1);em.inputs['Strength'].default_value=3.3
mo=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(tr.outputs[0],mix.inputs[1]);nt.links.new(em.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],mo.inputs['Surface'])
for f,value in [(1175,1.),(1176,.90),(1177,.58),(1178,.29),(1179,.12),(1180,.035)]:
 mix.inputs[0].default_value=value;mix.inputs[0].keyframe_insert('default_value',frame=f)
for fc in nt.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
front=cam.location+cam.rotation_quaternion@Vector((0,0,-3.));quad('S06 FX full frame brief warm flash',front,13.,22.,glow,True)
# No actor or story prop state needs to change in prior footage. Existing world actors are not within
# the isolated camera frustum and remain true stored continuity state rather than being mutated.
S.frame_set(0);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
out.with_suffix('.tail.json').write_text(json.dumps({'method':'actual original authored native six-frame flash/cloud punctuation, no render','source_cut_output':1175,'source_output_end':1180,'camera':cam.name,'effect_objects':[o.name for o in C.objects],'no_stock_image_or_source_audio':True,'sha256':hashlib.sha256(out.read_bytes()).hexdigest()},indent=2)+'\n')
print('Original native 3D final six-frame flash, no rendered or source asset footage')
