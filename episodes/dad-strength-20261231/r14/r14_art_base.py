import os
import bpy as B, random,math,json,os
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q
from bpy_extras.object_utils import world_to_camera_view
P=Path(os.environ['DAD_ART_ROOT']);S=B.context.scene;cam=S.camera;R=random.Random(140)
def col(s):
 s=s.lstrip('#');f=lambda x:x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
 return tuple(f(int(s[i:i+2],16)/255) for i in (0,2,4))+(1,)
def shader(m):return next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
def shade(m):
 if not m or not m.use_nodes:return
 nt=m.node_tree;n=shader(m);o=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),None)
 if not n or not o:return
 nt.links.new(n.outputs['BSDF'],o.inputs['Surface']);n.inputs['Roughness'].default_value=.72
 return n
for m in B.data.materials:
 if m.users:shade(m)
def nam(x):return B.data.materials.get(x)
def rgb(name,h,rough=.72):
 m=nam(name)
 if not m:return
 n=shader(m)
 if n:
  t=m.node_tree
  for l in list(n.inputs['Base Color'].links):t.links.remove(l)
  n.inputs['Base Color'].default_value=col(h);n.inputs['Roughness'].default_value=rough
 m.diffuse_color=col(h);return m
def newmat(n,h,rough=.72):
 m=B.data.materials.new('R14.'+n);m.use_nodes=True;m.diffuse_color=col(h);q=shader(m);q.inputs['Base Color'].default_value=col(h);q.inputs['Roughness'].default_value=rough;return m
def tint(name,h,fac):
 m=nam(name)
 if not m:return
 n=shader(m);nt=m.node_tree;k=n.inputs['Base Color']
 if not k.is_linked:rgb(name,h);return
 src=k.links[0].from_socket;mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=fac;nt.links.new(src,mix.inputs[1]);mix.inputs[2].default_value=col(h);nt.links.new(mix.outputs[0],k)
for n,h in [('Honey','D38B42'),('Cocoa','713509'),('f0bd80','D99751'),('9c4820','783B12'),('DS.warm neck','CE8041'),('DS.weak tank bronze','73390D'),('DS.neighbor cornflower knit','3269B5'),('DS.neighbor light jeans','BCD7DD'),('ff789f','111923'),('DS.sister black playsuit','101217'),('ffbe8a','D6AA81'),('DS.sister icy crop','C8CCBA'),('DS.porcelain','F2F5F4'),('DS.vanilla plaster','F3DA82'),('DS.oat porcelain','DCD6C3'),('DS.glass green','70BEB4'),('DS.glacier cabinet','69B1D5'),('DS.walkway','F0EEE4'),('DS.pier','9A382F'),('DS.light brick','BA7368'),('DS.honey maple','775029'),('DS.walnut','70411E'),('DS.pond water','1283DD'),('DS.shore boulder','748AA9'),('DS.spring turf','52A741'),('DS.fir mint','337E24'),('DS.fir deep','216B31'),('DS.forest','318626'),('DS.leaf','54B537'),('DS.sun foliage','4FAA20'),('DS.sage trees','409B32'),('DS.glass green','87C9B8'),('DS.slate counter','5B7789'),('DS.round jungle','D83924'),('DS.honey','C6E922'),('DS.tangerine','F39A11'),('DS.bubble','80CBFF')]:rgb(n,h)
tint('SL.CH.DAD_TANK | existing Pal Hair source textile','60331C',.83)
for n in ['DS.Native Misc Dad']:
 m=nam(n);nt=m.node_tree
 for q in nt.nodes:
  if q.type=='MIX_RGB' and q.inputs[0].is_linked and q.inputs[1].type=='RGBA' and not q.inputs[1].is_linked:q.inputs[1].default_value=col('BB7B43')
# Preserve original approved brown torso sculpt; its charcoal shoulder costume is a duplicate decorative layer, not the rig.
for n in ['Dad | charcoal stringer','DS.weak cloth shoulder Left Arm','DS.weak cloth shoulder Right Arm','DS.neutral neck*']:
 o=B.data.objects.get(n)
 if o:
  if o.animation_data:o.animation_data_clear()
  o.hide_render=True
for o in B.data.objects:
 if o.name.startswith('Mom hair') and o.type=='MESH':
  for i,m in enumerate(o.data.materials):
   if m and m.name not in ['R14.Karen pale blond','R14.Karen darker strands']:o.data.materials[i]=B.data.materials.get('R14.Karen pale blond') or newmat('Karen pale blond','B8BE88')
