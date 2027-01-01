"""PARKING S01 direct V1.1 scene, source output ordinals 0..146 (30 fps). No rendering.
Usage: blender -b --disable-autoexec --python build_scene.py -- --shared ../shared --dad ../DAD/Dad-Tank-V2.blend --out job/scene.blend
"""
import bpy as B, math, sys, json, argparse, runpy, hashlib, numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from bpy_extras.object_utils import world_to_camera_view
P=argparse.ArgumentParser(); P.add_argument('--shared',type=Path,required=True);P.add_argument('--dad',type=Path,required=True);P.add_argument('--out',type=Path,required=True);P.add_argument('--donor-only',action='store_true')
a=P.parse_args(sys.argv[sys.argv.index('--')+1:]); shared=a.shared.resolve(); out=a.out.resolve();out.parent.mkdir(parents=True,exist_ok=True)
B.ops.wm.read_factory_settings(use_empty=True); S=B.context.scene; S.render.engine='BLENDER_EEVEE_NEXT';S.render.resolution_x=1080;S.render.resolution_y=1920;S.render.resolution_percentage=100;S.render.fps=30;S.render.fps_base=1;S.frame_start=1;S.frame_end=147;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.film_transparent=False;S.render.filepath='//witness.png';S.view_settings.view_transform='Standard';S.view_settings.look='None';S.world=B.data.worlds.new('Parking daylight');S.world.color=(.35,.55,.76)
S.world.use_nodes=True;bg=S.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(0.30,0.63,0.90,1);bg.inputs['Strength'].default_value=.55
S.render.engine='BLENDER_EEVEE_NEXT'; B.context.preferences.filepaths.save_version=0
# Append actual locked donor collections (all native components retained), never old scene set.
with B.data.libraries.load(str(shared/'Teacher_C6_EDITABLE.blend'),link=False) as (src,dst):
    req=['TCH-REDHEAD','TCH-BLOND-WHITE'];assert all(x in src.collections for x in req);dst.collections=req
for c in dst.collections:S.collection.children.link(c)
misc=next((shared/'panel').rglob('Misc'))
runpy.run_path(str(shared/'relink_project_misc.py'))['restore'](misc)
# canonical Redhead outfit from current pinned astra/pa10 wardrobe recipe, unchanged native pivots, face, hair, proportions.
def mcolor(name,rgb,rough=.58):
 m=B.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*rgb,1);b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=m.diffuse_color;b.inputs['Roughness'].default_value=rough;return m
def col(hex):return tuple((int(hex[i:i+2],16)/255)**2.2 for i in (0,2,4))
if not a.donor_only:runpy.run_path(str(shared/'redhead_wardrobe.py'))['apply'](shared/'fabric')
jax=B.data.objects['Redhead']; assert abs(jax.scale.x-.87)<1e-5
# Baby sister absent from current approved cast index: derive new source-observed tiny actor from original R6 stock donor;
# keep mesh topology, six joint/pivot matrices, head UV, original face panel. Identity differs from BlondWhite adult pupil.
# This is a new candidate requiring independent QA, not claimed approved baby donor.
child=B.data.objects['BlondWhite']; cc=B.data.collections['TCH-BLOND-WHITE']; cc.name='PARKING-BABY-SISTER-NEW';child['canonical_template']='TCH-BLOND-WHITE stock R6; new observed baby appearance, not same identity'; child['family_role']='other';
for ob in list(cc.objects):ob.name=ob.name.replace('BlondWhite','BabySister');
child=B.data.objects['BabySister'];child.scale=(.43,)*3
# Recolor only baby's known skin regions. Actual authoritative Misc#25 alpha composited onto blue skin; original UV unchanged.
blue=col('cbecff'); b_head=B.data.objects['BabySister | Head']; mm=b_head.active_material.copy();mm.name='BabySister source blue face on original Misc25'; b_head.material_slots[0].link='OBJECT';b_head.material_slots[0].material=mm
src=B.data.images.load(str(misc/'texture.0025.png'),check_existing=False);src.scale(384,384);px=np.empty(384*384*4,dtype=np.float32);src.pixels.foreach_get(px);px=px.reshape((-1,4));alpha=px[:,3:4];px[:,:3]=px[:,:3]*alpha+np.asarray(blue,dtype=np.float32)*(1-alpha);px[:,3]=1
im=B.data.images.new('BabySister genuine Misc 25 source blue',384,384,float_buffer=True);im.pixels.foreach_set(px.ravel());im.update();im.pack();B.data.images.remove(src)
for n in mm.node_tree.nodes:
 if n.type=='TEX_IMAGE':n.image=im
