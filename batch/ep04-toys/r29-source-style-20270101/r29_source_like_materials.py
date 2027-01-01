"""EP04 owner corrected source appearance: stylized Roblox 3D recognizable,
real reflected light and restrained surface response; NOT camera-ray fake tint.

Applies only source-observed opening environment materials and practical lights,
plus genuine selfbuilt round hall ceiling fixtures. Keeps exact private actors,
original wardrobe/hair/Misc, toy geometry/custody, motion, existing camera keys.
No rendered imagery, no new asset download, no stage or physical approval.
"""
import bpy as b,math,json,hashlib,sys
from pathlib import Path
from mathutils import Vector as V
S=b.context.scene;O=b.data.objects
ACTORS=('Redhead','DAD | R6','BabySister','WindowMom','RespondingFirefighterA','RespondingFirefighterB','Commuter0','Commuter1','Commuter2')
CAST={x.name for n in ACTORS for x in [O[n],*O[n].children_recursive]}
def rgb(h):
 def sr(v):
  t=v/255.;return t/12.92 if t<=.04045 else ((t+.055)/1.055)**2.4
 return (*[sr(int(h[i:i+2],16))for i in (0,2,4)],1.)
def roundv(x):return round(float(x),6)
def m4(x):return [[roundv(q)for q in r]for r in x]
def state():
 # Genuine evaluated target matrices, skin/hair/Misc/material names, actual
 # prop/camera transforms across all C frames and three diagnostic anchors.
 rows={}
 for f in sorted({1,17,44,*range(45,92),106,120,121,125,144,171,172,197,220}):
  S.frame_set(f);dg=b.context.evaluated_depsgraph_get();row={}
  for name in ACTORS:
   a=O[name];q={}
   for x in [a,*a.children_recursive]:
    e=x.evaluated_get(dg);d={'matrix':m4(e.matrix_world),'hidden':bool(e.hide_render),
      'materials':[m.material.name if m.material else None for m in e.material_slots]}
    if x.type=='ARMATURE':d['pose']={p.name:m4(p.matrix)for p in e.pose.bones}
    if x.type=='MESH':d['vertices']=len(e.data.vertices)
    q[x.name]=d
   row[name]=q
  for n in ('P01 unique carry-size fire engine','P01 unique carry-size fire engine mesh 0','First claim sign','First gate sign'):
   x=O[n].evaluated_get(dg);row[n]={'matrix':m4(x.matrix_world),'hidden':bool(x.hide_render),'vertex_count':len(x.data.vertices)if x.type=='MESH'else None}
  c=S.camera.evaluated_get(dg);row['camera']={'name':c.name,'world':m4(c.matrix_world),'lens':roundv(c.data.lens)}
  rows[str(f)]=row
 return hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def clear_surface(o):
 assert o.type=='MESH' and o.name not in CAST and len(o.material_slots)==1 and not o.name.startswith('P01'),(o.name,o.type,len(o.material_slots))
 old=o.material_slots[0].material;assert old and old.use_nodes
 ma=old.copy();ma.name='EP04 source material | '+o.name
 ns=ma.node_tree.nodes;ls=ma.node_tree.links
 # Retain the original physical Principled as an entry-only base for shared
 # rug/selvedge. Remove all camera-only shader effects, not simply hide them.
 out=next(n for n in ns if n.type=='OUTPUT_MATERIAL'and n.is_active_output)
 original=out.inputs['Surface'].links[0].from_socket
 if original.node.name=='EP04 R28 softly retain shading on real room geometry':
  original=original.node.inputs[1].links[0].from_socket
 assert original.node.type=='BSDF_PRINCIPLED'
 p=original.node
 for x in list(out.inputs['Surface'].links):ls.remove(x)
 for n in list(ns):
  if n.name.startswith('EP04 R28'):ns.remove(n)
 if ma.node_tree.animation_data:ma.node_tree.animation_data_clear()
 if 'EP04_R28_camera_color'in ma:del ma['EP04_R28_camera_color']
 o.material_slots[0].link='OBJECT';o.material_slots[0].material=ma
 return ma,out,p
