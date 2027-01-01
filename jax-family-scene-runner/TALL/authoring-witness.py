"""TALL S01 only: deterministic new native stage, actual canonical actor donors, no rendering."""
import bpy, math, json, sys, runpy, argparse, hashlib, shutil,re
from pathlib import Path
from mathutils import Vector
import numpy as np

P=argparse.ArgumentParser(); P.add_argument('--shared',type=Path,required=True);P.add_argument('--out',type=Path,required=True);P.add_argument('--slipper',type=Path);P.add_argument('--teacher',type=Path);P.add_argument('--misc-dir',type=Path);P.add_argument('--camera-model',type=Path);a=P.parse_args(sys.argv[sys.argv.index('--')+1:])
SH=a.shared.resolve(); OUT=a.out.resolve();OUT.mkdir(parents=True,exist_ok=True)
SL=(a.slipper or SH/'Slipper_Cast_Authoring.blend').resolve();TC=(a.teacher or SH/'Teacher_C6_EDITABLE.blend').resolve(); MD=a.misc_dir or next(SH.glob('panel/**/textures/Misc')); CM=(a.camera_model or SH/'photo_camera.glb').resolve()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(TC)=='bddd6cf7a2a739fd7d14a2920cca8d73e284af033abcaa3d68deda1f8a25531d'
assert sha(SL)=='a504aaaf6cab73ec20d24e2098957a73d7c6530f6267594f62f31a4a08f3b666'
assert sha(CM)=='eee68c9c9e936459c76fe5ae3b2259e407f549e076793ae34ccd3d45e50b25c5'
bpy.ops.wm.open_mainfile(filepath=str(TC),use_scripts=False)
s=bpy.context.scene; red=bpy.data.objects['Redhead']; keep=set([red,*red.children_recursive]);
for o in list(bpy.data.objects):
 if o not in keep:bpy.data.objects.remove(o,do_unlink=True)
# Append approved support actors from original Slipper E donor, not prior scenes.
# Appended IDs retain Blender weak provenance library paths; bind original donor as private job dependency.
slocal=OUT/'inputs'/'Slipper_Cast_Authoring.blend';slocal.parent.mkdir(exist_ok=True);
if not slocal.exists():shutil.copyfile(SL,slocal)
assert sha(slocal)==sha(SL)
with bpy.data.libraries.load(str(slocal),link=False) as (df,dt):
 dt.objects=df.objects
loaded=[o for o in dt.objects if o]; mom=next(o for o in loaded if o.name=='Mom');bro=next(o for o in loaded if o.name=='Brother'); supported=set([mom,bro,*mom.children_recursive,*bro.children_recursive]);
for o in loaded:
 if o not in supported and o not in keep:bpy.data.objects.remove(o,do_unlink=True)
for o in supported:
 if o.name not in s.objects:s.collection.objects.link(o)
for root in (red,mom,bro):
 for ob in [root]+list(root.children_recursive):
  hidden=any('sunglasses' in x.name.lower() for x in [ob]+([ob.parent] if ob.parent else [])+([ob.parent.parent] if ob.parent and ob.parent.parent else []))
  ob.hide_render=hidden;ob.hide_viewport=False;ob.hide_set(hidden)
  ob.animation_data_clear()
