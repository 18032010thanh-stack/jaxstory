"""Swiss German environmental lettering and fitted studio hardware, before final mirror."""
import bpy as b
import math
from mathutils import Vector
from functools import lru_cache
WORDS={
    'MATH = POWER':'MATHE GIBT POWER','MATH TEST':'MATHEPRÜFUNG','SEE ME':'ZU MIR!',
    'WESTVIEW HIGH SCHOOL':'SCHULE WESTVIEW','ON AIR':'AUF SENDUNG',
    'ANNOUNCEMENTS':'DURCHSAGEN','ON':'AN','MATH DEPT':'MATHE',
    'DIPLOMA':'DIPLOM','PRINCIPAL':'REKTOR','ALGEBRA':'ALGEBRA','PHYSICS':'PHYSIK',
    'SCIENCE':'NATUR','MATH':'MATHE','POOKIE BEAR':'BÄRLI','INCOMING CALL':'ANRUF',
    'MR. DAVIS':'HERR MEIER','MR. DAVIS • MATH':'HERR MEIER • MATHE',
    'MATH QUIZ':'MATHEQUIZ','MATH CLASS':'MATHE','TEST':'TEST','SCHOOL':'SCHULE',
    'MATH TEACHER':'MATHELEHRER','NO PHONES':'KEINE HANDYS','IN CLASS':'IM UNTERRICHT',
    'MR. DAVIS · MATH':'HERR MEIER · MATHE','F':'1','A':'6'
}
def translate(ob):
    text=ob.data.body
    vi=WORDS.get(text.strip().upper()) if text not in ("F","A") or "grade" in ob.name.lower() else None
    if vi:
        ob.data=ob.data.copy()
        ob.data.body=vi
        ob.data.size*=min(.95,len(text)/max(1,len(vi))*1.025)
    elif any(c.isalpha() for c in text) and len(text)>1:
        print('CHECK_TEXT',ob.name,repr(text),flush=True)

@lru_cache(None)
def metal(hexcode):
    m=b.data.materials.new('Studio '+hexcode)
    m.diffuse_color=tuple((v/255.)**2.2 for v in bytes.fromhex(hexcode))+(1.,)
    m.metallic=.06;m.roughness=.68
    return m

def hardware(s):
    from pathlib import Path
    for img in list(b.data.images):
        for key in ("call_connected.png","call_incoming.png","original_math_worksheet_readable.png"):
            if img.name.startswith(key) or img.filepath.endswith(key):
                localized=b.data.images.load(str(Path(__file__).parent/"cloth"/key),check_existing=True)
                if localized!=img:img.user_remap(localized)
    blue='236699'; teal='247F90'; silver='D7E5ED'; gold='F2B75B'; steel='44637D'
    for ob in list(s.objects):
        if ob.type not in ('MESH','CURVE') or not ob.material_slots:continue
        for key,tint in [('Desktop mic black base',blue),('Desktop mic capsule',silver),('Fixed flexible desktop mic stem',steel),('Headset band',steel),('Mic curved boom',teal),('Headset tip',silver),('Headset right cup',blue),('Headset left cup',blue),('Cable into head mic',steel),('Mic pack antenna',steel),('Mic pack rectangular',blue),('Silver cable pull tab',gold)]:
            if ob.name.startswith(key):
                slot=ob.material_slots[0];slot.link='OBJECT';slot.material=metal(tint);break
    def part(parent,kind,name,xyz,size,color,r=0,rot=(0,0,0)):
        if kind=='ring':b.ops.mesh.primitive_torus_add(major_radius=size[0],minor_radius=size[1],major_segments=36,minor_segments=8)
        elif kind=='disc':b.ops.mesh.primitive_cylinder_add(vertices=32,radius=size[0],depth=size[1])
        else:b.ops.mesh.primitive_cube_add(size=1)
        ob=b.context.object;ob.name='Radio | '+name;ob.parent=parent;ob.location=xyz;ob.rotation_euler=rot
        if kind=='box':
            for v in ob.data.vertices:v.co=Vector([x*y for x,y in zip(v.co,size)])
        if r:
            md=ob.modifiers.new('Fillet','BEVEL');md.width=r;md.segments=3
        ob.data.materials.append(metal(color))
        return ob
    pack=s.objects.get('Personal mic LED stays ON')
    if pack and s.objects.get('Wearable live light'):
        # Keep lens, emitter, parent and coordinates strictly unchanged.
        part(pack,'ring','lamp bezel',(-.098,-.093,.113),(.101,.010),gold,rot=(math.pi/2,0,0))
        part(pack,'box','satin lower rail',(0,-.073,-.26),(.421,.009,.024),gold,.004)
        for j in range(4):
            part(pack,'box','speaker vent',(0,-.073,-.197+.029*j),(.265,.009,.012),silver,.004)
        part(pack,'disc','antenna collar',(-.147,0,.349),(.044,.058),gold,.006)
    desk=s.objects.get('Desktop broadcast microphone')
    if desk:
        part(desk,'box','desk rim',(0,0,.159),(.831,.591,.036),gold,.015)
        part(desk,'box','desk plate',(0,0,.182),(.79,.55,.028),teal,.012)
        part(desk,'disc','stem socket',(0,0,.21),(.119,.096),silver,.017)
        part(desk,'ring','socket band',(0,0,.244),(.103,.015),gold)
        # Follow the last segment of the gooseneck. Fine grille hoops taper at the crown.
        axis=Vector((-.16,.02,.035)).normalized()
        rot=axis.to_track_quat('Z','Y').to_euler()
        tip=Vector((-.84,.75,1.49))
        for j in range(-4,5):
            radius=.131*math.sqrt(1-(j*.025/.159)**2)
            part(desk,'ring','grille',tip+axis*(.025*j),(radius,.007),steel if j!=-4 else gold,rot=rot)
        part(desk,'disc','collar',tip-axis*.137,(.102,.077),teal,.009,rot)
        part(desk,'ring','brass band',tip-axis*.105,(.1,.012),gold,rot=rot)
    b.context.view_layer.update()

