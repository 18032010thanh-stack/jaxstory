"""Build the original Redhead kitchen scene on GitHub Actions."""
import math
import os
import sys
from pathlib import Path

import bpy as b
from mathutils import Vector as V

ROOT=Path.cwd()
OUT=Path(os.environ['RUNNER_TEMP'])/'redhead-snack'
assert os.environ.get('GITHUB_ACTIONS')=='true' and __debug__
sys.path[:0]=[str(ROOT/'canon/scripts'),str(ROOT/'canon/lab/v2')]
import stage as st
import face

face.tracks={'Redhead':[(0,5),(1,19),(2,95)]}
panel=face.open_panel(OUT/'panel')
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

def make(role,x,y,z,s,mood='normal',hair='jax',outfit=None,coat='293249',color='261e1e'):
    obj=st.actor(role,(x,y,z),s,mood,hair,outfit,coat,color)
    obj['brand_role']=role
    return obj

def joint(role,name):
    return b.data.objects[role+' '+name]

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

# A moonlit doorway and a warm worktop give the props clear silhouettes.
N=265
cube('KitchenFloor',(0,0,-.13),(11,12,.26),'909cb3')
cube('Hall left wall',(-2.38,2.85,2.35),(3.25,.24,4.7),'626982')
cube('Hall right wall',(3.01,2.85,2.35),(3.32,.24,4.7),'646e86')
cube('Door header',(.30,2.84,4.32),(2.18,.27,.77),'af926c')
for x in (-.84,1.45):
    cube('Oak jamb',(x,2.82,2.1),(.15,.29,4.2),'ad8969')
cube('Open door',(-1.20,2.20,2.05),(.15,1.34,4.1),'977152').rotation_euler.z=.15
cube('Entry rug',(.32,1.70,.012),(2.42,1.8,.023),'66738e')
cube('Night wall',(-4.35,-.15,2.7),(.23,8,5.6),'777d9a')
for i in range(12):
    cube('Blue backsplash',(-4.20,-3.35+i*.54,2.64),(.08,.51,1.25),'909bb5' if i%2 else 'a6afc1')
cube('Window recess',(-4.15,.31,3.62),(.09,2.8,1.71),'435a77')
cube('Window night glass',(-4.08,.31,3.62),(.05,2.53,1.46),'344663')
cube('Window mullion',(-4.035,.31,3.62),(.08,.06,1.48),'a0a0ba')
orb('Moon',(-4.031,.85,3.96),(.026,.29,.29),'f0e4bf')
cube('Oak kitchen counter',(-.17,-1.64,1.03),(3.3,1.30,2.06),'6b5b69')
cube('Counter top',(-.17,-1.59,2.11),(3.51,1.42,.16),'d5aa83')
for x in (-1.18,-.14,.90):
    cube('Cabinet panel',(x,-2.303,1.05),(.98,.07,1.79),'93869b',bevel=.06)
    cube('Pull handle',(x,-2.38,1.59),(.36,.085,.065),'d9c5a8')
pack=st.empty('Crisp packet',(.37,-1.46,2.2))
cube('Packet sealed bottom',(0,0,.05),(.53,.26,.10),'b25a35',pack)
orb('Crisp pouch',(0,0,.44),(.59,.37,.91),'d28044',pack)
seal=cube('Tear seam',(0,0,.90),(.54,.19,.105),'c49764',pack)
def title(body, size, loc, parent):
    f=b.data.curves.new(body,'FONT');f.body=body;f.size=size;f.align_x='CENTER'
    f.materials.append(st.color('3c2a3b'))
    o=st.link(b.data.objects.new(body,f));o.parent=parent;o.location=loc
    o.rotation_euler.x=math.pi/2
title('CHIPS',.145,(0,-.196,.45),pack)
cloth=cube('Towel around pouch',(.37,-1.46,2.30),(.79,.57,.22),'6a9c98',bevel=.095)
for x in (.15,.25):
    cube('Wrapped towel accent',(x-.37,0,.10),(.039,.54,.009),'b8cda8',cloth)
lip=cube('Open dark bag mouth',(0,0,.835),(.44,.229,.046),'483021',pack,bevel=.06)