mm.diffuse_color=(*blue,1)
# Distinct source-observed white bangs; the stock donor hair is a native accessory, white colour separate from skin.
hair=B.data.objects['BabySister hair'];hair.material_slots[0].link='OBJECT';hair.material_slots[0].material=mcolor('BabySister white hair',col('e7f7ff'),.7)
# Source black baby shirt and pale blue hands; separate dedicated wardrobe texture/material regions.
black=mcolor('BabySister black top',col('111720'),.83);pants=mcolor('BabySister dark pants',col('202333'),.82);skin=mcolor('BabySister pale blue exposed skin',blue,.65)
for role in ('Torso','Left Arm','Right Arm','Left Leg','Right Leg'):
 ob=B.data.objects['BabySister | '+role];ob.material_slots[0].link='OBJECT';ob.material_slots[0].material=black if 'Leg' not in role else pants
 if 'Arm' in role:
  ob.data=ob.data.copy();ob.data.materials.append(skin)
  mn=min(v.co.z for v in ob.data.vertices);mx=max(v.co.z for v in ob.data.vertices)
  for p in ob.data.polygons:
   zz=sum(ob.data.vertices[i].co.z for i in p.vertices)/len(p.vertices)
   if zz<mn+.22*(mx-mn):p.material_index=1
# Actual Dad original full rigid armature and all native children, no imported scenery.
with B.data.libraries.load(str(a.dad.resolve()),link=False) as (src,dst):dst.objects=[n for n in src.objects if n!='Portrait' and not n.startswith('Camera') and not n.startswith('Light')]
dc=B.data.collections.new('PARKING canonical Dad');S.collection.children.link(dc)
for o in dst.objects:
 if o is not None and o.name not in S.objects:dc.objects.link(o)
dad=B.data.objects['DAD | R6'];dad.animation_data_clear();assert abs(dad.scale.x-1.39)<1e-4
for pb in dad.pose.bones:pb.matrix_basis=Matrix.Identity(4);pb.rotation_mode='QUATERNION'
dad['Face']=2
def actor_inventory():
 actors={}
 for role,c in [('Redhead',B.data.collections['TCH-REDHEAD']),('BabySister',cc),('Dad',dc)]:
  parts=[]
  for o in c.objects:
   p={'object':o.name,'part_id':o.name}
   if o.type=='EMPTY' and o.parent and (o.name.startswith('Redhead ') or o.name.startswith('BabySister ')):
    p['native_joint']=True;p['rest_id']=o.name.split(' ',1)[1]
   if o.type=='MESH':
    n=o.name.lower();mroles={}
    for slot in range(len(o.material_slots)):
     if 'hair' in n:mr='hair'
     elif 'head' in n:mr='face'
     elif role=='Dad':mr='wardrobe' if ('stringer' in n or 'leg | sculpt' in n) else ('skin' if 'sculpt' in n else 'face')
     elif role=='BabySister' and 'arm' in n and slot==1:mr='skin'
     else:mr='wardrobe'
     mroles[str(slot)]=mr
    p['material_roles']=mroles
   parts.append(p)
  actors[role]={'parts':parts,'absent_regions':({'skin':'Head texture region combines skin+genuine face; arm sleeve skin masked in canonical shader, no standalone skin slot'} if role=='Redhead' else {})}
 return actors
