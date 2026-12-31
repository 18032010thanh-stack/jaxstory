import os
import bpy as B,math
from pathlib import Path
from mathutils import Vector as V
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;D=B.data.objects['DAD | R6'];Son=B.data.objects['Son'];Y=B.data.objects['Baby'];sg=B.data.objects['DS.back sign'];C=s.camera
# Actual Q3 source weak pelvis gap: existing approved R6 raw body intact, one source pants waist display shell
# parented to the existing Torso bone, no new bones/animation controls. Derived from evaluated approved sculpt overlap.
s.frame_set(322);B.context.view_layer.update();ob0=B.data.objects['R14.weak sculpt Torso'];ls=[B.data.objects['R14.weak slim '+x+' leg display'] for x in ['Left','Right']];q=[o.matrix_world@V(p) for o in ls for p in o.bound_box];q0=[ob0.matrix_world@V(p) for p in ob0.bound_box];cx=(min(p.x for p in q)+max(p.x for p in q))/2;cy=(min(p.y for p in q)+max(p.y for p in q))/2;z0=min(p.z for p in q0);top=max(p.z for p in q);rx=(max(p.x for p in q)-min(p.x for p in q))/2;ry=(max(p.y for p in q)-min(p.y for p in q))/2
verts=[];faces=[];n=48
for dz,fx,fy in [(-.22,.84,.72),(.02,.99,.88),(.30,.94,.83),(.56,.74,.70)]:
 for j in range(n):
  t=2*math.pi*j/n;verts.append((rx*fx*math.cos(t),ry*fy*math.sin(t),z0+dz))
for i in range(3):
 for j in range(n):faces.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
faces.extend([tuple(range(n-1,-1,-1)),tuple(3*n+j for j in range(n))]);m=B.data.meshes.new('R14 approved weak pants waist display');m.from_pydata(verts,[],faces);m.update();m.materials.append(ls[0].active_material)
for f in m.polygons:f.use_smooth=len(f.vertices)==4
o=B.data.objects.new(m.name,m);s.collection.objects.link(o);o.parent=D;o.parent_type='BONE';o.parent_bone='Torso';o.matrix_world.translation=(cx,cy,0);o.hide_render=False;o.keyframe_insert('hide_render',frame=1);o.hide_render=True;o.keyframe_insert('hide_render',frame=1740)
for fc in o.animation_data.action.fcurves:
 for p in fc.keyframe_points:p.interpolation='CONSTANT'
# Source first family shot observed oblique from side of right-column; preserve source-facing profiles, not lineup.
for f in range(297,385):
 s.frame_set(f+1);u=min(1,max(0,(f-297)/9));u=u*u*(3-2*u)
 for a in [D,Son,Y,sg]:a.location.y-=1.7*u;a.keyframe_insert('location',frame=f+1)
 D.rotation_euler.z+=.42*u;D.keyframe_insert('rotation_euler',frame=f+1);Son.rotation_euler.z+=.85*u;Son.keyframe_insert('rotation_euler',frame=f+1);Y.location.x+=.8*u;Y.keyframe_insert('location',frame=f+1);sg.location.x+=.8*u;sg.keyframe_insert('location',frame=f+1)
for f in [297,321,349,384]:
 s.frame_set(f+1);p=D.location.copy();C.location=p+V((-1.1,12.4,5.3));C.rotation_euler=(p+V((-.52,0,4.0))-C.location).to_track_quat('-Z','Y').to_euler();C.data.lens=25.5;C.keyframe_insert('location',frame=f+1);C.keyframe_insert('rotation_euler',frame=f+1);C.data.keyframe_insert('lens',frame=f+1)
# Source truck path neutral daylight instead of yellow: existing path material may be textured, remove only its color link and
# choose source neutral sRGB grey. Actual grass/brick textures remain untouched. Keep path variations in source scene.
m=B.data.materials.get('DS.walkway')
if m and m.use_nodes:
 n=m.node_tree.nodes.get('Principled BSDF')
 for l in list(n.inputs['Base Color'].links):m.node_tree.links.remove(l)
 n.inputs['Base Color'].default_value=(.48,.55,.57,1)
# Source driver cargo tall narrow truck. Scale only existing new episode cab and cargo display assembly (no vehicle controller)
# vertically, preserving lower wheels/chassis and actual truck motion/positions. Cargo box from source pale yellow-green.
T=B.data.objects['DS.banana truck full assembly']
for ob in T.children_recursive:
 if ob.type=='MESH' and ('delivery box' in ob.name.lower() or 'cab roof' in ob.name.lower() or 'cab side vertical post' in ob.name.lower() or 'front glacis' in ob.name.lower() or 'cab rear pillar' in ob.name.lower()):
  if ob.parent==T:ob.location.z=1.0+(ob.location.z-1.0)*1.12;ob.scale.z*=1.12
  if 'delivery box' in ob.name.lower():
   for m in ob.data.materials:
    if m.use_nodes:
     n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(.62,.78,.19,1)
# Roof banana follows taller cargo surface as the same physical assembly.
for ob in T.children_recursive:
 if 'roof crescent' in ob.name.lower() or 'upright roof banana' in ob.name.lower():ob.location.z+=.55
s.frame_set(322);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14Q4.blend'),compress=True,relative_remap=False)
