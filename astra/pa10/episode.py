"""Assemble the authorized C6 keys on the runner. No rendering here."""
import bpy as b
from mathutils import Vector as V
from pathlib import Path
import os, json, runpy, math

base=Path(os.environ['GITHUB_WORKSPACE'])
work=Path(os.environ['RUNNER_TEMP'])/'astra'
src=base/'pinned/production-assets/source'
cuts=json.loads((base/'astra/pa10/cuts.json').read_text())
audit=json.loads((src/'teacher/replay/teacher/cast_c1/Teacher_Cast_C6_look_audit.json').read_text())['asset_set']
misc=next(p.parent for p in (work/'panel').rglob('texture.0032.png') if p.parent.name=='Misc')
b.context.preferences.filepaths.save_version=0

def restore(path,pack):
    b.ops.wm.open_mainfile(filepath=str(path),use_scripts=False)
    if pack:
        relink=runpy.run_path(str(src/pack/'scripts/relink_project_misc.py'))
        relink['restore'](misc)
    b.context.view_layer.update()
    return b.context.scene

cast=restore(work/'cast/Teacher_C6_EDITABLE.blend','teacher')
# Use the cast transport to verify the actual stored identities, not a cast image.
def identity(o):
    return (o.get('immutable_look_sha256',''),o.get('base_donor_sha256',''))
roles={o['cast_id']:identity(o) for o in b.data.objects if o.get('cast_id')}
assert audit['Davis']['id'] in roles and audit['Lead']['id'] in roles

def ctr(o):
    return o.matrix_world @ (sum((V(v) for v in o.bound_box),V())/8)
def hide_group(name):
    obj=b.data.objects.get(name)
    if obj:
        for ob in [obj,*obj.children_recursive]: ob.hide_render=True
def area(name,pos,target,power,size,rgb,stretch=None):
    light=b.data.lights.new(name,'AREA')
    light.energy=power
    light.color=rgb
    light.shape='DISK' if not stretch else 'RECTANGLE'
    light.size=size
    if stretch: light.size_y=stretch
    item=b.data.objects.new(name,light)
    S.collection.objects.link(item)
    item.location=pos
    item.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
    item.visible_camera=False
    return item

def aim(pos,point,lens,fx=.5,fy=.42):
    C.location=V(pos)
    C.rotation_mode='QUATERNION'
    C.data.lens=lens
    C.data.sensor_fit='VERTICAL'
    C.data.sensor_height=32
    C.data.shift_x=C.data.shift_y=0.
    d=V(((fx-.5)*18/lens,(.5-fy)*32/lens,-1)).normalized()
    C.rotation_quaternion=(point-V(pos)).to_track_quat('-Z','Y')@d.rotation_difference(V((0,0,-1)))
def focus(point,stop):
    C.data.dof.use_dof=True
    C.data.dof.focus_object=None
    C.data.dof.focus_distance=max(.1,(V(point)-C.location).dot(C.rotation_quaternion@V((0,0,-1))))
    C.data.dof.aperture_fstop=stop
    C.data.dof.aperture_blades=7
