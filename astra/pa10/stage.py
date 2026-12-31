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
    colors='000000 B96E32 583574 DD9959 265470 864152 352D51 61382B 395484 765039 CD894F 392C54'.split()
    for idx,role in enumerate('Redhead Lead Orange Brunette LeftStudent Sport BlondDark BlondWhite Nerd CatBlack AuburnPlaid SkyBlue'.split()):
        root=next(o for o in S.objects if o.get('cast_id')==audit[role]['id'])
        if idx:
            rgb=[(int(colors[idx][n:n+2],16)/255)**2.2 for n in (0,2,4)]
            for ob in root.children_recursive:
                if ob.type!='MESH' or ob in [part(role,k) for k in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')]:continue
                if any(key in ob.name.lower() for key in ('glass','bow','earring','badge','hat','necklace')):continue
                for slot in ob.material_slots:
                    if not slot.material:continue
                    strength=.8+.52*max(slot.material.diffuse_color[:3])
                    hair=b.data.materials.new(role+' locks')
                    hair.diffuse_color=tuple(v*strength for v in rgb)+(1,)
                    slot.link='OBJECT'
                    slot.material=hair
        for k in ['Torso','Left Arm','Right Arm']:
            ob=part(role,k)
            garment='body' if k=='Torso' else 'arm'
            m=b.data.materials.new('Westview '+k)
            m.use_nodes=True
            nt=m.node_tree
            tex=nt.nodes.new('ShaderNodeTexImage')
            tex.image=b.data.images.load(str(work/(str(idx)+garment+'.png')))
            tex.image.pack()
            tex.extension='EXTEND'
            coord=nt.nodes.new('ShaderNodeTexCoord')
            split=nt.nodes.new('ShaderNodeSeparateXYZ')
            uv=nt.nodes.new('ShaderNodeCombineXYZ')
            nt.links.new(coord.outputs['Generated'],split.inputs[0])
            nt.links.new(split.outputs['X'],uv.inputs['X'])
            nt.links.new(split.outputs['Z'],uv.inputs['Y'])
            nt.links.new(uv.outputs[0],tex.inputs[0])
            for slot in ob.material_slots:
                slot.link='OBJECT'
                slot.material=m
    b.context.view_layer.update()

def interior():
    recast()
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
    h=ctr(b.data.objects['Redhead | Head'])
    aim((1.2,-7.25,6.04),h,40,.49,.41)
    C.data.dof.use_dof=False
    cy.samples=8
    cy.use_denoising=False

for start,k,stem,tag in cuts:
    scene_num=stem[1:3]
    S=restore(work/'native'/(stem+'.blend'),None if tag=='westview' else 'teacher-scene'+scene_num)
    C=S.camera
    for o in S.objects:
        if o.get('cast_id'): assert roles[o['cast_id']]==identity(o)
    S.frame_start=1
    S.frame_end=300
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
    if tag!='westview': interior()
    else:
        C.data.lens*=.84
        C.data.dof.use_dof=False
    b.context.view_layer.update()
    for font in list(b.data.fonts):
        if font.packed_file or font.name.startswith('Bfont') or font.filepath in ('','<builtin>'):
            continue
        if not Path(b.path.abspath(font.filepath)).is_file():
            replacement=b.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
            font.user_remap(replacement)
            b.data.fonts.remove(font)
    b.ops.file.pack_all()
    b.ops.wm.save_as_mainfile(filepath=str(work/'job'/f'key-{k}.blend'),compress=True)
    print('Prepared',tag,k,flush=True)
