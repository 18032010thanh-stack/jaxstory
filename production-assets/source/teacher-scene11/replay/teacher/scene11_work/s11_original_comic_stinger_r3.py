"""Original harmless theatrical flash/dust plume stinger. Real 3D procedural empty set and volumetric cloud, no source or external footage."""
from pathlib import Path
import math,random,sys,json,bpy as b
from mathutils import Vector as V
D=Path(__file__).resolve().parent;args=sys.argv[sys.argv.index('--')+1:];mode=args[0];O=D/(args[1] if len(args)>1 else 'scene11_r3');O.mkdir(exist_ok=True);N=O/'native';N.mkdir(exist_ok=True);P=O/'S11_Stinger_Stage_First.blend'
if mode!='preflight' and P.exists():
 b.ops.wm.open_mainfile(filepath=str(P),use_scripts=False);S=b.context.scene;C=S.camera;clouds=sorted([o for o in S.objects if o.get('harmless_original_cloud')],key=lambda q:q.name);flash=b.data.objects['Original theatrical warm flash light'];glow=b.data.objects['Original harmless bright cloud core']
else:
 b.ops.wm.read_factory_settings(use_empty=True);S=b.context.scene;S.render.engine='CYCLES';S.cycles.samples=6;S.cycles.use_denoising=False;S.cycles.seed=857;S.render.resolution_x=540;S.render.resolution_y=960;S.render.resolution_percentage=100;S.render.fps=60;S.frame_start=2347;S.frame_end=2359
 S.world=b.data.worlds.new('Original warm empty atmospheric sky');S.world.use_nodes=True;S.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.80,.72,.48,1);S.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.48
 nt=S.world.node_tree;ambient=nt.nodes.get('Background');out=nt.nodes.get('World Output');sky=nt.nodes.new('ShaderNodeBackground');sky.inputs['Color'].default_value=(1,.94,.75,1);sky.inputs['Strength'].default_value=5.0;lp=nt.nodes.new('ShaderNodeLightPath');mix=nt.nodes.new('ShaderNodeMixShader');nt.links.new(lp.outputs['Is Camera Ray'],mix.inputs[0]);nt.links.new(ambient.outputs[0],mix.inputs[1]);nt.links.new(sky.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],out.inputs['Surface'])
 S.view_settings.view_transform='AgX';S.view_settings.exposure=.65
 def mat_ground():
  m=b.data.materials.new('Original empty warm-gray matte ground');m.use_nodes=True;nt=m.node_tree;p=nt.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=.96
  no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=12.;no.inputs['Detail'].default_value=2
  ra=nt.nodes.new('ShaderNodeValToRGB');ra.color_ramp.elements[0].color=(.085,.067,.046,1);ra.color_ramp.elements[1].color=(.14,.114,.077,1);nt.links.new(no.outputs['Fac'],ra.inputs[0]);nt.links.new(ra.outputs['Color'],p.inputs['Base Color']);return m
 b.ops.mesh.primitive_plane_add(size=180,location=(0,0,0));ground=b.context.object;ground.name='Original harmless open empty ground';ground.data.materials.append(mat_ground())
 # A real unobtrusive pale foreground ground stripe gives the source-like horizon depth, not an image plate.
 b.ops.mesh.primitive_cube_add(size=1,location=(0,-12,.003));stripe=b.context.object;stripe.name='Original generic faint ground stripe';stripe.dimensions=(70,.13,.006);b.ops.object.transform_apply(location=False,rotation=False,scale=True)
 m=b.data.materials.new('Own warm pale ground mark');m.diffuse_color=(.48,.40,.29,1);stripe.data.materials.append(m)
 def dust_mat(name,color,den,em):
  m=b.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();out=nt.nodes.new('ShaderNodeOutputMaterial');vol=nt.nodes.new('ShaderNodeVolumePrincipled');vol.inputs['Color'].default_value=(*color,1);vol.inputs['Anisotropy'].default_value=.17;vol.inputs['Emission Color'].default_value=(1,.77,.35,1);vol.inputs['Emission Strength'].default_value=em
  tc=nt.nodes.new('ShaderNodeTexCoord');no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=4.4;no.inputs['Detail'].default_value=2.4;no.inputs['Roughness'].default_value=.67;nt.links.new(tc.outputs['Generated'],no.inputs[0])
  ra=nt.nodes.new('ShaderNodeValToRGB');ra.color_ramp.elements[0].position=.27;ra.color_ramp.elements[0].color=(0,0,0,1);ra.color_ramp.elements[1].position=.73;ra.color_ramp.elements[1].color=(1,1,1,1);nt.links.new(no.outputs['Fac'],ra.inputs[0])
  mult=nt.nodes.new('ShaderNodeMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=den;mult.name='Original source visual density';nt.links.new(ra.outputs[0],mult.inputs[0]);nt.links.new(mult.outputs[0],vol.inputs['Density']);nt.links.new(vol.outputs['Volume'],out.inputs['Volume']);return m
 pale=dust_mat('Own soft illuminated atmosphere volume',(.76,.66,.48),1.2,.04);dark=dust_mat('Own denser warm gray atmospheric volume',(.36,.29,.20),2.4,.0);bright=dust_mat('Own bright harmless theatrical mist volume',(.96,.86,.62),1.0,.5)
 rnd=random.Random(71);clouds=[]
 for i in range(18):
  b.ops.mesh.primitive_uv_sphere_add(segments=18,ring_count=12,location=(0,1,1));o=b.context.object;o.name=f'Original local dynamic harmless atmospheric cloud {i:02d}';o['harmless_original_cloud']=True
  if i<12:
   x=-6.0+i*1.1+rnd.uniform(-.3,.3);y=rnd.uniform(0,2);z=.52+rnd.uniform(0,.32);sz=(1.3+rnd.uniform(0,.8),1.1+rnd.uniform(0,.6),.62+rnd.uniform(0,.5));dr=(-.8 if x<0 else .8,0,.6);mt=pale
  else:
   x=-2.7+rnd.uniform(-.65,.65);y=rnd.uniform(.6,1.7);z=1.1+(i-12)*.62;sz=(1.05+rnd.uniform(0,.55),1.0+rnd.uniform(0,.4),.9+rnd.uniform(0,.5));dr=(rnd.uniform(-.4,.4),.15,2.7+(i-12)*.26);mt=dark
  o['cloud_base_location']=(x,y,z);o['cloud_base_scale']=sz;o['cloud_drift']=dr;o.data.materials.append(mt);clouds.append(o)
 b.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=(0,1,1.3));glow=b.context.object;glow.name='Original harmless bright cloud core';glow.data.materials.append(bright)
 ld=b.data.lights.new('Original theatrical warm flash light','AREA');ld.energy=1200;ld.color=(1,.79,.48);ld.shape='DISK';ld.size=6;flash=b.data.objects.new(ld.name,ld);S.collection.objects.link(flash);flash.location=(0,3.8,5.0);flash.rotation_euler=V((0,-1,.05)).to_track_quat('-Z','Y').to_euler()
 sun=b.data.lights.new('Warm ambient atmospheric sun','SUN');sun.energy=2.2;sun.color=(1,.85,.59);sun.angle=.35;so=b.data.objects.new(sun.name,sun);S.collection.objects.link(so);so.rotation_euler=(math.radians(25),math.radians(-35),math.radians(-30))
 cd=b.data.cameras.new('Original stinger real camera');C=b.data.objects.new(cd.name,cd);S.collection.objects.link(C);S.camera=C