# Physical data deliberately source-relative and unclaimed until actual pixels.
REC={
 'R23 Lounge mint back wall':('A6CA9F','paint'),
 'R23 Lounge mint right shoulder':('A6CA9F','paint'),
 'R23 Lounge mint left shoulder':('A6CA9F','paint'),
 'R23 Lounge physically shaded ceiling':('F6E7D3','ceiling'),
 'R23 Lounge cream baseboard':('F3E2C8','trim'),
 'R23 Lounge crown from actual ceiling':('F5E7D2','trim'),
 'R23 Lounge support matched rug':('E8CCA0','weave'),
 'R23 Lounge terracotta sofa back':('C92D22','fabric'),
 'R23 Lounge terracotta sofa seat':('CF3025','fabric'),
 'R23 Lounge terracotta sofa base':('A42921','fabric'),
 'R23 Hall real amber end wall':('EDB538','paint'),
 'R23 Hall amber longitudinal side':('EDB538','paint'),
 'R23 Hall amber longitudinal side.001':('EDB538','paint'),
 'R23 Hall true low-view ceiling':('F4E5D0','ceiling'),
 'R23 Hall native maple floor extension':('AE6B35','wood_floor'),
 'R23 Hall runner foreground extension':('C91D0F','weave'),
 'R23 Hall far blue-grey room door':('3276A0','wood_door'),
 'R23 Hall far door top rail':('F3E1C7','trim'),
 'R23 Hall baseboard':('F7E6CB','trim'),
 'R23 Hall baseboard.001':('F7E6CB','trim'),
 'Entry maple floor':('A96A30','wood_floor'),
 'Entry west wall':('ADCFA8','paint'),
 'Entry east wall':('ADCFA8','paint'),
 'Entry seam header':('ADCFA8','paint'),
 'R23 Entry threshold true ceiling':('F5E5D0','ceiling'),
 'Door clear stained casing':('F0E0C5','trim'),
 'Door clear stained casing.001':('F0E0C5','trim'),
 'Door stained lintel':('F0E0C5','trim'),
 'Door real thickness':('B77D37','wood_door'),
 'Door inset panel':('CF9C49','wood_door'),
 'Door inset panel.001':('CF9C49','wood_door'),
 'Entry hall inner panel':('ABD0AA','paint'),
 'Entry hall outer panel':('ABD0AA','paint'),
 'R23 Entry exterior continuous lawn':('527C25','grass'),
 'R23 Entry exterior porch deck':('C8AA88','stone'),
 'R23 Entry exterior stone walk':('CFC9B7','stone'),
 'R23 Entry exterior street foundation':('737C7D','stone'),
 'R23 Entry exterior pavement':('B6B2A2','stone'),
 'First claim sign lacquered placard':('241F1A','frame'),
 'First claim sign print border':('27211D','frame'),
 'First claim sign neutral print':('F7EAD7','paper'),
 'First gate sign lacquered placard':('241F1A','frame'),
 'First gate sign print border':('27211D','frame'),
 'First gate sign neutral print':('F7EAD7','paper'),
}
TIMED={'Entry rug':(('D2661D','weave'),('C91D0F','weave')),
       'Hall rug selvedge':(('DA9B3F','weave'),('D8A12B','weave')),
       'Hall rug selvedge.001':(('DA9B3F','weave'),('D8A12B','weave'))}
# kind: (roughness,specular_ior,noise_scale,color variation,bump strength,distance)
STYLE={
 'paint':(.79,.19,27.,.10,.16,.018),'ceiling':(.87,.12,19.,.045,.07,.008),
 'trim':(.69,.23,26.,.06,.09,.009),'paper':(.88,.14,39.,.05,.08,.009),
 'frame':(.55,.22,32.,.055,.07,.008),'fabric':(.90,.12,40.,.13,.24,.020),
 'weave':(.93,.12,32.,.16,.26,.022),'wood_floor':(.71,.21,2.8,.23,.16,.026),
 'wood_door':(.73,.18,2.6,.19,.19,.020),'grass':(.96,.09,23.,.28,.29,.032),
 'stone':(.89,.14,31.,.11,.15,.014),'siding':(.81,.15,19.,.13,.16,.012),
}
def tint(color,f):
 return tuple(min(1.,max(.0001,x*f))for x in color[:3])+(1.,)
