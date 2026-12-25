"""Reusable Sub-V2 screen collection. All switches and tap poses are native keys."""
from math import cos, sin, pi
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1] / "assets" / "sub-v2"
RINGS = (0, 8, 16, 25, 34, 42, 50, 58, 65, 72, 79, 84, 89, 93, 96, 98, 99)
START, CONTACT, REVEAL, END = 61, 77, 103, 144  # one-based Blender timeline
INK, WHITE, RED = "121927", "ffffff", "e61420"


def surface(name, color=None, path=None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    light = tree.nodes.new("ShaderNodeEmission")
    tree.links.new(light.outputs[0], out.inputs[0])
    if path:
        tex = tree.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(path), check_existing=True)
        tex.extension = "EXTEND"
        tex.name = "SCREEN"
        tree.links.new(tex.outputs["Color"], light.inputs[0])
    else:
        rgb = [int(color[i:i+2],16)/255 for i in (0,2,4)]
        light.inputs[0].default_value = [v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in rgb]+[1]
    return mat


def window(obj, first, stop):
    for frame, hidden in ((first-1, True), (first, False), (stop, True)):
        obj.hide_render = obj.hide_viewport = hidden
        obj.keyframe_insert("hide_render", frame=frame)
        obj.keyframe_insert("hide_viewport", frame=frame)


def place(obj, positions):
    for frame,x,y,scale in positions:
        obj.location.x, obj.location.y = x,y
        obj.scale = (scale,scale,1)
        obj.keyframe_insert("location", frame=frame)
        obj.keyframe_insert("scale", frame=frame)


