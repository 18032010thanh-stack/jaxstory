import os
import bpy as B
from pathlib import Path
from mathutils import Vector as V
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;s.frame_set(277)
# Exact physical E light canary independently accepted at source g276, no geometry/pose/key/camera changes.
m=B.data.materials['DS.porcelain'].copy();m.name='R14 source fridge white nonclipping';q=m.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(.48,.53,.53,1);q.inputs['Roughness'].default_value=.82
for n in ['DS.freezer front','DS.lower fridge swinging']:B.data.objects[n].data.materials[0]=m
# The same physical refrigerator material exists in both kitchen shots. Light energy is local to approved final reveal only,
# original other room/exterior animation kept. No global exposure or post-process.
su=B.data.objects['DS.direct sunshine'].data
for f,e in [(1,3.1),(236,3.1),(237,2.1),(297,2.1),(298,3.1),(2916,3.1)]:su.energy=e;su.keyframe_insert('energy',frame=f)
d=B.data.lights.new('R14 source living face soft bounce','AREA');d.shape='DISK';d.size=3.;d.color=(1,.94,.87);o=B.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=(5,-7.8,5.25);o.rotation_euler=(V((5,-3.7,4.55))-o.location).to_track_quat('-Z','Y').to_euler();cl=B.data.collections.new('R14 source indoor face light receivers');s.collection.children.link(cl)
for x in B.data.objects['Son'].children_recursive:
 if x.type=='MESH':cl.objects.link(x)
o.light_linking.receiver_collection=cl
for f,e in [(1,0),(236,0),(237,85),(297,85),(298,0),(2916,0)]:d.energy=e;d.keyframe_insert('energy',frame=f)
for x in [d,su]:
 for fc in x.animation_data.action.fcurves:
  for p in fc.keyframe_points:p.interpolation='CONSTANT'
s.frame_set(277);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14S_E.blend'),compress=True,relative_remap=False)
