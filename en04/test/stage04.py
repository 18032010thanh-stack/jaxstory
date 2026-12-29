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
from acting import DadEyes, blink, gaze, jaw, beat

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
dad_expression = DadEyes(face.attach(panel), faces)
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
    # Overlapping weight shifts lag the eyes. Use the same clock for the replay.
    def dad_face(index, look=(0,0), close=0, widen=1):
        dad_expression(index, look, close, widen)
    def breath(start, end):
        return beat(t,start,start+(end-start)*.38,end)
    def jax_face(direction, mouth, lids, brows):
        eyes(*direction, mouth, lids, brows)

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
        slide = go(3,2.98)
        shot((14.05+1.7*slide,6.85,8.86-.4*slide), (14.8,12.17,3.8), 30+1.4*slide)
        return
    if 72 <= f < 120:
        point = go(6.88,.44) - go(8.88,.53)
        glance = go(6.77,.32) - go(7.68,.38)
        nod = pulse(9.12,.58)
        listen = go(6.27,.56)
        lean = breath(6.12,8.53) + .67*breath(8.43,9.86)
        dad.location = (-19.5,11.55,floor+.14)
        angle(dad,z=153)
        jax.location = (-13.8-.21*lean,12.15,3.12+.085*lean)
        angle(jax,1.5*lean,-3*lean,-145-7*glance)
        angle(head,-19-10*listen+18*glance+6*pulse(8.41,.37),
              -4-6*lean+5*glance, 18-29*glance+7*go(8.23))
        angle(right,-18-78*point-10*pulse(7.09,.42)+7*pulse(8.05,.48),
              -13-9*lean, -8*point)
        angle(left,-9-12*lean,5)
        jax_face(gaze(t,[(6,.86,.84),(6.60,-.86,.04),(7.52,.96,.88),
                         (8.29,.54,.64),(8.83,.88,.91)]),jaw(t),blink(t,7.58,9.67),.26+.57*lean)
        m.rot('Torso',4*listen+3*nod,-3*lean,3*glance)
        m.rot('Left Arm',-14-5*lean,7+4*listen)
        m.rot('Right Arm',-21-4*nod,-10-5*lean)
        m.rot('Head',11+14*listen+12*nod-5*pulse(8.61,.53)-5*go(9.66),
              -2-7*lean+5*glance,2-17*listen+18*glance+11*go(9.63))
        dad_face(14 if t<8.75 else 1,
                 gaze(t,[(6,.5,.1),(6.09,-.91,-.73),(7.19,.84,-.16),
                         (7.81,-.88,-.72),(9.55,.59,.03)]),
                 blink(t,7.25,8.75),.94+.07*nod)
        shot((-15.9,18.86-.35*go(6,4),6.24),(-16.75,10.7,6.36),18.4)
        return
    if f >= 432:
        beg = go(36.46,.50)
        other = go(36.57,.46)
        shame = go(39.14,.61)
        follow = go(37.69,.47)
        bark = pulse(36.82,.39)
        jax.location.x = -40
        dad.location = (-19.05,11.68,floor-.17*shame)
        angle(dad,z=151+7*follow)
        dog.location = (-12.98,10.96,.04) if t<38.3 else (-12.98,8.85,2.02)
        angle(dog,z=169)
        m.rot('Head',3-11*beg-8*bark+22*follow-9*go(38.26)+22*shame,
              -6*go(36.06)+15*beg-14*shame,8-10*beg-20*follow+11*shame)
        m.rot('Right Arm',-19-57*beg-7*bark+7*follow+30*shame,-11,-19*beg)
        m.rot('Left Arm',-12-58*other+4*follow+32*shame,10,15*other)
        m.rot('Torso',-4*beg+3*bark+5*follow+11*shame,3*follow)
        dad_face(20 if t<36.84 else 102 if t<37.24 else 14 if t<39.42 else 121,
                 gaze(t,[(36,-.73,-.31),(36.28,.46,.68),(37.52,-.91,-.9),
                         (38.22,-.85,-.25),(38.74,.28,.23),(39.05,.02,-.95)]),
                 blink(t,36.33,37.25,39.33))
        shot((-16.25,19.12,5.26),(-16.12,10.9,5.02),13.8+.55*go(36,3.94))
        return
    if t < 19:
        scan = go(10.36,.47)-go(11.84,.58)
        want = go(13.30,.52)
        bark = pulse(15.29,.46)
        grab = go(16.15,.58)
        eat = go(16.76,.65)
        reset = go(17.56,.55)
        reach = go(14.10,.94)-go(15.33,.26)
        turn = go(15.53,.65)
        startle = pulse(15.34,.43)
        crouch = go(16.03,.53)
        chew = pulse(17.41,.33)+pulse(17.79,.34)
        weigh = breath(10.04,12.45)
        reconsider = breath(13.75,15.34)
        m.rot('Torso',3+3*weigh+4*want+23*(grab-reset)-3*reconsider,
              -3*want-2*weigh,-3*scan)
        m.rot('Head',5+3*scan+22*want-14*bark-22*eat+6*chew-7*reconsider,
              2-8*want+4*weigh+5*reconsider,-16-17*scan+31*want-37*reset-12*reconsider)
        m.rot('Right Arm',-22-27*(grab-reset)-5*weigh,-13)
        m.rot('Left Arm',-14-6*weigh+3*scan,6+4*scan)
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
        dad_face(14 if t<13.25 else 16 if t<15.28 else 102 if t<15.66 else
                 14 if t<16.8 else 102 if t<17.4 else 116 if t<18.15 else 14,
                 gaze(t,[(10,-.28,.2),(10.20,-.89,.15),(11.44,.18,-.29),
                         (12.11,-.71,.08),(13.05,.63,-.88),(13.92,-.78,.14),
                         (14.49,.32,-.82),(15.14,-.64,-.44),(16,.38,-.87)]),
                 blink(t,11.75,13.25,16.00), .82+.18*want+.07*reconsider)
        down = go(11.33,.45)
        appeal = breath(16.24,17.34)
        heard = go(17.59,.28)
        listen = pulse(18.25,.55)
        angle(jax, 4*down+7*crouch-6*heard,-3*weigh+5*appeal,-128+84*turn-8*heard)
        jax.location += Vector((-1.16*turn-.18*appeal,-1.01*turn+.14*reach,
                                .33*startle-.7*crouch+.1*weigh+.13*heard))
        angle(head,-22+36*down+5*crouch-23*startle+5*appeal-16*heard+7*listen,
              -5*weigh+5*turn-10*heard+6*listen,-19+32*down-18*turn-21*heard)
        angle(left,-58-38*reach+42*turn-8*down-14*appeal,10+6*reach)
        angle(right,-12-62*startle-18*turn-12*appeal+8*heard,-9-10*appeal)
        look = gaze(t,[(10,-.8,.85),(10.71,-.53,.57),(11.12,.47,-.78),
                       (12.14,-.16,-.78),(12.66,.67,-.72),(14.55,.24,-.9),
                       (15.36,.91,.26),(15.71,-.56,-.64),(16.38,-.79,-.88),
                       (17.48,-.94,.39),(18.11,-.44,-.44),(18.53,-.95,.51)])
        jax_face(look,jaw(t)+.82*startle+.27*heard,blink(t,11.25,15.42,16.92,18.58),
                 .1+.52*weigh+.78*turn+.22*heard)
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
            drift = go(15.2,2.96)
            shot((10.81-.52*drift,1.30,1.59+.18*drift),(7.76,6.14,1.41+.08*drift),
                 34+7*pulse(15.25,.41)+6*drift)
        elif playback and 17 <= t < 17.90:
            shot((16.10,11.05,6.95),(15.42,15.62,7.65),39)
        elif playback:
            shot((21.65,2.15,10.65),(13.5,12.36,4.65),24)
        elif t<13:
            shot((4.5,4.25,6.08),(14.68,13.6,5.67),27+1.1*go(10,3))
        elif t<14.35:
            shot((12.05,10.14,6.25),(15.7,17.15,8.02),46+3*go(13,1.33))
        elif t<16:
            shot((10.72,6.98,6.45),(14.6,11.5,3.94),37)
        else:
            shot((11.74,.91,2.34),(10.45+.17*heard,6.20,2.34+.23*heard),24+1.3*go(16,2.9))
        return
    # After the theft, Jax follows the missing biscuit with his eyes.
    peek = go(19.08,.59)
    ask = go(20.03,.44)
    shock = pulse(22.05,.45)
    hear = go(22.23,.39)
    blame = go(23.63,.35)
    gulp = pulse(26.47,.44)
    exposed = go(27.26,.51)
    realization = go(32.46,.73)
    freeze = go(35.19,.27)
    reply = pulse(21.04,1.01)
    plead = breath(20.59,21.9)
    recoil = go(26.80,.34)
    guilty = go(27.83,.41)
    rethink = go(33.46,.47)
    flinch = pulse(35.13,.53)
    jax.location.z += -1.29*(1-peek)+.28*shock+.13*plead-.09*blame
    angle(jax,2*ask+4*blame-5*realization,3*shock-4*plead,-138+73*hear+20*blame)
    angle(head,21-51*ask+20*hear+34*blame-58*realization-8*shock+6*plead,
          5*ask+6*plead-11*hear+7*blame,13-26*ask+22*hear-14*blame-56*realization)
    angle(left,-12-13*plead-52*blame+46*go(25.1)-10*shock,8+13*blame)
    angle(right,-18-23*plead-31*shock+7*blame,-8-5*plead)
    look = gaze(t,[(19,.79,-.85),(19.48,-.47,-.78),(19.91,-.92,.91),
                   (20.79,.29,-.57),(21.08,-.91,.86),(22.09,.87,.76),
                   (22.95,-.68,-.66),(23.19,.57,.55),(23.49,-.94,-.78),
                   (24.41,.54,.36),(32,.89,.06),(32.26,-.91,.89),
                   (33.38,.61,-.72),(33.94,-.91,.86)])
    jax_face(look,jaw(t)+.67*shock+.44*realization+.16*plead,
             blink(t,20.92,22.17,23.58,32.42,34.00),.24+.65*ask+.14*shock-.32*blame)
    m.rot('Head',6+11*reply-4*hear+5*blame+13*gulp-7*exposed+14*freeze
          -7*flinch+8*guilty+11*realization-12*rethink,
          -5*ask+9*reply+6*exposed-8*realization+8*freeze,
          -29+30*reply+12*hear+26*exposed-18*guilty+19*realization-8*rethink)
    m.rot('Torso',2*reply-4*gulp-5*recoil+4*guilty+4*realization-5*freeze,
          -3*reply+3*hear-2*realization,4*reply-3*hear+3*rethink)
    m.rot('Right Arm',-23-9*reply+4*hear-6*realization,-11-3*reply)
    m.rot('Left Arm',-12+4*reply-9*hear+5*recoil-4*realization,5+3*realization)
    dad_face(14 if t<22.17 else 16 if t<26.42 else 116 if t<26.77 else
             20 if t<28.5 else 14 if t<33.50 else 20 if t<35.18 else 16,
             gaze(t,[(19,-.84,.18),(20.83,.4,-.73),(21.63,-.85,.12),
                     (22.09,-.64,.58),(23.35,.69,-.78),(24.31,-.86,.34),
                     (26.66,-.74,.24),(27.19,.85,.62),(27.71,-.77,-.83),
                     (28.16,.68,.72),(32,-.78,.28),(32.78,.08,-.87),
                     (33.27,-.85,-.27),(33.86,-.54,.47),(34.64,.66,-.55),
                     (35.15,-.33,.26),(35.66,-.90,-.57)]),
             blink(t,21.83,23.08,27.83,33.5,35.17),1+.08*flinch)
    if t<20.1:
        angle(jax,z=-172)
        angle(head,15+9*peek,4*peek,13-19*peek)
        jax.location.z -= .26
        shot((15,16.1,8.35),(14.8,11.9,4.48),24)
    elif t<22:
        shot((6.8,11.12,5.22),(14,12.4,6),19)
    elif t<25:
        shot((9.45,3.8,4.29),(13.15,8.66,4.86),32)
    elif t<26.33:
        shot((11.12,1.3,1.43+.36*go(25,1.3)),(7.76,6.14,1.41),34-4*go(25,1.3))
    elif t<28.5:
        shot((11.4,10.7,6.60),(15.60,17.2,8.05),42+5*go(26.34,2))
    elif t<34.6:
        angle(jax,z=-135)
        angle(head,6-35*realization+15*breath(33.46,34.48),
              -4-7*realization+5*rethink,15-10*realization+7*rethink)
        shot((4.5,4.25,6.08),(14.68,13.6,5.90),27+2*go(32,2.55))
    else:
        shot((13.55,11.17,7.62),(15.60,17.21,8.13),45+6*go(34.6,1.32))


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
