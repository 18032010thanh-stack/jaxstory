"""EN04 acting pass. All coordinates are in a temporary copy of the Balanced set."""
from pathlib import Path
import json
import sys
from math import radians as deg, sin
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

root = Path(__file__).resolve().parents[2]
for folder in ('pilot', 'en04', 'lab/v2', 'en04/test'):
    sys.path.insert(0, str(root / folder))
import motion as m
import face
import lighting
from timing import poses

args = sys.argv[sys.argv.index('--')+1:]
mode = args[0]
out = root/'out/en04'
out.mkdir(parents=True, exist_ok=True)
faces = [1, 8, 14, 16, 17, 18, 20, 23, 25, 39, 52, 98, 99, 102, 113, 116, 121]
face.tracks = {'Dad': list(enumerate(faces))}
panel = face.open_panel('/workspace/face' if mode == 'layout' else root/'out/face')
m.init(False, 'lab/Dad-Tank-V2.blend')
dad = m.A
dad.rotation_mode = 'XYZ'
floor = dad.location.z
set_face = face.attach(panel)
jax, head, left, right, eyes = m.hero(0, 0, 3.06, 1)
for material in bpy.data.materials:
    if material.use_nodes and (shader := material.node_tree.nodes.get('Principled BSDF')):
        shader.inputs['Specular IOR Level'].default_value = .085
        if material.name in ('Milk', 'ffffff'):
            shader.inputs['Emission Color'].default_value = (1, 1, 1, 1)
            shader.inputs['Emission Strength'].default_value = .48
        if material.name == 'Honey':
            shader.inputs[0].default_value = (.88, .41, .135, 1)
cast = [o for o in m.S.objects if o.type not in ('CAMERA','LIGHT')]
with bpy.data.libraries.load(str(root/'en04/JAX-EN04-Balanced.blend')) as (source, target):
    target.scenes = source.scenes
scene = target.scenes[0]
children = bpy.data.collections.new('Cast')
scene.collection.children.link(children)
for obj in cast:
    children.objects.link(obj)
receivers = bpy.data.collections.new('House bounce receivers')
for collection in scene.collection.children:
    if collection != children:
        receivers.children.link(collection)
for obj in scene.collection.objects:
    receivers.objects.link(obj)
for obj in scene.objects:
    if obj.type == 'LIGHT' and obj.name.startswith('Bounce'):
        obj.light_linking.receiver_collection = receivers
bpy.context.window.scene = scene
m.update()
dog = scene.objects['EN04.Biscuit']
cookie = scene.objects['EN04.Cookie.11']
slot = cookie.location.copy()
camera = bpy.data.objects.new('EN04 rehearsal', bpy.data.cameras.new('Test lens'))
children.objects.link(camera)
scene.camera = camera
scene.render.resolution_x = 640
scene.render.resolution_y = 360
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.use_persistent_data = True
scene.cycles.samples = 4
scene.cycles.max_bounces = 2
scene.cycles.use_denoising = True
scene.cycles.seed = 4


def shot(eye, target, lens):
    camera.location = eye
    camera.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    camera.data.lens = lens


def angle(obj, x=0, y=0, z=0):
    obj.rotation_euler = tuple(map(deg, (x,y,z)))