if a.donor_only:
 # Actual neutral canonical donors, created by same native import and authorized source-derived baby asset prep;
 # Redhead remains original stock wardrobe for genuine before/after new_design evidence.
 # Only donor identity snapshot, no production render or proxy scene.
 jax.location=(0,0,3*jax.scale.x);child.location=(7,0,3*child.scale.x);dad.location=(-7,0,float(dad['floor_offset']));
 jax.rotation_euler=(0,0,0);child.rotation_euler=(0,0,0);dad.rotation_euler=(0,0,0)
 S.frame_start=1;S.frame_end=1;S.frame_set(1)
 c=B.data.cameras.new('Donor neutral camera');cam=B.data.objects.new(c.name,c);S.collection.objects.link(cam);S.camera=cam;cam.location=(0,-25,5);cam.rotation_euler=(Vector((0,0,4))-cam.location).to_track_quat('-Z','Y').to_euler();
 inv={'actors':actor_inventory(),'art':{},'cameras':[cam.name],'prop_anchors':{},'support_probes':[]};(out.parent/'inventory.json').write_text(json.dumps(inv,indent=2))
 spec={'schema':1,'episode':'PARKING','scene':'S01-donor-neutral','stage':'donor','output_ordinals':[0,0],'blender_first_frame':1,'resolution':[1080,1920],'engine':'BLENDER_EEVEE_NEXT','native_blend':out.name,'inventory':'inventory.json','dependencies':['inventory.json']};(out.parent/'spec.json').write_text(json.dumps(spec,indent=2))
 B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(out),compress=True);print('ACTUAL DONOR NATIVE',out,len(S.objects));raise SystemExit(0)
# Geometry primitives (direct story-specific set and car), no map import.
art={}; actor_objs=set([o.name for o in cc.objects]+[o.name for o in B.data.collections['TCH-REDHEAD'].objects]+[o.name for o in dc.objects]);
M={n:mcolor(n,col(h),r) for n,h,r in [('asphalt','536572',.96),('concrete','cbd6d8',.91),('curb','e8edf0',.8),('grass','65a75a',.87),('pink','ed4baf',.3),('pink_seat','8f315c',.56),('white_roof','f3f4fa',.34),('black_rubber','171c25',.8),('hub','ad3955',.35),('amber','ffc75c',.42),('car_white','f1f5ff',.38),('car_glass','344f70',.25),('metal','8a9aab',.38),('shop_wall','d4e5df',.83),('banner_green','438568',.68),('banner_blue','2b5f9b',.68),('banner_red','bc4e4c',.68),('window','386579',.36),('mark','e6e9da',.78),('leaf','53875f',.85),('bark','795b47',.85),('ink','152237',.54),('eye_white','f7fafc',.3),('eye_black','111923',.33),('wheel_red','e6424b',.42)]}
def reg(o,category,asset,check=False):art[o.name]={'category':category,'asset_id':asset,'collision_check':check};return o
def box(n,loc,dim,m,parent=None,b=.05,cat='set',asset='parking_environment',check=False):
 B.ops.mesh.primitive_cube_add(size=1);o=B.context.object;o.name=n;o.dimensions=dim;B.ops.object.transform_apply(location=False,rotation=False,scale=True);o.parent=parent;o.location=loc;o.data.materials.append(M[m] if isinstance(m,str) else m)
 if b:be=o.modifiers.new('soft molded edge','BEVEL');be.width=b;be.segments=3;o.modifiers.new('weighted normals','WEIGHTED_NORMAL')
 return reg(o,cat,asset,check)
def sphere(n,loc,scale,m,parent=None,cat='prop',asset='pink_rideon'):
 B.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=1);o=B.context.object;o.name=n;o.parent=parent;o.location=loc;o.scale=scale;o.data.materials.append(M[m] if isinstance(m,str) else m)
 for p in o.data.polygons:p.use_smooth=True
 return reg(o,cat,asset)
