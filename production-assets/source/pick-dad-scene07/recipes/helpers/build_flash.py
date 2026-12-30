"""Original neutral stylized light-gag / dust-haze punctuation. F2256–2267.
No source footage, real incident, person, weapon, audio or external asset."""
import os
import bpy as b, math, random,json,hashlib
from mathutils import Vector as V
from pathlib import Path
D=Path(os.environ['DAD_S07_HELPER_OUTPUT']).resolve();D.mkdir(parents=True,exist_ok=True);(D/'proof/clean_isolated').mkdir(parents=True,exist_ok=True);(D/'native').mkdir(parents=True,exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene;S.render.engine='BLENDER_WORKBENCH';S.render.resolution_x=540;S.render.resolution_y=960;S.render.resolution_percentage=100;S.render.fps=60;S.frame_start=1;S.frame_end=12
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.compression=4;S.display.render_aa='FXAA'
S.world=b.data.worlds.new('Original distant warm haze')
S.world.color=(.82,.74,.51);S.view_settings.view_transform='Standard';S.view_settings.look='None';S.view_settings.gamma=1
h=S.display.shading;h.color_type='MATERIAL';h.light='STUDIO';h.studio_light='paint.sl';h.show_shadows=False;h.show_cavity=False;h.show_specular_highlight=False;h.show_object_outline=False;h.background_type='WORLD'
def col(n,c):
 m=b.data.materials.new(n);m.diffuse_color=(*c,1);return m
def box(n,loc,dim,m):
 b.ops.mesh.primitive_cube_add(size=1,location=loc);o=b.context.object;o.name=n;o.dimensions=dim;o.data.materials.append(m);return o
ground=box('Authored neutral distant ground',(0,25,-.09),(130,170,.18),col('Soft warm neutral sand',(.46,.37,.23)))
camdat=b.data.cameras.new('Original distant gag camera');cam=b.data.objects.new('Original distant gag camera',camdat);S.collection.objects.link(cam);S.camera=cam
cam.location=(0,-14,3.3);cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(V((0,28,7.9))-cam.location).to_track_quat('-Z','Y');camdat.type='PERSP';camdat.lens=43;camdat.sensor_fit='AUTO';camdat.sensor_width=36;camdat.sensor_height=24;camdat.clip_end=200
rng=random.Random(557)
# Soft shape layers, an original abstract dust bank rather than a real event.
# No external model, footage, structural damage or recognizable incident.
puffs=[]
# Continuous joined forms are original procedural stage haze. Metaballs
# merge into softly rounded cloud surfaces rather than disconnected beads.
def haze(name,centers,color):
 data=b.data.metaballs.new(name);data.resolution=.24;data.render_resolution=.14
 data.threshold=.62
 o=b.data.objects.new(name,data);S.collection.objects.link(o);data.materials.append(col(name+' warm shade',color))
 for x,y,z,r in centers:
  el=data.elements.new();el.co=(x,y,z);el.radius=r
 return o
bank_centers=[]
for i in range(22):
 bank_centers.append((-9+i*.85,rng.uniform(-.8,.8),rng.uniform(.25,.85),rng.uniform(1.35,2.05)))
bank=haze('Original continuous low warm haze',bank_centers,(.72,.63,.49))
central=[]
for i in range(34):
 z=1.0+(i//5)*1.30+rng.uniform(-.4,.4)
 x=rng.uniform(-2.8,2.8);y=rng.uniform(-1.4,1.3)
 central.append((x,y,z,rng.uniform(1.7,2.65)))
cloud=haze('Original continuous upright cream cloud',central,(.82,.70,.52))
# Additional diffuse pale layer, wider at the base for a broad abstract
# luminous cloud silhouette, no real incident or external images.
halo=haze('Original diffuse cream haze layer',[(x*.93,y+.8,z*.96,r*1.05)for x,y,z,r in central],(.86,.77,.61))
for i,o in enumerate((bank,cloud,halo)):puffs.append(o)
# Brief pure light glint, not a physical blast. Studio-style pale luminous layer
# fades/shrinks away within the gag while distant haze gently develops.
b.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=20,radius=1,location=(0,29.2,3.2));glint=b.context.object;glint.name='Original soft cream optical glint'
for f in glint.data.polygons:f.use_smooth=True
gm=col('Pure cream light glint',(1.,.98,.74));glint.data.materials.append(gm)
def sm(t):t=max(0,min(1,t));return t*t*(3-2*t)
rows=[]
for f in range(2256,2268):
 l=f-2255;S.frame_set(l);u=sm((f-2256)/11.);v=sm((f-2256)/5.)
 S.view_settings.exposure=.80*(1-v)+.08;S.view_settings.keyframe_insert('exposure',frame=l)
 glint.scale=(6.8*(1-v)+.05,2.05*(1-v)+.05,5.5*(1-v)+.05);glint.hide_render=f>=2263;glint.hide_viewport=f>=2263
 for k in ('scale','hide_render','hide_viewport'):glint.keyframe_insert(data_path=k,frame=l)
 bank.location=(0,35,.35);bank.scale=(.68+.53*u,1.,.64+.53*u)
 cloud.location=(0,34,.65+.48*u);cloud.scale=(.68+.54*u,.91+.10*u,.22+1.12*u)
 halo.location=(.12,35.8,.81+.38*u);halo.scale=(.74+.54*u,1.,.24+1.05*u)
 for o in puffs:
  o.keyframe_insert(data_path='location',frame=l);o.keyframe_insert(data_path='scale',frame=l)
 rows.append({'frame':f,'cloud_upper_world_z':cloud.location.z+cloud.scale.z*max(z+r for x,y,z,r in central),'glint_visible':f<2263,'soft_illumination':float(S.view_settings.exposure),'original_connected_haze_forms':len(puffs)})
for o in [glint]+puffs:
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='CONSTANT' if 'hide_' in fc.data_path else 'LINEAR'
# Original soft optical glow and haze diffusion in native Blender compositor.
S.use_nodes=True;nt=S.node_tree;nt.nodes.clear()
rl=nt.nodes.new('CompositorNodeRLayers');gl=nt.nodes.new('CompositorNodeGlare');gl.glare_type='FOG_GLOW';gl.quality='HIGH';gl.threshold=.73;gl.size=8
blur=nt.nodes.new('CompositorNodeBlur');blur.filter_type='GAUSS';blur.size_x=12;blur.size_y=12
co=nt.nodes.new('CompositorNodeComposite');nt.links.new(rl.outputs['Image'],gl.inputs['Image']);nt.links.new(gl.outputs['Image'],blur.inputs['Image']);nt.links.new(blur.outputs['Image'],co.inputs['Image'])
S.frame_set(1);S.render.filepath='//native/f2256.png';b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(D/'flash_component.blend'),compress=True)
for f in range(2256,2268):
 S.frame_set(f-2255);b.context.view_layer.update();S.render.filepath=str(D/'native'/f'f{f}.png');b.ops.render.render(write_still=True)
(D/'proof/motion.json').write_text(json.dumps({'native_range':[2256,2267],'native_count':12,'style':'original neutral stylized cream light glint with authored distant rounded haze, no real incident/source footage','rows':rows},indent=2)+'\n')