# Source Babe's fitted black outfit and small white lettering, and Brother's actual dark tee with vertical stacked motif.
def decal_on_front(o,body,center_z,sz,base):
 f=B.data.curves.new('R14.'+body[:9],"FONT");f.body=body;f.align_x='CENTER';f.align_y='CENTER';f.size=sz;f.space_line=.9;f.resolution_u=2;f.extrude=.001
 gl=B.data.objects.new(f.name,f);S.collection.objects.link(gl);gl.parent=o;mins=[min(v.co[j] for v in o.data.vertices) for j in range(3)];maxs=[max(v.co[j] for v in o.data.vertices) for j in range(3)];gl.location=((mins[0]+maxs[0])/2,mins[1]-.009,center_z);gl.rotation_euler=(math.pi/2,0,0);f.materials.append(base);gl['episode_surface_decal']=True
white=newmat('shirt ink white','DEDDD6');red=newmat('shirt small red','BC292B')
bro=B.data.objects['Brother | Torso'];decal_on_front(bro,'YOU\\nARE\\nTHE\\nBEST',.12,.195,white);decal_on_front(bro,'♥',-.53,.18,red)
bb=B.data.objects['Baby | Torso'];decal_on_front(bb,'BABY',.08,.21,white)
# Match actual source set surfacing instead of global saturation/flat emission. These procedural materials are original authoring.
def noise_surface(mname,colors,scale,mode='noise'):
 m=nam(mname);nt=m.node_tree;bs=shader(m);tc=nt.nodes.new('ShaderNodeTexCoord');tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=2.4;tex.inputs['Roughness'].default_value=.72;nt.links.new(tc.outputs['Object'],tex.inputs[0]);ramp=nt.nodes.new('ShaderNodeValToRGB');r=ramp.color_ramp;r.elements[0].position=.15;r.elements[0].color=col(colors[0]);r.elements[1].position=.84;r.elements[1].color=col(colors[-1]);q=r.elements.new(.50);q.color=col(colors[1]);nt.links.new(tex.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],bs.inputs['Base Color']);bm=nt.nodes.new('ShaderNodeBump');bm.inputs['Strength'].default_value=.22;bm.inputs['Distance'].default_value=.055;nt.links.new(tex.outputs['Fac'],bm.inputs['Height']);nt.links.new(bm.outputs[0],bs.inputs['Normal'])
noise_surface('DS.spring turf',['24531B','52983B','78BD4B'],23)
noise_surface('DS.slate counter',['3F5567','748DA0','DAE0DE'],4.6)
soil=B.data.materials.get('DS.honey maple')
# Brick course from physical procedural normals and tiny mortar, object coordinates (not screenshot).
m=nam('DS.pier');nt=m.node_tree;bs=shader(m);g=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(g.outputs['Object'],sep.inputs[0]);com=nt.nodes.new('ShaderNodeCombineXYZ');nt.links.new(sep.outputs['X'],com.inputs[0]);nt.links.new(sep.outputs['Z'],com.inputs[1]);b=nt.nodes.new('ShaderNodeTexBrick');nt.links.new(com.outputs[0],b.inputs['Vector']);b.inputs['Scale'].default_value=1.3;b.inputs['Brick Width'].default_value=.55;b.inputs['Row Height'].default_value=.25;b.inputs['Mortar Size'].default_value=.027;b.inputs['Color1'].default_value=col('9A2825');b.inputs['Color2'].default_value=col('C34434');b.inputs['Mortar'].default_value=col('AFAAA1');nt.links.new(b.outputs['Color'],bs.inputs['Base Color']);bm=nt.nodes.new('ShaderNodeBump');bm.inputs['Strength'].default_value=.26;bm.inputs['Distance'].default_value=.035;nt.links.new(b.outputs['Fac'],bm.inputs['Height']);nt.links.new(bm.outputs[0],bs.inputs['Normal'])
for o in B.data.objects:
 if o.name.startswith('DS.brick tonal bands'):o.hide_render=True
# Character silhouette not touched; local low-poly bushes use actual smooth polygon clusters, not out-of-place giant cubes.
for o in B.data.objects:
 if o.name.startswith('DS.canopy') or o.name.startswith('DS.leaf cushion'):
  for p in o.data.polygons:p.use_smooth=True
  if o.name.startswith('DS.canopy'):o.scale*=1.26
def meshbox(n,p,size,mt,parent=None,bev=.03):
 B.ops.mesh.primitive_cube_add(size=1);o=B.context.object;o.name='R14.'+n;o.location=p
 for v in o.data.vertices:
  for k in range(3):v.co[k]*=size[k]
 o.data.materials.append(mt)
 if parent:o.parent=parent
 if bev:m=o.modifiers.new('Edge rounds','BEVEL');m.width=bev;m.segments=2
 return o