def tube(n,p,q,r,m,parent=None,cat='prop',asset='pink_rideon'):
 a,b=Vector(p),Vector(q);B.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=(b-a).length);o=B.context.object;o.name=n;o.parent=parent;o.location=(a+b)/2;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();o.data.materials.append(M[m] if isinstance(m,str) else m)
 for p in o.data.polygons:p.use_smooth=True
 return reg(o,cat,asset)
def empty(n,parent=None):o=B.data.objects.new(n,None);S.collection.objects.link(o);o.parent=parent;return o
box('Continuous asphalt roadway',(3,6,-.15),(100,60,.30),'asphalt',b=0,check=True)
box('Walkway concrete',(3,-1.5,.12),(100,5,.24),'concrete',b=.04,check=True)
box('Curb white edge',(3,-4.05,.13),(100,.20,.26),'curb',b=.025,check=True)
box('Grass verge',(3,2.1,.07),(100,2.2,.14),'grass',b=.04,check=True)
# Real direct set foundations shown in S01 only; V1.2 is permitted art-only enrichment later.
box('Strip mall main mass',(8,22,3),(72,7,6),'shop_wall',b=.10)
for j,(name,m) in enumerate([('Pharmacy','banner_green'),('Market','banner_blue'),('Pizza Cafe','banner_red'),('Laundry','banner_blue')]):
 x=-19+j*17.8;box(f'Shop band {name}',(x,18.43,4.90),(16.4,.20,.9),m,b=.03)
 for k in range(3):box(f'{name} window {k}',(x-5+k*5,18.39,2.2),(3.8,.16,3.4),'window',b=.025)
 # neutral storefront graphic: label store in source English scenery, not audience dialogue. Text curve.
 c=B.data.curves.new(name,'FONT');c.body=name.upper();c.align_x='CENTER';c.align_y='CENTER';c.size=.55;c.extrude=.007;o=B.data.objects.new('Store lettering '+name,c);S.collection.objects.link(o);o.location=(x,18.29,4.91);o.rotation_euler=(math.pi/2,0,0);c.materials.append(M['car_white']);reg(o,'set','parking_environment')
# Full lot from actual establishing view; stylized vehicle silhouettes, distinct paint, open circulation lane.
for i,h in enumerate(['5e80ad','bd5d64','52796b','889dc1','d0dce3','635b91','45939c','d8ac59']):
 paint=mcolor('Lot paint '+str(i),col(h),.32)
 for row in (0,1):
  x=-13+i*5.0+(row*.8);y=8.5+row*6.1
  root=empty(f'Parked compact {row}-{i}');root.location=(x,y,.0);reg(root,'prop','parked_compact')
  box(f'Compact {row}-{i} body',(0,0,.68),(2.8,4.5,.74),paint,root,.23,'prop','parked_compact');box(f'Compact {row}-{i} cabin',(0,.10,1.22),(2.35,2.45,.88),'car_glass',root,.20,'prop','parked_compact');box(f'Compact {row}-{i} roof',(0,.10,1.66),(2.38,2.42,.14),paint,root,.10,'prop','parked_compact')
  for s in (-1,1):
   for yy in(-1.45,1.45):tube(f'Compact wheel {row}-{i}-{s}-{yy}',(s*1.30,yy,.39),(s*1.51,yy,.39),.40,'black_rubber',root,'prop','parked_compact')
for x in range(-16,27,5):box('Parking stripe '+str(x),(x,11.3,.013),(.12,12.5,.025),'mark',b=0)
# Context trees and lampposts kept behind sidewalk.
for i,x in enumerate((-18,0,20,36)):
 tube('Verge tree trunk '+str(i),(x,4.7,.05),(x,4.7,3.3),.18,'bark',None,'set','parking_environment');sphere('Verge tree canopy '+str(i),(x,4.7,4.1),(1.1,1.0,1.3),'leaf',None,'set','parking_environment')
for i,x in enumerate((-8,12,32)):
 tube('Lot lamp pole '+str(i),(x,5.3,.0),(x,5.3,7.3),.07,'ink',None,'set','parking_environment');box('Lot lamp shade '+str(i),(x,5.3,7.3),(.34,.34,.34),'amber',b=.06)