def physical(ma,p,color,kind):
 ns=ma.node_tree.nodes;ls=ma.node_tree.links
 rough,spec,scale,var,bumpstr,dist=STYLE[kind]
 p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=0
 if p.inputs.get('Specular IOR Level'):p.inputs['Specular IOR Level'].default_value=spec
 p.inputs['Emission Strength'].default_value=0
 coord=ns.new('ShaderNodeTexCoord');coord.name='EP04 source world-scale surface coordinates'
 n=ns.new('ShaderNodeTexNoise');n.name='EP04 restrained material surface grain';n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=2.0;n.inputs['Roughness'].default_value=.62
 tex=coord.outputs['Object']
 if kind in ('wood_floor','wood_door'):
  scalevec=ns.new('ShaderNodeVectorMath');scalevec.operation='MULTIPLY'
  scalevec.inputs[1].default_value=(.55,11.,3.0)if kind=='wood_floor'else(.68,.30,12.)
  ls.new(tex,scalevec.inputs[0]);ls.new(scalevec.outputs['Vector'],n.inputs['Vector'])
 else:ls.new(tex,n.inputs['Vector'])
 height=n.outputs['Fac'];col=n.outputs['Fac']
 if kind in ('weave','fabric'):
  waves=[]
  # Real close-observed woven pattern, subtle enough not to become stripes.
  for direction,sc in [('X',4.4),('Y',4.9)]:
   w=ns.new('ShaderNodeTexWave');w.wave_type='BANDS';w.bands_direction=direction
   w.inputs['Scale'].default_value=sc;w.inputs['Distortion'].default_value=.24;w.inputs['Detail'].default_value=2.;ls.new(tex,w.inputs['Vector']);waves.append(w)
  mul=ns.new('ShaderNodeMath');mul.operation='MULTIPLY'
  ls.new(waves[0].outputs['Fac'],mul.inputs[0]);ls.new(waves[1].outputs['Fac'],mul.inputs[1])
  mix=ns.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[0].default_value=.52
  ls.new(n.outputs['Fac'],mix.inputs[1]);ls.new(mul.outputs[0],mix.inputs[2]);height=mix.outputs[0];col=mix.outputs[0]
 if kind in ('wood_floor','wood_door','siding'):
  w=ns.new('ShaderNodeTexWave');w.wave_type='BANDS';w.bands_direction='Y'if kind=='wood_floor'else 'Z'
  w.inputs['Scale'].default_value=.43 if kind=='wood_floor'else .70
  w.inputs['Distortion'].default_value=.13;ls.new(tex,w.inputs['Vector'])
  mix=ns.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.22
  ls.new(n.outputs['Fac'],mix.inputs[1]);ls.new(w.outputs['Fac'],mix.inputs[2]);height=mix.outputs[0];col=mix.outputs[0]
 ramp=ns.new('ShaderNodeValToRGB');ramp.name='EP04 restrained source pigment variation'
 a,z=ramp.color_ramp.elements;a.position=.18;z.position=.84
 base=rgb(color);a.color=tint(base,1-var);z.color=tint(base,1+var)
 ls.new(col,ramp.inputs['Fac']);ls.new(ramp.outputs['Color'],p.inputs['Base Color'])
 bump=ns.new('ShaderNodeBump');bump.name='EP04 scale-aware surface micro-relief (no displacement)'
 bump.inputs['Strength'].default_value=bumpstr;bump.inputs['Distance'].default_value=dist
 ls.new(height,bump.inputs['Height']);ls.new(bump.outputs['Normal'],p.inputs['Normal'])
 return {'pigment':color,'surface':kind,'roughness':rough,'specular_ior_level':spec,'noise_scale':scale,'bump_strength':bumpstr,'bump_distance':dist}
def target(o,recipe,timed=None):
 ma,out,p=clear_surface(o)
 if timed is None:
  x=physical(ma,p,*recipe);ma.node_tree.links.new(p.outputs[0],out.inputs['Surface'])
 else:
  ns=ma.node_tree.nodes;ls=ma.node_tree.links
  first=physical(ma,p,*recipe)
  v=ns.new('ShaderNodeBsdfPrincipled');v.name='EP04 true source hall textile'
  second=physical(ma,v,*timed)
  ctrl=ns.new('ShaderNodeValue');ctrl.name='EP04 frame-timed actual physical material by location, never camera-ray'
  for f,val in ((1,0),(171,0),(172,1),(220,1),(221,0)):
   ctrl.outputs[0].default_value=val;ctrl.outputs[0].keyframe_insert('default_value',frame=f)
  for fc in ma.node_tree.animation_data.action.fcurves:
   for key in fc.keyframe_points:key.interpolation='CONSTANT'
  mix=ns.new('ShaderNodeMixShader');ls.new(ctrl.outputs[0],mix.inputs[0]);ls.new(p.outputs[0],mix.inputs[1]);ls.new(v.outputs[0],mix.inputs[2]);ls.new(mix.outputs[0],out.inputs['Surface'])
  x={'entry':first,'hall':second}
 assert not any(n.type=='LIGHT_PATH' for n in ma.node_tree.nodes)
 return {'object':o.name,'mat':ma.name,'recipe':x,'camera_ray_emission_removed':True}
