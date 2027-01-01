"""Vietnamese environmental lettering and fitted studio hardware, before final mirror."""
import bpy as b
import math
from mathutils import Vector
from functools import lru_cache
WORDS={'MATH = POWER':'TOÁN LÀ SỨC MẠNH','MATH TEST':'BÀI KIỂM TRA TOÁN','SEE ME':'GẶP THẦY','WESTVIEW HIGH SCHOOL':'TRƯỜNG THPT WESTVIEW','ON AIR':'ĐANG PHÁT','ANNOUNCEMENTS':'THÔNG BÁO','ON':'BẬT','MATH DEPT':'TỔ TOÁN','DIPLOMA':'BẰNG TỐT NGHIỆP','PRINCIPAL':'HIỆU TRƯỞNG','ALGEBRA':'ĐẠI SỐ','PHYSICS':'VẬT LÝ','SCIENCE':'KHOA HỌC','MATH':'TOÁN','POOKIE BEAR':'GẤU CƯNG','INCOMING CALL':'CUỘC GỌI ĐẾN','MR. DAVIS':'THẦY DAVIS','MR. DAVIS • MATH':'THẦY DAVIS • TOÁN','MATH QUIZ':'KIỂM TRA TOÁN','MATH CLASS':'LỚP TOÁN','TEST':'KIỂM TRA','SCHOOL':'TRƯỜNG HỌC','MATH TEACHER':'GIÁO VIÊN TOÁN'}
WORDS.update({"NO PHONES":"CẤM ĐIỆN THOẠI","IN CLASS":"TRONG LỚP","MR. DAVIS · MATH":"THẦY DAVIS · TOÁN"})
def translate(ob):
    text=ob.data.body
    vi=WORDS.get(text.strip().upper())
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
    m.metallic=.35;m.roughness=.33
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
