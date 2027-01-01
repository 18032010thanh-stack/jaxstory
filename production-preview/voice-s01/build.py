"""Author the VOICE opening on the approved cast, with a private native checkpoint."""
from pathlib import Path
from math import radians, sin, cos, pi
import hashlib
import json
import os
import sys

import bpy as b
from mathutils import Matrix, Quaternion, Vector as V

HERE = Path(__file__).resolve().parent
CANON = Path.cwd() / 'canon'
OUT = Path(os.environ['RUNNER_TEMP']) / 'voice-s01'
assert os.environ.get('GITHUB_ACTIONS') == 'true' and __debug__
sys.path[:0] = [str(CANON / 'scripts'), str(CANON / 'lab/v2')]
import stage as st
import face

spec = json.loads((HERE / 'scene.json').read_text())
asset = HERE / 'aircraft.glb'
assert hashlib.file_digest(asset.open('rb'), 'sha256').hexdigest() == spec['aircraft']['sha256']
frames = (spec['source_end_exclusive'] + 1) // 2
OUT.mkdir(parents=True, exist_ok=True)

face.tracks = {
    'Dad': [(0, 17), (20, 5), (40, 39), (65, 19)],
    'Redhead': [(0, 19), (20, 5), (40, 115), (251, 39)],
    'Pilot': [(0, 5), (139, 17), (193, 39), (212, 115)],
}
panel = face.open_panel(OUT / 'panel')
st.start('lab/Dad-Tank-V2.blend')
S = st.S
dad = st.A
dad.rotation_euler = (0, 0, 0)
dad.location = (-2.02, .52, .95)
dad.scale = (.69,) * 3
dad_tree = set(dad.children_recursive)
for ob in tuple(S.objects):
    if ob not in dad_tree and ob != dad:
        ob.hide_render = True
for ob in dad_tree:
    if ob.type == 'MESH' and not (ob.animation_data and ob.animation_data.drivers):
        ob.hide_render = False

def bone_turn(name, x=0, y=0, z=0):
    bone = dad.pose.bones.get(name)
    if bone is None:
        return
    rest = bone.bone.matrix_local.to_quaternion()
    bone.rotation_mode = 'QUATERNION'
    bone.rotation_quaternion = rest.inverted() @ Quaternion((0, 0, 1), radians(z)) @ Quaternion((0, 1, 0), radians(y)) @ Quaternion((1, 0, 0), radians(x)) @ rest
    bone.keyframe_insert('rotation_quaternion', frame=S.frame_current, group=name)

def cube(name, p, size, color, parent=None, bevel=.035):
    ob = st.part(parent, p, size, color, bevel, 'box', name)
    return ob

def ball(name, p, size, color, parent=None):
    ob = st.oval(parent, p, size, color)
    ob.name = name
    return ob

def rig(role,p,scale,style='jax',hair='311e18',coat='26334b', mood='normal'):
    ob = st.actor(role,p,scale,mood,style,None,coat,hair)
    ob['donor'] = 'assets/cast/jax/avatar.json'
    return ob, {n:b.data.objects[role+' '+n] for n in ['Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg']}

def seat(x,y):
    for label,z,depth,width in [('seat',.86,.72,1.13),('back',1.52,.2,1.13)]:
        cube(label,(x,y+(.36 if label=='back' else .05),z),(width,depth,1.37 if label=='back' else .19),'274ca1',bevel=.08)
    cube('headrest',(x,y+.238,2.00),(.79,.078,.42),'c4d7f3')
    for k in (-.60,.60):
        cube('arm rest',(x+k,y-.06,1.12),(.11,.68,.11),'364762')
        cube('seat rail',(x+k*.8,y+.12,.39),(.09,.68,.71),'8393a7')

cube('Cabin floor',(0,2.4,-.08),(7.8,19.2,.18),'a0adbe')
cube('Aisle runner',(0,2.4,.018),(1.51,19.1,.04),'a03639',bevel=.01)
cube('Forward bulkhead',(0,11.3,2.05),(7.8,.23,4.1),'cbd7e3')
cube('Door',(.1,11.12,1.5),(1.25,.09,2.95),'aebed0')
cube('Ceiling',(0,2.5,4.1),(7.9,19.6,.18),'f3eee3')
for side in (-1,1):
    cube('Cabin wall',(3.86*side,2.4,1.8),(.19,19.4,3.6),'e0e6ec')
    cube('Overhead bins',(2.76*side,2.4,3.45),(2.0,19.2,.67),'cfdbec',bevel=.15)
    cube('Lighting strip',(1.72*side,2.4,3.757),(.075,19.2,.055),'fff6df')
    for row in range(7):
        y=row*2.05-1.75
        for x in (1.28,2.55):
            seat(x*side,y)
        cube('Window rim',(3.739*side,y,2.28),(.09,.97,.67),'f8f8f0',bevel=.28)
        cube('Window',(3.682*side,y,2.28),(.04,.77,.50),'68bce1',bevel=.19)
        cube('Bin seam',(2.78*side,y+.83,3.09),(1.8,.018,.02),'8293a9',bevel=.006)
