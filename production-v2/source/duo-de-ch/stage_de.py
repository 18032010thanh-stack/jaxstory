"""One Blender evaluation path. Frame checks run before the only raster sinks."""
from pathlib import Path
import bpy as b
import sys,os,math,json,runpy,hashlib
from mathutils import Vector,Quaternion,Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
from locomotion import GroundQA, plan_steps, pose_steps
from functools import lru_cache

R=Path.cwd()
W=R/'work'
ep,part,phase=sys.argv[sys.argv.index('--')+1:]
assert os.environ.get('GITHUB_ACTIONS')=='true' and phase in ('qa','render') and __debug__
sl=ep=='slipper'
task=json.loads((W/'tasks.json').read_text())[int(part)]
out=W/task['tag']
out.mkdir()
if phase=='qa':
    def forbid(*_):raise RuntimeError('Rasterisation disabled in preflight')
    b.app.handlers.render_init.append(forbid)
if sl:
    src=W/'merged'/task['source']
    os.environ.update(JAX_STORYTIME_REPO=str(R/'canon'),SL_WIDTH='432',S07_PROVISIONAL_ORIGINAL='1',
                      SLIPPER_CAST_RUNTIME=str(W/'cast.blend'),S08_FAST_PACKED='0',SLIPPER_CURRENT_OUTPUT=str(out))
    os.environ[task['environment_tag']+'_OUT']=str(out)
    sys.argv=['blender','--','motion']
    g={'__file__':str(src),'__name__':'native_even'}
    exec(compile(src.read_text().split("\nif __name__=='__main__':",1)[0],str(src),'exec'),g)
    if task['tag']=='01':g['d']['holdpars'](json.loads((src.parent/'audit/palmfit_J_selected.json').read_text())['params'])
    seq=range(task['first_native'],task['last_native']+1)
    assert list(seq)[task['first_native']%2::2]==task['selected_native']
else:
    if not task['tag'].startswith('S07_FLASH'):
        fix=R/'v1/production-assets/source'/Path(task['blend']).parent.parent.name/'scripts/relink_project_misc.py'
        runpy.run_path(str(fix))['restore'](next((W/'faces').rglob('textures/Misc')))
    seq=task['frame_map']
S=b.context.scene
assert S.render.engine=='BLENDER_WORKBENCH',S.render.engine
S.render.resolution_x,S.render.resolution_y=(1000,1460) if task.get('photo') else (1080,1920)
S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG'
S.render.image_settings.color_mode='RGB'
S.render.image_settings.compression=12
S.render.threads_mode='FIXED'
S.render.threads=3
S.display.render_aa='FXAA'
S.display.shading.show_specular_highlight=False
S.use_nodes=False
role='Son' if sl else 'Lead'
head=S.objects.get(role+' | Head')
base=S.objects.get('Son hair') if sl else None
@lru_cache(None)
def solid(c):
    m=b.data.materials.new('Block '+c)
    m.diffuse_color=tuple((n/255.)**2.2 for n in bytes.fromhex(c))+(1.,)
    m.roughness=.82
    return m