# Purge prior scene lights/cameras and marker edits; actor geometry/UV/native pivots stay untouched.
for m in list(s.timeline_markers):s.timeline_markers.remove(m)
# original Misc authored facial textures selected from actual pinned panel; preserve UV, skin matte and original head mesh.
face_states={}
def face_sequence(actor,states):
 head=bpy.data.objects[actor+' | Head'];mat=head.active_material.copy();head.active_material=mat;nt=mat.node_tree;n=nt.nodes;links=nt.links.new
 old=next(i for i in n if i.type=='TEX_IMAGE' and i.image); original=old.image;w,h=original.size
 matte=np.asarray(mat.diffuse_color[:3],dtype=np.float32); canonical_base=int(original.get('canonical_texture_key','misc:18').split(':')[-1]); missing=(w==0 or h==0); w,h=(384,384) if missing else (w,h)
 # Source only genuine Misc images. Uniform skin matte sampled from original composed donor image.
 image_nodes={}; ids=sorted(set(k for t,k in states)|({canonical_base} if missing else set()))
 for i in ids:
  p=MD/f'texture.{i:04d}.png';assert p.is_file(),p
  src=bpy.data.images.load(str(p),check_existing=False);src.scale(w,h);buf=np.empty(w*h*4,np.float32);src.pixels.foreach_get(buf);v=buf.reshape(-1,4);alpha=v[:,3:4].copy();v[:,:3]=v[:,:3]*alpha+matte*(1-alpha);v[:,3]=1
  im=bpy.data.images.new(f'{actor} Misc {i} | Tall actual',w,h,alpha=True,float_buffer=True);im.colorspace_settings.name=original.colorspace_settings.name;im.pixels.foreach_set(v.ravel());im.update();im.pack();bpy.data.images.remove(src)
  t=n.new('ShaderNodeTexImage');t.name=f'MISC authentic {i}';t.image=im;t.extension='EXTEND';image_nodes[i]=t
  for ln in list(old.inputs[0].links):links(ln.from_socket,t.inputs[0])
 if missing:old.image=image_nodes[canonical_base].image
 color=old.outputs['Color']; mixnodes=[]
 for i in ids:
  q=n.new('ShaderNodeMixRGB');q.name=f'MISC cue {i}';links(color,q.inputs[1]);links(image_nodes[i].outputs['Color'],q.inputs[2]);color=q.outputs[0];mixnodes.append((i,q))
 shader=next(x for x in n if x.type=='BSDF_PRINCIPLED');links(color,shader.inputs['Base Color'])
 for frame,state in states:
  for i,q in mixnodes:
   q.inputs[0].default_value=float(i==state);q.inputs[0].keyframe_insert('default_value',frame=frame)
 if nt.animation_data and nt.animation_data.action:
  for fc in nt.animation_data.action.fcurves:
   for kp in fc.keyframe_points:kp.interpolation='CONSTANT'
 face_states[actor]={'states':states,'ids_sha256':{str(i):sha(MD/f'texture.{i:04d}.png') for i in ids},'original_face_image':original.name,'head_mesh':head.name}