def position(f):
    # One continuous theft seen at normal speed, in the cold open and on CCTV.
    t = f/12
    playback = 342 <= f < 384
    if playback:
        t -= 14
    elif f < 36:
        t += 15.20
    def go(start, length=.3):
        return m.a(t, start, start+length)
    def pulse(start, duration=.3):
        return m.bump(t, start, start+duration*.45, start+duration)
    def dad_face(index):
        set_face(faces.index(index))
    living = 72 <= f < 120 or f >= 432
    lighting.set_room(scene, not living)
    dad.location = (15.7,17.4,floor+.06)
    angle(dad, z=-15)
    jax.location = (13.45,8.83,3.06)
    angle(jax,z=-120)
    dog.location = (7.78,6.14,.02)
    angle(dog,z=31)
    cookie.location = slot
    cookie.rotation_euler.x = 0
    for piece in cookie.children_recursive:
        piece.hide_render = t >= 17.39
    m.rot('Torso')
    m.rot('Left Arm', -15, 6)
    m.rot('Right Arm', -24, -10)
    angle(left,-9,5)
    angle(right,-12,-8)
    if 36 <= f < 72:
        jax.location.x = dad.location.x = -40
        shot((14.92,6.75,8.41), (14.8,12.28,3.81), 32)
        return
    if 72 <= f < 120:
        point = go(6.86,.42) - go(8.95,.38)
        nod = pulse(9.20,.69)
        dad.location = (-19.5,11.55,floor+.14)
        angle(dad,z=153)
        jax.location = (-13.8,12.15,3.12)
        angle(jax,z=-145)
        angle(head,-29+9*point,-5,14-18*point)
        angle(right,-18-84*point,-13)
        eyes(.88-.36*point,.8-.25*point,.22+.6*abs(sin(12*t)),pulse(7.7),.4)
        m.rot('Head',18+12*go(6.32)+15*nod,-5,3-17*go(6.45))
        dad_face(8 if t<8.9 else 1)
        shot((-15.9,18.86,6.24),(-16.75,10.7,6.36),18.4)
        return
    if f >= 432:
        beg = go(36.46,.46)
        shame = go(39.17,.50)
        jax.location.x = -40
        dad.location = (-19.05,11.68,floor)
        angle(dad,z=151)
        dog.location = (-12.98,10.96,.04) if t<38.3 else (-12.98,8.85,2.02)
        angle(dog,z=169)
        m.rot('Head',-4+39*shame,12*beg-14*shame,6-15*beg)
        m.rot('Right Arm',-19-57*beg,-11,-19*beg)
        m.rot('Left Arm',-12-58*beg,10,15*beg)
        m.rot('Torso',10*shame)
        dad_face(20 if t<36.84 else 102 if t<37.24 else 52 if t<39.23 else 121)
        shot((-16.25,19.12,5.26),(-16.12,10.9,5.02),13.8)
        return
    if t < 19:
        want = go(13.32,.35)
        bark = pulse(15.29,.46)
        grab = go(16.15,.58)
        eat = go(16.76,.65)
        reset = go(17.56,.55)
        reach = go(14.10,.94)-go(15.33,.21)
        turn = go(15.51,.69)
        startle = pulse(15.34,.43)
        crouch = go(16.03,.53)
        scan = go(10.4,.37)-go(12.11,.37)
        chew = pulse(17.41,.33)+pulse(17.79,.34)
        m.rot('Torso',5+23*(grab-reset),-3*want)
        m.rot('Head',3+27*want-14*bark-22*eat+6*chew,4-9*want,
              -21-15*scan+41*want-37*reset)
        m.rot('Right Arm',-22-27*(grab-reset),-13)
        m.rot('Left Arm',-14,6)
        # Let the right arm swing from the shoulder toward slot 11.
        # The camera cuts from the pickup to Dad's face before the elbow would need to fold.
        if grab > reset:
            dad.location.y -= .65*(grab-reset)
            m.update()
            arm = dad.pose.bones['Right Arm']
            palm = dad.pose.bones['Right Hand']
            target = Vector((15.44,13.1,4.13)).lerp(Vector((17.66,13.3,5.0)), eat)
            aim = dad.matrix_world.inverted() @ target - arm.head
            swing = (palm.tail-arm.head).rotation_difference(aim)
            original = arm.matrix.to_quaternion()
            rotation = original.inverted() @ swing @ original
            arm.rotation_quaternion = arm.rotation_quaternion @ m.Q().slerp(rotation,grab-reset)
            m.update()
        dad_face(98 if t<13.32 else 23 if t<15.28 else 102 if t<15.66 else
                 39 if t<16.8 else 99 if t<17.4 else 116 if t<18.15 else 8)
        angle(jax, z=-120+75*turn)
        jax.location += Vector((-1.16*turn,-1.01*turn,.33*startle-.7*crouch))
        angle(head,-17+37*go(11.3)+3*crouch-23*startle,5*turn,
              -15+32*go(11.3)-18*turn)
        angle(left,-65-31*reach+45*turn,10)
        angle(right,-12-62*startle-18*turn,-9)
        eyes(-.8+1.5*go(11.27)-1.55*turn,.8-1.7*go(11.3),.17+.8*startle+
             (.69*abs(sin(13*t)) if 16.1<t<18.33 else 0),pulse(15.27,.18),turn)
        if 16.73 <= t < 17.39:
            m.update()
            mouth = bpy.data.objects['R6 | Head'].matrix_world @ Vector((0,-.58,-.23))
            world = cookie.matrix_world.copy()
            tip = dad.matrix_world @ dad.pose.bones['Right Hand'].tail
            if t < 17:
                world.translation = world.translation.lerp(tip, min(1, 3*eat))
            else:
                world.translation = mouth + Vector((.16, -.34, -.36)) * (1-eat)
            cookie.matrix_world = world
            cookie.rotation_euler.x = deg(65*eat)
        if f < 36:
            shot((10.81,1.30,1.59),(7.76,6.14,1.41),40+7*go(15.26,.3))
        elif playback and 17 <= t < 17.90:
            shot((16.10,11.05,6.95),(15.42,15.62,7.65),39)
        elif playback:
            shot((21.65,2.15,10.65),(13.5,12.36,4.65),24)
        elif t<13:
            shot((4.5,4.25,6.08),(14.68,13.6,5.67),27)
        elif t<14.35:
            shot((12.05,10.14,6.25),(15.7,17.15,8.02),49)
        elif t<16:
            shot((10.72,6.98,6.45),(14.6,11.5,3.94),37)
        else:
            shot((11.74,.91,2.34),(10.45,6.20,2.34),24)
        return
    # After the theft, Jax follows the missing biscuit with his eyes.
    peek = go(19.16,.55)
    ask = go(20.07,.42)
    shock = pulse(22,.42)
    blame = go(23.63,.31)
    gulp = pulse(26.47,.41)
    exposed = go(27.26,.51)
    realization = go(32.4,.84)
    freeze = go(35.19,.25)
    jax.location.z += -1.29*(1-peek)+.28*shock
    angle(jax,z=-138+73*go(22.21,.27)+20*blame)
    angle(head,21-51*ask+22*go(22.18)+43*blame-58*realization,5*ask,
          13-26*ask+19*blame-56*realization)
    angle(left,-9-53*blame+46*go(25.1),8)
    eyes(.79-1.58*ask+1.55*go(22.1)-1.6*blame,-.85+1.7*ask-1.65*blame+1.68*realization,
         .32+.52*abs(sin(12*t)) if 20.1<t<21.97 or 23.9<t<24.83 else .22+.64*shock+.55*realization,
         pulse(21.3,.21)+pulse(26.2,.2),.83)
    m.rot('Head',4+13*pulse(21.23,.9)+13*gulp-8*exposed+16*freeze,
          -5*ask+8*exposed,-29+34*pulse(21.1,.89)+41*exposed)
    m.rot('Torso',-4*gulp-4*freeze)
    dad_face(98 if t<21 else 39 if t<21.85 else 116 if t<26.71 else
             23 if t<27.32 else 20 if t<35.18 else 16)
    if t<20.1:
        angle(jax,z=-172)
        angle(head,19)
        jax.location.z -= .61
        shot((15,16.1,8.35),(14.8,11.9,4.48),24)
    elif t<22:
        shot((6.8,11.12,5.22),(14,12.4,6),19)
    elif t<25:
        shot((9.45,3.8,4.29),(13.15,8.66,4.86),32)
    elif t<26.33:
        shot((11.12,1.3,1.43),(7.76,6.14,1.41),34)
    elif t<28.5:
        shot((11.4,10.7,6.60),(15.60,17.2,8.05),46)
    elif t<34.6:
        angle(jax,z=-135)
        angle(head,6-36*realization,-4,7)
        shot((4.5,4.25,6.08),(14.68,13.6,5.90),27)
    else:
        shot((13.55,11.17,7.62),(15.60,17.21,8.13),52)


def render(frame, path):
    position(frame)
    m.update()
    if mode == 'layout':
        def project(location):
            p = world_to_camera_view(scene, camera, location)
            return (round(p.x*100),round((1-p.y)*100))
        print('CHECK', frame, *[project(obj.matrix_world.translation) for obj in (
            bpy.data.objects['R6 | Head'],bpy.data.objects['Jax | Head'],cookie)],
            project(dog.location + Vector((0,0,1.4))))
        return
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True, scene=scene.name)


if mode == 'render':
    for frame in poses[int(args[1])::int(args[2])]:
        render(frame, out/f'{frame:03}.png')
else:
    plan = json.loads((root/'VISUAL_REVIEW/plans/en04.json').read_text())
    keys = list(plan['frames'])
    if mode == 'preview':
        keys = keys[int(args[1])::int(args[2])]
    for key in keys:
        render(int(key.split('-')[1]),out/f'{key}.png')
