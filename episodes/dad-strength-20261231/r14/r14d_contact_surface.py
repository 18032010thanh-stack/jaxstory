import os
import bpy as b,math,json
from pathlib import Path
from mathutils import Vector as V,Matrix
P=Path(os.environ['DAD_ART_ROOT']);s=b.context.scene;D=b.data.objects['DAD | R6'];gr=b.data.objects['DS.fridge grip'];hand=b.data.objects['R14.weak sculpt Right Hand']
def center(ob):
 eo=ob.evaluated_get(b.context.evaluated_depsgraph_get());q=[eo.matrix_world@V(v) for v in eo.bound_box];return (V([min(v[i] for v in q) for i in range(3)])+V([max(v[i] for v in q) for i in range(3)]))/2
def orient_hand(pb,t):
 # Compare actual evaluated displayed palm centre, not just armature tail with a different visual mesh.
 dp=b.context.evaluated_depsgraph_get();q=D.matrix_world.inverted()@center(hand);origin=pb.head;tar=D.matrix_world.inverted()@t
 if (q-origin).length<1e-6 or (tar-origin).length<1e-6:return
 rot=(q-origin).rotation_difference(tar-origin);pb.matrix=Matrix.Translation(origin)@rot.to_matrix().to_4x4()@Matrix.Translation(-origin)@pb.matrix
 b.context.view_layer.update()
def record(g):
 q=center(hand);v=center(gr);return [g,list(q),list(v),round((q-v).length,4)]
# Frame-specific local rig movement during only the source struggle before it actually falls.
records=[]
for g in range(0,83):
 s.frame_set(g+1);b.context.view_layer.update();pb=D.pose.bones['Right Arm'];rotmode=pb.rotation_mode
 raw=D.location.copy();target=center(gr);target.z=4.95+min(.44,.5*math.sin(math.pi*g/126));target.y-=.12
 before=record(g)
 for passi in range(4):
  orient_hand(pb,target);q=center(hand);diff=target-q
  if passi<3:
   D.location.x+=max(-.28,min(.28,diff.x))*.85;D.location.y+=max(-.28,min(.28,diff.y))*.85;b.context.view_layer.update()
 if (D.location-raw).length>1.25:raise RuntimeError('contact correction too large; do not stretch body')
 D.keyframe_insert(data_path='location',frame=g+1,group='R14 source grip positions')
 pb.keyframe_insert(data_path='rotation_quaternion',frame=g+1,group='R14 source evaluated grip')
 after=record(g);records.append({'ordinal':g,'before_to_handle_center':before[-1],'corrected_center_distance':after[-1],'visual_palm_center':after[1],'actual_handle_center':after[2],'root_shift':list(D.location-raw),'rig_rotation_mode':rotmode})
# Source shirt actual words are read from f703. Do not label this font/graphic as identical artwork from author.
for o in b.data.objects:
 if o.type=='FONT' and o.name.startswith('R14.YOU'):
  o.data.body="don't\nmake\nme\nmad";o.data.size=.21;o.data.space_line=.9
 if o.type=='FONT' and o.name.startswith('R14.♥'):o.data.body='●';o.data.size=.16
# Slight physical kitchen counter shift to match source near right side foreground. Existing door path stays clear.
for name in ['DS.island','DS.island top']:
 o=b.data.objects.get(name)
 if o:
  o.location.x-=.75;o.location.y-=1.45;o.scale.y*=1.32
# Source floor joints subtle, not black grid; separate material from metal handles.
m=b.data.materials.new('R14.floor grout subtle');m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.68,.62,.49,1)
for o in b.data.objects:
 if o.name.startswith('DS.tile joint'):
  o.data.materials.clear();o.data.materials.append(m)
# Increase source-visible grass micro-pattern rather than accidental smooth field: preserve original T1 texture asset license,
# use its existing genuine image material on episode turf with independent UV mapping. New diffuse remains scene-specific.
m=b.data.materials['DS.spring turf'];nt=m.node_tree;tex=next((x for x in nt.nodes if x.type=='TEX_NOISE'),None)
if tex:tex.inputs['Scale'].default_value=9.0;tex.inputs['Detail'].default_value=3.5
rr=next((x for x in nt.nodes if x.type=='VALTORGB'),None)
if rr:
 for e,col in zip(rr.color_ramp.elements,[(.034,.14,.025,1),(.10,.31,.046,1),(.28,.55,.096,1)]):e.color=col
# Save as isolated candidate, no old file replaced; preserves exact original scene clock.
s.frame_set(25);b.context.preferences.filepaths.save_version=0;b.ops.file.pack_all();b.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14D.blend'),compress=True,relative_remap=False)
(P/'qa/R14D_S01_palm-center.json').write_text(json.dumps(records,indent=2));print('R14D',len(records),max(x['corrected_center_distance'] for x in records),flush=True)