# Car semantic anchor; local forward -Y. Rounded tub with real open seated cavity, not opaque block around baby.
car=empty('Baby pink ride-on | semantic anchor');art[car.name]={'category':'prop','asset_id':'pink_rideon','collision_check':False};car.rotation_euler.z=math.pi/2
# bottom, side door sills, backrest, rounded tapered nose. Mesh sizes allow child leg/torso clearance.
box('Ride-on molded floor',(0,.08,.27),(1.94,2.50,.20),'pink',car,.12,'prop','pink_rideon');box('Ride-on front hood',(0,-1.07,.91),(2.02,.90,.80),'pink',car,.24,'prop','pink_rideon');box('Ride-on rear shell',(0,1.0,.89),(1.93,.61,.95),'pink',car,.19,'prop','pink_rideon')
for s in (-1,1):box('Ride-on side sill '+str(s),(s*.91,.07,.81),(.23,1.54,.63),'pink',car,.10,'prop','pink_rideon')
box('Ride-on seat cushion',(0,.52,.695),(1.42,.60,.23),'pink_seat',car,.12,'prop','pink_rideon');box('Ride-on seat back',(0,.79,1.10),(1.38,.18,.70),'pink_seat',car,.08,'prop','pink_rideon')
for s in(-1,1):
 tube('Roof front pillar '+str(s),(s*.92,-.95,1.04),(s*.88,-.70,2.63),.105,'white_roof',car)
 tube('Roof rear pillar '+str(s),(s*.91,.91,1.06),(s*.88,.70,2.63),.14,'white_roof',car)
box('Ride-on rounded canopy',(0,.02,2.64),(2.08,1.88,.28),'white_roof',car,.14,'prop','pink_rideon')
for s in (-1,1):
 sphere('Car white eye '+str(s),(s*.23,-1.43,1.34),(.22,.16,.33),'eye_white',car);sphere('Car pupil '+str(s),(s*.23,-1.56,1.35),(.103,.06,.19),'eye_black',car);box('Car orange corner lamp '+str(s),(s*.79,-1.42,.85),(.27,.105,.25),'amber',car,.035,'prop','pink_rideon')
# Euler wheel pivots rotate around local X as car travels -Y.
wheels=[]
for side in (-1,1):
 for yy in (-1.02,1.0):
  pivot=empty(f'Wheel axle {side} {yy}',car);pivot.location=(side*1.01,yy,.31);art[pivot.name]={'category':'prop','asset_id':'pink_rideon','collision_check':False};wheels.append(pivot)
  tube('Black wheel '+str(side)+' '+str(yy),(-.17,0,0),(.17,0,0),.31,'black_rubber',pivot);tube('Wheel red hub '+str(side)+' '+str(yy),(side*.17,0,0),(side*.185,0,0),.09,'hub',pivot)
# Steering wheel actual held location; rim modeled torus, axle connected to floor/hood.
tube('Steering column',(0,-.66,.98),(0,-.35,1.46),.075,'metal',car)
B.ops.mesh.primitive_torus_add(major_radius=.33,minor_radius=.055,major_segments=32,minor_segments=12);wheel=B.context.object;wheel.name='Steering rim';wheel.parent=car;wheel.location=(0,-.35,1.49);wheel.rotation_euler.x=math.radians(35);wheel.data.materials.append(M['ink']);reg(wheel,'prop','pink_rideon')
sphere('Red horn button',(0,-.38,1.55),(.11,.10,.11),'wheel_red',car)
# Attach child to same moving semantic anchor; real original R6 sitting rotation, legs forward, arms reach steering.
child.parent=car;child.location=(0,.31,1.24);child.rotation_euler=(0,0,0)
for side,sign in [('Left',-1),('Right',1)]:
 leg=B.data.objects['BabySister '+side+' Leg'];leg.rotation_euler.x=math.radians(-76)
 arm=B.data.objects['BabySister '+side+' Arm'];source_vec=Vector((sign*.5,0,-1.5));target_vec=Vector((sign*.34,-.35,1.49))-(child.location+arm.location*child.scale.x);arm.rotation_euler=source_vec.rotation_difference(target_vec).to_euler('XYZ')
