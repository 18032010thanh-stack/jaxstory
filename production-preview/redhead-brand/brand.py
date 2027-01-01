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

face.tracks={'LogoRedhead':[(0,84)],'Redhead':[(0,84)],'Dad':[(0,59)]}
panel=face.open_panel(OUT/'panel')
assert Path(panel[2][84]).name=='texture.0084.png'
st.start('assets/cast/Dad-V4.blend')
S=st.S
dad=st.A
dad_meshes=[ob for ob in dad.children_recursive if ob.type=='MESH']
dad_tree=set(dad.children_recursive)
for ob in list(S.objects):
    if ob not in dad_tree and ob!=dad:
        ob.hide_render=True
for ob in dad_meshes:
    if not (ob.animation_data and ob.animation_data.drivers):
        ob.hide_render=False
dad['brand_role']='Dad'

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

def type_obj(msg,p,size,color):
    f=b.data.curves.new('Brand type '+msg,'FONT')
    f.body=msg
    f.align_x='CENTER'
    f.align_y='CENTER'
    f.size=size
    f.space_character=1.11
    f.resolution_u=8
    f.extrude=.006
    f.font=b.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',check_existing=True)
    f.materials.append(st.color(color))
    o=b.data.objects.new('Brand type '+msg,f)
    S.collection.objects.link(o)
    o.location=p
    o.rotation_euler.x=math.pi/2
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
            uv.data[l].uv=((tile%3+.003+.994*u)/3,(1-tile//3+.003+.994*v)/2)
    mesh.uv_layers.active=uv
    uv.active_render=True

def redhead(role,x,y,z,scale,show_legs=True):
    obj=make(role,x,y,z,scale,'normal','jax',None,'181521','b53722')
    obj['identity']='Approved Redhead'
    for part,key in [('Torso','body'),('Left Arm','arm'),('Right Arm','arm'),('Left Leg','L'),('Right Leg','R')]:
        piece=b.data.objects[role+' | '+part]
        clothing_uv(piece.data)
        m=st.tex(str(OUT/'fabric'/f'11-{key}.png'))
        piece.active_material=m
        if not show_legs and key in ('L','R'):
            piece.hide_render=True
    assert b.data.objects[role+' hair'].parent
    return obj

# The family composition is centred inside the 1546 x 423 YouTube safe zone.
W=26.0
cube('Family backdrop',(0,6,4.6),(43,.35,25),'151d32',bevel=.001)
circle('Warm background disc',(0,5.60,4.56),6.1,'802c41',.12)
circle('Inner red disc',(0,5.43,4.56),5.6,'a73342',.13)
for side in (-1,1):
    cube('Inset decorative band',(side*11.2,5.3,4.2),(.10,.14,11),'be4a4b').rotation_euler.y=math.radians(26*side)
    for i in range(6):
        mark('Background sparkle',side*(8.5+i*.65),5.0,2.1+(i%3)*2.12,.13+.037*(i%3),'b87069')
        orb('Background dot',(side*(7.95+i*.8),5.07,7.11+(i%2)*.24),(.07,.07,.07),'edb78e')
cube('Banner foreground fade',(0,-3.5,1.74),(32,.33,1.1),'192138',bevel=.04)
dad.location=(-5.65,1.23,2.98)
dad.scale=(.49,)*3
dad.rotation_euler.z=math.radians(12)
for name,angle in [('Left Arm',9),('Right Arm',-9)]:
    bone=dad.pose.bones.get(name)
    if bone:
        bone.rotation_mode='QUATERNION'
        rest=bone.bone.matrix_local.to_quaternion()
        bone.rotation_quaternion=rest.inverted() @ Matrix.Rotation(math.radians(angle),3,'Y').to_quaternion() @ rest
fit_head(dad,4.60)
family={
    'Dad':dad,
    'Mom':make('Mom',-3.55,.68,3.1,.72,'normal','mom','lead_f.png',color='efd7ab'),
    'Brother':make('Brother',-2.13,1.91,3.06,.59,'normal','ben','ziggy.png',color='392538'),
    'Redhead':redhead('Redhead',0,-.75,2.67,.95),
    'Baby':make('Baby',1.69,-1.43,2.70,.42,'wow','rosa',None,'ed779b','f8e3ab'),
    'Grandma':make('Grandma',3.15,.73,3.10,.62,'normal','rosa',None,'9177ce','eae4de'),
    'Grandpa':make('Grandpa',4.80,1.24,3.3,.64,'normal',None,None,'d7a341'),
    'Uncle':make('Uncle',6.57,1.8,3.1,.67,'wow','remy','father_new.png',color='252437'),
}
for role,height in {'Mom':4.48,'Brother':4.91,'Redhead':4.33,'Baby':3.85,'Grandma':4.43,'Grandpa':4.62,'Uncle':4.57}.items():
    fit_head(family[role],height)
for role,tilt in {'Mom':7,'Brother':-8,'Redhead':-7,'Baby':-7,'Grandma':-6,'Grandpa':-8,'Uncle':-10}.items():
    family[role].rotation_euler.z=math.radians(tilt)
    joint(role,'Head').rotation_euler.y=math.radians(-4 if tilt>0 else 3)
for role in ('Redhead','Mom','Brother','Baby','Grandma','Grandpa','Uncle'):
    joint(role,'Left Arm').rotation_euler=(math.radians(-15),math.radians(-7),0)
    joint(role,'Right Arm').rotation_euler=(math.radians(-18),math.radians(6),0)
joint('Redhead','Left Arm').rotation_euler=(math.radians(-29),math.radians(-14),math.radians(-9))
# Wordmark sits safely above the tallest accessories and remains legible on mobile.
type_obj('RED HEAD',(0,-1.3,5.94),1.25,'2f1b30').location.z-=.065
word=type_obj('RED HEAD',(0,-1.46,6.0),1.25,'fff1db')
for x in (-4.13,4.13):
    mark('Wordmark glint',x,-1.37,6.03,.28,'f8ac75')
for x in (-5.7,-4.8,4.78,5.63):
    mark('Small accent',x,4.52,5.75+(abs(x)%1)*.65,.13,'e7a0aa')

# Separate square set. The body mesh ends at the waist, and both arms are in pose.
CX=45.0
cube('Logo background',(CX,5,3.0),(15,.3,15),'171c32',bevel=.001)
circle('Logo outer badge rim',(CX,4.72,2.98),2.97,'e7aa88')
circle('Logo badge',(CX,4.52,2.98),2.86,'6d283f')
circle('Logo inner field',(CX,4.30,3.07),2.65,'a1374c')
circle('Warm offset logo halo',(CX+.34,4.17,3.45),2.18,'b94754')
for x,z,q in [(-2.01,4.28,.20),(1.99,4.5,.24),(2.26,3.75,.15),(-2.27,2.77,.13),(1.82,1.66,.12)]:
    mark('Logo sparkle',CX+x,3.96,z,q,'f4c9ad')
selfie=redhead('LogoRedhead',CX,0,1.83,1.0,show_legs=False)
fit_head(selfie,3.56)
selfie.rotation_euler.z=math.radians(-9)
joint('LogoRedhead','Head').rotation_euler=(math.radians(-4),math.radians(-9),math.radians(12))
joint('LogoRedhead','Left Arm').rotation_euler=(math.radians(-48),math.radians(-43),math.radians(-11))
arm=joint('LogoRedhead','Right Arm')
arm.rotation_euler=(math.radians(-67),math.radians(26),math.radians(-10))
# Parent the handset to the reaching wrist. The rear-facing camera lenses read in silhouette.
phone=st.empty('Selfie phone',(.59,-.14,-1.37),arm)
phone.rotation_euler=(math.radians(80),math.radians(-10),math.radians(14))
cube('Phone coral edge',(0,0,0),(.49,.12,.81),'ef755b',phone,bevel=.095)
cube('Phone dark back',(0,-.066,0),(.425,.044,.744),'33364f',phone,bevel=.063)
cube('Phone camera island',(-.074,-.095,.215),(.23,.05,.23),'50617b',phone,bevel=.043)
for x,z in [(-.121,.263),(-.03,.176)]:
    circle('Phone lens rim',(x,-.126,z),.048,'7887a4',.027,phone)
    circle('Phone lens',(x,-.148,z),.035,'101a31',.022,phone)
orb('Phone flash',(.027,-.125,.269),(.048,.029,.048),'f6d7a4',phone)
cube('Badge lower edge',(CX,-3.34,.055),(4.9,.10,.16),'6f293e',bevel=.065)

# The FacePanel's original Misc channel is measured and assigned before saving.
paint=face.attach(panel)
paint(0)
for role in face.tracks:
    im=head_of(role).active_material.node_tree.nodes.active.image
    assert im and im.name.endswith('84' if 'Redhead' in role else '59')
    if im.packed_file is None:
        im.pack()
    head_of(role)['misc_index']=84 if 'Redhead' in role else 59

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

banner=cam('YouTube banner',(0,-25,4.65),(0,0,4.65),W)
logo=cam('Square avatar',(CX,-20,2.94),(CX,0,2.94),6.22)
intro_logo=cam('Intro selfie',(CX,-20,2.95),(CX,0,2.95),10.6)
intro_family=cam('Intro family',(0,-25,4.57),(0,0,4.57),23.3)
for f,cam_obj in [(1,intro_logo),(44,intro_family)]:
    m=S.timeline_markers.new(cam_obj.name,frame=f)
    m.camera=cam_obj

def pose_keys(obj,property_name,vals):
    for f,v in vals:
        setattr(obj,property_name,v)
        obj.keyframe_insert(property_name,frame=f)

pose_keys(intro_logo.data,'ortho_scale',[(1,12.4),(17,10.15),(43,10.6)])
pose_keys(intro_family.data,'ortho_scale',[(44,23.3),(69,21.9),(126,22.6)])
head=joint('LogoRedhead','Head')
a=head.rotation_euler.copy()
pose_keys(head,'rotation_euler',[(1,a),(18,(a.x+.053,a.y-.09,a.z-.07)),(36,a),(43,a)])
a=arm.rotation_euler.copy()
pose_keys(arm,'rotation_euler',[(1,(a.x+.40,a.y-.16,a.z+.06)),(17,a),(38,(a.x+.034,a.y,a.z)),(43,a)])
for i,role in enumerate(('Mom','Brother','Redhead','Baby','Grandma','Grandpa','Uncle')):
    target=joint(role,'Head')
    a=target.rotation_euler.copy()
    pose_keys(target,'rotation_euler',[(1,a),(44,a),(62+i*2,(a.x-.11,a.y+(-1)**i*.12,a.z)),(94+i,a),(126,a)])
m=joint('Redhead','Left Arm')
a=m.rotation_euler.copy()
pose_keys(m,'rotation_euler',[(1,a),(45,a),(70,(a.x-.42,a.y-.30,a.z-.19)),(82,(a.x-.34,a.y-.23,a.z-.35)),(103,a),(126,a)])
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
S.world.color=(.048,.063,.105)
S.view_settings.view_transform='Standard'
S.view_settings.look='None'
S.view_settings.exposure=0
S.frame_start,S.frame_end=1,126
S.frame_set(1)
b.ops.file.pack_all()
assert b.ops.wm.save_as_mainfile(filepath=str(OUT/'branding.blend'))=={'FINISHED'}