def sky():
 o=O['R23 Entry exterior teal sky horizon'];ma,out,p=clear_surface(o)
 ns=ma.node_tree.nodes;ls=ma.node_tree.links
 # The ONLY authored environment emission here is the distant real sky card.
 # Soft cloud luminance is intended and scene-specific, not actor or wall tint.
 coord=ns.new('ShaderNodeTexCoord');vm=ns.new('ShaderNodeVectorMath');vm.operation='MULTIPLY';vm.inputs[1].default_value=(2.5,.3,1.2)
 noise=ns.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=3.2;noise.inputs['Detail'].default_value=3.;noise.inputs['Roughness'].default_value=.57
 ls.new(coord.outputs['Generated'],vm.inputs[0]);ls.new(vm.outputs[0],noise.inputs['Vector'])
 ramp=ns.new('ShaderNodeValToRGB');a,z=ramp.color_ramp.elements;a.position=.34;z.position=.82;a.color=rgb('1778B6');z.color=rgb('A2D0E5')
 ramp.color_ramp.elements.new(.63).color=rgb('388BBE');ls.new(noise.outputs['Fac'],ramp.inputs['Fac'])
 e=ns.new('ShaderNodeEmission');e.inputs['Strength'].default_value=.86;ls.new(ramp.outputs['Color'],e.inputs['Color']);ls.new(e.outputs[0],out.inputs['Surface'])
 return {'object':o.name,'kind':'physical distant daylight sky card with fine subtle source clouds; not a room surface or actor emission'}
def warm_fixture(o,round_geometry=False):
 # Real source shows matte round frosted ceiling fixtures, not square tan biscuits.
 assert o.name not in CAST and len(o.material_slots)==1
 base=o.material_slots[0].material
 ma=b.data.materials.new('EP04 source warm frosted disc | '+o.name);ma.use_nodes=True
 p=ma.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=rgb('FFF4E3');p.inputs['Roughness'].default_value=.78
 p.inputs['Emission Color'].default_value=rgb('FFF6E5');p.inputs['Emission Strength'].default_value=2.2
 v=[];N=40
 for h in (-.054,.054):
  v.extend((.47*math.cos(i*2*math.pi/N),.47*math.sin(i*2*math.pi/N),h)for i in range(N))
 faces=[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]
 faces.extend((i,(i+1)%N,(i+1)%N+N,i+N)for i in range(N))
 if round_geometry:
  mesh=b.data.meshes.new(o.name+' frosted round ceiling shade');mesh.from_pydata(v,[],faces);mesh.update();mesh.materials.append(ma);o.data=mesh
 else:
  # Same source root and current existing physical surface; no shape change.
  assert len(o.material_slots)==1
 o.material_slots[0].link='OBJECT';o.material_slots[0].material=ma
 return {'object':o.name,'kind':'genuine physical frosted warm ceiling practical, same root and native visibility','source_round_geometry':round_geometry}
def lamp(name,pos,target,color,size,w,range0):
 assert O.get(name)is None
 l=b.data.lights.new(name,'AREA');l.shape='DISK';l.size=size;l.color=color;o=b.data.objects.new(name,l);S.collection.objects.link(o)
 o.location=V(pos);o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
 a,z=range0
 for f,p in ((1,w if a==1 else 0.),(a,w),(z+1,0.)):
  l.energy=p;l.keyframe_insert('energy',frame=f)
 for fc in l.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
 return {'name':name,'pos':pos,'target':target,'color':color,'size':size,'watts':w,'native_frame_range':range0,'actual_physical_area':True}
