"""Render canonical Jax Family branding from one packaged Blender scene."""
import hashlib
import json
import math
import os
import sys
from pathlib import Path

import bpy as b
from mathutils import Matrix, Vector as V

ROOT=Path.cwd()
OUT=Path(os.environ['RUNNER_TEMP'])/'redhead-brand'
assert os.environ.get('GITHUB_ACTIONS')=='true' and __debug__
sys.path[:0]=[str(ROOT/'canon/scripts'),str(ROOT/'canon/lab/v2')]
import stage as st
import face

face.tracks={'LogoRedhead':[(0,84)],'Redhead':[(0,95)]}
panel=face.open_panel(OUT/'panel')
assert Path(panel[2][84]).name=='texture.0084.png'
st.start('assets/cast/Dad-V4.blend')
S=st.S
for ob in list(S.objects):
    ob.hide_render=True

def cube(name,p,dim,color,pa=None,bevel=.04):
    return st.part(pa,p,dim,color,bevel,'box',name)

def orb(name,p,dim,color,pa=None):
    o=st.oval(pa,p,dim,color)
    o.name=name
    return o

def circle(name,p,r,color,depth=.11,pa=None):
    o=st.disc(pa,p,r,depth,color,tilt=90)
    o.name=name
    return o

def mark(name,x,y,z,size,color):
    pts=[(0,0,size),(size*.23,0,size*.25),(size*.86,0,0),(size*.24,0,-size*.20),(0,0,-size),(-size*.24,0,-size*.20),(-size*.86,0,0),(-size*.23,0,size*.25)]
    ob=st.mesh(name,pts,[tuple(range(8))])
    ob.location=(x,y,z)
    ob.data.materials.append(st.color(color))
    return ob

def make(role,x,y,z,s,mood='normal',hair='jax',outfit=None,coat='293249',color='261e1e'):
    obj=st.actor(role,(x,y,z),s,mood,hair,outfit,coat,color)
    obj['brand_role']=role
    return obj

def head_of(role):
    return b.data.objects['R6 | Head' if role=='Dad' else role+' | Head']

def joint(role,name):
    return b.data.objects[role+' '+name]

def center(ob):
    return ob.matrix_world @ (sum((V(v) for v in ob.bound_box),V((0,0,0)))/8)

def fit_head(root,z):
    b.context.view_layer.update()
    root.location.z+=z-center(head_of(root['brand_role'])).z