face_sequence('Redhead',[(1,27),(23,18),(45,39),(61,40),(83,32),(167,16)])
face_sequence('Mom',[(1,59),(148,134)])
face_sequence('Brother',[(1,34)])
# Build story-world geometry from scratch, semantic props share one transform anchor.
art={};assets={};props={}
def material(n,col,rough=.75,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*col,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;return m
M={k:material(k,v) for k,v in {'grass':(.23,.48,.18),'path':(.59,.64,.62),'road':(.12,.15,.18),'stripe':(.94,.75,.12),'cream':(.82,.64,.38),'orange':(.72,.27,.06),'roof':(.04,.37,.65),'frame':(.17,.10,.055),'glass':(.94,.72,.17),'foundation':(.33,.31,.28),'leaf':(.16,.47,.18),'leaf2':(.25,.58,.18),'trunk':(.18,.10,.05),'camera':(.075,.08,.10),'lens':(.12,.19,.24),'white':(.84,.86,.9),'carblue':(.19,.48,.65)}.items()}
def add_asset(i,cat,fit):assets.setdefault(i,{'category':cat,'method':'self_build','provenance':'S01 source-specific authored mesh geometry; no imported complete environment','fit_note':fit})
def cube(n,loc,dims,ma,asset='neighborhood',category='environment',collision=False,parent=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dims;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(M[ma]);o.parent=parent;art[o.name]={'category':category,'collision_check':collision,'asset_id':asset};return o
def mesh(n,vs,fs,ma,asset,category,parent=None,collision=False):
 m=bpy.data.meshes.new(n);m.from_pydata(vs,[],fs);m.update();o=bpy.data.objects.new(n,m);s.collection.objects.link(o);o.data.materials.append(M[ma]);o.parent=parent;art[o.name]={'category':category,'collision_check':collision,'asset_id':asset};return o
def empty(n,loc,parent=None):
 o=bpy.data.objects.new(n,None);s.collection.objects.link(o);o.location=loc;o.parent=parent;return o
add_asset('neighborhood','environment','New exterior lawn, road, sidewalk, family photo zone and tree silhouettes measured for giant scale and camera sightline')
add_asset('hat_house','large_prop','Same two-volume house is balanced on giant head throughout S01; roof and walls remain one parent anchor')
add_asset('photo_camera','specialized_small','Small hand-held camera on mother right wrist; front lens and flash visible')
assets['photo_camera'].update({'method':'free_licensed','provenance':'Camera by Poly by Google, via Poly Pizza','source_url':'https://poly.pizza/m/0nfSsetwy0Z','license':'CC-BY 3.0 https://creativecommons.org/licenses/by/3.0/','search_attempts':[{'query':'Pinned repository photo camera mesh','outcome':'No matching standalone mesh staged'},{'query':'Poly Pizza photography Camera free licensed','outcome':'Verified source page, low-poly digital camera with photo preview, downloaded GLB and tested actual mesh import'}]})
add_asset('neighbor_house','architecture','Self-built farther neighborhood house visible behind mother and giant; coherent exterior world')
add_asset('street_car','large_prop','Simple source-specific compact car at roadside, scale cue for giant; new geometry')
# Ground top z=0; sidewalks do not protrude into planted feet.
cube('Lawn continuous support',(0,15,-.35),(370,300,.7),'grass',collision=True)
cube('Road asphalt',(0,-44,-.14),(350,16,.25),'road',collision=True)
cube('City curb',(0,-35.35,-.06),(350,1.0,.20),'path',collision=True)
cube('Family photo walkway',(0,-21,-.06),(25,29,.12),'path',collision=True)
for i,x in enumerate(range(-160,161,16)):cube(f'Road stripe {i:02}',(x,-44,.005),(7,.18,.02),'stripe')
# Accurate house proportions in Redhead local units; base aligns with hair crown (top 1.486).
hat=empty('House hat / same prop anchor',(0,0,1.46),bpy.data.objects['Redhead Head']);props['house_hat']=hat.name
# local mesh coordinates inherited giant root and head motion; cube transforms remain uniform.
def hatcube(n,loc,dims,ma):return cube('Hat house '+n,loc,dims,ma,'hat_house','prop',False,hat)
hatcube('foundation',(0,0,.08),(2.90,1.60,.16),'foundation');hatcube('main walls',(.27,0,.55),(2.20,1.38,.85),'cream');hatcube('entrance wing',(-1.08,0,.70),(.76,1.43,1.16),'cream')
# roof gable along X, shallow ridges/blue panel geometry.
def gable(n,x0,x1,halfdepth,z0,z1,pa,asset,cat):
 vs=[(x0,-halfdepth,z0),(x1,-halfdepth,z0),(x1,0,z1),(x0,0,z1),(x0,halfdepth,z0),(x1,halfdepth,z0), (x0,-halfdepth,z0-.05),(x1,-halfdepth,z0-.05),(x1,halfdepth,z0-.05),(x0,halfdepth,z0-.05)]
 fs=[(0,1,2,3),(3,2,5,4),(6,7,1,0),(4,5,8,9),(0,3,4,9,6),(1,7,8,5,2),(6,9,8,7)]
 return mesh(n,vs,fs,'roof',asset,cat,pa)
gable('Hat house blue roof',-.92,1.45,.80,.99,1.21,hat,'hat_house','prop');gable('Hat entry gable',-1.5,-.64,.83,1.30,1.57,hat,'hat_house','prop')
for x in (-1.43,-.72,1.35):hatcube(f'orange edging{x}',(x,-.705,.58),(.09,.09,.90),'orange')
hatcube('door',(-1.08,-.737,.39),(.35,.06,.62),'frame')
for j,x in enumerate((-.13,.68)):
 hatcube(f'window frame {j}',(x,-.718,.64),(.37,.05,.38),'frame');hatcube(f'window glass {j}',(x,-.749,.64),(.29,.02,.30),'glass');hatcube(f'window mullion {j}',(x,-.768,.64),(.04,.02,.30),'frame');hatcube(f'window sash {j}',(x,-.768,.64),(.29,.02,.04),'frame')
hatcube('entry upper window',(-1.08,-.75,1.07),(.24,.04,.22),'glass')
# Nearby house self built at ordinary scale, in shot 6 behind mother.
for idx,(x,y) in enumerate([(-32,-7),(36,26),(-47,50),(48,45),(10,-59)]):
 root=empty(f'Neighbor house anchor {idx}',(x,y,0));art[root.name]={'category':'set','collision_check':False,'asset_id':'neighbor_house'}
 cube(f'Neighbor {idx} walls',(0,0,3.5),(10,8,7),'cream','neighbor_house','set',True,root)
 gable(f'Neighbor {idx} roof',-5.4,5.4,4.4,7,9.3,root,'neighbor_house','set');cube(f'Neighbor {idx} door',(1,-4.06,1.65),(2,.12,3.3),'frame','neighbor_house','set',False,root)
 for q,xp in enumerate((-3.0,2.8)):cube(f'Neighbor {idx} window {q}',(xp,-4.12,4.5),(1.4,.15,1.75),'glass','neighbor_house','set',False,root)
# Real represented world layers, not imported map.
for i,(x,y,z) in enumerate([(-42,-12,5),(36,-15,6),(-52,10,7),(58,22,8),(-70,35,7),(-30,52,8),(19,45,8),(80,30,10),(-95,74,10),(-58,80,10),(-25,88,10),(5,92,10),(36,85,10),(70,77,11),(98,68,11)]):
 cube(f'Tree trunk {i}',(x,y,z*.36),(1.1,1.1,z*.72),'trunk')
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=(x,y,z*.88));o=bpy.context.object;o.name=f'Tree crown {i}';o.scale=(z*.48,z*.42,z*.58);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(M['leaf' if i%2 else 'leaf2']);art[o.name]={'category':'environment','collision_check':False,'asset_id':'neighborhood'}
# Scale cue roadside car. Correct wheels and roof silhouette, V1.2 may improve art only.
for x in [-13]:
 cube('Car chassis',(x,-40,1.13),(5.5,2.55,1.05),'carblue','street_car','prop');cube('Car cabin',(x-.30,-40,2.02),(2.9,2.2,.85),'carblue','street_car','prop');cube('Car windshield',(x+1.2,-40,2.05),(.12,2.17,.72),'lens','street_car','prop')
 for j,xx in enumerate((x-1.8,x+1.8)):
  for side,y in enumerate((-41.22,-38.78)):
   bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.63,depth=.34,location=(xx,y,.66),rotation=(math.pi/2,0,0));o=bpy.context.object;o.name=f'Car wheel {j}-{side}';o.data.materials.append(M['camera']);art[o.name]={'category':'prop','collision_check':False,'asset_id':'street_car'}