def apply(round_geometry=False):
 before=state();S.frame_set(45)
 mats=[]
 for n,q in REC.items():
  if O.get(n):mats.append(target(O[n],q))
 for n,q in TIMED.items():
  if O.get(n):mats.append(target(O[n],q[0],q[1]))
 for o in list(S.objects):
  if o.type!='MESH':continue
  n=o.name
  if n.startswith('R23 Lounge soft sofa arm'):mats.append(target(o,('C92D22','fabric')))
  if n.startswith('R23 Entry exterior cottage cladding'):
   # Source uses small homes with painted plank/siding. Retain each distinct
   # original color and only add source-style physical grain.
   old=o.material_slots[0].material;rgb0=old.diffuse_color
   def sr(x):return max(0,min(255,round((12.92*x if x<=.0031308 else 1.055*(x**(1/2.4))-.055)*255)))
   tint=''.join('%02X'%sr(x)for x in rgb0[:3]);mats.append(target(o,(tint,'siding')))
 skyrow=sky()
 fixtures=[warm_fixture(o,round_geometry)for o in list(S.objects)if o.name.startswith('R23 Hall shaded ceiling light box')]
 L=[
 ('EP04 source entrance daylight spill',(1.,-2.5,6.25),(.2,6.,4.0),(1.,.97,.89),7.4,105.,(1,44)),
 ('EP04 source entrance warm reflected trim',(0.,-.3,5.1),(0.,4.7,8.35),(1.,.94,.83),6.4,65.,(1,44)),
 ('EP04 source lounge ceiling bounced ivory',(0.,-2.0,5.5),(0.,2.9,9.1),(1.,.94,.85),6.8,115.,(45,171)),
 ('EP04 source lounge wall diffuse indirect',(-3.6,5.75,6.7),(0.,8.37,4.4),(1.,.96,.87),5.4,135.,(45,171)),
 ('EP04 source lounge broad daylight reflected fill',(1.,-5.9,5.8),(0.,4.3,4.2),(1.,.97,.91),8.,45.,(45,171)),
 ('EP04 source hall left wall indirect',(-2.7,-.4,7.2),(-6.15,-.4,4.2),(1.,.96,.86),4.7,95.,(172,220)),
 ('EP04 source hall right wall indirect',(2.7,-.4,7.2),(6.15,-.4,4.2),(1.,.96,.86),4.7,95.,(172,220)),
 ('EP04 source hall far end wall indirect',(0.,6.4,6.6),(0.,8.2,4.2),(1.,.95,.85),4.6,115.,(172,220)),
 ('EP04 source hall ceiling broad bounced ivory',(0.,-2.8,5.8),(0.,-.6,8.5),(1.,.95,.87),5.8,85.,(172,220)),
 ]
 lights=[lamp(*x)for x in L]
 # Only visible source frosted hallway fixtures contribute modest additional
 # downlight; the previously calibrated direct face fill stays identical.
 for i,y in enumerate((-2.7,2.7,7.3)):
  lights.append(lamp(f'EP04 source hall actual frosted downlight {i+1}',(0.,y,8.32),(0.,y,3.1),(1.,.98,.91),1.1,18.,(172,220)))
 after=state();assert before==after,'Source material art cannot change existing actor poses, rig, props, cameras'
 # Check true active graph contains no camera-only shader in any R28 copied
 # environment; canonical actors are not recolored or re-shaded.
 bad=[]
 for x in S.objects:
  if x.type!='MESH' or x.name in CAST:continue
  for sl in x.material_slots:
   ma=sl.material
   if ma and ma.use_nodes and any(n.name.startswith('EP04 R28') for n in ma.node_tree.nodes):bad.append(x.name)
 assert not bad,('old camera tint still present',bad)
 return {'scope':'EP04 source-like opening material/light diagnosis only, no actual style/scene pass','protected_native_roles_pose_prop_camera_digest_before':before,
  'protected_native_roles_pose_prop_camera_digest_after':after,'art_materials':mats,'sky':skyrow,'physical_practical_geometry':fixtures,'physical_scene_area_bounce_lights':lights,
  'unchanged_global_grade':{'transform':S.view_settings.view_transform,'look':S.view_settings.look,'exposure':S.view_settings.exposure},
  'source_style_policy':'Real rough paint, real rug weave, wood grain, warm cream trim and round fixtures; no bright plastic camera-only tint. Existing actor shaders unchanged. Only daytime opening. Later actual NIGHT, nursery muted, and exterior source lighting independently designed.'}
if __name__=='__main__':
 argv=sys.argv[sys.argv.index('--')+1:];dest,proof=map(Path,argv[:2]);r=apply(len(argv)==3 and argv[2]=='source-round-fixtures');proof.write_text(json.dumps(r,indent=2,allow_nan=False)+'\n')
 S.frame_set(45);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True,relative_remap=True)
 print('Actual scene physically responding source-like material and light authored; protected cast/camera/prop state exactly unchanged. No rendering.')