def clothing_uv(mesh):
    uv=mesh.uv_layers.new(name='Wardrobe six-panel projection')
    positions=[v.co for v in mesh.vertices]
    mn=[min(v[a] for v in positions) for a in range(3)]
    mx=[max(v[a] for v in positions) for a in range(3)]
    tiles={(1,False):0,(1,True):1,(0,False):2,(0,True):3,(2,True):4,(2,False):5}
    for polygon in mesh.polygons:
        axis=max(range(3),key=lambda i:abs(polygon.normal[i]))
        positive=polygon.normal[axis]>0
        tile=tiles[axis,positive]
        for l in polygon.loop_indices:
            pt=positions[mesh.loops[l].vertex_index]
            x,y,z=[(pt[i]-mn[i])/max(1e-7,mx[i]-mn[i]) for i in range(3)]
            u,v=(x if not positive else 1-x,z) if axis==1 else (y if not positive else 1-y,z) if axis==0 else (x,y)
            if axis == 1 and not positive:
                u = 1 - u  # Undo the official atlas front-panel premirror.
            uv.data[l].uv=((tile%3+.003+.994*u)/3,(1-tile//3+.003+.994*v)/2)
    mesh.uv_layers.active=uv
    uv.active_render=True

def redhead(role,x,y,z,scale,show_legs=True):
    obj=make(role,x,y,z,scale,'normal','jax',None,'181521','b53722')
    obj['identity']='Approved Redhead'
    # Use the same light, warm-neutral skin on the face, exposed wrists and hands.
    old_skin=st.color('ffbe8a')
    light_skin=st.color('f4d6c6')
    for mesh in (ob for ob in obj.children_recursive if ob.type=='MESH'):
        for slot in mesh.material_slots:
            if slot.material==old_skin:
                slot.link='OBJECT'
                slot.material=light_skin
    for part,key in [('Torso','body'),('Left Arm','arm'),('Right Arm','arm'),('Left Leg','L'),('Right Leg','R')]:
        piece=b.data.objects[role+' | '+part]
        clothing_uv(piece.data)
        m=st.tex(str(OUT/'fabric'/f'11-{key}.png'))
        piece.active_material=m
        if part.endswith('Arm'):
            # The rigid R6 sleeve and hand are one mesh. Keep the sleeve;
            # shade the exposed end cap from the same skin material as the head.
            skin=b.data.objects[role+' | Head'].active_material
            piece.data.materials.append(skin)
            skin_slot=len(piece.data.materials)-1
            bottom=min(v.co.z for v in piece.data.vertices)
            top=max(v.co.z for v in piece.data.vertices)
            count=0
            for polygon in piece.data.polygons:
                if polygon.normal.z<-.45 and polygon.center.z<bottom+.14*(top-bottom):
                    polygon.material_index=skin_slot
                    count+=1
            assert count>0,(role,part)
            piece['skin_cap_polygon_count']=count
        if not show_legs and key in ('L','R'):
            piece.hide_render=True
    assert b.data.objects[role+' hair'].parent
    return obj

# Redhead perches on the upper edge of the subscribe sign.
solo=redhead('Redhead',0,-.055,3.3,1.0)
solo.rotation_euler.z=math.radians(-14)
joint('Redhead','Torso').rotation_euler=(math.radians(3),math.radians(-6),0)
joint('Redhead','Head').rotation_euler=(math.radians(-6),math.radians(9),math.radians(16))
joint('Redhead','Left Arm').rotation_euler=(math.radians(-21),math.radians(20),0)
joint('Redhead','Right Arm').rotation_euler=(math.radians(-36),math.radians(125),math.radians(8))
joint('Redhead','Left Leg').rotation_euler=(math.radians(-90),0,math.radians(-8))
joint('Redhead','Right Leg').rotation_euler=(math.radians(-90),0,math.radians(11))

board=st.empty('Subscribe sign assembly',(0,0,2.71))
cube('Subscribe seat block',(0,.095,-.025),(5.27,1.20,1.17),'9f1e31',board,bevel=.085)
cube('Subscribe red face',(0,-.471,.006),(5.23,.185,1.11),'e52a3e',board,bevel=.13)
b.context.view_layer.update()
leg_parts=[b.data.objects['Redhead | '+side+' Leg'] for side in ('Left','Right')]
seat= b.data.objects['Subscribe seat block']
seat_corners=[seat.matrix_world @ V(co) for co in seat.bound_box]
support=max(point.z for point in seat_corners)
low=min((ob.matrix_world @ vertex.co).z for ob in leg_parts for vertex in ob.data.vertices)
solo.location.z+=support-low-.008
solo['seat_surface_z']=support
# A small tonal contact shadow stays flush on the top, away from the lettering.
st.oval(board,(0,-.085,support-board.location.z+.003),(2.21,.63,.007),'7e1828')
label=b.data.curves.new('Subscribe lettering','FONT')
label.body='SUBSCRIBE'
label.align_x='CENTER'
label.align_y='CENTER'
label.size=.84
label.space_character=1.05
label.resolution_u=12
label.font=b.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',check_existing=True)
label.materials.append(st.color('ffffff'))
lettering=b.data.objects.new('SUBSCRIBE',label)
S.collection.objects.link(lettering)
lettering.parent=board
lettering.location=(0,-.575,.023)
lettering.rotation_euler.x=math.pi/2
b.context.view_layer.update()
if lettering.dimensions.x>4.65:
    label.size*=4.65/lettering.dimensions.x

# Separate square set. The body mesh ends at the waist, and both arms are in pose.
CX=45.0
selfie=redhead('LogoRedhead',CX,0,1.83,1.0,show_legs=False)
fit_head(selfie,3.56)
selfie.rotation_euler.z=math.radians(-9)
joint('LogoRedhead','Head').rotation_euler=(math.radians(-4),math.radians(-9),math.radians(12))
joint('LogoRedhead','Left Arm').rotation_euler=(math.radians(-48),math.radians(-43),math.radians(-11))
arm=joint('LogoRedhead','Right Arm')
arm.rotation_euler=(math.radians(-67),math.radians(26),math.radians(-10))
# Parent the handset to the reaching wrist. The rear-facing camera lenses read in silhouette.
phone=st.empty('Selfie phone',(.77,-.29,-1.73),arm)
phone.rotation_euler=(math.radians(75),math.radians(-9),math.radians(16))
phone.scale=(1.14,)*3
cube('Phone coral edge',(0,0,0),(.49,.12,.81),'ef755b',phone,bevel=.095)
cube('Phone dark back',(0,-.066,0),(.425,.044,.744),'33364f',phone,bevel=.063)
cube('Phone camera island',(-.074,-.095,.215),(.23,.05,.23),'50617b',phone,bevel=.043)
for x,z in [(-.121,.263),(-.03,.176)]:
    circle('Phone lens rim',(x,-.126,z),.048,'7887a4',.027,phone)
    circle('Phone lens',(x,-.148,z),.035,'101a31',.022,phone)
orb('Phone flash',(.027,-.125,.269),(.048,.029,.048),'f6d7a4',phone)

# The FacePanel's original Misc channel is measured and assigned before saving.
paint=face.attach(panel)
paint(0)
for role in face.tracks:
    im=head_of(role).active_material.node_tree.nodes.active.image
    expected=84 if role=='LogoRedhead' else 95
    assert im and im.name.endswith(str(expected))
    if im.packed_file is None:
        im.pack()
    head_of(role)['misc_index']=expected

def cam(name,eye,target,scale,far=90):
    d=b.data.cameras.new(name)
    d.type='ORTHO'
    d.ortho_scale=scale
    d.clip_end=far
    o=b.data.objects.new(name,d)
    S.collection.objects.link(o)
    o.location=eye
    o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
    return o

# YouTube quotes 1235 x 338 at 2048 x 1152. At our recommended
# 2560 x 1440 canvas, round down to 1543 x 422 and leave extra padding.
b.context.view_layer.update()
points=[ob.matrix_world @ V(co) for ob in [*solo.children_recursive,*board.children_recursive]
        if ob.type in {'MESH','FONT'} and not ob.hide_render for co in ob.bound_box]
assert points
xlo,xhi=min(p.x for p in points),max(p.x for p in points)
zlo,zhi=min(p.z for p in points),max(p.z for p in points)
cx,cz=(xlo+xhi)/2,(zlo+zhi)/2
maximum=max((xhi-xlo)*2560/1543,(zhi-zlo)*2560/422)
banner=cam('YouTube banner',(cx,-35,cz+2.15),(cx,0,cz),maximum/.86)
logo=cam('Square avatar',(CX,-20,2.94),(CX,0,2.94),6.22)
S.timeline_markers.clear()
S.camera=banner
S.render.engine='BLENDER_WORKBENCH'
S.render.fps=30
S.render.fps_base=1
S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG'
S.render.image_settings.color_mode='RGB'
S.render.image_settings.compression=10
S.render.use_file_extension=True
S.render.threads_mode='FIXED'
S.render.threads=4
S.display.render_aa='FXAA'
S.display.shading.light='STUDIO'
S.display.shading.color_type='TEXTURE'
S.display.shading.show_specular_highlight=False
S.display.shading.show_shadows=False
S.display.shading.show_cavity=True
S.display.shading.cavity_type='WORLD'
S.display.shading.cavity_ridge_factor=.52
S.display.shading.cavity_valley_factor=.37
S.display.shading.background_type='WORLD'
S.world.color=(1.0,1.0,1.0)
S.view_settings.view_transform='Standard'
S.view_settings.look='None'
S.view_settings.exposure=0
S.frame_start,S.frame_end=1,1
S.frame_set(1)
b.ops.file.pack_all()
assert b.ops.wm.save_as_mainfile(filepath=str(OUT/'branding.blend'))=={'FINISHED'}
