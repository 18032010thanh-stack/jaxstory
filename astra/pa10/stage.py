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
S=cast
for obj in list(S.objects):obj.hide_render=True
C=b.data.objects.new('Portrait',b.data.cameras.new('Portrait'))
S.collection.objects.link(C)
S.camera=C
C.data.type='ORTHO'
C.data.dof.use_dof=False
r=S.render
r.engine='CYCLES'
S.cycles.samples=5
S.cycles.use_denoising=False
r.resolution_x=640
r.resolution_y=880
r.resolution_percentage=100
r.pixel_aspect_x=r.pixel_aspect_y=1
r.film_transparent=True
r.use_border=False
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGBA'
r.image_settings.color_depth='8'
r.use_stamp=False
items={}
for role,entry in audit.items():
    root=next(o for o in b.data.objects if o.get('cast_id')==entry['id'])
    objs=[root,*root.children_recursive]
    for o in objs:
        if o.name not in S.objects:S.collection.objects.link(o)
        o.hide_render=True
    root.location=(0,0,0)
    root.rotation_mode='XYZ'
    root.rotation_euler=(0,0,0)
    changes=[]
    if role in order:
        for k in ['Torso','Left Arm','Right Arm']+(['Left Leg','Right Leg'] if role=='Redhead' else []):
            ob=b.data.objects[role+' | '+k]
            for slot in ob.material_slots:
                if slot.material:
                    m=slot.material.copy()
                    part='body' if k=='Torso' else ('arm' if 'Arm' in k else k[0])
                    m['fabric']=f'{order.index(role)}-{part}.png'
                    changes.append((slot,m))
    items[role]=(objs,changes)
interior()
for role,(objs,changes) in items.items():
    for o in objs:o.hide_render=False
    b.context.view_layer.update()
    pts=[o.matrix_world@V(v) for o in objs if o.type=='MESH' for v in o.bound_box]
    z=[v.z for v in pts]
    x=[v.x for v in pts]
    target=V(((max(x)+min(x))/2,0,(max(z)+min(z))/2))
    C.location=target+V((0,-25,1.3))
    C.rotation_euler=(target-C.location).to_track_quat('-Z','Y').to_euler()
    C.data.ortho_scale=max((max(x)-min(x))*880/640,max(z)-min(z))*1.09
    for version in range(1+bool(changes)):
        if version:
            for slot,m in changes:
                slot.link='OBJECT'
                slot.material=m
        r.filepath=str(work/f'{role}-{version}.png')
        b.ops.render.render(write_still=True)
    for o in objs:o.hide_render=True
