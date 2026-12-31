"""R7 opening geometry-only correction; supports source update and bounded native replay.
Keep every camera and cast transform unchanged. The door is now physically wide/tall
enough for the already-locked actor silhouette to clear.
"""
def apply(objects):
 def set_box(n,l,scale):
  o=objects[n];o.location=l;o.scale=scale
 set_box('Entry west wall',(-5.80,8,4.55),(3.90/5.10,1,9.10/7.60))
 set_box('Entry east wall',(5.80,8,4.55),(3.90/5.70,1,9.10/7.60))
 set_box('Entry seam header',(0,8,9.33),(7.88/4.10,1,.83/.80))
 set_box('Door clear stained casing',(-3.79,7.93,4.46),(1,1,8.92/6.85))
 set_box('Door clear stained casing.001',(3.79,7.93,4.46),(1,1,8.92/6.85))
 set_box('Door stained lintel',(0,7.93,8.98),(7.77/5.18,1,1))
 x=objects['Entry door swung away from hand path'];x.location.x=3.83;x.rotation_euler.z=-1.28142
 x['authored_clearance']='Corrected after actual BVH while preserving exclusive authoring caster scope and camera locks.'
if __name__=='__main__':
 from pathlib import Path
 import sys,bpy as b
 o=Path(sys.argv[sys.argv.index('--')+1]);apply(b.data.objects);b.context.view_layer.update()
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(o.resolve()),compress=True,relative_remap=True)