def interior():

    S.use_nodes=False
    S.view_settings.view_transform='Standard'
    S.view_settings.look='None'
    S.view_settings.exposure=0
    S.view_settings.gamma=1
    hide_group('Original 3D PA floating eye-catching notes')
    for ob in S.objects:
        if ob.type=='LIGHT': ob.hide_render=True
    for m in list(b.data.materials):
        m.use_nodes=True
        tree=m.node_tree
        nodes=tree.nodes
        link=tree.links.new
        def node(t): return nodes.new('ShaderNode'+t)
        def mix(a,c,mode,fac):
            x=node('MixRGB')
            x.blend_type=mode
            for sock,val in zip(x.inputs,[fac,a,c]):
                if isinstance(val,(float,int,tuple)): sock.default_value=val
                else: link(val,sock)
            return x.outputs[0]
        out=next((n for n in nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
        if out is None: out=node('OutputMaterial')
        tex=next((n for n in nodes if n.type=='TEX_IMAGE' and n.image),None)
        face=tex and 'misc' in tex.image.name.lower()
        base=tex.outputs[0] if tex else tuple(m.diffuse_color)
        if m.get('fabric'):
            tx=node('TexImage')
            tx.image=b.data.images.load(str(work/m['fabric']),check_existing=True)
            tx.extension='EXTEND'
            xyz=node('TexCoord')
            split=node('SeparateXYZ')
            uv=node('CombineXYZ')
            link(xyz.outputs['Generated'],split.inputs[0])
            link(split.outputs['X'],uv.inputs['X'])
            link(split.outputs['Z'],uv.inputs['Y'])
            link(uv.outputs[0],tx.inputs[0])
            if m['fabric'].endswith('arm.png'):
                mask=node('Math')
                mask.operation='GREATER_THAN'
                link(split.outputs['Z'],mask.inputs[0])
                mask.inputs[1].default_value=.15
                base=mix(base,tx.outputs[0],'MIX',mask.outputs[0])
            else:
                base=tx.outputs[0]
        if tex and any(x in tex.image.name.lower() for x in ('floor','oak')):
            base=mix(base,(.82,.44,.17,1),'MIX',.72)
        sat=node('HueSaturation')
        sat.inputs['Saturation'].default_value=1 if face else 1.15
        if isinstance(base,tuple): sat.inputs['Color'].default_value=base
        else: link(base,sat.inputs['Color'])
        geo=node('NewGeometry')
        dot=node('VectorMath')
        dot.operation='DOT_PRODUCT'
        link(geo.outputs['Normal'],dot.inputs[0])
        dot.inputs[1].default_value=(-.48,-.57,.66)
        rem=node('MapRange')
        rem.inputs['From Min'].default_value=-1
        link(dot.outputs['Value'],rem.inputs[0])
        tone=node('ValToRGB')
        link(rem.outputs[0],tone.inputs[0])
        ramp=tone.color_ramp
        ramp.interpolation='EASE'
        ramp.elements[0].color=(.46,.50,.68,1)
        ramp.elements[1].color=(1.18,1.11,1.02,1)
        for t,rgb in [(.38,(.57,.62,.79)),(.49,(.86,.89,.97)),(.7,(.94,.96,1)),(.79,(1.13,1.08,1))]:
            ramp.elements.new(t).color=(*rgb,1)
        col=mix(sat.outputs[0],tone.outputs[0],'MULTIPLY',.66 if face else 1)
        ao=node('AmbientOcclusion')
        ao.samples=4
        ao.inputs['Distance'].default_value=.52
        col=mix(col,ao.outputs['AO'],'MULTIPLY',.26 if face else .46)
        rim=node('LayerWeight')
        rim.inputs['Blend'].default_value=.5
        edge=node('Math')
        edge.operation='POWER'
        link(rim.outputs['Facing'],edge.inputs[0])
        edge.inputs[1].default_value=5
        col=mix(col,(.23,.19,.125,1),'ADD',edge.outputs[0])
        shader=node('Emission')
        link(col,shader.inputs[0])
        link(shader.outputs[0],out.inputs['Surface'])

order='Lead Orange Brunette LeftStudent Sport BlondDark BlondWhite Nerd CatBlack AuburnPlaid SkyBlue Redhead Davis Principal'.split()
def recast():
    roots=[next(o for o in S.objects if o.get('cast_id')==audit[r]['id']) for r in ('Lead','Redhead')]
    def swap(a,z,attr):
        x=getattr(a,attr).copy()
        y=getattr(z,attr).copy()
        setattr(a,attr,y)
        setattr(z,attr,x)
    swap(*roots,'matrix_world')
    def part(role,k):return b.data.objects[role+' | '+k]
    for k in ['Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg']:
        swap(part('Lead',k).parent,part('Redhead',k).parent,'matrix_basis')
    swap_face=[part(r,'Head').active_material.node_tree.nodes.active for r in ('Lead','Redhead')]
    a,z=swap_face
    a.image,z.image=z.image,a.image
    b.context.view_layer.update()
def books():
    old=[o for o in S.objects if o.name.startswith('Book hard cover') and o.parent and o.parent.name.startswith('Book ')]
    if not old:return
    desk=old[0].parent.parent
    slab=next(o for o in desk.children if 'desktop' in o.name)
    z=max((slab.matrix_local@V(v)).z for v in slab.bound_box)
    for cover in old:
        parent=cover.parent
        for ob in list(parent.children_recursive)+[parent]:b.data.objects.remove(ob,do_unlink=True)
    def mat(c):
        m=b.data.materials.new('School '+c)
        m.diffuse_color=tuple((int(c[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
        return m
    ivory=mat('fff3d5')
    gilt=mat('ffc96b')
    ink=mat('183354')
    def place(o,p,m):
        o.parent=root
        o.location=p
        o.data.materials.append(m)
    def box(name,p,size,m,r=.005):
        b.ops.mesh.primitive_cube_add(size=1)
        o=b.context.object
        o.name=name
        for v in o.data.vertices:v.co=V([a*d for a,d in zip(v.co,size)])
        place(o,p,m)
        mod=o.modifiers.new('Soft binding','BEVEL')
        mod.width=r
        mod.segments=3
    font=b.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
    for i,(title,col,w,d,h,angle) in enumerate([('ALGEBRA','203e69',1.12,.91,.30,-2),('PHYSICS','b94c39',1.06,.84,.26,4),('SCIENCE','167778',1.09,.87,.29,-4),('MATH','315888',1.01,.81,.24,3)]):
        root=b.data.objects.new('Westview '+title,None)
        S.collection.objects.link(root)
        root.parent=desk
        root.location=(-.899+.015*(i%2),.018,z)
        root.rotation_euler.z=math.radians(angle)
        cloth=mat(col)
        for height in (.014,h-.014):box('Cloth cover',(0,0,height),(w,d,.028),cloth,.011)
        box('Paper',(0,.008,h/2),(w-.045,d-.061,h-.056),ivory)
        box('Binding',(0,-d/2+.022,h/2),(w,.066,h),cloth,.024)
        for j in range(1,5):
            box('Leaf edge',(w/2-.022,0,.028+(h-.056)*j/5),(.003,d-.08,.004),mat('d3af82'),.001)
        for x in (-w/2+.064,w/2-.064,w/2-.097):
            box('Foil',(x,-d/2-.012,h/2),(.015,.005,h-.05),gilt,.002)
        def label(t,p,sz,top=False):
            cr=b.data.curves.new(t,'FONT')
            cr.body=t;cr.font=font;cr.align_x='CENTER';cr.align_y='CENTER';cr.size=sz;cr.extrude=.001
            ob=b.data.objects.new(t,cr);S.collection.objects.link(ob)
            place(ob,p,ivory)
            if not top:ob.rotation_euler.x=math.pi/2
        label(title,(.005,-d/2-.015,h/2),.127 if i!=3 else .155)
        if i==3:
            box('Top band',(0,-.30,h+.002),(w-.025,.043,.004),gilt)
            label('MATH',(0,.08,h+.004),.235,True)
            label('WESTVIEW',(0,-.13,h+.004),.075,True)
        if i in (0,2):
            box('Ribbon',(w/2-.017,.11,h*.42),(.14,.085,.009),gilt)
        z+=h
    b.context.view_layer.update()


def dress():
    for role in order:
        if not S.objects.get(role+' | Torso'):continue
        for k in ['Torso','Left Arm','Right Arm']+(['Left Leg','Right Leg'] if role=='Redhead' else []):
            ob=b.data.objects[role+' | '+k]
            for slot in ob.material_slots:
                if slot.material:
                    m=slot.material.copy()
                    part='body' if k=='Torso' else ('arm' if 'Arm' in k else k[0])
                    m['fabric']=f'{order.index(role)}-{part}.png'
                    slot.link='OBJECT'
                    slot.material=m

def stage_key():
    if tag in ('listen','chorus','speaker'):
        recast()
        books()
    dress()
    for ob in list(S.objects):
        if ob.name.startswith('Original expanding golden ring'):hide_group(ob.name)
        if ob.name.startswith(('Wearable live light','Wearable red inset')):
            m=b.data.materials.new('Active LED')
            m.diffuse_color=(1,.003,.001,1)
            ob.active_material=m
    interior()
    C.data.dof.use_dof=False
    cy.samples=8
    cy.use_denoising=False
    if tag=='westview':
        S.world=b.data.worlds.new('Morning sky')
        S.world.color=(.36,.69,1)
        C.data.lens*=.84
        return
    if tag in ('question','smile','press','live'):
        h=ctr(b.data.objects['Davis | Head'])
        if tag=='question':
            aim((1.85,-10.4,5.1),h,29,.49,.46)
        elif tag=='smile':
            aim((-2.42,-7.4,4.88),h,40,.51,.415)
        elif tag=='press':
            q=ctr(b.data.objects['Console red dome button'])
            aim((-2.2,-5.92,6.66),q,32,.47,.59)
        else:
            q=ctr(b.data.objects['Wearable live light'])
            aim(q+V((-.40,-1.59,.18)),q,24,.58,.45)
    elif tag in ('call','caught'):
        h=ctr(b.data.objects['Davis | Head'])
        C.data.lens*=.94 if tag=='caught' else .89
    else:
        h=ctr(b.data.objects['Redhead | Head'])
        if tag=='speaker':
            q=ctr(b.data.objects['Black speaker dust cap'])
            aim((6.52,-8,7.86),q,24.5,.49,.345)
        elif tag=='listen':
            aim((1.2,-7.25,6.04),h,35,.545,.40)
        else:
            aim((6.15,-10.85,7.65),h,24.6,.43,.465)

# The temporary donor never leaves this runner.
principal_id=audit['Principal']['id']
donor=next(o for o in b.data.objects if o.get('cast_id')==principal_id)
grp=b.data.collections.new('AstraFaculty')
for ob in [donor,*donor.children_recursive]:grp.objects.link(ob)
private=work/'faculty.blend'
b.data.libraries.write(str(private),{grp},compress=True)
episode=runpy.run_path(str(base/'astra/pa10/continuation.py'))
shots=runpy.run_path(str(base/'astra/pa10/timeline.py'))['shots']
offset=300+int(os.environ['PAIR'])*120
stop=offset+120
for ix,(start,stem,action) in enumerate(shots):
    end=shots[ix+1][0] if ix+1<len(shots) else 1500
    if offset>=end or stop<=start:continue
    k=start
    tag={'03':'listen','08':'call','10':'chorus'}[stem[1:3]]
    if action=='echo':tag='westview'
    if action=='end':tag='speaker'
    scene_num=stem[1:3]
    S=restore(work/'native'/(stem+'.blend'),None if tag=='westview' else 'teacher-scene'+scene_num)
    C=S.camera
    for o in S.objects:
        if o.get('cast_id'): assert roles[o['cast_id']]==identity(o)
    S.frame_start=1
    S.frame_end=1500
    S.frame_set(k+1)
    for t,_,_,label in cuts: S.timeline_markers.new(label,frame=t+1)
    S['review_key']=k
    S['review_pose']=stem
    S['cut_map']=json.dumps(cuts)
    r=S.render
    r.engine='CYCLES'
    r.fps=30
    r.fps_base=1
    r.resolution_x=1080
    r.resolution_y=1920
    r.resolution_percentage=100
    r.pixel_aspect_x=r.pixel_aspect_y=1
    r.film_transparent=False
    r.use_border=r.use_multiview=r.use_sequencer=False
    r.use_stamp=False
    r.filepath='//review.png'
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    cy=S.cycles
    cy.device='CPU'
    cy.samples=12
    cy.use_adaptive_sampling=True
    cy.adaptive_threshold=.055
    cy.adaptive_min_samples=4
    cy.max_bounces=4
    cy.diffuse_bounces=2
    cy.glossy_bounces=2
    cy.sample_clamp_indirect=3.5
    cy.use_denoising=True
    cy.denoiser='OPENIMAGEDENOISE'
    if action in ('arrival','signature','father','ask','mother','secret'):
        with b.data.libraries.load(str(private),link=False) as (source,target):
            target.collections=['AstraFaculty']
        group=target.collections[0]
        S.collection.children.link(group)
        for ob in group.objects:ob.hide_render=False
        b.context.view_layer.update()
    stage_key()
    b.context.view_layer.update()
    for font in list(b.data.fonts):
        if font.packed_file or font.name.startswith('Bfont') or font.filepath in ('','<builtin>'):
            continue
        if not Path(b.path.abspath(font.filepath)).is_file():
            replacement=b.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
            font.user_remap(replacement)
            b.data.fonts.remove(font)
    episode['run'](S,C,start,end,action,aim,ctr,offset,stop,principal_id)