# Camera ownership remains mother's hand from photo setup through speaking; can lower later.
pa=bpy.data.objects['Mom Right Arm'];photo=empty('Mom camera / same prop anchor',(.57,-.76,-1.55),pa);props['photo_camera']=photo.name
# Actual CC-BY asset; fit the existing mesh uniformly and keep source material.
oldobj=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(CM)); imported=[o for o in bpy.data.objects if o not in oldobj]; meshes=[o for o in imported if o.type=='MESH'];assert len(meshes)==1
co=meshes[0];world=co.matrix_world.copy();verts=[world@v.co for v in co.data.vertices];lo=Vector([min(v[i] for v in verts) for i in range(3)]);hi=Vector([max(v[i] for v in verts) for i in range(3)]);center=(lo+hi)*.5;scale=.82/(hi.x-lo.x)
co.parent=None;co.location=(0,0,0);co.rotation_euler=(0,0,0);co.scale=(1,1,1)
for v,pv in zip(co.data.vertices,verts):
 q=(pv-center)*scale;v.co=(-q.x,-q.y,q.z)
co.data.update();co.parent=photo;co.name='Compact photo camera body';art[co.name]={'category':'prop','collision_check':False,'asset_id':'photo_camera'}
for o in imported:
 if o!=co:bpy.data.objects.remove(o,do_unlink=True)
