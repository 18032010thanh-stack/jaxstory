"""Build the S01 checkpoint from a verified local Family actor. No raster operations."""
from pathlib import Path
import json
import math
import sys
import tempfile
import zipfile

import bpy as b
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parents[1]/'tools')]
from plan import ROOT, PIN, json_file, sha, need
from direct_s01 import design, HEAD

out=Path(sys.argv[-1]).resolve()
lock=json_file(ROOT/'redhead-lock.json')
need(b.app.version[:3]==(5,1,2),'Wrong Blender')
from performance import cast
cast(b.context.scene,[])
plan=design()
spec=plan['scenes'][0]
s=b.context.scene
s.name='S01 | Der lautlose Snack'
s['render_hold']=True
s.render.engine='CYCLES'
s.render.use_sequencer=False
s.render.use_compositing=False
s.render.use_motion_blur=False
s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=540,960,100
s.render.pixel_aspect_x=s.render.pixel_aspect_y=1
s.render.fps,s.render.fps_base=30,1
s.frame_start,s.frame_end,s.frame_step=1,265,1
s.view_settings.view_transform='AgX'
s.world=b.data.worlds.new('Midnight')
s.world.color=(.057,.087,.16)
s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(*s.world.color,1)
obj=b.data.objects
root=obj['Redhead']
def key(o,f,**kw):
    for field,v in kw.items():
        setattr(o,field,v)
        o.keyframe_insert(data_path=field,frame=f+1)

def faces():
    tree=obj[HEAD].active_material.node_tree
    base=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color']
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(ROOT.parent/PIN['family']['misc']) as arc:
        last=None
        for i in sorted({e['misc'] for e in spec['expressions']}):
            suffix=f'/textures/Misc/texture.{i:04}.png'
            path=Path(tmp)/Path(suffix).name
            path.write_bytes(arc.read(next(n for n in arc.namelist() if n.endswith(suffix))))
            need(sha(path)==lock['faces'][str(i)],'Misc mismatch')
            tex=tree.nodes.new('ShaderNodeTexImage')
            tex.image=b.data.images.load(str(path))
            tex.image.pack()
            tex.extension='EXTEND'
            skin=tree.nodes.new('ShaderNodeMixRGB')
            skin.inputs[1].default_value=base.default_value
            tree.links.new(tex.outputs['Alpha'],skin.inputs[0])
            tree.links.new(tex.outputs['Color'],skin.inputs[2])
            choose=tree.nodes.new('ShaderNodeMixRGB')
            choose.name='Misc '+str(i)
            if last: tree.links.new(last,choose.inputs[1])
            tree.links.new(skin.outputs[0],choose.inputs[2])
            for row in spec['expressions']:
                for f in [row['frames'][0],row['frames'][1]-1]:
                    key(choose.inputs[0],f,default_value=float(i==row['misc']))
            last=choose.outputs[0]
        tree.links.new(last,base)
faces()

def mat(name,rgb):
    m=b.data.materials.new(name)
    m.diffuse_color=(*rgb,1)
    m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*rgb,1)
    return m

wood=mat('Breadboard',(.47,.222,.103))
ink=mat('Prussian blue',(.023,.064,.132))
teal=mat('Cabinet',(.034,.165,.195))
brass=mat('Brass',(.96,.54,.144))
cream=mat('Porcelain',(.92,.838,.65))
azure=mat('Night sky',(.01,.047,.204))
mint=mat('Linen',(.024,.56,.51))
paprika=mat('Paprika',(.794,.047,.013))
gold=mat('Corn',(.99,.374,.021))
ochre=mat('Toasted edge',(.58,.16,.012))
butter=mat('Salt', (1,.8,.23))
def shape(name,loc,size,m,bevel=.025,ball=False):
    if ball: b.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12)
    else: b.ops.mesh.primitive_cube_add(size=1)
    o=b.context.object
    o.name=name
    o.location=loc
    for v in o.data.vertices:
        v.co=Vector([v.co[k]*size[k]/(2 if ball else 1) for k in range(3)])
    o.data.materials.append(m)
    if bevel and not ball:
        mod=o.modifiers.new('Rolled edge','BEVEL')
        mod.width=bevel
        mod.segments=3
    return o