speaker=cube('Cabin PA speaker',(0,.2,3.99),(.51,.52,.085),'354760',bevel=.10)
for i in range(4):
    cube('Speaker grille',((i-1.5)*.088,.2,3.939),(.027,.32,.025),'152039')

jax,J = rig('Redhead',(-1.10,.31,1.22),.36,hair='a73921')
jax['cast_id']='Redhead'

def wardrobe_uv(mesh):
    uv = mesh.uv_layers.new(name='Approved six-panel wardrobe')
    vertices = [v.co for v in mesh.vertices]
    lo = [min(v[i] for v in vertices) for i in range(3)]
    hi = [max(v[i] for v in vertices) for i in range(3)]
    tiles = {(1, False):0,(1, True):1,(0, False):2,(0, True):3,(2, True):4,(2, False):5}
    for polygon in mesh.polygons:
        axis = max(range(3), key=lambda i: abs(polygon.normal[i]))
        positive = polygon.normal[axis] > 0
        tile = tiles[axis,positive]
        for loop in polygon.loop_indices:
            point = vertices[mesh.loops[loop].vertex_index]
            x,y,z = [(point[i]-lo[i])/max(1e-7,hi[i]-lo[i]) for i in range(3)]
            u,v = (x if not positive else 1-x,z) if axis==1 else (y if not positive else 1-y,z) if axis==0 else (x,y)
            uv.data[loop].uv = ((tile%3+.004+.992*u)/3,(1-tile//3+.004+.992*v)/2)
    mesh.uv_layers.active = uv
    uv.active_render = True

for n,key in [('Torso','body'),('Left Arm','arm'),('Right Arm','arm'),('Left Leg','L'),('Right Leg','R')]:
    ob=b.data.objects['Redhead | '+n]
    wardrobe_uv(ob.data)
    ob.active_material=st.tex(str(OUT/'fabric'/f'11-{key}.png'))
for n in ('Left Leg','Right Leg'):
    J[n].rotation_euler.x=-pi/2
for i,(x,y,c) in enumerate([(1.30,.39,'336577'),(2.58,.4,'9d5b53'),(-2.57,2.38,'457d7b'),(1.3,2.38,'763b56'),(2.58,2.38,'a15d42'),(-1.30,4.43,'5e5269'),(1.30,4.43,'58765d'),(2.57,6.48,'426599')]):
    person,j=rig(f'Passenger {i+1}',(x,y,1.20),.34,style='jax' if i%2 else 'theo',hair=('281e19' if i%2 else '542c18'),coat=c,mood='wow')
    for n in ('Left Leg','Right Leg'):
        j[n].rotation_euler.x=-pi/2
    for n in ('Left Arm','Right Arm'):
        j[n].rotation_euler.x=-.52
    person['shot_reaction']=i

teddy=st.empty('Teddy bear',(-1.60,-.45,1.62))
ball('Teddy body',(0,0,.08),(.53,.43,.57),'b77b50',teddy)
ball('Teddy head',(0,-.018,.50),(.63,.54,.56),'d49965',teddy)
ball('Teddy muzzle',(0,-.254,.455),(.33,.095,.223),'edb18a',teddy)
ball('Teddy nose',(0,-.308,.497),(.091,.060,.071),'3a2924',teddy)
for side in (-1,1):
    ball('Teddy ear',(side*.237,-.015,.75),(.24,.18,.23),'d49965',teddy)
    ball('Teddy ear inset',(side*.237,-.107,.75),(.147,.032,.142),'edc2ac',teddy)
    ball('Teddy eye',(side*.138,-.259,.57),(.047,.052,.054),'191e2b',teddy)
    ball('Teddy arm',(side*.28,0,.15),(.26,.32,.30),'d49965',teddy)
    ball('Teddy foot',(side*.16,-.075,-.17),(.29,.31,.24),'d49965',teddy)

X=42
cube('Cockpit deck',(X,0,-.1),(7,8,.22),'a0adbd')
cube('Cockpit rear',(X,3.0,1.9),(6.5,.16,4.2),'dbe5ec')
cube('Cockpit sidewall',(X-3.55,0,2.0),(.18,7.5,4.1),'c6d1df')
cube('Cockpit sidewall',(X+3.55,0,2.0),(.18,7.5,4.1),'c6d1df')
cube('Windshield sky',(X,-3.3,2.62),(6.4,.13,2.6),'6fc5eb')
for x in (-2.65,-.85,.85,2.65):
    cube('Windshield mullion',(X+x,-3.20,2.65),(.09,.14,2.60),'c7d0d7')
cube('Pilot chair', (X+.54,.70,1.45),(1.35,.30,2.15),'476c97',bevel=.10)
cube('Cockpit instrument desk',(X,-1.26,.9),(6.5,.93,.54),'172e45',bevel=.12)
for j in range(9):
    cube('Flight display',(X-2.8+j*.64,-.86,1.195),(.51,.30,.035),['23465d','168d9e','3d6989'][j%3])
    for i in range(3):
        cube('Instrument indicator',(X-2.93+j*.64+i*.12,-.62,1.20),(.065,.052,.04),['84ceb4','f4bf58','44798f'][(i+j)%3])
pilot,P=rig('Pilot',(X+.54,.36,1.14),.45,hair='b86e35',coat='142238')
for n in ('Left Leg','Right Leg'):
    P[n].rotation_euler.x=-pi/2
for s in (-1,1):
    arm=P['Right Arm' if s>0 else 'Left Arm']
    for i in range(3):
        cube('Pilot cuff gold stripe',(s*.5,0,-1.31+i*.105),(1.021,1.021,.037),'e4b548',arm,bevel=.005)
cube('Pilot shirt front',(0,-.519,.14),(.68,.045,1.48),'e8eff4',P['Torso'])
cube('Pilot tie',(0,-.548,.00),(.16,.045,.84),'bf3344',P['Torso'])
hat=st.empty('Pilot hat',(0,0,1.04),P['Head'])
st.disc(hat,(0,0,.02),.83,.20,'102236')
st.disc(hat,(0,0,.015),.843,.076,'e7b950')
ball('Pilot visor',(0,-.52,-.10),(1.52,.87,.145),'102236',hat)
cube('Pilot wing badge',(0,-.76,.08),(.33,.08,.061),'edc55d',hat)
handset=st.empty('PA handset',(X+.05,-.68,2.12))
cube('Handset shell',(0,0,0),(.34,.23,.50),'223650',handset,bevel=.09)
cube('Push-to-talk',(0,-.135,.06),(.16,.043,.12),'ca4b55',handset)
for i in range(3):
    cube('Handset grille',(0,-.12,-.06-.055*i),(.19,.019,.021),'101c2b',handset)
baby=st.empty('Baby-voice visual props',(0,0,.0),P['Head'])
ball('Pacifier shield',(0,-.64,.33),(.53,.19,.22),'92cbe8',baby)
ball('Pacifier knob',(0,-.78,.33),(.20,.11,.18),'f5efdc',baby)
for s in (-1,1):
    ball('Tear streak',(s*.21,-.62,.49),(.095,.098,.48),'68d1eb',baby)
bib=st.empty('Baby bib',(0,-.54,0),P['Torso'])
ball('Bib',(0,-.024,.32),(.77,.095,.73),'edf6fb',bib)
ball('Bib decoration',(0,-.079,.32),(.22,.032,.19),'f6be62',bib)

remote=-75
assert b.ops.import_scene.gltf(filepath=str(asset)) == {'FINISHED'}
plane=next(o for o in b.context.selected_objects if o.type=='MESH' and 'airplane' in o.name.lower())
plane.name='A320 exterior - amvlab CC BY 4.0'
plane.location=(remote,0,5)
plane.scale*=.58
b.context.view_layer.update()
assert 7<max(plane.dimensions)<60
for m in plane.data.materials:
    if m and m.use_nodes:
        node=next((n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image),None)
        if node:
            m.node_tree.nodes.active=node
for i in range(15):
    x=remote+(i%5-2)*6.2
    y=9+(i//5)*4.7
    ball('Stylized cloud',(x,y,1.0+.43*sin(i)),(6.8,3.9,2.0+.64*cos(i)),'e4f1fa')
    ball('Cloud highlight',(x+1.0,y-.15,1.6+.38*sin(i)),(5.1,2.9,1.4),'f5faff')

def sound_rings(label):
    result=[]
    for i,color in enumerate(('e88caa','96c7e7','f2c56d')):
        b.ops.mesh.primitive_torus_add(major_segments=44,minor_segments=8,major_radius=.32+i*.14,minor_radius=.018)
        ob=b.context.object
        ob.name=label+f' {i}'
        ob.data.materials.append(st.color(color))
        result.append(ob)
    return result

pa_rings=sound_rings('Cabin announcement')
pilot_rings=sound_rings('Handset announcement')

# The authentic Misc atlas stays on the original head variants and retains hair attachments.
change=face.attach(panel)
variants={}
for role,items in face.tracks.items():
    original=b.data.objects['R6 | Head' if role=='Dad' else role+' | Head']
    original.hide_render=True
    variants[role]={}
    for first,expression in items:
        change(first)
        ob=original.copy()
        ob.data=original.data.copy()
        ob.name=f'{role} expression Misc {expression}'
        S.collection.objects.link(ob)
        ob.data.materials[0]=original.active_material.copy()
        image = ob.active_material.node_tree.nodes.active.image
        if image and image.packed_file is None:
            image.pack()
        ob.hide_render=False
        variants[role][first]=ob

camdata=b.data.cameras.new('Portrait camera')
cam=b.data.objects.new('VOICE camera',camdata)
S.collection.objects.link(cam)
S.camera=cam
cam.rotation_mode='QUATERNION'
camdata.sensor_fit='VERTICAL'
camdata.sensor_height=32
camdata.clip_start=.07
camdata.clip_end=62

def visible(ob,show,f):
    ob.hide_render=not show
    ob.keyframe_insert('hide_render',frame=f)

def settree(root, show, f):
    for ob in [root,*root.children_recursive]:
        visible(ob,show,f)

def view(eye,target,lens,f):
    cam.location=eye
    cam.rotation_quaternion=(V(target)-cam.location).to_track_quat('-Z','Y')
    camdata.lens=lens
    cam.keyframe_insert('location',frame=f)
    cam.keyframe_insert('rotation_quaternion',frame=f)
    camdata.keyframe_insert('lens',frame=f)

def rot(obj,vals,f):
    obj.rotation_euler=vals
    obj.keyframe_insert('rotation_euler',frame=f)

cuts=spec['source_cuts']
for n in range(frames):
    f=n+1
    source=n*2
    S.frame_set(f)
    beat=max(i for i,v in enumerate(cuts) if v<=source)
    lo=cuts[beat]
    hi=(cuts+[spec['source_end_exclusive']])[beat+1]
    a=(source-lo)/(hi-lo)
    pulse=sin(a*pi)
    for role,states in variants.items():
        current=max(k for k in states if k<=n)
        for k,obj in states.items():
            visible(obj,k==current,f)
    setTreeTeddy=beat==2
    setTreeBaby=beat in (7,8)
    setTreePilot=beat in (4,5,7,8)
    for prop,show in [(teddy,setTreeTeddy),(baby,setTreeBaby),(bib,setTreeBaby),(handset,setTreePilot)]:
        settree(prop,show,f)
    # Dad uses his native armature and retains the muscular proportions.
    bone_turn('Head',(-8 if beat==0 else 7 if beat==1 else 14 if beat==2 else -5)+5*pulse,0,-6*pulse)
    bone_turn('Left Arm', -32 if beat in (1,2) else -15, 14+16*pulse, -8)
    bone_turn('Right Arm', -18 if beat in (1,2) else -35, -25-32*pulse if beat==0 else -15, 10)
    bone_turn('Left Leg',-76)
    bone_turn('Right Leg',-76)
    rot(J['Head'],(.08*pulse,0,-.11+.26*pulse),f)
    for k in ('Left Arm','Right Arm'):
        rot(J[k],(-.36-.23*pulse if beat==9 else -.22,0,0),f)
    rot(P['Head'],(.20*pulse if beat==8 else -.05*pulse,0,-.48+.36*pulse if beat==4 else -.14),f)
    rot(P['Right Arm'],(-.96-.23*pulse,0,.17),f)
    rot(P['Left Arm'],(-.68-.28*pulse if beat==8 else -.64,0,-.09),f)
    for ob in S.objects:
        if 'shot_reaction' in ob:
            i=ob['shot_reaction']
            reaction=max(0,(source-515-i*3))/75 if beat==9 else 0
            rot(b.data.objects[ob.name+' Head'],(-.20*sin(reaction*pi),0,.19*sin(reaction*pi)),f)
            for k in ('Left','Right'):
                rot(b.data.objects[ob.name+' '+k+' Arm'],(-.49-.39*sin(reaction*pi),0,0),f)
    b.context.view_layer.update()
    if beat==2:
        hand=dad.pose.bones.get('Right Hand')
        if hand:
            grip=dad.matrix_world @ hand.head
            teddy.location=(grip.x+.21,grip.y-.18,grip.z+.16)
        else:
            teddy.location=(-1.6,-.45,1.62)
    else:
        teddy.location=(-1.6,-.45,1.62)
    teddy.keyframe_insert('location',frame=f)
    plane.location=(remote-1.8+4.6*a if beat==3 else remote,0,5+.35*pulse)
    plane.rotation_euler=(.04*pulse,-.052+.025*a,.16+.10*a if beat==3 else .16)
    plane.keyframe_insert('location',frame=f)
    plane.keyframe_insert('rotation_euler',frame=f)
    for family,show,origin in [
        (pa_rings,beat==6,V((0,.21,3.88))),
        (pilot_rings,beat in (5,8),handset.location)
    ]:
        for i,ring in enumerate(family):
            visible(ring,show,f)
            ring.location=origin+V((0,-.12-i*.07,-.15-i*.08 if family==pa_rings else 0))
            ring.rotation_euler.x=radians(65 if family==pa_rings else 90)
            ring.scale=(.62+(.48*sin(pi*a+i*.55)**2),)*3
            ring.keyframe_insert('location',frame=f)
            ring.keyframe_insert('rotation_euler',frame=f)
            ring.keyframe_insert('scale',frame=f)
    if beat in (0,1,2):
        head=b.data.objects['R6 | Head']
        focal=head.matrix_world @ (sum((V(v) for v in head.bound_box),V())/8)
        if beat==0:
            view(focal+V((.53,-3.65,.16)),focal+V((.24,0,-.42)),29+2*a,f)
        elif beat==1:
            view(focal+V((-.50,-2.62,.10)),focal+V((0,0,-.24)),35+2*a,f)
        else:
            view(focal+V((.65,-3.37,.10)),focal.lerp(teddy.location,.29),34,f)
    elif beat==3:
        view((remote+4-3*a,-28+3*a,8.6), (remote+.3+2*a,0,4.6),35,f)
    elif beat==4:
        view((X-2.01,-2.10,2.47),(X+.38,.18,2.06),35+3*a,f)
    elif beat==5:
        view((X-.75,-2.18,2.40),(X+.46,.19,2.29),44+4*a,f)
    elif beat in (6,9):
        view((.04,-4.65+a*.23,2.20),(0,5,2.13 if beat==9 else 2.62),30,f)
    elif beat==7:
        view((X-.46,-2.34,2.38),(X+.46,.14,2.28),54,f)
    else:
        view((X-1.33,-2.43,2.49),(X+.48,.11,2.03),38,f)

S.frame_start,S.frame_end=1,frames
S.render.engine='BLENDER_WORKBENCH'
S.render.fps=30
S.render.fps_base=1.0
S.render.resolution_x,S.render.resolution_y=spec['resolution']
S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG'
S.render.image_settings.color_mode='RGB'
S.render.image_settings.compression=10
S.render.threads_mode='FIXED'
S.render.threads=3
S.render.film_transparent=False
S.display.render_aa='FXAA'
S.display.shading.light='STUDIO'
S.display.shading.color_type='TEXTURE'
S.display.shading.show_shadows=True
S.display.shading.show_specular_highlight=False
S.display.shading.show_cavity=True
S.display.shading.cavity_type='WORLD'
S.display.shading.cavity_ridge_factor=.48
S.display.shading.cavity_valley_factor=.45
S.display.shading.background_type='WORLD'
S.world.color=(.24,.54,.80)
S.view_settings.view_transform='Standard'
S.view_settings.look='None'
S.view_settings.exposure=0
S.frame_set(1)
S.render.filepath=str(OUT/'frames'/'')
b.ops.file.pack_all()
assert b.ops.wm.save_as_mainfile(filepath=str(OUT/'scene.blend'))=={'FINISHED'}