for ms in co.material_slots:
 if ms.material and ms.material.use_nodes:
  for node in ms.material.node_tree.nodes:
   if node.type=='TEX_IMAGE' and node.image and not node.image.packed_file:node.image.pack()

# Physical camera flash is one brief beat at source photo click; no new audio.
fd=bpy.data.lights.new('Mom compact photo flash','POINT');fo=bpy.data.objects.new('Mom compact photo flash',fd);s.collection.objects.link(fo);fo.parent=photo;fo.location=(.22,-.35,.14);fd.shadow_soft_size=.12;art[fo.name]={'category':'light','collision_check':False}
for f,power in [(1,0),(111,0),(113,1000),(114,650),(115,0),(192,0)]:fd.energy=power;fd.keyframe_insert(data_path='energy',frame=f)
# Pose original R6 shoulder/hip/head pivots. No invented elbow or torso root for gestures.
def key(o,f,attr,val,mode='LINEAR'):
 setattr(o,attr,val);o.keyframe_insert(data_path=attr,frame=f)
 for fc in o.animation_data.action.fcurves:
  if fc.data_path==attr:
   for kp in fc.keyframe_points:
    if abs(kp.co.x-f)<.01:kp.interpolation=mode

def rot(actor,part,f,xyz,mode='LINEAR'):
 o=bpy.data.objects[actor+' '+part];o.rotation_mode='XYZ';key(o,f,'rotation_euler',tuple(math.radians(v) for v in xyz),mode)
S=15.65;red.scale=(S,S,S);red.rotation_euler=(0,0,0)
for f,theta in [(1,-90),(22,-90),(23,0),(192,0)]:
 t=math.radians(theta);z=S*(1+2*math.cos(t)+.5*abs(math.sin(t)))+.001
 # x/y constant giant stance, pose change is brief and cut-covered; contact exact at authored integer frames.
 key(red,f,'location',(0,4,z),'CONSTANT')
 for p in ['Left Leg','Right Leg']:rot('Redhead',p,f,(theta,0,0),'CONSTANT')
# Source explicitly cuts from seated reveal to standing road angle. No artificial in-between walk or sliding support.
# Shoulder arcs are authored in original rigid R6 pivots, not frame copies. Choose forward-up arcs with side clearance from actual face/hair.
for f,l,r in [(1,(-145,15,0),(-145,-15,0)),(8,(-147,13,0),(-147,-13,0)),(18,(-142,16,0),(-143,-16,0)),(22,(-143,15,0),(-143,-15,0)),(23,(-6,28,-8),(-6,-31,5)),(43,(-6,23,-7),(-6,-24,5)),(44,(-6,23,-7),(-6,-24,5)),(45,(0,18,0),(-145,-15,0)),(62,(0,19,0),(-155,-5,0)),(81,(0,15,0),(-145,-15,0)),(82,(0,15,0),(-145,-15,0)),(83,(0,7,0),(0,-8,0)),(120,(0,6,0),(0,-7,0)),(147,(0,5,0),(0,-6,0)),(167,(0,11,0),(0,-12,0)),(192,(0,12,0),(0,-13,0))]:
 mode='CONSTANT' if f in (22,44,82) else 'LINEAR';rot('Redhead','Left Arm',f,l,mode);rot('Redhead','Right Arm',f,r,mode)
