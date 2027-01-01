"""Check the saved scene without rendering. On failure the render step is skipped."""
import json
import math
import os
import hashlib
from pathlib import Path

import bpy as b
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

assert os.environ.get('GITHUB_ACTIONS') == 'true' and __debug__
source = json.loads(Path(__file__).with_name('scene.json').read_text())
root = Path(os.environ['RUNNER_TEMP'])/'voice-s01'
S = b.context.scene
b.app.handlers.render_init.append(lambda _: (_ for _ in ()).throw(RuntimeError('No rendering allowed in preflight')))
count = (source['source_end_exclusive']+1)//2
assert S.frame_start == 1 and S.frame_end == count
assert S.render.fps == 30 and S.render.fps_base == 1 and S.render.resolution_percentage == 100
assert [S.render.resolution_x,S.render.resolution_y] == [540,960]
assert S.render.engine == 'BLENDER_WORKBENCH' and S.camera.name == 'VOICE camera'
assert b.data.objects['DAD | R6'].type == 'ARMATURE'
for n in ['Redhead','Pilot']:
    assert b.data.objects[n]['donor']=='assets/cast/jax/avatar.json'
assert b.data.objects['Redhead']['cast_id']=='Redhead'
assert all(b.data.objects[n].type=='MESH' for n in ['A320 exterior - amvlab CC BY 4.0','Cabin PA speaker','Handset shell'])

def centre(ob):
    return ob.matrix_world @ (sum((Vector(v) for v in ob.bound_box),Vector((0,0,0)))/8)

variants={role:[o for o in S.objects if o.name.startswith(role+' expression Misc ')] for role in ('Dad','Redhead','Pilot')}
assert all(len(v)==4 for v in variants.values())
assert b.data.objects['Redhead hair'].parent is not None and not b.data.objects['Redhead hair'].hide_render
for seq in variants.values():
    for ob in seq:
        m=ob.active_material
        im=m.node_tree.nodes.active.image
        assert im is not None and im.packed_file is not None

checks=[]
pilot_focus={4,5,7,8}
for n in range(count):
    S.frame_set(n+1)
    b.context.view_layer.update()
    assert all(math.isfinite(x) for row in S.camera.matrix_world for x in row)
    assert all(sum(not o.hide_render for o in group)==1 for group in variants.values()),n
    beat=max(i for i,ts in enumerate(source['source_cuts']) if ts<=2*n)
    assert b.data.objects['Pacifier shield'].hide_render == (beat not in {7,8}),n
    assert b.data.objects['Teddy head'].hide_render == (beat!=2),n
    assert b.data.objects['Handset shell'].hide_render == (beat not in pilot_focus),n
    if beat<3:
        focal=next(o for o in variants['Dad'] if not o.hide_render)
    elif beat==3:
        focal=b.data.objects['A320 exterior - amvlab CC BY 4.0']
    elif beat in pilot_focus:
        focal=next(o for o in variants['Pilot'] if not o.hide_render)
    else:
        focal=b.data.objects['Aisle runner']
    screen=world_to_camera_view(S,S.camera,centre(focal))
    assert screen.z>0 and all(math.isfinite(v) for v in screen),(n,focal.name,list(screen))
    assert -.18 < screen.x < 1.18 and -.27 < screen.y < 1.27,(n,focal.name,list(screen))
    checks.append([n,2*n,beat,focal.name,[round(v,4) for v in screen]])
assert len(checks)==296 and {v[2] for v in checks}==set(range(10))
assert not list((root/'frames').glob('*.png')), 'pre-render gate found unexpected rasters'
receipt={
    'state':'NATIVE_PREFLIGHT_PASS','scene_sha256':hashlib.file_digest((root/'scene.blend').open('rb'),'sha256').hexdigest(),
    'resolution':[540,960],'fps':30,'count':count,'frame_map':checks,
    'visual_review':'pending','scope':'geometry presence, expression/prop timing, framing targets, source clock; no perceptual approval',
}
(root/'qa-native.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('NATIVE_PREFLIGHT_PASS',count)