def swiss_grade(s):
    # Preserve the first paper's parent, reveal, underline and animation.
    grade=s.objects.get('S05 first landed paper grade A reveal')
    if not grade:return
    strokes=[o for o in grade.children if o.name.startswith('Original red A ')]
    assert len(strokes)==3
    face=b.data.curves.new('Bestnote','FONT')
    face.body='6'
    face.font=b.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
    face.align_x=face.align_y='CENTER'
    face.size=.68
    mark=b.data.objects.new('Bestnote',face)
    s.collection.objects.link(mark)
    mark.parent=grade
    mark.location=(0,-.002,.06)
    mark.rotation_euler.x=math.pi/2
    mark.hide_render=grade.hide_render
    face.materials.append(strokes[0].active_material)
    for stroke in strokes:stroke.data.clear_geometry()

def textures(m):
    if m and m.use_nodes and m.node_tree:
        for node in m.node_tree.nodes:
            if node.type in ('TEX_IMAGE','TEX_ENVIRONMENT') and node.image:
                yield node.image

def decal(image):
    # The only raster art permitted on the set is the locked face rig and
    # the project graphics generated by fabric.py. No background plates.
    from pathlib import Path
    if not image.filepath:return False
    path=Path(b.path.abspath(image.filepath)).resolve()
    return path.parent==Path(__file__).resolve().parent/'cloth' and path.suffix=='.png'

@lru_cache(None)
def plastic(rgb):
    m=b.data.materials.new('Block '+rgb)
    rgba=tuple((v/255.)**2.2 for v in bytes.fromhex(rgb))+(1.,)
    m.diffuse_color=rgba
    m.use_nodes=True
    shader=m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=rgba
    shader.inputs['Roughness'].default_value=.84
    return m

def block_style(s,roles):
    palette={'brick':'CA7060','lawn':'78C864','grass':'78C864','walk':'D5CBB8',
             'concrete':'D5CBB8','cord':'EDAE51','rope':'EDAE51',
             'oak':'DFA966','floor':'DEBB80','wood':'BC7943','desk':'DFA966',
             'paper':'FFF6DB','door':'8E6047','wall':'ECD9B8'}
    for o in s.objects:
        if o.type not in ('MESH','CURVE','FONT','SURFACE'):continue
        for i,slot in enumerate(o.material_slots):
            imgs=list(textures(slot.material))
            if not imgs or all(decal(img) for img in imgs):continue
            # Preserve the animated face slot (the original rig can start blank).
            if o.name.endswith(' | Head') and o.name.split(' | ')[0] in roles:
                continue
            name=(' '.join(img.name for img in imgs)+' '+o.name).lower()
            rgb=next((v for k,v in palette.items() if k in name),'96B0CA')
            if 'brick' in name:rgb=('C96758','D57460','D06C5B')[i%3]
            if 'floor' in name:rgb=('DCB77E','D7B37B','DEBA80')[i%3]
            if o.name.endswith(' Leg'):
                rgb={'Davis':'95663D','Principal':'442F41'}.get(o.name.split(' | ')[0],'344563')
            slot.link='OBJECT'
            slot.material=plastic(rgb)
        if o.type=='MESH' and o.name.startswith(('Cartoon pebbled ring','Cartoon decorative wood','Rising warm spark')):
            for poly in o.data.polygons:poly.use_smooth=False
    s['block_set']=True

def style_check(s,roles):
    assert s.get('block_set')
    s.camera.data.dof.use_dof=False
    s.display.shading.show_specular_highlight=False
    for o in s.objects:
        if o.hide_render:continue
        if o.name.endswith(' | Head') and o.name.split(' | ')[0] in roles:continue
        for slot in o.material_slots:
            for img in textures(slot.material):
                assert decal(img),('UNAPPROVED_TEXTURE',o.name,img.name)
    if s.world and s.world.use_nodes:
        assert not list(textures(s.world)),'WORLD_PLATE'
    if s.use_nodes and s.node_tree:
        for node in s.node_tree.nodes:
            assert node.type not in ('IMAGE','MOVIECLIP'),'COMPOSITE_PLATE'
            if node.type=='GLARE':node.mute=True
