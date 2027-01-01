"""Reopen the native file, verify layout, then render the assigned outputs."""
from pathlib import Path
import hashlib
import json
import math
import os
import sys

import bpy as b
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

OUT=Path(os.environ['RUNNER_TEMP'])/'redhead-brand'
mode,part=sys.argv[sys.argv.index('--')+1:]
assert os.environ.get('GITHUB_ACTIONS')=='true' and __debug__
S=b.context.scene
assert S.render.engine=='BLENDER_WORKBENCH' and S.render.fps==30
assert (S.frame_start,S.frame_end)==(1,126)
receipt=OUT/'preflight.json'
sha=hashlib.file_digest((OUT/'branding.blend').open('rb'),'sha256').hexdigest()

def camera(name,w,h):
    S.camera=b.data.objects[name]
    S.render.resolution_x=w
    S.render.resolution_y=h
    b.context.view_layer.update()

def project(ob):
    center=ob.matrix_world @ (sum((Vector(q) for q in ob.bound_box),Vector((0,0,0)))/8)
    return world_to_camera_view(S,S.camera,center)

if mode=='check':
    for role in ('LogoRedhead','Redhead'):
        head=b.data.objects[role+' | Head']
        assert head['misc_index']==84
        assert b.data.objects[role+' hair'].parent and not b.data.objects[role+' hair'].hide_render
        im=head.active_material.node_tree.nodes.active.image
        assert im.packed_file and im.name.endswith('84')
    assert all(b.data.objects['LogoRedhead | '+part].hide_render for part in ('Left Leg','Right Leg'))
    assert b.data.objects['Selfie phone'].parent==b.data.objects['LogoRedhead Right Arm']
    family=['Dad','Redhead','Mom','Brother','Baby','Grandma','Grandpa','Uncle']
    assert all(any(o.get('brand_role')==r for o in S.objects) for r in family)
    S.frame_set(1)
    camera('YouTube banner',2560,1440)
    loc={}
    for role in family:
        ob=b.data.objects['R6 | Head' if role=='Dad' else role+' | Head']
        v=project(ob)
        assert .198<v.x<.802 and .353<v.y<.647 and v.z>0,(role,list(v))
        loc[role]=[round(x,4) for x in v]
    camera('Square avatar',1000,1000)
    v=project(b.data.objects['LogoRedhead | Head'])
    assert .26<v.x<.74 and .35<v.y<.83 and v.z>0,list(v)
    if part=='video':
        for f in (1,19,43,44,70,126):
            S.frame_set(f)
            assert S.camera.name==('Intro selfie' if f<44 else 'Intro family'),(f,S.camera.name)
            assert all(math.isfinite(x) for row in S.camera.matrix_world for x in row)
    receipt.write_text(json.dumps({'state':'PREFLIGHT_PASS','native_sha256':sha,
        'face':'Misc 0084','roles':family,'family_projected_centers':loc,
        'banner_safe_area':[1546,423],'scope':'scene checks only, visual review separate'},indent=2)+'\n')
    print('BRANDING_PREFLIGHT_PASS',part)
else:
    assert json.loads(receipt.read_text())['native_sha256']==sha
    if part=='images':
        S.timeline_markers.clear()
        for name,w,h,filename in [('Square avatar',1000,1000,'RED-HEAD-logo.png'),('YouTube banner',2560,1440,'RED-HEAD-banner.png')]:
            S.frame_set(1)
            camera(name,w,h)
            S.display.render_aa='8'
            S.render.filepath=str(OUT/filename)
            assert not S.timeline_markers and S.camera.name==name
            b.ops.render.render(write_still=True)
    else:
        S.render.resolution_x,S.render.resolution_y=1280,720
        S.render.filepath=str(OUT/'frames')+'/'
        S.frame_set(1)
        b.ops.render.render(animation=True)