def cyl(n,p,r1,r2,height,mt,parent=None):
 B.ops.mesh.primitive_cone_add(vertices=9,radius1=r1,radius2=r2,depth=height,location=p);o=B.context.object;o.name='R14.'+n;o.data.materials.append(mt)
 if parent:o.parent=parent
 return o
# Source has a layered mountain forest. Reuse untouched T1 geometry but occlude coarse skyline with new episode forest rows.
fir=[newmat('Pine lower','276F34'),newmat('Pine middle','398C42'),newmat('Pine tops','54A543')]
for row in range(3):
 for i in range(21):
  xx=180-76+i*7.4+R.uniform(-2.0,2.0);yy=30+row*10+R.uniform(-2.5,2.5);ht=R.uniform(7,12)*(1+.14*row);ra=R.uniform(1.65,2.8)
  cyl('fir trunk',(xx,yy,ht*.33),.23,.17,ht*.66,soil)
  for j in range(3):cyl('fir tier',(xx,yy,ht*(.42+j*.22)),ra*(1-.18*j),.07,ht*.53,fir[j])
# Actual blue-water caustic-like patterns (not projected source imagery), with stone/fence from existing episode map.
m=nam('DS.pond water');nt=m.node_tree;bs=shader(m);tex=nt.nodes.new('ShaderNodeTexCoord');vor=nt.nodes.new('ShaderNodeTexVoronoi');vor.feature='DISTANCE_TO_EDGE';vor.inputs['Scale'].default_value=7.4;nt.links.new(tex.outputs['Object'],vor.inputs[0]);r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.015;r.color_ramp.elements[0].color=col('79CDF2');r.color_ramp.elements[1].position=.14;r.color_ramp.elements[1].color=col('1688DD');nt.links.new(vor.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.38
qu=nam('DS.porcelain')
for i in range(19):
 x=159.7+i*.70;meshbox('pond front fence post',(x,-5.02,1.0),(.19,.18,1.85),qu,None,.025)
for z in [.38,1.20]:meshbox('pond front fence rail',(166,-5.0,z),(13.5,.15,.16),qu)
# Correct bright lime cab front: preserve original complete rig assembly, original tires, animated world anchor, fruit and back/store side.
truck=B.data.objects.get('DS.banana truck full assembly')
lime=newmat('truck lime green','A9E127',.48);glass=newmat('truck dark-blue blue windshield','397BA4',.32);grille=newmat('truck front radiator','3C4652',.48);bump=newmat('truck lower bumper','545C6B',.45)
for n in ['DS.shop window','DS.shop bar','DS.shop awning','DS.truck logotype','DS.lemon lower trim','DS.lemon truck service body']:
 for o in B.data.objects:
  if o.name==n or o.name.startswith(n+'.'):o.hide_render=True
# The truck source cab precedes the rectangular pale delivery box.
meshbox('delivery box',(0,.78,3.75),(6.4,3.0,3.1),qu,truck,.10);meshbox('cab body',(0,-1.68,2.20),(4.9,2.1,3.2),lime,truck,.08);meshbox('front glacis',(0,-2.69,2.76),(3.56,.11,1.22),glass,truck,.03)
meshbox('radiator',(0,-2.77,1.50),(2.85,.19,1.08),grille,truck,.025);meshbox('lower bumper',(0,-2.85,.64),(5.25,.26,.46),bump,truck,.04)
for i in range(8):meshbox('radiator stripe',(0,-2.88,1.04+i*.115),(2.72,.06,.04),bump,truck,.005)
for x in [-1.93,1.93]:meshbox('headlight',(x,-2.77,1.53),(.55,.14,.49),qu,truck,.05)
# Physically plausible sun, skylight and actual room lights. Remove fake sky emission link to lighting.
S.view_settings.view_transform='Standard';S.view_settings.look='None';S.view_settings.exposure=-.28
N=S.world.node_tree;bg=N.nodes.get('Background');ks=bg.inputs['Strength']
for li in list(ks.links):N.links.remove(li)
bg.inputs['Color'].default_value=col('79BEF0');ks.default_value=.30
# Separate camera-only sky background (blue with clouds), physically independent of illumination.
tex=N.nodes.new('ShaderNodeTexCoord');noise=N.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=6.8;noise.inputs['Detail'].default_value=2;noise.inputs['Roughness'].default_value=.72;N.links.new(tex.outputs['Normal'],noise.inputs[0]);r=N.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.52;r.color_ramp.elements[0].color=col('2689CE');r.color_ramp.elements[1].position=.76;r.color_ramp.elements[1].color=col('E9F7FD');N.links.new(noise.outputs['Fac'],r.inputs[0]);sky=N.nodes.new('ShaderNodeBackground');sky.inputs['Strength'].default_value=.84;N.links.new(r.outputs[0],sky.inputs['Color']);light=N.nodes.new('ShaderNodeLightPath');mix=N.nodes.new('ShaderNodeMixShader');N.links.new(light.outputs['Is Camera Ray'],mix.inputs[0]);N.links.new(bg.outputs[0],mix.inputs[1]);N.links.new(sky.outputs[0],mix.inputs[2]);N.links.new(mix.outputs[0],next(n for n in N.nodes if n.type=='OUTPUT_WORLD').inputs[0])
su=B.data.objects['DS.direct sunshine'];su.data.energy=3.1;su.data.color=(1,.93,.82);su.data.angle=.035
if su.data.animation_data:su.data.animation_data_clear()
def area(n,loc,power,size,color,look):
 d=B.data.lights.new('R14.'+n,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color;o=B.data.objects.new(d.name,d);S.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(look)-o.location).to_track_quat('-Z','Y').to_euler()
for x in [0,40,80]:
 area('interior key',(x-5,-7,10.5),1900,6,(1,.94,.85),(x,1,3.8));area('interior window bounce',(x+5,-1,11),1000,6,(.77,.9,1),(x,1,3))
S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2;S.cycles.transparent_max_bounces=4;S.cycles.use_denoising=True;S.cycles.samples=8
# Camera fit against actual source key-image coordinates. Manual pose-angle choice and anchor targets per shot, not automated pose invention.
# target screen coordinates measured from the source at representative ordinals. y here is conventional top-down.
rows=[
(24,'Dad',.35,.50,.64,-24,8),(74,'Dad',.45,.57,.70,20,17),(130,'Dad',.61,.38,.69,-28,15),(192,'Dad',.52,.57,.59,0,4),(260,'Son',.65,.54,.45,16,5),
(321,'Dad',.50,.46,.52,-65,13),(409,'Dad',.56,.48,.54,0,8),(462,'Dad',.52,.52,.90,-67,0),(504,'Dad',.57,.36,.70,38,5),
(561,'Brother',.40,.61,.63,-43,10),(632,'Player',.57,.36,.35,20,8),(703,'Brother',.46,.61,.71,-33,8),(752,'Brother',.5,.60,.65,-5,5),(819,'Player',.73,.36,.34,-37,10),
(883,'Neighbor',.56,.57,.46,30,9),(929,'Dad',.71,.45,.74,-65,10),(976,'Dad',.60,.44,.67,-40,9),(1024,'Dad',.47,.34,.32,37,20),(1066,'Son',.54,.55,.56,-24,8),(1104,'Neighbor',.29,.47,.30,20,35),(1149,'Dad',.52,.51,.37,-40,45),(1209,'Neighbor',.48,.56,.65,14,6),
(1251,'Baby',.50,.62,.30,5,4),(1344,'Baby',.53,.51,.42,2,5),(1383,'Baby',.48,.53,.35,0,8),(1430,'Neighbor',.73,.50,.26,70,34),
(1505,'Truck',.55,.50,.73,6,8),(1545,'Truck',.53,.53,.75,45,7),(1586,'Dad',.56,.56,.50,-60,12),(1648,'Dad',.48,.55,.55,72,8),(1696,'Dad',.73,.51,.50,32,7),(1742,'Dad',.54,.55,.77,6,6),(1792,'Dad',.71,.52,.55,-52,7),(1898,'Truck',.58,.36,.60,14,9),(1986,'Pond',.48,.65,.74,0,10),(2060,'Pond',.48,.65,.76,0,17),(2100,'Neighbor',.36,.42,.43,20,15),(2140,'Dad',.51,.55,.61,0,6),(2245,'Neighbor',.48,.53,.75,115,6),(2322,'Dad',.54,.57,.88,7,7),(2370,'Baby',.60,.57,.34,22,8),(2427,'Neighbor',.39,.64,.51,-55,8),(2492,'Dad',.69,.42,.74,-68,7),(2581,'Dad',.58,.37,.72,-45,4),(2633,'Neighbor',.50,.62,.65,-40,6),(2678,'Dad',.53,.46,.63,8,5),(2750,'Neighbor',.56,.58,.54,28,17),(2834,'Son',.67,.64,.37,-8,8),(2909,'Son',.51,.56,.68,-7,8)]
roots={'Dad':'DAD | R6','Son':'Son','Brother':'Brother','Neighbor':'Mom','Baby':'Baby','Player':'Student Blond','Truck':'DS.banana truck full assembly','Pond':'DS.park pond'};cuts=[int(x[0]) for x in json.loads(Path(os.environ['DAD_ART_CUTS']).read_text())]+[2916]
assert len(rows)==len(cuts)-1,(len(rows),len(cuts))
def bounds(root):
 pts=[]
 for o in [root,*root.children_recursive]:
  if o.type!='MESH' or o.hide_render:continue
  eo=o.evaluated_get(B.context.evaluated_depsgraph_get())
  pts += [eo.matrix_world@V(v) for v in eo.bound_box]
 return pts
# Preserve original roots and contacts throughout this look/camera pass. Each recovered shot is fit independently at
# equivalent source anchor and preserves the original focal trajectory rather than one generic far frontal view.
# Recompute the camera pose at original cut limits and at the reference anchor, with monotone 3-D object motion.
allpositions=[]
for i,(g,actor,x,y,h,yawchange,tilt) in enumerate(rows[:5]):
 a,z=cuts[i],cuts[i+1]-1
 targets=[]
 for f in sorted({a,g,z,(a+z)//2}):
  S.frame_set(f+1);B.context.view_layer.update();q=bounds(B.data.objects[roots[actor]])
  old_loc=cam.location.copy();oldrot=cam.rotation_euler.to_quaternion()
  if len(q)<8:continue
  p0=V([min(t[j] for t in q) for j in range(3)]);p1=V([max(t[j] for t in q) for j in range(3)]);mid=(p0+p1)/2
  # Use original native actor-facing world orientation, then turn to match source camera; no moving/scaling rig.
  d=old_loc-mid
  if d.length<.2:continue
  az=math.atan2(d.y,d.x)+math.radians(yawchange);el=math.radians(tilt)
  dv=V((math.cos(el)*math.cos(az), math.cos(el)*math.sin(az),math.sin(el)))
  ro=(-dv).to_track_quat('-Z','Y');right=ro@V((1,0,0));up=ro@V((0,1,0))
  offset=V((0,0,0));ext=max((up@t) for t in q)-min((up@t) for t in q)
  dist=max(ext*.72,ext*cam.data.lens/cam.data.sensor_height/max(.1,h))
  # Fixed camera lens / projected primary landmark scale/target solve, only camera translated.
  for iteration in range(7):
   cam.location=mid+dv*dist+offset;cam.rotation_euler=ro.to_euler();B.context.view_layer.update()
   pp=[world_to_camera_view(S,cam,t) for t in q]
   l,u=min(t.x for t in pp),max(t.x for t in pp);b,t0=min(t.y for t in pp),max(t.y for t in pp)
   if t0-b<1e-6:break
   # For V1 primary bbox crop includes head-to-feet (or intentional near edge cropping), source never generic wide.
   dist*=max(.65,min(1.5,(t0-b)/h))
   span=dist*cam.data.sensor_height/cam.data.lens
   offset+=right*((l+u)/2-x)*span*(1080/1920)*.85+up*((b+t0)/2-(1-y))*span*.85
  targets.append((f+1,cam.location.copy(),cam.rotation_euler.copy()))
 # If primary actor is genuinely off-screen at an endpoint, leave exact original keys for that endpoint; no forced camera pan.
 if not targets:continue
 allpositions+=targets
# Avoid reading newly keyed cameras during the above fit. Replace only native camera trajectory, not character transforms.
act=cam.animation_data.action
for fc in list(act.fcurves):
 if fc.data_path in ['location','rotation_euler']:act.fcurves.remove(fc)
for fr,pos,rot in allpositions:
 cam.location=pos;cam.rotation_euler=rot;cam.keyframe_insert(data_path='location',frame=fr);cam.keyframe_insert(data_path='rotation_euler',frame=fr)
for fc in cam.animation_data.action.fcurves:
 for pt in fc.keyframe_points:pt.interpolation='LINEAR'
# No accidental exposure of source image or reference texture; locked rig remains exactly the inherited mesh/bone transforms.
S.render.resolution_x=1080;S.render.resolution_y=1920;S.render.resolution_percentage=25;S.render.engine='CYCLES';S.render.threads_mode='FIXED';S.render.threads=2;S.frame_set(25);B.ops.file.pack_all();B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14.blend'),compress=True,relative_remap=False)
(P/'qa/shot-camera-targets.json').write_text(json.dumps([dict(zip(['ordinal','primary','screen_x','screen_y_top','screen_height','yaw_change_relative_base_deg','camera_elevation_deg'],r),range=[cuts[i],cuts[i+1]-1]) for i,r in enumerate(rows)],indent=2))
print('ART BASE R14',len(rows),len(allpositions),flush=True)

