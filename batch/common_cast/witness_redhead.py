"""Approved C6 Redhead: actual neutral front, three-quarter and rear witnesses.

Open the prepared *private* donor. Default mode author/evaluate only.
--render refuses non-GitHub-hosted contexts; use with Root's real runner lease.
"""
import argparse, hashlib, json, math, os, sys
from pathlib import Path
import bpy as b
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

p=argparse.ArgumentParser()
p.add_argument('out',type=Path);p.add_argument('--render',action='store_true')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
if a.render:
    assert os.environ.get('GITHUB_ACTIONS')=='true'
    assert os.environ.get('GITHUB_REPOSITORY')=='18032010thanh-stack/jaxstory'
    assert os.environ.get('RUNNER_ENVIRONMENT')=='github-hosted' and os.environ.get('GITHUB_RUN_ID','').isdigit()
assert b.app.version==(4,3,2)
path=Path(b.data.filepath)
inventory=json.loads(path.with_suffix('.inventory.json').read_text())
sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
assert sha(path)==inventory['donor_sha256']
S=b.context.scene
root=b.data.objects['Redhead']
assert root['family_actor_id']=='Redhead' and root['family_role']=='OLDER_BROTHER_MAIN'
assert root['immutable_look_sha256']==inventory['legacy_c6_identity']
assert sorted(q.name for q in S.objects)==inventory['objects']
freeze=lambda ob:[list(row) for row in ob.matrix_basis]
assert all(freeze(b.data.objects[n])==rest for n,rest in inventory['parts'].items())
m=b.data.objects['Redhead | Head'].active_material
face=[n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image]
assert inventory['misc']==[['Redhead Misc 18',18]]
assert len(face)==1 and face[0].name==inventory['misc'][0][0] and face[0].packed_file
for ob,pat in [('Torso','body'),('Left Arm','arm'),('Right Arm','arm'),('Left Leg','L'),('Right Leg','R')]:
    mat=b.data.objects['Redhead | '+ob].active_material
    assert mat['fabric']==f'11-{pat}.png'
    assert any(n.type=='TEX_IMAGE' and n.image and n.image.packed_file for n in mat.node_tree.nodes)
b.context.view_layer.update()
bounds=[ob.matrix_world@Vector(v) for ob in root.children_recursive if ob.type=='MESH' and not ob.hide_render for v in ob.bound_box]
cx,cy=root.location.x,root.location.y
floor=min(q.z for q in bounds)
top=max(q.z for q in bounds)
h=top-floor
assert 4.84<h<4.87 and abs(floor)<.00001

# A physical sweep and soft neutral light, with no episode objects or textures beyond Redhead.
b.ops.mesh.primitive_plane_add(size=260,location=(cx,cy,floor-.005))
obj=b.context.object;obj.name='Cast studio matte floor'
mat=b.data.materials.new('Matte blue grey');mat.use_nodes=True
node=mat.node_tree.nodes.get('Principled BSDF')
node.inputs['Base Color'].default_value=(.105,.135,.175,1)
node.inputs['Roughness'].default_value=.79
obj.data.materials.append(mat)
world=b.data.worlds.new('Neutral cast studio');world.use_nodes=True
bg=world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.30,.37,.49,1);bg.inputs['Strength'].default_value=.34
S.world=world
target=Vector((cx,cy,floor+h*.52))
for name,offset,energy,diameter,color in [
    ('Softbox / warm key',(-4,-6,8.4),2200,5.7,(1,.90,.81)),
    ('Softbox / front fill',(5,-5,5.7),1450,6.0,(.80,.88,1)),
    ('Softbox / back edge',(-.6,5.3,6.9),2300,4.1,(.87,.94,1)),
    ('Softbox / rear fill',(6,5,4.8),660,5.6,(.92,.95,1)),
]:
    L=b.data.lights.new(name,'AREA');L.energy=energy;L.shape='DISK';L.size=diameter;L.color=color
    ob=b.data.objects.new(name,L);S.collection.objects.link(ob);ob.location=(cx+offset[0],cy+offset[1],floor+offset[2]);ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
C=b.data.cameras.new('Cast witness 54 mm');cam=b.data.objects.new('Cast witness camera',C);S.collection.objects.link(cam)
S.camera=cam;C.lens=54;C.sensor_fit='VERTICAL';C.sensor_height=32;C.clip_start=.1;C.clip_end=290
C.dof.use_dof=False
S.render.engine='CYCLES'
S.cycles.device='CPU';S.cycles.samples=12;S.cycles.adaptive_min_samples=4;S.cycles.adaptive_threshold=.074
S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2
S.cycles.use_denoising=False
try:
    S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.use_denoising=True
except TypeError:
    S.cycles.samples=24
r=S.render;r.fps=30;r.fps_base=1;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=100
r.pixel_aspect_x=r.pixel_aspect_y=1;r.use_border=False;r.use_multiview=False;r.film_transparent=False;r.use_stamp=False
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.compression=30
S.view_settings.view_transform='AgX'
res={'kind':'cast-only native neutral witness; no scene or episode approval', 'actor':'Redhead','source_inventory_sha256':sha(path.with_suffix('.inventory.json')), 'role':'older brother main','misc_id':18,'blender':b.app.version_string,'engine':'CYCLES CPU','resolution':[1080,1920],'samples':S.cycles.samples,'denoise':S.cycles.use_denoising,'views':{},'mode':'render' if a.render else 'evaluate-only'}
if a.render:
    res['provider']={k:os.environ.get(k) for k in ('GITHUB_REPOSITORY','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_JOB','GITHUB_SHA','RUNNER_ENVIRONMENT','RUNNER_OS')}
for name,angle,radius in [('front',0,12.1),('oblique',38,12.0),('rear',180,12.1)]:
    q=math.radians(angle)
    cam.location=(cx+radius*math.sin(q),cy-radius*math.cos(q),floor+h*.58)
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    b.context.view_layer.update()
    uv=[world_to_camera_view(S,cam,v) for v in bounds]
    u0=min(v.x for v in uv);u1=max(v.x for v in uv)
    v0=min(v.y for v in uv);v1=max(v.y for v in uv)
    assert min(v.z for v in uv)>C.clip_start and min(u0,v0)>.035 and max(u1,v1)<.965
    assert all(freeze(b.data.objects[n])==rest for n,rest in inventory['parts'].items())
    res['views'][name]={'portrait_uv_bounds':[u0,v0,u1,v1],'yaw_from_front':angle,'lens_mm':54}
    if a.render:
        im=out/f'redhead-{name}.png'
        assert not im.exists()
        r.filepath=str(im)
        b.ops.render.render(write_still=True)
        assert im.stat().st_size>10000
        res['views'][name]['png_sha256']=sha(im)
(out/'cast-witness.json').write_text(json.dumps(res,indent=2)+'\n')
print('Verified approved cast, unchanged local part transforms, safe portrait framing and requested witness mode',res['mode'])
