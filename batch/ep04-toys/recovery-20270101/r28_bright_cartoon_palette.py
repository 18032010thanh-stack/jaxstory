"""EP04 owner art direction change: brighter colorful handmade cartoon, not a realistic grade.

A separate art-only module for the R26 pinned package + reconstructed source action.
No object geometry, casting, actor shaders, pose, lights, camera or global display
transform is changed; only designated self-built set's camera-facing ambient color.
Cycles non-camera light paths keep exactly their original shader as before.
"""
import json
from pathlib import Path
import bpy as b

# RGB in sRGB source-relative art direction; not an assertion of achieved output.
# Each tuple: visible pigment, camera diffuse floor (linear), camera-only mix weight.
LOUNGE = {
 'R23 Lounge mint back wall': ('79D5AC', .83, .66),
 'R23 Lounge mint right shoulder': ('86DBB7', .83, .67),
 'R23 Lounge mint left shoulder': ('80D5AF', .83, .66),
 'R23 Lounge physically shaded ceiling': ('F9F4E7', .67, .49),
 'R23 Lounge cream baseboard': ('F4E4CA', .63, .38),
 'R23 Lounge crown from actual ceiling': ('FFF4E2', .69, .51),
 'R23 Lounge support matched rug': ('E8D3AA', .54, .26),
 'R23 Lounge terracotta sofa back': ('E66152', .62, .33),
 'R23 Lounge terracotta sofa seat': ('E36C58', .59, .31),
 'R23 Lounge terracotta sofa base': ('BC4D42', .43, .26),
}
HALL = {
 'R23 Hall real amber end wall': ('F8BF36', .83, .70),
 'R23 Hall amber longitudinal side': ('F8C646', .83, .69),
 'R23 Hall amber longitudinal side.001': ('F8C646', .83, .69),
 'R23 Hall true low-view ceiling': ('FBF3DF', .75, .71),
 'R23 Hall native maple floor extension': ('D9914C', .58, .32),
 'R23 Hall runner foreground extension': ('C8152C', .58, .45),
 'R23 Hall far blue-grey room door': ('56ABC3', .60, .40),
 'R23 Hall far door top rail': ('F4DFC0', .65, .42),
 'R23 Hall baseboard': ('F9E9C8', .63, .41),
 'R23 Hall baseboard.001': ('F9E9C8', .63, .41),
}
TIMED_HALL_ONLY = {
 'Entry rug': ('C8152C', .58, .45),
 'Hall rug selvedge': ('F2A624', .64, .33),
 'Hall rug selvedge.001': ('F2A624', .64, .33),
}
REQUIRED = {
 'R23 Lounge mint back wall','R23 Lounge mint right shoulder','R23 Lounge mint left shoulder',
 'R23 Lounge physically shaded ceiling','R23 Hall real amber end wall',
 'R23 Hall amber longitudinal side','R23 Hall true low-view ceiling',
 'R23 Hall runner foreground extension','Entry rug',
}
ACTORS = ('DAD | R6','BabySister','Redhead')
def rgb(hexcode):
 def to_linear(x):
  x=x/255.0
  return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
 return (*[to_linear(int(hexcode[i:i+2],16)) for i in (0,2,4)],1.0)
def render_shader_pointer(slot):
 node=next(n for n in slot.node_tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output and n.target in ('ALL','CYCLES'))
 link=node.inputs['Surface'].links
 assert len(link)==1
 return node,link[0].from_socket