def kitchen():
    from reuse_home import kitchen_set
    spec['environment']=kitchen_set(s)
    for name,loc,strength,color,size in [('Pantry spill',(-3,-4,6),480,(1,.81,.63),4),
            ('Window light',(1.2,2.1,5.6),610,(.46,.69,1),2.5),('Bounce',(3,-3,4),190,(.52,.78,1),3),('Living spill',(-4,8,6),320,(.4,.57,1),4)]:
        data=b.data.lights.new(name,'AREA')
        data.energy,data.color,data.shape,data.size=strength,color,'DISK',size
        o=obj.new(name,data)
        s.collection.objects.link(o)
        o.location=loc
        o.rotation_euler=(Vector((0,0,3))-o.location).to_track_quat('-Z','Y').to_euler()
kitchen()
bag=shape('Bag',(0,-1.455,2.56),(1,.44,1.18),gold,.085)
shape('Badge',(0,-1.687,2.55),(.8,.048,.64),paprika,ball=True)
for j in [-1,1]:
    mark=shape('Crisp mark',(j*.105,-1.726,2.55),(.249,.045,.398),butter,ball=True)
    mark.rotation_euler.y=.43*j
shape('Crimp',(0,-1.455,2.03),(1.078,.405,.092),ochre)
chip=shape('Chip',(0,-1.455,2.85),(.412,.113,.506),butter,ball=True)
chip.rotation_euler.y=.37
towel=shape('Towel',(0,0,0),(1.23,.095,1),mint,.04)
stripe=shape('Weave',(0,0,0),(1.227,.01,.048),cream,.004)
for sign,side in [(-1,'L'),(1,'R')]:
    shape('Hem '+side,(0,0,0),(.13,.123,.12),mint)
    shape('Fold '+side,(0,0,0),(.098,1,1),mint,.047)
    shape('Seal '+side,(0,0,0),(.54,.132,.16),paprika)
    for i in range(5):
        pleat=shape('Pleat',(0,0,0),(.025,.012,.108),brass,.005)
        pleat.parent=obj['Seal '+side]
        pleat.location=(i*.099-.198,-.066,0)

cam=obj.new('Portrait',b.data.cameras.new('Portrait'))
s.collection.objects.link(cam)
s.camera=cam
cam.data.sensor_fit='VERTICAL'
cam.data.sensor_height=36
for shot in spec['direction']['shots']:
    s.timeline_markers.new(shot['view'],frame=shot['frames'][0]+1)
    pos=Vector(shot['position'])
    for f in (shot['frames'][0],shot['frames'][1]-1):
        key(cam,f,location=pos,rotation_euler=(Vector(shot['target'])-pos).to_track_quat('-Z','Y').to_euler())
        key(cam.data,f,lens=shot['lens'])

sin,cos,pi=math.sin,math.cos,math.pi
def ease(f,a,b):
    u=max(0,min(1,(f-a)/(b-a)))
    return u*u*(3-2*u)

def curve(f,*points):
    return points[0][1]+sum((y-x)*ease(f,a,b) for (a,x),(b,y) in zip(points,points[1:]))

def stride(t):
    return 1.74*sin(t)+.435*.87*(1-cos(t))