actor=redhead('Redhead',.38,1.83,2.58,.86)
actor['cast_id']='Redhead'
actor['motion_donor']='003-crouch-walk.blend'
legnames=['Left Leg','Right Leg']
armnames=['Left Arm','Right Arm']
J={n:joint('Redhead',n) for n in legnames+armnames+['Head','Torso']}
paint=face.attach(panel)
head=b.data.objects['Redhead | Head']; variants=[]
for i in range(3):
    paint(i)
    clone=head.copy();clone.data=head.data.copy();clone.name=f'Redhead face {i}';S.collection.objects.link(clone)
    clone.active_material=head.active_material.copy()
    image=clone.active_material.node_tree.nodes.active.image
    if image and not image.packed_file:image.pack()
    variants.append(clone)
head.hide_render=True

# Sample the original R6 Action on its donor. Use its cadence for arm/head accents;
# retarget foot support to this kitchen using the approved rigid Redhead legs.
clip=Path(os.environ['RUNNER_TEMP'])/'snack-motion/assets/r6-blender/003-crouch-walk.blend'
with b.data.libraries.load(str(clip)) as (src,dst):
    assert len(src.actions)==1
    dst.actions=list(src.actions);dst.objects=list(src.objects)
action=dst.actions[0]
rig=next(o for o in dst.objects if o and o.type=='ARMATURE')
S.collection.objects.link(rig);rig.hide_render=True
animation=rig.animation_data_create()
animation.action=action
if not animation.action_slot and len(action.slots):
    animation.action_slot=action.slots[0]
lo,hi=action.frame_range
assert hi>lo
signals=[]
for k in range(24):
    t=lo+(hi-lo)*k/23
    S.frame_set(int(t),subframe=t-int(t))
    b.context.view_layer.update()
    # The angular energy of the real six-part cycle is retained as secondary acting.
    signals.append(sum(abs(q.matrix_basis.to_quaternion().angle) for q in rig.pose.bones))
span=max(signals)-min(signals)
signals=[(x-min(signals))/max(span,1e-5)-.5 for x in signals]
action.use_fake_user=True
for o in dst.objects:
    if o:b.data.objects.remove(o,do_unlink=True)
S.frame_set(1)

def key(o, field, f):
    o.keyframe_insert(field,frame=f)

def visible(o,state,f):
    o.hide_render=not state;key(o,'hide_render',f)

def ease(t):
    t=max(0,min(1,t));return t*t*(3-2*t)

def points(part):
    mesh=b.data.objects['Redhead | '+part]
    return [mesh.matrix_world @ v.co for v in mesh.data.vertices]

b.context.view_layer.update()
anchors={}
soles={side:st.empty(side+" sole witness") for side in legnames}
for side in legnames:
    ob=b.data.objects['Redhead | '+side]
    local=[J[side].matrix_world.inverted()@(ob.matrix_world@v.co) for v in ob.data.vertices]
    low=min(v.z for v in local)
    base=[v for v in local if v.z<low+.02]
    anchors[side]=sum(base,V((0.,0.,0.)))/len(base)
    anchors[side].z=low
leg_home={side:J[side].location.copy() for side in legnames}

def hand_target(side, target, f):
    j=J[side];local=actor.matrix_world.inverted()@V(target)-j.location
    ref=V((-.46 if side=='Left Arm' else .46,0,-1.44))
    j.rotation_mode='QUATERNION';j.rotation_quaternion=ref.rotation_difference(local)
    key(j,'rotation_quaternion',f)