# Lighting is faithful bright daytime cartoon, not moody realism.
B.ops.object.light_add(type='SUN',location=(0,0,10));sun=B.context.object;sun.name='Morning sunlight';sun.rotation_euler=(.65,-.40,-.35);sun.data.energy=2.2;sun.data.angle=.12;art[sun.name]={'category':'light','collision_check':False}
B.ops.object.light_add(type='AREA',location=(0,-10,16));f=B.context.object;f.name='Sky fill';f.data.energy=1500;f.data.shape='DISK';f.data.size=18;f.rotation_euler=(Vector((4,0,2))-f.location).to_track_quat('-Z','Y').to_euler();art[f.name]={'category':'light','collision_check':False}
# Every frame is a continuous world-space walk/travel, camera transforms independent and cut exactly to source mapping.
def key(o,path,fr):o.keyframe_insert(data_path=path,frame=fr)
def rot_q(pb,angle,axis='X'):pb.rotation_quaternion=Quaternion(Vector((1,0,0) if axis=='X' else (0,0,1)),angle)
def bottom(o):
 M=np.asarray(o.matrix_world);return float(np.min(leg_verts[o.name] @ M[2,:3]+M[2,3]))
def distal(o):
 vs=[Vector(v) for v in o.bound_box];mz=min(p.z for p in vs);vs=[v for v in vs if abs(v.z-mz)<1e-5];return o.matrix_world@(sum(vs,Vector())/len(vs))
# Actual rest-mesh coordinates; update only original animated joints, never length/scale.
legnames=['Redhead | Left Leg','Redhead | Right Leg','Left Leg | sculpt','Right Leg | sculpt']
leg_verts={}
for n in legnames:
 o=B.data.objects[n];v=np.empty(len(o.data.vertices)*3,dtype=np.float32);o.data.vertices.foreach_get('co',v);leg_verts[n]=v.reshape((-1,3))
