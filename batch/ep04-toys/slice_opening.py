"""Derive only the first coherent action scope on a complete assembled native timeline.
Authored geographic limits are actual geometry and light nodes, not hidden defects. Keep
all characters and cast identities, all camera keys, both relevant signs, and the unique
toy truck. The complete native remains private for proper inter-scope continuity.
"""
import bpy as b, sys
from pathlib import Path
S=b.context.scene
dest=Path(sys.argv[sys.argv.index('--')+1])
def group(root):return [root,*root.children_recursive]
names=[];keep=set()
for n in ['SET Entry and stairless hall','Redhead','DAD | R6','BabySister','WindowMom','RespondingFirefighterA','RespondingFirefighterB',
 'Commuter0','Commuter1','Commuter2','P01 unique carry-size fire engine','First claim sign','First gate sign']:
 keep.update(group(b.data.objects[n]))
keep.update(o for o in S.objects if o.type in ('CAMERA','LIGHT'))
for n in list(S.objects):
 if n not in keep:b.data.objects.remove(n,do_unlink=True)
S['scope']='Opening action only: output ordinals 0–219; other sets not needed in these doorway/interior cameras.'
S['slice_scene']='toys-01-entry'
S.render.resolution_x=432;S.render.resolution_y=768;S.render.resolution_percentage=100;S.frame_set(1);b.context.view_layer.update()
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True)
print('OPENING_SCOPE',len(S.objects),'native objects; no render')