def phone_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, END
    sc.render.fps = 30
    sc.render.resolution_x, sc.render.resolution_y = 540, 960
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "Standard"
    sc.world = bpy.data.worlds.new("Slate")
    sc.world.color = (.018,.038,.073)
    bpy.ops.object.camera_add(location=(0,0,14))
    sc.camera = bpy.context.object
    sc.camera.data.type = "ORTHO"
    sc.camera.data.sensor_fit = "VERTICAL"
    sc.camera.data.ortho_scale = 13.65
    col = bpy.data.collections.new("Jax | Sub-V2 phone")
    sc.collection.children.link(col)
    col.asset_mark()
    mats = {}
    font = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')

    def add(name, data=None, pos=(0,0,0), color=None, parent=None, span=None):
        obj = bpy.data.objects.new(name,data)
        col.objects.link(obj)
        obj.parent = parent
        obj.location = pos
        if color:
            if color not in mats:
                mats[color] = surface(color, color)
            obj.data.materials.append(mats[color])
        if span:
            window(obj,*span)
        return obj

    def poly(name, coords, pos, color, parent=None, span=None):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([(x,y,0) for x,y in coords],[],[list(range(len(coords)))])
        mesh.update()
        return add(name,mesh,pos,color,parent,span)

    def rect(name,w,h,r,pos,color,parent=None,span=None):
        pts=[]
        for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for k in range(13):
                t=(j+k/12)*pi/2
                pts.append((sx*(w/2-r)+r*cos(t),sy*(h/2-r)+r*sin(t)))
        return poly(name,pts,pos,color,parent,span)

    def text(name,label,size,pos,color,parent,span):
        c=bpy.data.curves.new(name,"FONT")
        c.body,c.size,c.font=label,size,font
        c.align_x=c.align_y="CENTER"
        return add(name,c,pos,color,parent,span)

    rect("Bezel",6.06,12.52,.22,(0,0,-.05),INK)
    rect("Side key",.09,.74,.04,(-3.04,1.5,-.08),"8492a4")
    spans=[("jax",1,37),("jax2",REVEAL,END+1)]
    for k,v in enumerate(RINGS):
        spans.append(("ring"+str(v),37+k,38+k if k<len(RINGS)-1 else REVEAL))
    for label,first,stop in spans:
        ob=poly("Display "+label,[(-2.86,-6.09),(2.86,-6.09),(2.86,6.09),(-2.86,6.09)],
                (0,0,0),None,span=(first,stop))
        uv=ob.data.uv_layers.new()
        for loop,p in zip(uv.data,[(0,0),(1,0),(1,1),(0,1)]):
            loop.uv=p
        ob.data.materials.append(surface("DISPLAY "+label,path=ROOT/(label+".png")))

    span=(START,REVEAL)
    button=add("Subscribe")
    rect("Shadow",4.82,1.14,.56,(0,-.06,.04),INK,button,span)
    rect("Border",4.82,1.14,.56,(0,0,.06),WHITE,button,span)
    rect("Red",4.72,1.04,.51,(0,0,.08),RED,button,span)
    poly("Play",[(-.17,-.21),(-.17,.21),(.19,0)],(-1.85,0,.1),WHITE,button,span)
    text("Action","SUBSCRIBE",.62,(.1,0,.11),WHITE,button,span)
    place(button,[(61,0,-4.12,.45),(65,0,-4.12,1.05),(69,0,-4.12,1),
                  (76,0,-4.12,1),(78,0,-4.16,.935),(82,0,-4.12,1.04),(86,0,-4.12,1)])
    hand=add("Finger")
    pts=[(-.11,-.62),(-.11,-.1),(-.08,-.02),(0,0),(.08,-.02),(.11,-.1),
         (.11,-.41),(.22,-.39),(.30,-.44),(.39,-.43),(.47,-.51),(.56,-.52),
         (.63,-.6),(.63,-.95),(.51,-1.18),(.51,-1.29),(-.08,-1.29),
         (-.08,-1.18),(-.47,-.77),(-.48,-.68),(-.41,-.61),(-.31,-.60),(-.11,-.76)]
    edge=[(x*1.11,(y+.64)*1.075-.64) for x,y in pts]
    poly("Outline",edge,(0,0,.21),INK,hand,(66,REVEAL))
    poly("Pointer",pts,(0,0,.23),WHITE,hand,(66,REVEAL))
    place(hand,[(66,2.56,-5.38,1),(74,1.81,-4.49,1),(77,1.68,-4.07,.92),
                (79,1.68,-4.07,.92),(84,1.88,-4.72,1),(102,1.95,-4.86,1)])
    pulse=add("Tap")
    curve=bpy.data.curves.new("Contact", "CURVE")
    curve.dimensions="3D"
    curve.bevel_depth=.034
    line=curve.splines.new("POLY")
    line.points.add(63)
    for k,p in enumerate(line.points):
        p.co=(cos(k*pi/32),sin(k*pi/32),0,1)
    line.use_cyclic_u=True
    add("Ripple",curve,(0,0,.18),WHITE,pulse,(CONTACT,87))
    place(pulse,[(77,1.68,-4.07,.16),(86,1.68,-4.07,.66)])
    for n,(f,x,y,msg) in enumerate([(72,-1.92,4.57,"Go Jax!"),(81,1.84,2.10,"I subbed!")]):
        parent=add("Support")
        life=(f,f+20)
        rect("Bubble",2.36,.58,.22,(0,0,.12),WHITE,parent,life)
        text("Comment",msg,.31,(0,0,.14),INK,parent,life)
        place(parent,[(f,x*2.45,y-.22,1),(f+5,x,y,1),(f+15,x,y+.12,1),(f+19,x*2.45,y+.24,1)])
    sc.frame_set(1)
    return sc


def verify(sc):
    for f in range(1,END+1):
        sc.frame_set(f)
        visible=[o.name for o in sc.objects if o.name.startswith("Display ") and not o.hide_render]
        want="jax" if f<37 else "jax2" if f>=REVEAL else "ring"+str(RINGS[min(f-37,len(RINGS)-1)])
        assert visible==["Display "+want],(f,visible,want)
        assert sc.objects["Red"].hide_render == (not START<=f<REVEAL)
        assert sc.objects["Pointer"].hide_render == (not 66<=f<REVEAL)
        if f==CONTACT:
            p=sc.objects["Finger"].location
            assert abs(p.x-1.68)<.01 and abs(p.y+4.07)<.01
    sc.frame_set(1)
    print("PASS: 144 frames, 19 Sub-V2 displays, contact 77, reveal 103")