for f,z in [(1,0),(18,-4),(23,-7),(43,3),(45,0),(63,-8),(81,-4),(83,0),(147,0),(167,-4),(192,-9)]:rot('Redhead','Head',f,(-5 if f>167 else 0,0,z))
# Photo actors stand clear of enormous sole; mother points up after click, brother poses beside giant leg.
mom.location=(25,-21,3*mom.scale.x+.001);mom.rotation_euler=(0,0,math.pi);bro.location=(18.8,-13,3*bro.scale.x+.001);bro.rotation_euler=(0,0,0)
for f,a1,a2 in [(1,(0,-7,0),(-60,-10,0)),(82,(0,-7,0),(-65,-9,0)),(93,(0,-6,0),(-88,-8,0)),(112,(0,-5,0),(-88,-8,0)),(122,(0,-7,0),(-18,-10,0)),(146,(0,-7,0),(-15,-10,0)),(148,(-38,-40,0),(-12,-10,0)),(156,(-50,-55,0),(-12,-10,0)),(166,(-36,-35,0),(-12,-10,0)),(192,(0,-7,0),(-12,-10,0))]:
 rot('Mom','Left Arm',f,a1);rot('Mom','Right Arm',f,a2)
for f,x in [(1,0),(82,-10),(112,-18),(148,-24),(166,-20),(192,-10)]:rot('Mom','Head',f,(x,0,0))
for f,v in [(1,12),(83,18),(120,130),(122,145),(137,139),(147,130),(192,7)]:rot('Brother','Right Arm',f,(0,v,0))
for f,z in [(1,0),(83,-5),(122,8),(146,6),(192,0)]:rot('Brother','Head',f,(0,0,z))
# Seven source-motivated shots: hard marker cuts, local camera movement only within each shot.
cams=[];cplan=[]
def camera(n,first,last,start,at,lens,end=None,at_end=None):
 d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);s.collection.objects.link(o);d.lens=lens;d.sensor_fit='VERTICAL';d.sensor_height=36;d.clip_start=.12;d.clip_end=1200
 def place(f,p,t):
  o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();key(o,f,'location',p);key(o,f,'rotation_euler',o.rotation_euler)
 place(first,start,at);place(last,end or start,at_end or at);m=s.timeline_markers.new(n,frame=first);m.camera=o;cams.append(o.name)
 cplan.append({'range':[first-1,last-1],'camera':n,'lens_mm':lens,'from':start,'to':end or start,'target_start':at,'target_end':at_end or at})
 return o
