"""Blender saved-state checks for R6 performance and portrait composition."""
from hashlib import sha256
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
from plan import need, ROOT, json_file

HEAD='Redhead | Head'
HAIR='Redhead hair'


def image_hash(tex):
    need(tex.type=='TEX_IMAGE' and tex.image and tex.image.packed_file,'Unpacked or absent cast image')
    return sha256(tex.image.packed_file.data).hexdigest()


def base(o):
    tree=o.active_material.node_tree
    shader=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output).inputs[0].links[0].from_node
    return shader.inputs['Base Color']


def cast(scene,expressions):
    lock=json_file(ROOT/'redhead-lock.json')
    root=scene.objects['Redhead']
    need(root.get('cast_id')==lock['cast'],'Unexpected cast')
    meshes={}
    for o in [root,*root.children_recursive]:
        need(not o.hide_render and o.visible_get(),f'Hidden actor part {o.name}')
        if o.type=='MESH':
            digest=sha256(str([tuple(v.co) for v in o.data.vertices]).encode()).hexdigest()
            meshes[o.name]=[o.parent.name,len(o.data.vertices),digest]
    need(meshes==lock['mesh'],'Hair, bind or mesh changed')
    for part,key in [('Torso','body'),('Left Leg','L'),('Right Leg','R'),('Left Arm','arm'),('Right Arm','arm')]:
        o=scene.objects['Redhead | '+part]
        n=base(o).links[0].from_node
        if key=='arm':
            n=n.inputs[2].links[0].from_node
        need(image_hash(n)==lock['costume'][key],f'Costume mismatch {part}')
    color=base(scene.objects[HAIR])
    need(not color.is_linked and abs(color.default_value[0]-.5174)<.001 and max(color.default_value[1:3])<.02,'Hair colour changed')
    if not expressions:
        return {}
    node=base(scene.objects[HEAD]).links[0].from_node
    switches={}
    for misc in sorted({e['misc'] for e in expressions},reverse=True):
        need(node.name==f'Misc {misc}' and node.blend_type=='MIX','Broken expression switch')
        skin=node.inputs[2].links[0].from_node
        tex=skin.inputs[2].links[0].from_node
        need(image_hash(tex)==lock['faces'][str(misc)] and skin.inputs[0].links[0].from_node==tex,'Wrong face')
        switches[misc]=node.inputs[0]
        if node.inputs[1].is_linked:
            node=node.inputs[1].links[0].from_node
    return switches