def scope(obj,hexcode,em,amount,time_guard):
 assert obj.type=='MESH' and len(obj.material_slots)==1 and obj.name not in {v.name for name in ACTORS for v in [b.data.objects[name],*b.data.objects[name].children_recursive]}
 old=obj.material_slots[0].material
 assert old and old.use_nodes and not old.get('EP04_R28_camera_color'),obj.name
 assert obj.data.users>=1
 # A local per-object slot preserves other sets that use the same original stock color.
 ma=old.copy()
 ma.name='EP04 R28 Bright Cartoon | '+obj.name
 ma['EP04_R28_camera_color']=hexcode
 sl=obj.material_slots[0];sl.link='OBJECT';sl.material=ma
 n=ma.node_tree
 output,old_shader=render_shader_pointer(ma)
 original_node=old_shader.node.name
 for edge in list(output.inputs['Surface'].links):n.links.remove(edge)
 p=n.nodes.new('ShaderNodeLightPath');p.name='EP04 R28 Visible camera surfaces only'
 strength=n.nodes.new('ShaderNodeMath');strength.operation='MULTIPLY';strength.name='EP04 R28 camera ambient blend amount'
 n.links.new(p.outputs['Is Camera Ray'],strength.inputs[0])
 strength.inputs[1].default_value=amount
 if time_guard:
  for frame,r in ((1,0.0),(171,0.0),(172,amount),(220,amount),(221,0.0)):
   strength.inputs[1].default_value=r
   strength.inputs[1].keyframe_insert('default_value',frame=frame)
  for fc in n.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='CONSTANT'
 light=n.nodes.new('ShaderNodeEmission');light.name='EP04 R28 Pigmented ambient camera floor, matte cartoon'
 light.inputs['Color'].default_value=rgb(hexcode);light.inputs['Strength'].default_value=em
 mix=n.nodes.new('ShaderNodeMixShader');mix.name='EP04 R28 softly retain shading on real room geometry'
 n.links.new(strength.outputs[0],mix.inputs[0]);n.links.new(old_shader,mix.inputs[1])
 n.links.new(light.outputs[0],mix.inputs[2]);n.links.new(mix.outputs[0],output.inputs['Surface'])
 assert mix.inputs[1].links[0].from_node.name==original_node
 return {'object':obj.name,'old_material':old.name,'new_camera_palette':hexcode,'weight':amount,'visible_radiance':em,
         'original_non_camera_shader_node':original_node,'only_hall_frames_172_220':time_guard}
def actor_references():
 return {v.name:{'material_slots':[m.material.name if m.material else None for m in v.material_slots],
                 'vertex_count':len(v.data.vertices) if v.type=='MESH' else None}
         for name in ACTORS for v in [b.data.objects[name],*b.data.objects[name].children_recursive]}
def art_state():
 s=b.context.scene
 return {'actor_slot_and_mesh':actor_references(),
         'transform':s.view_settings.view_transform,'look':s.view_settings.look,'exposure':s.view_settings.exposure,'gamma':s.view_settings.gamma,
         'engine':s.render.engine,'active_calendar_pose_cameras':sorted((m.name,m.frame,m.camera.name if m.camera else None) for m in s.timeline_markers),
         'current_lights':{o.name:(o.type,o.data.energy,tuple(o.data.color),tuple(o.location)) for o in s.objects if o.type=='LIGHT'}}
def apply():
 s=b.context.scene;assert s.render.engine=='CYCLES','this camera-ray art treatment was written for Cycles'
 all_selected=set(LOUNGE)|set(HALL)|set(TIMED_HALL_ONLY)
 missing=REQUIRED-{n for n in all_selected if n in b.data.objects}
 if missing:raise RuntimeError(f'Missing exact self-built rooms: {sorted(missing)}')
 before=art_state()
 changed=[]
 for data in (LOUNGE,HALL,TIMED_HALL_ONLY):
  for n,(color,floor,weight) in data.items():
   o=b.data.objects.get(n)
   if o:changed.append(scope(o,color,floor,weight,data is TIMED_HALL_ONLY))
 after=art_state();assert before==after,'protected cast/scene controls changed'
 s['EP04_owner_bright_cartoon_direction']='2027-01-01; bright cream ceilings, vibrant mint/golden walls and a deep saturated red runner. No global gain or cast overrides.'
 return {'scope':'EP04 style witness, not final or motion approval','changed_environment_objects':changed,
         'protected_before_equals_after':True,
         'unchanged_scene_color_management':{n:before[n] for n in ('transform','look','exposure','gamma','engine')},
         'native_limit':'Proposed values are not claimed as achieved raster luminance; compare actual GitHub images at output 143 and 196.'}
if __name__=='__main__':
 import sys
 argv=sys.argv[sys.argv.index('--')+1:]
 dest,evidence=map(Path,argv)
 result=apply()
 evidence.write_text(json.dumps(result,indent=2)+'\n')
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True,relative_remap=True)
 print('Verified protected controls identical; wrote private bright-cartoon native scene, no rendering.')
