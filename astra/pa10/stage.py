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
def finish_materials():
    for m in b.data.materials:
        if not m.use_nodes: continue
        tree=m.node_tree
        p=next((q for q in tree.nodes if q.type=='BSDF_PRINCIPLED'),None)
        if p is None: continue
        a=tree.nodes.active
        if a and a.type=='TEX_IMAGE' and a.image and 'misc' in a.image.name.lower():
            tree.links.new(a.outputs['Color'],p.inputs['Base Color'])
            tree.links.new(a.outputs['Color'],p.inputs['Emission Color'])
            p.inputs['Emission Strength'].default_value=.21
            p.inputs['Roughness'].default_value=.72
            p.inputs['Specular IOR Level'].default_value=.16
        else:
            p.inputs['Roughness'].default_value=.55
            p.inputs['Specular IOR Level'].default_value=.26
            if a and a.type=='TEX_IMAGE' and a.image:
                name=a.image.name.lower()
                if any(w in name for w in ['carpet','foam','oak','wood','floor']):
                    bump=tree.nodes.new('ShaderNodeBump')
                    bump.inputs['Strength'].default_value=.16
                    bump.inputs['Distance'].default_value=.028
                    tree.links.new(a.outputs['Color'],bump.inputs['Height'])
                    tree.links.new(bump.outputs['Normal'],p.inputs['Normal'])
                    p.inputs['Roughness'].default_value=.84 if ('foam' in name or 'carpet' in name) else .42
                    tree.nodes.active=a
    for ob in list(S.objects):
        key=ob.name.lower()
        if ob.type=='LIGHT': ob.hide_render=True
        if key.startswith(('original expanding golden ring','original 3d pa floating')):
            hide_group(ob.name)
        if not ob.active_material: continue
        live=key.startswith(('wearable live light','wearable red inset'))
        on=key.startswith(('on air red lens','on air lettering','console red dome button')) and tag in ('question','smile')
        if live or on:
            m=ob.active_material.copy()
            ob.active_material=m
            m.use_nodes=True
            p=m.node_tree.nodes.get('Principled BSDF')
            if p:
                p.inputs['Emission Color'].default_value=(1,.006,.002,1) if 'lettering' not in key else (1,.89,.73,1)
                p.inputs['Emission Strength'].default_value=3.4 if live else 1.1
                p.inputs['Roughness'].default_value=.27
        if key.startswith(('mixer angled','black speaker dust cap','desktop mic capsule','speaker visible screw')):
            m=ob.active_material.copy()
            ob.active_material=m
            if m.use_nodes:
                p=m.node_tree.nodes.get('Principled BSDF')
                if p:
                    p.inputs['Metallic'].default_value=.32
                    p.inputs['Roughness'].default_value=.34

def interior():
    S.use_nodes=False
    S.world=b.data.worlds.new('Westview | ambient sky')
    S.world.use_nodes=True
    bg=S.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.55,.71,1,1)
    bg.inputs[1].default_value=.35
    S.view_settings.view_transform='AgX'
    S.view_settings.look='AgX - Medium High Contrast'
    S.view_settings.exposure=.22
    S.view_settings.gamma=1.
    finish_materials()
    warm=(1,.85,.67)
    sky=(.68,.83,1)
    if tag in ('question','smile','press','live'):
        h=ctr(b.data.objects['Davis | Head'])
        area('Booth | high left key',(-3.5,-4,7.2),h,385,4.1,warm)
        area('Booth | console bounce',(3.9,-3.7,4.5),(0,0,3.6),205,3.3,sky)
        area('Booth | hair strip',(2.5,.83,7.2),h,240,2.8,(1,.80,.50),1.25)
        area('Booth | acoustic panels',(-3,-1,7.9),(0,1.5,6),92,4,sky,1)
        if tag=='question':
            aim((1.85,-10.4,5.1),h,29,.49,.46)
            focus(h+V((0,-.46,0)),2.8)
        elif tag=='smile':
            aim((-2.42,-7.4,4.88),h,40,.51,.415)
            focus(h+V((0,-.49,0)),1.4)
        elif tag=='press':
            q=ctr(b.data.objects['Console red dome button'])
            aim((-2.2,-5.92,6.66),q,32,.47,.59)
            focus(q,2.6)
        else:
            q=ctr(b.data.objects['Wearable live light'])
            aim(q+V((-.40,-1.59,.18)),q,24,.58,.45)
            focus(q,3.5)
    elif tag in ('call','caught'):
        h=ctr(b.data.objects['Davis | Head'])
        area('Hall | side window',h+V((-3,-3,2.2)),h,320,3.6,(1,.89,.77))
        area('Hall | cool sky',h+V((3,-2,1.1)),h,165,3.3,sky)
        area('Hall | sun edge',h+V((1.8,1.4,2.3)),h,275,2.9,(1,.78,.51),1.2)
        area('Hall | ceiling',h+V((0,3,2.7)),h+V((0,3,-3)),390,4,sky)
        C.data.lens*=.94 if tag=='caught' else .89
        focus(h+(C.location-h).normalized()*.49,1.85)
    else:
        h=ctr(b.data.objects['Lead | Head'])
        area('Class | sunlit windows',(10.6,-3,6.1),(0,1,3),1100,7.8,(1,.87,.67),3.9)
        area('Class | bounced sky',(-5,-4.3,7.6),(0,0,2.7),590,5.7,sky)
        area('Class | front softbox',(2,-6.2,7.7),(1,0,3.3),480,4.5,(1,.91,.82))
        area('Class | back row',(-1,5.45,7.2),(0,1,3.7),640,5.2,warm,2.5)
        area('Class | side fill',(-9,1,6.4),(-5,1,2),350,3.5,sky)
        area('Class | front wall',(4,-8,9.35),(5,-12.5,6.6),290,4.2,(1,.91,.8))
        if tag=='speaker':
            q=ctr(b.data.objects['Black speaker dust cap'])
            aim((6.52,-8,7.86),q,24.5,.49,.345)
            focus(q,4)
        elif tag=='listen':
            aim((1.43,-7.48,6.28),h,38,.49,.43)
            focus(h+V((0,-.48,0)),1.65)
        else:
            aim((6.15,-10.85,7.65),h,24.6,.43,.465)
            focus(h,4.5)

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