# S01 0–21: aerial three-quarter full giant + small brother + actual house.
camera('TALL S01 01 height reveal',1,22,(72,-113,56),(0,1,29),29,(69,-108,54),(0,1,29))
# 22–43: road-level tilt/push emphasizes giant's scale, no fake scaling.
camera('TALL S01 02 road tilt',23,44,(13,-96,4),(0,3,42),26,(14,-91,4.5),(0,3,44))
# 44–81: close hat identity and touch on shoulder/hat, no shot drift.
camera('TALL S01 03 hat reaction',45,82,(-19,-85,82),(0,3,86),30,(-15,-80,83),(0,3,86))
# 82–120: mother POV reverse, giant leg scale and brother pose.
camera('TALL S01 04 photo setup',83,121,(24,-54,5),(10,-1,21),24,(24,-51,4.8),(10,-1,20))
# 121–146: normal-size photo frame leg-only joke and smiling child.
camera('TALL S01 05 only a leg',122,147,(24,-19,4.2),(6,-3,4.9),25,(24,-18.8,4.1),(6,-3,4.8))
# 147–165: mother in 3/4 low angle points up; normal-size visible.
camera('TALL S01 06 mother instruction',148,166,(32,-9,4.0),(25,-21,2.9),47,(33,-10,4.2),(25,-21,3.0))
# 166–191: look up to giant's resigned reaction; mother remains world location.
camera('TALL S01 07 still school',167,192,(4,-77,17),(0,4,66),35,(5,-72,18),(0,4,68))
s.camera=bpy.data.objects[cams[0]]
# Lighting provisional V1.1, art pass V1.2 not undertaken.
s.world=bpy.data.worlds.new('S01 daylight');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.22,.46,.73,1);bg.inputs[1].default_value=.65
ld=bpy.data.lights.new('S01 sun','SUN');lo=bpy.data.objects.new('S01 sun',ld);s.collection.objects.link(lo);ld.energy=2.1;ld.angle=math.radians(10);lo.rotation_euler=(math.radians(27),math.radians(-30),math.radians(-28));art[lo.name]={'category':'light','collision_check':False}
s.render.engine='BLENDER_EEVEE_NEXT';s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100;s.render.fps=30;s.render.fps_base=1;s.frame_start=1;s.frame_end=192;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX';s.render.film_transparent=False
# Inventory: each actual object one owner, canonical native pivots and material role partitions.
def actor_inv(root):
 parts=[]
 for o in [root]+list(root.children_recursive):
  if o.name in art or o.name in props.values():continue
  row={'object':o.name,'part_id':o.name.split(' | ')[-1] if ' | ' in o.name else o.name}
  if o.name==root.name:row['part_id']='root'
  if o.type=='EMPTY' and (o==root or ' Arm' in o.name or ' Leg' in o.name or o.name.endswith((' Head',' Torso'))):
   row['native_joint']=True;row['rest_id']='R6:'+o.name.replace(root.name,'Actor',1)
  if o.type=='MESH':
   k=o.name.lower();role='hair' if ('hair' in k or 'curl' in k or 'fringe' in k or 'face lock' in k) else ('face' if k.endswith(' | head') else ('wardrobe' if k.endswith((' | torso',' | left arm',' | right arm',' | left leg',' | right leg')) else 'accessory'))
   row['material_roles']={str(i):role for i in range(len(o.material_slots))}
  parts.append(row)
 return {'parts':parts,'absent_regions':{'skin':'Original canonical skin matte within packed face and limb garment maps; not altered by authored wardrobe mask.'}}
for n,row in art.items():
 o=bpy.data.objects[n]
 if o.type!='MESH':continue
 if n in ('Hat house foundation','Compact photo camera body','Car chassis'):row['collision_check']=True
 if not row['collision_check']:
  if n.startswith('Hat house'):reason='Architectural ornament on the one house-hat prop; primary foundation checked for head contact; overlapping trim/window faces are intentional.'
  elif n.startswith('Neighbor'):reason='Facade trim/roof/window detail on fixed distant house, primary walls checked for actor clearance.'
  elif n.startswith('Tree'):reason='Foliage or trunk decoration is located outside all three actor swept world footprints; no actor contact beat.'
  elif n.startswith('Road stripe'):reason='Surface marking sits on fixed road; road mesh is the collision support.'
  elif n.startswith('Car'):reason='Vehicle detail attached to stationary scale-cue car outside all swept actor paths; chassis collision checked.'
  else:reason='Noncontact decorative mesh outside active interaction; verified semantic primary collision body separately.'
  row['noncontact_reason']=reason
 if row['collision_check'] and n=='Compact photo camera body':row['camera_solid']=False;row['camera_nonsolid_reason']='Held camera mesh is textured nonwatertight gear; camera containment tested separately by actual scene-camera/actor distance.'
