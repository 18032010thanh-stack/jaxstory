"""Build a tiny synthetic scene to exercise actual evaluated preflight. No render."""
from pathlib import Path
import json
import os
import sys

import bpy

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from plan import json_file, sha

folder=Path(os.environ['RUNNER_TEMP'])/'redhead-fixture'
folder.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
scene.frame_start,scene.frame_end=1,8
bpy.ops.mesh.primitive_cube_add(size=2,location=(0,0,-1))
bpy.context.object.name='Floor'
for name, xyz in [('LeftSole',(-.2,0,0)),('RightSole',(.2,0,0)),('Focus',(0,0,1))]:
    obj=bpy.data.objects.new(name,None)
    scene.collection.objects.link(obj)
    obj.location=xyz
bpy.ops.object.camera_add(location=(0,-6,1))
cam=bpy.context.object
cam.rotation_euler=(scene.objects['Focus'].location-cam.location).to_track_quat('-Z','Y').to_euler()
scene.camera=cam
blend=folder/'fixture.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
plan=json_file(ROOT/'episodes/der-lautlose-snack/plan.json')
plan['id']='synthetic-preflight'
plan['frames']=8
plan['scenes']=[
    dict(id='s01',actors=['redhead'],frames=[0,8],
         beats=[dict(frames=[0,8],cause='fixture',action='stand',reaction='hold',mute_read='framing')],
         native={'file':blend.name,'sha256':sha(blend)},probes=[
             dict(kind='visible',object='Focus',frames=[0,8]),
             dict(kind='plant',object='LeftSole',foot='left',actor='redhead',support='Floor',frames=[0,8]),
             dict(kind='plant',object='RightSole',foot='right',actor='redhead',support='Floor',frames=[0,8]),
         ])
]
(folder/'plan.json').write_text(json.dumps(plan))
plan['scenes'][0]['probes'][1]['point']=[0,0,1]
(folder/'must-fail.json').write_text(json.dumps(plan))