jaxj={j:B.data.objects['Redhead '+j] for j in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')}
rest_leg_pos={s:jaxj[s+' Leg'].location.copy() for s in ('Left','Right')}
# Dad's sculpt extends beyond bone-tail; calibrate actual rigid distal point under native rotation, not guessed lengths.
dad.location=(0,0,float(dad['floor_offset']));dad.rotation_euler=(0,0,math.pi/2)
coeff={};dad_neutral_y={}
for side in ('Left','Right'):
 p=dad.pose.bones[side+' Leg'];m=B.data.objects[side+' Leg | sculpt'];xs=[]
 for ang in (0,.12,-.12):
  rot_q(p,ang);B.context.view_layer.update();xs.append(distal(m).x)
  if ang==0:dad_neutral_y[side]=distal(m).y
 x0,xp,xm=xs;coeff[side]=((xp-xm)/(2*math.sin(.12)),((xp+xm)/2-x0)/(math.cos(.12)-1));rot_q(p,0)
# Fixed 0.85s cycle, walking 2.65 world units/sec. Alternating stance anchor stays world-fixed.
def gait(t,offset):
 q=(t/.85+offset)%1;step=2.65*.85
 if q<.5:dx=step*(.25-q);lift=0.;stance=True
 else:
  u=(q-.5)*2;ease=u*u*(3-2*u);dx=step*(-.25+.5*ease);lift=math.sin(math.pi*u);stance=False
 return dx,lift,stance
for i in range(147):
 fr=i+1;t=i/30;distance=2.65*t;S.frame_set(fr)
 car.location=(distance,-2.20,.24);key(car,'location',fr);key(car,'rotation_euler',fr)
 for wp in wheels:wp.rotation_euler.x=distance/.31;key(wp,'rotation_euler',fr)
 phase=2*math.pi*t/.85
 # Mild alternating pelvis roll provides real swing clearance without new knee/ankle control.
 jax.location=(distance-1.30,.35,2.85);jax.rotation_euler=(0,-.12*math.sin(phase),math.pi/2);key(jax,'rotation_euler',fr)
 gj={}
 for sign,side in ((-1,'Left'),(1,'Right')):
  dx,lift,stance=gait(t,.5 if sign==1 else 0);gj[side]=(lift,stance);j=jaxj[side+' Leg'];j.location=rest_leg_pos[side];j.rotation_euler.x=-math.asin(max(-.92,min(.92,dx/(2*.87))))
  jaxj[side+' Arm'].rotation_euler.x=-sign*.28*math.sin(phase)+(-.13 if i<25 else 0);jaxj[side+' Arm'].rotation_euler.y=sign*.06
  key(j,'rotation_euler',fr);key(jaxj[side+' Arm'],'rotation_euler',fr)
 jaxj['Head'].rotation_euler=(0,.035,-.18 if i<25 else .03*math.sin(phase));key(jaxj['Head'],'rotation_euler',fr)
 B.context.view_layer.update();stance=next(side for side,(lift,s) in gj.items() if s);swing=next(side for side,(lift,s) in gj.items() if not s)
 # Root compensates lateral pelvis roll against exact planted sole; no lateral sliding.
 planted=B.data.objects['Redhead | '+stance+' Leg'];target_y=.35+(-.5 if stance=='Left' else .5)*jax.scale.x;jax.location.y += target_y-distal(planted).y
 B.context.view_layer.update();jax.location.z+=.24-bottom(planted);B.context.view_layer.update()
 # R6 has no knees. Small native hip-control vertical offset only where required to avoid toe scrape, no scaling or new articulation.
 target=.145*gj[swing][0];actual=bottom(B.data.objects['Redhead | '+swing+' Leg'])-.24;correction=max(0.,target-actual)
 if correction>0:jaxj[swing+' Leg'].location=rest_leg_pos[swing]+jax.matrix_world.to_3x3().inverted()@Vector((0,0,correction))
 for side in ('Left','Right'):key(jaxj[side+' Leg'],'location',fr)
 key(jax,'location',fr)
 dp=phase+2*math.pi*.14;dad.location=(distance-3.75,2.1,float(dad['floor_offset']));dad.rotation_euler=(0,-.082*math.sin(dp),math.pi/2);key(dad,'rotation_euler',fr);gd={}
 for sign,side in ((-1,'Left'),(1,'Right')):
  p=dad.pose.bones[side+' Leg'];p.location=(0,0,0);dx,lift,stance=gait(t,(.5 if sign==1 else 0)+.14);gd[side]=(lift,stance);A,C=coeff[side];ang=dx/A
  for _ in range(5):ang-=(A*math.sin(ang)+C*(math.cos(ang)-1)-dx)/(A*math.cos(ang)-C*math.sin(ang))
  rot_q(p,ang);key(p,'rotation_quaternion',fr)
  p=dad.pose.bones[side+' Arm'];p.rotation_quaternion=Quaternion((1,0,0),-sign*.20*math.sin(dp))@Quaternion((0,0,1),-sign*.18);key(p,'rotation_quaternion',fr)
 hp=dad.pose.bones['Head'];hp.rotation_quaternion=Quaternion((0,1,0),.04*math.sin(dp));key(hp,'rotation_quaternion',fr)
 B.context.view_layer.update();stance=next(side for side,(lift,s) in gd.items() if s);swing=next(side for side,(lift,s) in gd.items() if not s)
 planted=B.data.objects[stance+' Leg | sculpt'];dad.location.y += 2.1+dad_neutral_y[stance]-distal(planted).y
 B.context.view_layer.update();dad.location.z+=.14-bottom(planted);B.context.view_layer.update()
 target=.20*gd[swing][0];actual=bottom(B.data.objects[swing+' Leg | sculpt'])-.14;correction=max(0.,target-actual)
 if correction>0:dad.pose.bones[swing+' Leg'].location.y-=correction/(dad.scale.x*math.cos(dad.rotation_euler.y))
 for side in ('Left','Right'):key(dad.pose.bones[side+' Leg'],'location',fr)
 key(dad,'location',fr)
 bh=B.data.objects['BabySister Head'];bh.rotation_euler=(.035*math.sin(phase),.02,0);key(bh,'rotation_euler',fr)
# Camera design, one physical camera per source-motivated cut; exact source ordinal mapping.
# The layout has a fixed continuous path, so camera relative positions vary while every actor keeps world continuity.
shots=[(0,24,'01 introduction frontal',(10.0,-4.7,5.0),(-.5,-.25,2.8),43),(25,50,'02 car and family side',(4.0,-10.6,4.15),(-.65,-.15,2.8),43),(51,69,'03 wide walking',(1.7,-15.5,7.15),(.0,.2,3.0),39),(70,107,'04 overhead store and parking',(-4.5,-14.5,15.8),(-.8,4.0,1.1),34),(108,123,'05 driver close-up',(4.5,-7.5,3.5),(.1,-2.0,1.85),46),(124,146,'06 Dad side / family walk',(7.0,13.5,6.1),(-1.4,.2,3.35),37)]
cameras=[]
for lo,hi,name,offset,target,lens in shots:
 d=B.data.cameras.new(name);cam=B.data.objects.new(name,d);S.collection.objects.link(cam);cam.data.type='PERSP';cam.data.lens=lens;cam.data.sensor_width=36;cam.data.sensor_fit='HORIZONTAL';cam.data.clip_start=.1;cam.data.clip_end=180;cam.data.dof.use_dof=False;cameras.append(cam.name);m=S.timeline_markers.new(name,frame=lo+1);m.camera=cam
 for i in range(lo,hi+1):
  fr=i+1;t=i/30;base=Vector((2.65*t,0,0));p=base+Vector(offset);q=base+Vector(target)
  # small lens-motivated steady push, no wobble, no per-frame imitation.
  z=(i-lo)/max(1,hi-lo);p=q+(p-q)*(1-.04*z if lo in (0,108) else 1-.02*z)
  cam.location=p;cam.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler();key(cam,'location',fr);key(cam,'rotation_euler',fr)
S.camera=B.data.objects[cameras[0]]
for o in S.objects:
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for p in fc.keyframe_points:p.interpolation='LINEAR'
# Capture canonical and actor native parts inventory. No self-approved scene QA.
actors=actor_inventory()
# Semantic steering anchor is distinct from mesh, exact car-local position; no duplicate inventory ownership.
steer_anchor=empty('Steering wheel semantic anchor',car);steer_anchor.location=(0,-.35,1.49);art.pop(car.name,None)
known=set([p['object'] for k in actors.values() for p in k['parts']]+list(art)+cameras+[car.name,steer_anchor.name])
for o in S.objects:
 if o.name not in known:
  if o.type in ('LIGHT','CAMERA'):art[o.name]={'category':'light' if o.type=='LIGHT' else 'effect','collision_check':False}
  else:art[o.name]={'category':'effect','collision_check':False}
for name,r in art.items():
 if S.objects[name].type=='MESH' and not r['collision_check']:
  r['noncontact_reason']='Fixed distant background outside swept actor path' if r.get('asset_id') in ('parking_environment','parked_compact') else 'Toy car authored contact geometry; check child physical contacts separately; intentional attached wheels/seat/steering relationship'
inv={'actors':actors,'art':art,'cameras':cameras,'prop_anchors':{'baby_ride_on':car.name,'steering_wheel':steer_anchor.name},'support_probes':[]}
(out.parent/'inventory.json').write_text(json.dumps(inv,indent=2))
S.frame_set(1);B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print('WROTE',out,'objects',len(S.objects),'frames',S.frame_start,S.frame_end,'cameras',cameras)
# No render calls.