def audit(scene,spec,bpy):
    d=spec['direction']
    switches=cast(scene,spec['expressions'])
    for name,rgb in {'Bag':(.99,.374,.021),'Towel':(.024,.56,.51),'Chip':(1,.8,.23),
                     'Seal L':(.794,.047,.013),'Seal R':(.794,.047,.013)}.items():
        socket=base(scene.objects[name])
        need(not socket.is_linked and max(abs(a-b) for a,b in zip(socket.default_value,rgb))<1e-5,
             'Incorrect Cycles material '+name)
    paths=[]
    sizes={s['view']:[] for s in d['shots']}
    lift={'Left':[],'Right':[]}
    marks={}
    hand_bounds=[]
    chip_width=[]
    for f in range(scene.frame_end):
        scene.frame_set(f+1)
        g=bpy.context.evaluated_depsgraph_get()
        cam=scene.camera.evaluated_get(g)
        def check(ok,msg):
            need(ok,f'Frame {f}: {msg}')
        def live(name):
            return scene.objects[name].evaluated_get(g)
        def point(name,local=(0,0,0)):
            return live(name).matrix_world@Vector(local)
        def project(p):
            return world_to_camera_view(scene,cam,p)
        def mesh(name):
            o=live(name)
            return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
                                        [p.vertices[:] for p in o.data.polygons])
        def visible(name,local):
            p=point(name,local)
            ray=p-cam.location
            hit,_,_,_,o,_=scene.ray_cast(g,cam.location,ray.normalized(),distance=ray.length+.06)
            check(hit and o.name==name,f'Hidden {name} at {local}')
        shot=next(x for x in d['shots'] if x['frames'][0]<=f<x['frames'][1])
        position=Vector(shot['position'])
        axis=(Vector(shot['target'])-position).normalized()
        check(cam.data.type=='PERSP' and (cam.matrix_world.translation-position).length<.001 and
              (cam.matrix_world.to_quaternion()@Vector((0,0,-1))).dot(axis)>.99999 and
              abs(cam.data.lens-shot['lens'])<.001,'Undeclared camera change')
        for name in ['Redhead',HAIR,HEAD,'Redhead | Torso','Redhead | Left Arm','Redhead | Right Arm',
                     'Redhead | Left Leg','Redhead | Right Leg','Bag','Chip','Towel']:
            o=live(name)
            check(not o.hide_render and scene.objects[name].visible_get(),f'Hidden {name}')
            if name.startswith('Redhead'):
                expected=.8874 if name==HAIR else .87
                check(max(abs(x-expected) for x in o.matrix_world.to_scale())<.001,'Changed proportions')
        active=next(e['misc'] for e in spec['expressions'] if e['frames'][0]<=f<e['frames'][1])
        check(all(abs(sock.default_value-int(i==active))<.001 for i,sock in switches.items()),'Wrong face state')
        head=live(HEAD)
        xs=[project(head.matrix_world@v.co).x for v in head.data.vertices]
        span=max(xs)-min(xs)
        sizes[shot['view']].append(span)
        check(.15<span<.40 and min(xs)>.045 and max(xs)<.955,'Face size or framing')
        hair=live(HAIR)
        crown=hair.matrix_world@max(hair.data.vertices,key=lambda v:v.co.z).co
        check(.035<project(crown).x<.965 and project(crown).y<.958,'Hair cropped')
        check((hair.matrix_world.translation-head.matrix_world.translation).length<.08,'Detached hair')
        pose=[point(HEAD,(0,-.55,0)),point('Redhead | Torso',(0,0,.94))]
        obstacles={n:mesh(n) for n in ['Counter',HEAD,HAIR,'Bag','Chip','Towel']}
        for side,sign in [('Left',-1),('Right',1)]:
            visible(HEAD,(sign*.145,-.49,.038))
            leg='Redhead | '+side+' Leg'
            arm='Redhead | '+side+' Arm'
            foot=live(leg)
            bottom=min((foot.matrix_world@v.co).z for v in foot.data.vertices)
            check(bottom>=-.002,'Floor penetration')
            lift[side].append(bottom)
            hand=point(arm,(-sign*.435,0,-1))
            pose.extend([hand,point(leg,(0,0,-1))])
            if f>=128:
                hand_bounds.append(project(hand).x)
                check(.035<project(hand).x<.965 and .12<project(hand).y<.88,'Working hand cropped')
            arm_mesh=mesh(arm)
            for name,m in obstacles.items():
                check(not arm_mesh.overlap(m),f'{arm} intersects {name}')
            check(not arm_mesh.overlap(mesh(leg)),f'{arm} intersects leg')
        paths.append(pose)
        if f>=237:
            width=abs(project(point('Chip',(.185,0,0))).x-project(point('Chip',(-.185,0,0))).x)
            chip_width.append(width)
            check(width>.088,'Chip too small')
        if f in (128,143,172,215,222,241):
            marks[f]=[live('Bag').scale.x,live('Towel').scale.z,point('Seal R').x,point('Chip').z,
                      live('Redhead Head').rotation_euler.z]
    check(marks[128][0]-marks[143][0]>.05 and marks[215][1]-marks[172][1]>.5,'Missing squeeze or wrap')
    check(marks[241][2]-marks[222][2]>.15 and marks[241][3]-marks[222][3]>.35,'Missing split or reveal')
    for side,a,b in [('Right',68,94),('Left',100,122)]:
        check(max(lift[side][a:b])>.10 and min(lift[side][a+4:b-4])>.0001,f'No real swing {side}')
    # Detect a frozen pose, including when the camera moves. Ignore tiny subthreshold jitter.
    def distance(x,y):
        return max((p-q).length for p,q in zip(x,y))
    speeds=[distance(x,y) for x,y in zip(paths,paths[1:])]
    need(max(speeds)<.29,f'Body jump after {speeds.index(max(speeds))}')
    movement=[]
    for beat in d['beats']:
        a,b=beat['frames']
        change=max(distance(paths[a],paths[j]) for j in range(a,b))
        need(change>.10,f'No readable pose change in {a}:{b}')
        movement.append(round(change,4))
    for i in range(len(paths)-11):
        need(max(distance(paths[i],paths[j]) for j in range(i+1,i+12))>.016,f'Frozen pose from {i}')
    return dict(frames=len(paths),cuts=[x['frames'][0] for x in d['shots'][1:]],face_width_fraction={
        k:[round(min(v),4),round(max(v),4)] for k,v in sizes.items()},min_chip_width=round(min(chip_width),4),
        hand_x_range=[min(hand_bounds),max(hand_bounds)],swing_peak={k:max(v) for k,v in lift.items()},
        beat_displacements=movement,peak_frame_displacement=max(speeds),cast='TCH-REDHEAD',expressions=len(switches))