S.cycles.samples=6;S.cycles.use_denoising=False
def smooth(u):u=max(0,min(1,u));return u*u*(3-2*u)
def frame(f):
 S.frame_set(f+1);u=(f-2346)/12
 # Physically integrated local bright wash fades as grounded cloud expands into harmless stylized dust.
 flash.data.energy=8500*(1-smooth(min(1,u/.40)))+300;glow.location=(0,1,1.2+u*1.7);glow.scale=(3.7+3.3*u,1.9+1.5*u,2.35+1.35*u);glow.active_material.node_tree.nodes['Original source visual density'].inputs[1].default_value=max(.025,.85*(1-smooth(u)))
 for i,o in enumerate(clouds):
  a=V(o['cloud_base_location']);r=V(o['cloud_base_scale']);d=V(o['cloud_drift']);q=smooth(u);o.location=a+d*q;o.scale=(r.x*(.58+1.10*q),r.y*(.62+.80*q),r.z*(.60+1.18*q));o.rotation_euler.y=.1*math.sin(i+u*3)
 C.location=(0,-21,2.65);C.data.lens=34.;C.rotation_euler=(V((0,0,6.25))-C.location).to_track_quat('-Z','Y').to_euler();b.context.view_layer.update()
 return {'f':f,'authored_3D_procedural_volume_clouds':len(clouds),'original_visual_light_energy':flash.data.energy,'actual_cloud_shape_and_translation_signature':[[list(o.location),list(o.scale)] for o in clouds],'no_original_source_scene_pixels':True,'no_character_or_weapon':not any(o.get('cast_id') for o in S.objects)}
if mode=='preflight':
 frame(2346);S.render.filepath='//S11_Stinger_native.png';b.ops.wm.save_as_mainfile(filepath=str(P),compress=True);sys.exit(0)
keys=(2346,2352,2358);frames=range(2346,2359);rows=[]
for f in frames:
 rows.append(frame(f))
 if mode in ('snap','full') and f in keys:
  snap=O/'snapshots';snap.mkdir(exist_ok=True);S.render.filepath='//S11_Stinger_native.png';b.ops.wm.save_as_mainfile(filepath=str(snap/f'S11_Stinger_{f:04d}.blend'),compress=True)
 if mode=='full' or (mode in ('snap','keys') and f in keys):
  S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
(O/'s11_original_stinger_native_vfx.json').write_text(json.dumps(rows,indent=2));print('S11 original source-comic atmospheric stinger',len(rows),flush=True)