def pose(f):
    step1=ease(f,68,94)
    step2=ease(f,100,122)
    angle=.36*(step1-step2)
    y=2*stride(.36)-stride(angle) if f<94 else stride(angle)
    z=.87+1.74*cos(angle)+.435*.87*sin(angle)
    key(root,f,location=(0,y,z))
    breath=sin(f*.147)
    lean=curve(f,(0,.11),(18,.04),(34,-.12),(50,-.06),(66,.096),(93,-.092),(119,.06),
               (136,.018),(152,-.1),(167,-.02),(194,.07),(219,.01),(237,-.04),(255,.046))
    pitch=curve(f,(0,-.09),(23,-.25),(36,-.092),(49,-.079),(62,-.29),(100,-.21),(134,-.36),
                (143,-.39),(149,-.085),(159,-.055),(172,-.375),(205,-.28),(221,-.35),
                (227,-.04),(239,-.072),(246,-.26),(259,-.097))
    yaw=curve(f,(0,-.21),(22,.025),(31,.015),(41,-.64),(50,-.58),(64,.04),(90,-.29),(118,-.09),
              (142,.02),(154,-.59),(163,-.57),(175,.045),(199,-.054),(220,.012),
              (229,-.68),(238,-.62),(250,-.125),(264,-.18))
    key(obj['Redhead Head'],f,rotation_euler=(pitch+.014*breath,-lean*.8,yaw))
    key(obj['Redhead Torso'],f,rotation_euler=(-.04+.025*breath,lean*.61,yaw*.084))
    grip=curve(f,(0,0),(128,0),(140,1),(146,1),(155,0))
    wrap=ease(f,183,215)
    split=ease(f,226,240)
    key(bag,f,scale=(1-.073*grip,1+.064*grip,1-.033*grip))
    key(chip,f,location=(.039*split,-1.455,2.84+.485*split))
    for sign,side,part,phase in [(-1,'L','Left',step2),(1,'R','Right',step1)]:
        leg=obj['Redhead '+part+' Leg']
        key(leg,f,rotation_euler=(-sign*angle,0,0),location=(.5*sign,0,-1+.17*sin(pi*phase)**2))
        # Offset each shoulder on approach, meet the cloth together.
        t=f-(2*(ease(f,19,34)-ease(f,117,140)) if sign<0 else 0)
        x=curve(t,(0,-2.02 if sign>0 else -.38),(19,-2.05 if sign>0 else -.27),
               (39,-1.49 if sign>0 else -.49),(54,-1.18 if sign>0 else -.52),
               (67,-.48),(94,-.51+.35*sign),(122,-.54-.23*sign),(140,-1.502),(146,-1.502),
               (152,-1.04),(166,-1.18),(183,-.98),(215,-1.484),(222,-1.677),
               (227,-1.677),(240,-1.739),(244,-1.739),(258,-1.21),(264,-1.19))
        twist=curve(t,(0,.867 if sign>0 else -.06),(19,.871 if sign>0 else -.01),
                    (35,.56 if sign>0 else -.15),(63,-.19),(95,-.21),(123,-.13),
                    (140,.362),(146,.362),(154,-.12),(169,.058),(183,.29),(215,.235),
                    (222,.31),(226,.31),(240,.184),(244,.184),(258,.008),(264,.02))
        key(obj['Redhead '+part+' Arm'],f,rotation_euler=(x,-sign*.14*(ease(f,70,79)-ease(f,88,98)),-sign*twist))
        # Back edge of the towel follows the inner end of the block hand.
        h=2.29+.02*ease(f,171,183)+.621*wrap
        back=-1.22+.18*ease(f,176,183)-.21*wrap
        key(obj['Hem '+side],f,location=(sign*.618,back,h))
        key(obj['Fold '+side],f,location=(sign*.585,(back-1.78)/2,(h+1.974)/2),scale=(1,back+1.78,h-1.97))
        key(obj['Seal '+side],f,location=(sign*(.27+.173*split),-1.327,3.18-.036*grip+.075*split),
            rotation_euler=(0,-sign*.187*split,0))
    key(towel,f,location=(0,-1.794,(h+1.974)/2),scale=(1,1,h-1.964))
    key(stripe,f,location=(0,-1.845,h-.032))
for f in range(265):
    pose(f)
s.frame_set(1)
s.render.filepath='//HOLD/'
b.data.orphans_purge(do_recursive=True)
b.context.preferences.filepaths.save_version=0
out.mkdir(parents=True,exist_ok=True)
file=out/'s01.blend'
b.ops.wm.save_as_mainfile(filepath=str(file),compress=True)
spec['native']=dict(file=file.name,sha256=sha(file))
(out/'plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