def dress():
    recipe=json.loads((R/'v1/production-assets/source/teacher/replay/teacher/cast_c1/cast_recipe.json').read_text())
    red=next(x for x in recipe['roles'] if x['alias']=='Redhead')
    assert red['hair']=='jax' and red['id']=='TCH-REDHEAD'
    geo=json.loads((R/'canon/assets/cast/jax/avatar.json').read_text())['accessories'][0]
    mesh=b.data.meshes.new('Redhead crown')
    mesh.from_pydata([(x,z,y) for x,y,z in geo['verts']],[],[face[::-1] for face in geo['faces']])
    mesh.update()
    hair=b.data.objects.new(red['id'],mesh)
    S.collection.objects.link(hair)
    hair.parent=head.parent
    hair.location=(0,0,.575)
    hair.scale=(1.02,)*3
    mesh.materials.append(solid(red['hair_color']))
    for part,key in [('Torso','body'),('Left Arm','arm'),('Right Arm','arm'),('Left Leg','L'),('Right Leg','R')]:
        ob=S.objects.get(role+' | '+part)
        if not ob:continue
        # Reuse original six-island clothing UVs and the same approved Redhead outfit.
        m=b.data.materials.new('Redhead '+part)
        m.use_nodes=True
        nt=m.node_tree
        t=nt.nodes.new('ShaderNodeTexImage')
        im=b.data.images.load(str(W/'cloth'/f'11-{key}.png'),check_existing=True)
        if key=='arm' and part=='Left Arm':
            import numpy as np
            buf=np.empty(len(im.pixels),np.float32)
            im.pixels.foreach_get(buf)
            a=buf.reshape(640,960,4)
            skin=tuple(head.active_material.diffuse_color[:3])
            a[320:366,:,:3]=skin
            a[:46,:320,:3]=skin
            a[:320,640:,:3]=skin
            im.pixels.foreach_set(buf)
            im.update()
        t.image=im
        nt.nodes.active=t
        nt.links.new(t.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color'])
        m.diffuse_color=(.28,.02,.04,1.) if key in ('arm','body') else (.05,.065,.11,1.)
        slot=ob.material_slots[0]
        slot.link='OBJECT'
        slot.material=m
    return hair

hair=dress() if head else None
prior=[o for o in S.objects if o.type in ('MESH','CURVE') and o.name.startswith(
    ('Son hair','Son / curved asymmetric black lock') if sl else ('Lead hair','Lead / curved asymmetric black lock'))]
# A transformed child still wears Mum's platinum hair, glasses and pearls.
labels={'FAIR':'MESSE','READ!':'LIES!','SCIENCE':'NATURKUNDE',
        'FIRST NATIONAL BANK':'STADTBANK','MAPLE STREET MIDDLE SCHOOL':'SCHULE AHORNWEG',
        'JUDGE XENOST':'JURY REDHEAD','JUICE':'SAFT','NEW DAD AUDITION':'PAPA-CASTING','AUDITIONS':'CASTING','10:00 SHARP':'PÜNKTLICH 10 UHR','RELAX SPA':'WELLNESS','BANK':'BANK','SCHOOL':'SCHULE','PRINCIPAL':'REKTOR',
        'MOM':'MAMA','MUM':'MAMA','DAD':'PAPA','JUDGE':'JURY','NEXT':'WEITER',
        'CLASSWORK':'MATHEPRÜFUNG','A+':'6','MENU':'MENÜ','NAMES':'KONTAKTE',
        'POLICE':'POLIZEI','DAD AUDITIONS':'PAPA-CASTING','NO.':'NR.','MATH':'MATHE',
        'MY MOM':'MAMA','MOTHER':'MAMA','CALL':'ANRUF','APPLICANT':'BEWERBER'}
# V1 turns these labels into meshes before the animation loop.
prints={'RELAX SPA authored sign letters':('WELLNESS',.79),'Self-built package print NEW!':('NEU!',.162),
        'Self-built package print BRUSH':('BÜRSTE',.078)}
seen=set()
for ob in list(S.objects):
    if ob.type=='FONT':
        ob.data=ob.data.copy()
        old=ob.data.body.strip()
        new=labels.get(old.upper(),old)
        ob.data.body=new
        ob.data.size*=min(1,len(old)/max(1,len(new)))
        ob.scale.x=-abs(ob.scale.x)
        if ob.data.align_x in ('LEFT','RIGHT'):
            ob.data.align_x='LEFT' if ob.data.align_x=='RIGHT' else 'RIGHT'
        seen.add(new)
    if ob.type!='MESH':continue
    if ob.name in prints:
        phrase,size=prints[ob.name]
        curve=b.data.curves.new('Druck','FONT')
        curve.body=phrase
        curve.size=size
        curve.align_x=curve.align_y='CENTER'
        curve.extrude=.002
        curve.materials.append(ob.active_material)
        temp=b.data.objects.new('Druck',curve)
        S.collection.objects.link(temp)
        b.context.view_layer.update()
        letters=b.data.meshes.new_from_object(temp.evaluated_get(b.context.evaluated_depsgraph_get()))
        b.data.objects.remove(temp,do_unlink=True)
        for v in letters.vertices:v.co.x*=-1
        letters.flip_normals()
        ob.data=letters
        seen.add(phrase)
    name=ob.name.lower()
    if name.startswith('pd_phone_3310 actual thick'):
        for i,col in [(1,'244973'),(2,'7BACBC')]:
            if i<len(ob.material_slots):
                ob.material_slots[i].link='OBJECT'
                ob.material_slots[i].material=solid(col)
    elif name.startswith('pd_phone_3310 actual raised'):
        ob.material_slots[0].link='OBJECT'
        ob.material_slots[0].material=solid('E6EAD4')
    elif name.startswith(('pd teddy bear | mint','pd real stitched brown')):
        ob.material_slots[0].link='OBJECT'
        ob.material_slots[0].material=solid('DA9455' if 'teddy' in name else 'F8C373')
    elif 'provisional original source-fitted' in name or name.startswith('sl.prop.removed_dad_shoe_r | mirrored'):
        # Colour the actual faces. No edits to grips, physics or collision envelopes.
        colors=('E95C89','FFA3BD') if 'pink' in name else ('D5E9E6','32919B') if 'basket' in name else ('684335','291F28')
        ob.data=ob.data.copy()
        ob.data.materials.clear()
        for col in colors:ob.data.materials.append(solid(col))
        z=[v.co.z for v in ob.data.vertices]
        cut=min(z)+(max(z)-min(z))*(.77 if 'basket' in name else .32)
        for face in ob.data.polygons:
            face.material_index=int(face.center.z>cut if 'shoe' not in name else face.center.z<cut)
    elif 'slipper strap' in name or 'slipper sole' in name:
        mod=ob.modifiers.new('Soft moulded rim','BEVEL')
        mod.width=.009
        mod.segments=2
        mod.limit_method='ANGLE'
        mod.angle_limit=.76
for mat in list(b.data.materials):
    if not mat.use_nodes:continue
    for node in mat.node_tree.nodes:
        if node.type!='TEX_IMAGE' or not node.image:continue
        key=(node.image.name+' '+node.image.filepath+' '+mat.name).lower()
        for name,hint in [('telephone_front_authored.png','3310 authored'),('authored_worksheet.png','a-plus worksheet')]:
            if name in key or hint in key:
                node.image=b.data.images.load(str(W/'cloth'/name),check_existing=True)
                seen.add(name)
        if not sl and 'sign_i.png' in key:
            node.image=b.data.images.load(str(W/'cloth/Casting.png'),check_existing=True)
            seen.add('Casting.png')
        if any(t in key for t in ('classroom_wood','oak_floor','classroom_window','grass.jpg','wood.jpg')):
            mat.diffuse_color=(.25,.52,.76,1.) if 'window' in key else (.22,.49,.15,1.) if 'grass' in key else (.64,.40,.20,1.)
            node.image=None
        if node.image:assert node.image.source not in ('MOVIE','SEQUENCE')
print('LETTERING',sorted(seen),flush=True)
assert not (seen & {'NEW DAD AUDITION','JUICE','JUDGE XENOST','MAPLE STREET MIDDLE SCHOOL','FIRST NATIONAL BANK','RELAX SPA','READ!','SCIENCE','AUDITIONS','10:00 SHARP'})
if task['tag']=='S05_H4b':assert 'telephone_front_authored.png' in seen
if task['tag']=='08':assert 'WELLNESS' in seen

if task['tag']=='S01_01':assert 'Casting.png' in seen
# Every alternate face shares one physical R6 Head joint. When V1 changes
# expression, its base mesh may be hidden while a different head remains live.
face_slots=[ob for ob in S.objects if head and ob.parent==head.parent and ob.type=='MESH'
            and (ob==head or ob.name.startswith(('Lead | Identical approved head','Lead | Identical head geometry')))]
def visible_faces():
    return [ob for ob in face_slots if not ob.hide_render]
def face_id():
    if not sl:return tuple(ob.name for ob in visible_faces())

    if not head or not head.active_material:return ''
    m=head.active_material
    return (m.name,tuple(n.image.name for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image)) if m.use_nodes else m.name

def update():b.context.view_layer.update()
# Small head reactions on previously frozen dialogue. No change to hands,
# foot contacts, physical gags, facial artwork, duration or source edit points.
beats=[
    (111,134,'Applicant 1',-4,3),(135,164,'Applicant 1',5,-5),
    (170,190,'Lead',-4,5),(241,265,'Applicant 2',-4,4),
    (279,307,'Applicant 2',6,-3),(314,356,'Lead',-5,6),
    (397,426,'Applicant 3',5,6),(490,514,'Lead',5,-7),
    (591,614,'Applicant 4',-5,4),(614,642,'Applicant 4',4,-6),
    (649,663,'Lead',4,3),(695,721,'Applicant 4',-6,5),
    (761,785,'Lead',4,6),(790,811,'Applicant 5',-4,5),
    (938,951,'Applicant 6',-4,-2),(953,974,'Applicant 6',5,4),
    (1036,1056,'Lead',-6,5)]
def react(i):
    undo=[]
    for a,z,name,nod,turn in beats:
        if a<i<z:
            pivot=S.objects.get(name+' Head')
            if pivot:
                k=math.sin(math.pi*(i-a)/(z-a))**2
                undo.append((pivot,pivot.matrix_basis.copy()))
                pivot.matrix_basis=pivot.matrix_basis@Matrix.Rotation(math.radians(nod*k),4,'X')@Matrix.Rotation(math.radians(turn*k),4,'Z')
    return undo

ground=GroundQA(S,task['tag']) if not sl else None
steps=plan_steps(S,seq,task['tag']) if ground else {}
clock=S.objects.get('PD_CLOCK_1020') if not sl else None
def evaluate(i,f):
    update()
    cam=S.camera
    prior_pose=face_id()
    adjusted=[] if sl else react(i)
    adjusted.extend(pose_steps(steps.get(f,())))
    if clock:
        adjusted.append((clock,clock.matrix_basis.copy()))
        clock.scale.x=-abs(clock.scale.x)
    update()
    if ground:ground.sample(f)
    if clock:assert clock.scale.x<0
    if not sl and i in (315,496):
        assert head and hair and visible_faces(),('MISSING_LEAD',i)
    old=cam.matrix_world.copy()
    assert all(math.isfinite(x) for row in old for x in row) and 1<=cam.data.lens<=300
    saved=[(o,o.hide_render) for o in prior]
    for o,_ in saved:o.hide_render=True
    if hair:
        hair.hide_render=(head.hide_render or next((v for o,v in saved if o==base),False)) if sl else not bool(visible_faces())
        if not sl:
            hair.hide_viewport=hair.hide_render
            assert not visible_faces() or (not hair.hide_render and not hair.hide_viewport)
            if task['tag'] in ('S03_10','S04_COURT_H2') and i in (315,496):
                assert visible_faces() and not hair.hide_render,('HAIR_REGRESSION',i)
        assert hair.parent==head.parent and len(hair.data.vertices)>0
        if sl and task['tag'] in ('04','16'):
            transformed=221<=f<2661
            assert hair.hide_render==transformed,('TRANSFORM',f)
            for key in ('Son | transformation platinum hair and square frames','Son | transformation pearl necklace'):
                assert any(not x.hide_render for x in S.objects[key].children_recursive if x.type=='MESH')==transformed,(f,key)
    swapped=[]
    if sl:
        for ob in shoe_parts:
            slot=ob.material_slots[0]
            prev=slot.material
            if not prev:continue
            swapped.append((slot,slot.link,prev))
            slot.link='OBJECT'
            r,green,blue=prev.diffuse_color[:3]
            mint=green>=blue*.80 and green>r
            slot.material=solid(('67C7BB' if mint else '357EC1') if 'sole' in ob.name.lower() else ('B1ECE0' if mint else '7EC9EE'))
    cam.data.dof.use_dof=False
    # Small arc about a point on the original optical axis; neutral at each cut.
    a,z=next((a,z) for a,z in spans if a<=f<=z)
    theta=math.radians(1.15)*math.sin(math.pi*(f-a)/max(1,z-a))**2
    if task.get('photo') or task['tag'] in ('S07_FLASH_R2','08','S02_06'):theta=0
    pivot=old@Vector((0,0,-4))
    delta=Quaternion((0,0,1),theta)
    M=(delta.to_matrix().to_4x4()@old)
    M.translation=pivot+delta@(old.translation-pivot)
    cam.matrix_world=M
    update()
    assert (cam.matrix_world.translation-old.translation).length<.13
    if not sl and visible_faces():
        assert not hair.hide_render and hair.parent==head.parent
        delta_h=(hair.matrix_world.translation-head.parent.matrix_world.translation).length
        assert 0.12<delta_h<1.7,('DETACHED_HAIR',i,delta_h)
    assert prior_pose==face_id(),'V1 expression drift'
    assert not any(o.type=='FONT' and not o.hide_render and o.scale.x>0 for o in fonts)
    row=[i,f,task['tag'],[round(x,3) for x in cam.matrix_world.translation],round(cam.data.lens,3),
         bool(hair and not hair.hide_render),str(prior_pose)]
    with (W/'poses.jsonl').open('a') as h:print(json.dumps(row),file=h)
    if phase=='render':
        if task['tag']=='08':
            g['fluid'].fluid_passes(b,S,g['water'],out,i)
        else:
            S.render.filepath=str(W/f'{i:04}.png')
            b.ops.render.render(write_still=True)
    cam.matrix_world=old
    for pivot,basis in adjusted:pivot.matrix_basis=basis
    for o,hidden in saved:o.hide_render=hidden
    for slot,link,prev in swapped:
        slot.material=prev
        slot.link=link
    update()
fonts=[o for o in S.objects if o.type=='FONT']
shoe_parts=[o for o in S.objects if o.name.lower().startswith(('slipper sole','slipper strap')) and o.type=='MESH' and o.material_slots]
spans=[(task['first_native'],task['last_native'])] if sl else task['source_native_ranges']
for row in seq:
    if sl:
        f=row
        g[task['pose']](f)
        g[task['camera']](f)
        if f%2:continue
        i=f//2
    else:
        f=row['source_native_f']
        i=row['output_f']
        S.frame_set(row['blender_local_f'])
    assert f==i*2
    evaluate(i,f)
if ground:ground.verify()
if phase=='qa':assert not list(out.rglob('*.png'))
