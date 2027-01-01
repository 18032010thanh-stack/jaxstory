"""Validate the independent still cameras and render the two approved formats."""
from pathlib import Path
import hashlib
import json
import os
import sys

import bpy as b
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

OUT=Path(os.environ['RUNNER_TEMP'])/'redhead-brand'
mode=sys.argv[sys.argv.index('--')+1]
assert os.environ.get('GITHUB_ACTIONS')=='true' and __debug__
S=b.context.scene
assert S.render.engine=='BLENDER_WORKBENCH'
assert (S.frame_start,S.frame_end)==(1,1)
assert not S.timeline_markers
receipt=OUT/'preflight.json'
sha=hashlib.file_digest((OUT/'branding.blend').open('rb'),'sha256').hexdigest()

def set_camera(name,w,h):
    S.camera=b.data.objects[name]
    S.render.resolution_x=w
    S.render.resolution_y=h
    b.context.view_layer.update()

def project(ob):
    center=ob.matrix_world @ (sum((Vector(q) for q in ob.bound_box),Vector((0,0,0)))/8)
    return world_to_camera_view(S,S.camera,center)

if mode=='check':
    for role,expected in [('LogoRedhead',84),('Redhead',95)]:
        head=b.data.objects[role+' | Head']
        assert head['misc_index']==expected
        skin=tuple(head.active_material.diffuse_color)
        assert all(abs(x-y)<1e-5 for x,y in zip(skin, b.data.materials['f4d6c6'].diffuse_color))
        for side in ('Left','Right'):
            arm=b.data.objects[role+' | '+side+' Arm']
            assert any(slot.material and tuple(slot.material.diffuse_color)==skin for slot in arm.material_slots)
        assert b.data.objects[role+' hair'].parent and not b.data.objects[role+' hair'].hide_render
        im=head.active_material.node_tree.nodes.active.image
        assert im.packed_file and im.name.endswith(str(expected))
    assert all(b.data.objects['LogoRedhead | '+part].hide_render for part in ('Left Leg','Right Leg'))
    assert b.data.objects['Selfie phone'].parent==b.data.objects['LogoRedhead Right Arm']
    assert len([o for o in S.objects if o.get('brand_role')])==2
    assert tuple(S.world.color)==(1.,1.,1.)
    set_camera('YouTube banner',2560,1440)
    hero=b.data.objects['Redhead']
    board=b.data.objects['Subscribe sign assembly']
    text=b.data.objects['SUBSCRIBE']
    assert text.type=='FONT' and text.data.body=='SUBSCRIBE' and text.parent==board
    legs=[b.data.objects['Redhead | '+side+' Leg'] for side in ('Left','Right')]
    seat=b.data.objects['Subscribe seat block']
    bounds=[seat.matrix_world @ Vector(q) for q in seat.bound_box]
    x0,x1=min(q.x for q in bounds)+.1,max(q.x for q in bounds)-.1
    y0,y1=min(q.y for q in bounds)+.1,max(q.y for q in bounds)-.1
    surface=max(q.z for q in bounds)
    contact={}
    for leg in legs:
        vertices=[leg.matrix_world @ v.co for v in leg.data.vertices]
        patch=[v for v in vertices if x0<=v.x<=x1 and y0<=v.y<=y1 and abs(v.z-surface)<=.055]
        assert len(patch)>=2,(leg.name,'no thigh support on the actual board', len(patch))
        contact[leg.name]=len(patch)
    text_top=max((text.matrix_world @ Vector(co)).z for co in text.bound_box)
    assert surface>text_top+.12,(surface,text_top)
    points=[world_to_camera_view(S,S.camera,ob.matrix_world @ Vector(co))
            for ob in [*hero.children_recursive,*board.children_recursive]
            if ob.type in {'MESH','FONT'} and not ob.hide_render for co in ob.bound_box]
    margin_x=(1-1543/2560)/2
    margin_y=(1-422/1440)/2
    assert all(margin_x<pt.x<1-margin_x and margin_y<pt.y<1-margin_y
               and pt.z>0 for pt in points),[(p.x,p.y) for p in points]
    for role in ('Redhead','LogoRedhead'):
        for side in ('Left','Right'):
            assert b.data.objects[role+' | '+side+' Arm']['skin_cap_polygon_count']>0
    head=project(b.data.objects['Redhead | Head'])
    assert project(b.data.objects['LogoRedhead | Head']).x>1.2
    set_camera('Square avatar',1000,1000)
    avatar=project(b.data.objects['LogoRedhead | Head'])
    assert .26<avatar.x<.74 and .35<avatar.y<.83 and avatar.z>0,list(avatar)
    receipt.write_text(json.dumps({'state':'PREFLIGHT_PASS','native_sha256':sha,
       'logo_face':'Misc 0084','banner_face':'Misc 0095','banner_head':list(head),
       'seat_contacts':contact,'banner_safe_area':[1543,422],'banner_background':'white'},indent=2)+'\n')
    print('BRANDING_PREFLIGHT_PASS')
else:
    assert mode=='render'
    assert json.loads(receipt.read_text())['native_sha256']==sha
    set_camera('YouTube banner',2560,1440)
    S.display.render_aa='8'
    S.render.filepath=str(OUT/'RED-HEAD-banner.png')
    assert S.camera.name=='YouTube banner'
    b.ops.render.render(write_still=True)