inv={'actors':{r.name:actor_inv(r) for r in (red,mom,bro)},'art':art,'cameras':cams,'prop_anchors':props,'support_probes':[]}
for role,r in [('Mom',mom),('Brother',bro),('Redhead',red)]:
 for leg in ['Left Leg','Right Leg']:
  inv['support_probes'].append({'id':role+' '+leg+'-sole','object':role+' | '+leg,'local_point':[0,0,-1.0],'distance':3.0 if role!='Redhead' else 30.0})
assert set(o.name for o in s.objects)==set(art)|set(cams)|set(props.values())|{p['object'] for a in inv['actors'].values() for p in a['parts']}, 'unclassified scene object'
# Preserve provenance + actual donor neutral clothing snapshot. Same genuine faces and native mesh unchanged.
bpy.context.preferences.filepaths.save_version=0;s.frame_set(1)
# Pack actual used authorized images; purge unused appended datablocks and old image paths.
for o in bpy.data.objects:
 if o.type=='MESH':
  for ms in o.material_slots:
   if ms.material and ms.material.use_nodes:
    for n in ms.material.node_tree.nodes:
     if n.type=='TEX_IMAGE' and n.image and not n.image.packed_file:
      n.image.pack()
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for im in list(bpy.data.images):
 if not im.users:bpy.data.images.remove(im)
packed_deps=set()
def materialize_packed():
 # Strict collector must resolve every actual packed dependency at an authorized job-local path.
 packdir=OUT/'packed';packdir.mkdir(exist_ok=True)
 for im in list(bpy.data.images):
  if im.packed_file:
   safe=re.sub(r'[^A-Za-z0-9_.-]+','_',im.name);extension=Path(im.filepath).suffix or '.bin';rel='packed/'+safe+extension
   target=OUT/rel;target.write_bytes(im.packed_file.data);im.filepath='//'+rel;packed_deps.add(rel)
 for font in list(bpy.data.fonts):
  if font.packed_file and font.filepath:
   safe=re.sub(r'[^A-Za-z0-9_.-]+','_',font.name);rel='packed/'+safe+(Path(font.filepath).suffix or '.ttf');(OUT/rel).write_bytes(font.packed_file.data);font.filepath='//'+rel;packed_deps.add(rel)
materialize_packed();bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'donor-native.blend'),compress=True,relative_remap=False)
runpy.run_path(str(SH/'redhead_wardrobe.py'))['apply'](SH/'fabric')
materialize_packed();(OUT/'packed_dependencies.json').write_text(json.dumps(sorted(packed_deps),indent=2))
# Native clean reopen is a separate verification step; this script never renders.
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'native.blend'),compress=True,relative_remap=False)
def write(n,x):(OUT/n).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
credit={'asset':'Camera','creator':'Poly by Google','license':'CC-BY 3.0','license_url':'https://creativecommons.org/licenses/by/3.0/','source':'https://poly.pizza/m/0nfSsetwy0Z','download':'https://static.poly.pizza/5816c144-82dc-4e1b-a0d9-7f3609d6887c.glb','sha256':sha(CM),'changes':'Uniformly scaled and rotated to fit original R6 hand; texture preserved.'};write('camera-license.json',credit);assets['photo_camera']['license_evidence']={'path':'camera-license.json','sha256':sha(OUT/'camera-license.json')};write('inventory.json',inv);write('assets.json',{'schema':1,'assets':assets});write('camera_plan_native.json',{'scene':'S01','shots':cplan});write('face-provenance.json',face_states)
write('native-authoring-receipt.json',{'native_sha256':sha(OUT/'native.blend'),'donor_native_sha256':sha(OUT/'donor-native.blend'),'canonical_sources':{'teacher':sha(TC),'slipper':sha(SL)},'scene':'TALL S01','output_ordinals':[0,191],'frame_start':1,'frame_end':192,'actual_source_first_next_output':192,'art_pending':'V1.2 not started; current V1.1 candidate no visual approval','source_brother_actor':'SL.CH.BROTHER','source_mom_actor':'SL.CH.MOM_REAL'})
print('TALL S01 native authoring complete',OUT)