camera=b.data.objects.new('Snack portrait camera',b.data.cameras.new('Snack portrait'))
S.collection.objects.link(camera)
S.camera=camera;camera.data.sensor_fit='VERTICAL';camera.data.sensor_height=32;camera.data.clip_end=50
camera.rotation_mode='QUATERNION'
for f in range(1,N+1):
    n=f-1;S.frame_set(f)
    # Four alternating steps. Stance targets remain fixed while the opposite foot swings.
    feet=[1.83,1.83];lift=[0.,0.]
    step=max(0,min(4,(n-68)/18))
    for k in range(4):
        i=k%2; q=max(0,min(1,step-k))
        old=feet[i];end=1.83-(k+1)*.57
        feet[i]=old+(end-old)*ease(q)
        if 0<q<1:lift[i]=.21*math.sin(math.pi*q)
    actor.location.y=sum(feet)/2
    actor.location.x=.38+.07*math.sin((n-68)*math.pi/18) if 68<=n<140 else .38
    # Convert 30 fps output time into the donor's 60 fps action clock.
    index=int(((n-68)*2) % (hi-lo)/(hi-lo)*len(signals))
    phase=signals[index] if 68<=n<140 else 0
    actor.location.z=2.55+.045*phase
    key(actor,'location',f)
    b.context.view_layer.update()
    for i,side in enumerate(legnames):
        # One rigid segment per R6 leg. Solve each ankle against a world-space target.
        j=J[side];j.location=leg_home[side].copy()
        local=actor.matrix_world.inverted()@V((.38+j.location.x*.86,feet[i],lift[i]))
        j.rotation_mode='QUATERNION'
        j.rotation_quaternion=anchors[side].rotation_difference(local-j.location)
        reached=j.location+j.rotation_quaternion@anchors[side]
        j.location+=local-reached
        key(j,'location',f);key(j,'rotation_quaternion',f)
        b.context.view_layer.update()
        floor=min(p.z for p in points(side))
        j.location.z+=(lift[i]-floor)/.86
        key(j,'location',f)
        b.context.view_layer.update()
        witness=j.matrix_world@anchors[side]
        witness.z=min(p.z for p in points(side))
        soles[side].location=witness
        key(soles[side],'location',f)
    head_angle=.19*ease(n/30) if n<68 else -.18 if n<232 else -.18+.26*ease((n-232)/24)
    J['Head'].rotation_euler=(.06+head_angle,.10*math.sin(n*.028),-.22 if n<68 else .03)
    key(J['Head'],'rotation_euler',f)
    J['Torso'].rotation_euler.x=-.09+phase*.13
    key(J['Torso'],'rotation_euler',f)
    if n<68:
        q=ease(n/13)
        right=(.90-.41*q,1.48-.37*q,2.0+1.45*q)
        left=(-.24,1.48,2.08)
    elif n<140:
        swing=.22*math.sin((n-68)*math.pi/18)+.12*phase
        right=(1.03,actor.location.y-.26+swing,2.06)
        left=(-.24,actor.location.y-.26-swing,2.07)
    else:
        q=ease((n-140)/18)
        fold=ease((n-165)/18)
        pull=ease((n-195)/26)
        right=(1.01+(.62-1.01)*q+.12*pull,-.81-.61*q,2.08+.72*q+.22*pull)
        left=(-.20+.28*fold,-.82-.52*q,2.07+.55*q)
    hand_target('Left Arm',left,f)
    hand_target('Right Arm',right,f)
    wrap=ease((n-159)/23)
    cloth.location=( -.85+1.22*wrap,-1.46,2.21+.35*wrap+.13*math.sin(math.pi*wrap))
    cloth.scale=(1.0,.92,.25+.75*wrap)
    key(cloth,'location',f);key(cloth,'scale',f)
    seal.location=(.16*ease((n-199)/24),-.12*ease((n-199)/24),.90+.14*ease((n-199)/24))
    seal.rotation_euler.x=.35*ease((n-199)/24)
    key(seal,'location',f);key(seal,'rotation_euler',f)
    visible(lip,n>=206,f)
    for i,o in enumerate(variants):
        visible(o,i==(1 if n<68 else 0 if n<226 else 2),f)
    if n<68:
        eye=(3.03,-2.42,3.75);target=(.28,1.68,2.54);lens=32
    elif n<140:
        eye=(3.43,actor.location.y-1.77,3.48);target=(.35,actor.location.y-.21,1.94);lens=32
    elif n<226:
        eye=(1.95,-3.85,3.94);target=(.30,-1.23,2.77);lens=40
    else:
        q=ease((n-226)/38);eye=(1.47,-3.13+.22*q,3.73);target=(.37,-.22,3.15);lens=49
    camera.location=eye; camera.rotation_quaternion=(V(target)-camera.location).to_track_quat('-Z','Y')
    camera.data.lens=lens
    key(camera,'location',f);key(camera,'rotation_quaternion',f);key(camera.data,'lens',f)

S.frame_start,S.frame_end,S.frame_step=1,N,1
S.render.fps,S.render.fps_base=30,1
S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=540,960,100
S.render.engine='BLENDER_WORKBENCH';S.display.render_aa='FXAA'
S.display.shading.light='STUDIO';S.display.shading.color_type='TEXTURE'
S.display.shading.show_cavity=True;S.display.shading.cavity_type='WORLD'
S.display.shading.show_shadows=False;S.display.shading.show_specular_highlight=False
S.display.shading.background_type='WORLD';S.world.color=(.24,.28,.40)
S.view_settings.view_transform='Standard';S.view_settings.look='None';S.view_settings.exposure=0
S.frame_set(1)
b.ops.file.pack_all()
b.ops.wm.save_as_mainfile(filepath=str(OUT/'S01.blend'))
