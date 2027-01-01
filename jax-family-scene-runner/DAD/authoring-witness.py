"""DAD / S01: direct V1.1 home montage, 149 output frames.
Actual pinned donor rigs; no source picture imported. Authored in Blender.
The weak volume is a non-destructive narrative shape-key state, not a new actor.
Blender production rendering is deliberately not invoked here.
Run: blender -b -t 2 --python authoring.py -- SHARED_DONOR_DIR DAD_DONOR.blend JOB_DIR
"""
import bpy as b, math, sys, json, hashlib, runpy
import numpy as np
from pathlib import Path
from mathutils import Vector as V, Quaternion, Euler, Matrix
from bpy_extras.object_utils import world_to_camera_view
A=sys.argv[sys.argv.index('--')+1:]
SH=Path(A[0]).resolve(); DAD=Path(A[1]).resolve(); OUT=Path(A[2]).resolve(); OUT.mkdir(parents=True,exist_ok=True); DONOR_ONLY=len(A)>3 and A[3]=='donor'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(SH/'Teacher_C6_EDITABLE.blend')=='bddd6cf7a2a739fd7d14a2920cca8d73e284af033abcaa3d68deda1f8a25531d'
assert sha(DAD)=='185881115e4cac44fa2794e9909e5bda55c524f5e305a97e29e34d4876a322b4'
MISC=next(p.parent for p in (SH/'panel').rglob('texture.0032.png') if p.parent.name=='Misc')
b.ops.wm.open_mainfile(filepath=str(SH/'Teacher_C6_EDITABLE.blend'),use_scripts=False)
b.context.preferences.filepaths.save_version=0
S=b.context.scene
R=b.data.objects['Redhead']; redparts={R,*R.children_recursive}
for o in list(b.data.objects):
 if o not in redparts:b.data.objects.remove(o,do_unlink=True)
head=b.data.objects['Redhead | Head']; oldtex=next(n for n in head.active_material.node_tree.nodes if n.type=='TEX_IMAGE' and n.image)
matte=tuple(oldtex.image.get('base_matte_rgb',head.active_material.diffuse_color[:3]))
runpy.run_path(str(SH/'relink_project_misc.py'))['restore'](MISC)
# Faithful approved Family #11 wardrobe maps (native UV and skin/hair unchanged).
if not DONOR_ONLY:runpy.run_path(str(SH/'redhead_wardrobe.py'))['apply'](SH/'fabric')
# Redhead actual Misc worried face, same source UV/matte.
face_states=[(1,20),(119,20),(135,133)]
mh=head.active_material.copy();head.active_material=mh;nt=mh.node_tree;ns=nt.nodes;lk=nt.links.new
first=next(n for n in ns if n.type=='TEX_IMAGE' and n.image);uv=first.inputs['Vector'].links[0].from_socket if first.inputs['Vector'].is_linked else None
texmap={}
for i in [20,133]:
 p=MISC/f'texture.{i:04d}.png';im=b.data.images.load(str(p),check_existing=False);im.scale(384,384)
 arr=np.empty(384*384*4,np.float32);im.pixels.foreach_get(arr);b.data.images.remove(im);arr=arr.reshape(-1,4);aa=arr[:,3:4].copy();arr[:,:3]=arr[:,:3]*aa+np.asarray(matte,np.float32)*(1-aa);arr[:,3]=1
 im=b.data.images.new(f'DAD Redhead actual Misc {i}',384,384,float_buffer=True,alpha=True);im.pixels.foreach_set(arr.ravel());im.update();im.pack()
 n=ns.new('ShaderNodeTexImage');n.image=im;n.extension='EXTEND'
 if uv:lk(uv,n.inputs['Vector'])
 texmap[i]=n
mix=ns.new('ShaderNodeMixRGB');lk(texmap[20].outputs['Color'],mix.inputs[1]);lk(texmap[133].outputs['Color'],mix.inputs[2])
for f,i in face_states:mix.inputs[0].default_value=float(i==133);mix.inputs[0].keyframe_insert('default_value',frame=f)
shader=next((x for x in ns if x.type=='BSDF_PRINCIPLED'),None)
if shader is None:shader=ns.new('ShaderNodeBsdfPrincipled');lk(shader.outputs[0],next(x for x in ns if x.type=='OUTPUT_MATERIAL').inputs['Surface'])
lk(mix.outputs[0],shader.inputs['Base Color'])
for fc in nt.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='CONSTANT'
# Genuine Dad-Tank armature and its original mesh/face geometry, append only objects.
with b.data.libraries.load(str(DAD),link=False) as (fr,to):to.objects=[n for n in fr.objects if n!='Portrait']
for o in to.objects:
 if o and o.name not in S.objects: S.collection.objects.link(o)
D=b.data.objects['DAD | R6']; dadparts={D,*D.children_recursive}
def digest_geom(o):
 if o.type!='MESH':return None
 h=hashlib.sha256()
 for v in o.data.vertices:h.update((';'.join(f'{x:.9g}' for x in v.co)+'\n').encode())
 for f in o.data.polygons:h.update((','.join(map(str,f.vertices))+'\n').encode())
 return h.hexdigest()
dad_rest={p.name:{'head':list(p.bone.head_local),'tail':list(p.bone.tail_local),'matrix':[list(r) for r in p.bone.matrix_local]} for p in D.pose.bones}
dad_basis={o.name:digest_geom(o) for o in dadparts if o.type=='MESH'}
# Story-specific weak body shape: base mesh remains byte-identical by vertex order/topology.
# Narrow only radial muscle volume, keep original limbs' length and original black trousers.
for name,pivot,sx,sy in ([] if DONOR_ONLY else [
 ('Torso | sculpt',0,.58,.58),('Dad | charcoal stringer',0,.58,.58),
 ('Left Arm | sculpt',-1.49,.42,.42),('Right Arm | sculpt',1.49,.42,.42),
 ('Left Hand | sculpt',-1.49,.76,.76),('Right Hand | sculpt',1.49,.76,.76)]):
 o=b.data.objects[name];o.shape_key_add(name='Basis',from_mix=False);k=o.shape_key_add(name='Source narrative weak volume',from_mix=False)
 for v,kv in zip(o.data.vertices,k.data):kv.co.x=pivot+(v.co.x-pivot)*sx;kv.co.y=v.co.y*sy
 k.value=1
# Outfit source adaptation: original knit and original Pal Hair actual geometry preserved.
# Tint separate garment/hair only, never skin. The support cast approved snapshot used analogous warm Pal tint.
def color_mat(obj,color):
 o=b.data.objects[obj]; m=o.active_material.copy();o.active_material=m
 n=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');inp=n.inputs['Base Color']
 if inp.is_linked:
  old=inp.links[0].from_socket; mix=m.node_tree.nodes.new('ShaderNodeMixRGB');mix.inputs[0].default_value=.72;mix.inputs[2].default_value=(*color,1);m.node_tree.links.new(old,mix.inputs[1]);m.node_tree.links.new(mix.outputs[0],inp)
 else:inp.default_value=(*color,1)
 m.diffuse_color=(*color,1)
color_mat('Dad | charcoal stringer',(.29,.083,.025));color_mat('Pal Hair | 63690008',(.14,.038,.012))
# Remove hidden portrait camera only; face variants remain actual donor pieces.
# No alternate rig, no bones removed/scaled, no head/hair reshaping.
face_groups=('Who me','Fine','Brain freeze','Nope','Showoff','System crash')
body_objs=[b.data.objects[n] for n in ('Torso | sculpt','Dad | charcoal stringer','Left Arm | sculpt','Right Arm | sculpt','Left Hand | sculpt','Right Hand | sculpt','Left Leg | sculpt','Right Leg | sculpt','R6 | Head','Pal Hair | 63690008')]
for o in D.children:
 if o.name.startswith('R6 | ') and o.name!='R6 | Head':o.hide_render=True;o.hide_set(True)
 if any(o.name.startswith(g) for g in face_groups):o.hide_set(False)
for o in body_objs:o.hide_set(False);o.hide_render=False
def dad_face(f,group):
 for o in D.children:
  if any(o.name.startswith(g) for g in face_groups):
   o.hide_render=not o.name.startswith(group);o.keyframe_insert('hide_render',frame=f)
   o.hide_viewport=not o.name.startswith(group);o.keyframe_insert('hide_viewport',frame=f)
for f,g in [(1,'Fine'),(25,'Who me'),(37,'Brain freeze'),(54,'Fine'),(78,'Nope'),(85,'Who me'),(99,'Brain freeze'),(114,'System crash')]:dad_face(f,g)
D.animation_data_clear()
for p in D.pose.bones:
 p.rotation_mode='QUATERNION';p.rotation_quaternion=Quaternion();p.location=(0,0,0);p.scale=(1,1,1)
def region(o):
 n=o.name.lower()
 if 'hair' in n:return 'hair'
 if n=='redhead | head' or 'face' in n or any(o.name.startswith(g) for g in face_groups):return 'face'
 if 'head' in n:return 'skin'
 if 'shirt' in n or 'stringer' in n or 'leg' in n or ('redhead' in n and ('torso' in n or 'arm' in n)):return 'wardrobe'
 return 'skin'
def actor_inv(objs,roleid):
 parts=[]
 for o in sorted(objs,key=lambda z:z.name):
  p={'object':o.name,'part_id':o.name}
  if o.type=='MESH':p['material_roles']={str(i):region(o) for i in range(len(o.material_slots))}
  if o.type=='EMPTY':p['native_joint']=True;p['rest_id']=o.name
  parts.append(p)
 r={'parts':parts,'absent_regions':{'accessory':'No separate accessory region; approved necklace motif in wardrobe material only'}}
 if roleid=='Redhead':r['absent_regions']['skin']='Native head matte included in actual face material; preserved arm base texture below wardrobe Generated-Z mask, mixed slot. Actual mask evidence required.'
 return r

# Shared strict collector expects actual job-local packed path bytes, no stale donor paths.
def save_native():
 import re
 b.context.view_layer.update();b.data.orphans_purge(do_recursive=True);b.ops.file.pack_all()
 packdir=OUT/'packed';packdir.mkdir(exist_ok=True);deps=[]
 for image in list(b.data.images):
  if image.packed_file and image.filepath:
   safe=re.sub(r'[^A-Za-z0-9_.-]+','_',image.name);ext=Path(image.filepath).suffix or '.bin';rel='packed/'+safe+ext
   (OUT/rel).write_bytes(image.packed_file.data);image.filepath='//'+rel;deps.append(rel)
 for font in list(b.data.fonts):
  if font.packed_file and font.filepath:
   safe=re.sub(r'[^A-Za-z0-9_.-]+','_',font.name);rel='packed/'+safe+(Path(font.filepath).suffix or '.ttf')
   (OUT/rel).write_bytes(font.packed_file.data);font.filepath='//'+rel;deps.append(rel)
 (OUT/'packed_dependencies.json').write_text(json.dumps(deps,indent=2))
 if (OUT/'spec.json').exists():
  spec=json.loads((OUT/'spec.json').read_text());spec['dependencies']=[x for x in spec['dependencies'] if not x.startswith('packed/')]+deps;(OUT/'spec.json').write_text(json.dumps(spec,indent=2))
 b.ops.wm.save_as_mainfile(filepath=str(OUT/'native.blend'),compress=True,relative_remap=False)

# Genuine donor snapshot authoring: only actual original actors and canonical material
# preparation for approved birth/identity, no weak shape key, no scene pose, no new wardrobe.
if DONOR_ONLY:
 D.rotation_mode='QUATERNION';D.rotation_quaternion=Quaternion();D.location=(3,0,.743)
 R.location=(-4,0,3*R.scale.x);R.rotation_euler=(0,0,0)
 for q in R.children_recursive:
  if q.type=='EMPTY' and q.name.startswith('Redhead '):q.rotation_mode='XYZ';q.rotation_euler=(0,0,0)
 S.timeline_markers.clear()
 cd=b.data.cameras.new('Donor neutral camera');co=b.data.objects.new('Donor neutral camera',cd);S.collection.objects.link(co);co.location=(0,-22,7);co.rotation_euler=(V((0,0,4.0))-co.location).to_track_quat('-Z','Y').to_euler();S.camera=co
 S.frame_start=1;S.frame_end=1;S.render.resolution_x=1080;S.render.resolution_y=1920;S.render.resolution_percentage=100;S.render.fps=30;S.render.fps_base=1;S.render.engine='BLENDER_EEVEE_NEXT'
 inv={'actors':{'Redhead':actor_inv(redparts,'Redhead'),'DAD | R6':actor_inv(dadparts,'DAD | R6')},'art':{},'cameras':[co.name],'prop_anchors':{},'support_probes':[]}
 (OUT/'inventory.json').write_text(json.dumps(inv,indent=2))
 spec={'schema':1,'inventory':'inventory.json','native_blend':'native.blend','dependencies':['inventory.json'],'output_ordinals':[0,0],'blender_first_frame':1,'resolution':[1080,1920],'engine':'BLENDER_EEVEE_NEXT'}
 (OUT/'spec.json').write_text(json.dumps(spec,indent=2));S.frame_set(1);save_native()
 print('DAD canonical neutral donor saved',OUT/'native.blend',flush=True);sys.exit(0)

# Authored coherent set. Separate rooms in one house footprint; all are own geometry.
ART={}
def mat(name,c,rough=.6,metal=0):
 m=b.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*c,1);n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal;return m
cream=mat('Warm ivory enamel',(.82,.85,.83),.40)
blue=mat('Satin muted cyan',(.15,.45,.57),.47)
yellow=mat('Butter pastel walls',(.64,.57,.25))
mint=mat('Soft sage bath walls',(.36,.64,.54))
living=mat('Living room sage',(.38,.53,.43))
floor=mat('Warm ceramic',(.58,.56,.48));tile=mat('Bath ceramic',(.68,.75,.74))
wood=mat('Honey wood',(.34,.15,.056));oak=mat('Light oak',(.57,.36,.16))
trim=mat('Ivory trim',(.82,.80,.72));chrome=mat('Steel handles',(.48,.54,.55),.33,.40)
black=mat('TV/trim charcoal',(.025,.033,.038));screen=mat('TV glass',(.06,.24,.31),.3)
red=mat('Red sign text',(.68,.02,.014));white=mat('Board paint',(.88,.84,.71));teal=mat('Toothbrush cobalt',(.026,.15,.63))
soft=mat('Couch blue',(.09,.27,.39));glass=mat('Window panorama',(.25,.59,.78));dark=mat('Dark interior panel',(.46,.50,.48))
def artrec(o,asset,cat='set',collision=True):
 ART[o.name]={'category':cat,'collision_check':collision,'asset_id':asset}
 if not collision:ART[o.name]['noncontact_reason']='Decorative facing/soft bristle/detail only; supporting parent furniture or actual handle is the physical collision hull.'
 return o
def cube(name,loc,dim,m,asset='house',cat='set',collision=True,bevel=0):
 b.ops.mesh.primitive_cube_add(size=1, location=loc);o=b.context.object;o.name=name;o.dimensions=dim;b.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bevel:
  mod=o.modifiers.new('Soft furniture edges','BEVEL');mod.width=bevel;mod.segments=2
 return artrec(o,asset,cat,collision)
def cylinder(name,loc,r,depth,m,asset,cat='prop',collision=True):
 b.ops.mesh.primitive_cylinder_add(vertices=20,radius=r,depth=depth,location=loc);o=b.context.object;o.name=name;o.data.materials.append(m);return artrec(o,asset,cat,collision)
def empty(name,loc=(0,0,0)):
 o=b.data.objects.new(name,None);S.collection.objects.link(o);o.location=loc;return o
def parent_local(o,p,loc):
 o.parent=p;o.matrix_parent_inverse=Matrix.Identity(4);o.location=loc
def area(name,loc,power,size,target):
 data=b.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size;o=b.data.objects.new(name,data);S.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler();ART[o.name]={'category':'light','collision_check':False};return o
def room(x,wallmat,flmat,name):
 cube(name+' floor',(x,0,-.20),(19,20,.40),flmat)
 cube(name+' rear wall',(x,-9.9,6.5),(19,.3,13),wallmat)
 cube(name+' left wall',(x-9.5,0,6.5),(.3,20,13),wallmat)
 cube(name+' rear skirting',(x,-9.7,.2),(18.6,.12,.4),trim)
 cube(name+' left skirting',(x-9.27,0,.2),(.12,19.6,.4),trim)
 area(name+' large window softbox',(x+7,3,13),2000,10,(x,-3,3))
 area(name+' warm ceiling fill',(x-5,-5,11),950,8,(x,0,3))
room(0,yellow,floor,'Kitchen');room(27,mint,tile,'Bath');room(54,living,wood,'Lounge')
# Home fridge. Door hinge and graspable handle share world geometry; lower chamber empty.
fy=-4.5; fw=5.2; fh=8.3; fd=3.3; fyfront=fy+fd/2
frback=cube('Fridge shell rear',(0,fy-fd/2+.13,fh/2),(fw,.26,fh),cream,'fridge','prop',True,.10)
for sx in (-1,1):cube('Fridge side '+str(sx),(sx*(fw/2-.15),fy,fh/2),(.30,fd,fh),cream,'fridge','prop',True,.07)
for z in (.12,4.35,fh-.12):cube('Fridge shell shelf '+str(z),(0,fy,z),(fw-.25,fd,.24),cream,'fridge','prop',True,.05)
for z in (1.45,2.8,3.9):cube('Empty shelf '+str(z),(0,fy,z),(fw-.65,fd-.42,.13),dark,'fridge','prop',True,.04)
# Door split at 4.35; handle positions on right free edge; lower door open at reveal.
door=empty('Fridge lower door hinge',(-fw/2+.06,fyfront,0))
prop_anchors={'fridge_lower_door':door.name}
lower=cube('Fridge lower door',(0,0,0),(fw-.12,.30,4.24),cream,'fridge','prop',True,.08);parent_local(lower,door,(fw/2-.06,.10,2.14))
handle=cube('Fridge lower vertical handle',(0,0,0),(.28,.24,1.04),chrome,'fridge','prop',True,.07);parent_local(handle,door,(fw-.88,.35,3.48))
upper=cube('Fridge freezer upper door',(0,fyfront+.10,6.37),(fw-.12,.30,3.9),cream,'fridge','prop',True,.08)
cube('Fridge upper handle',(fw/2-.82,fyfront+.35,5.10),(.28,.24,1.04),chrome,'fridge','prop',True,.07)
# Counter behind and right of fridge, visibly closes kitchen space without occluding action.
cube('Kitchen counter cabinetry',(6,-6.45,2.0),(5.2,4,4),blue,'counter','prop',True,.06)
cube('Kitchen countertop',(6,-6.45,4.08),(5.5,4.2,.22),dark,'counter','prop',True,.07)
for x in (4.4,6.1,7.8):
 cube('Cabinet panel '+str(x),(x,-4.40,2.0),(1.48,.12,3.8),blue,'counter','prop',True,.035)
 cube('Cabinet pull '+str(x),(x,-4.27,2.95),(.55,.18,.10),chrome,'counter','prop',True,.02)
clock=cylinder('Kitchen clock',(5.1,-9.68,9.1),.74,.10,cream,'decor','prop',False);clock.rotation_euler.x=math.pi/2
for label,d,ang in [('hour',.36,.8),('minute',.53,-.25)]:
 o=cube('Clock '+label,(5.1+math.sin(ang)*d/2,-9.59,9.1+math.cos(ang)*d/2),(.055,.05,d),black,'decor','prop',False);o.rotation_euler.y=ang
# Bathroom sink/table. Toothbrush stays supported on its tray, visibly cannot be lifted.
cube('Bath vanity cabinet',(27,-5.9,2.0),(6.6,3.1,4),cream,'sink','prop',True,.08)
cube('Bath vanity slab',(27,-5.9,4.14),(6.9,3.3,.28),cream,'sink','prop',True,.10)
cube('Wash basin recessed interior',(27,-6.0,4.31),(3.45,1.83,.12),dark,'sink','prop',False,.09)
cube('Bath basin base',(27,-6.0,4.34),(2.72,1.38,.10),cream,'sink','prop',False,.10)
cube('Bath faucet stem',(27,-6.9,4.88),(.18,.18,1.04),chrome,'sink','prop',True,.04)
cube('Bath faucet spout',(27,-6.56,5.30),(.18,.75,.16),chrome,'sink','prop',True,.04)
cube('Bath mirror frame',(27,-9.63,8.1),(5.9,.18,4.15),trim,'decor','prop',False,.10)
cube('Bath mirror pane',(27,-9.47,8.1),(5.6,.06,3.85),glass,'decor','prop',False)
# Toilet silhouette simple own furniture proxy, out of active contact path.
cube('Toilet cistern',(32.8,-7.7,3.45),(2.1,1.35,2.5),cream,'toilet','prop',True,.18)
cube('Toilet bowl',(32.8,-6.35,1.55),(2.12,2.45,2.6),cream,'toilet','prop',True,.28)
tooth=empty('Toothbrush contact anchor',(27,-4.17,4.345));tooth.rotation_euler.z=-math.pi/2;prop_anchors['toothbrush']=tooth.name
th=cube('Toothbrush handle',(0,0,0),(1.35,.19,.13),teal,'toothbrush','prop',True,.04);parent_local(th,tooth,(0,0,0))
br=cube('Toothbrush head',(0,0,0),(.44,.26,.14),white,'toothbrush','prop',True,.04);parent_local(br,tooth,(.78,0,.04))
for i in range(8):
 p=cube('Toothbrush bristle row '+str(i),(0,0,0),(.045,.24,.15),cream,'toothbrush','prop',False,.01);parent_local(p,tooth,(.57+i*.053,0,.18))
# Living room volumes, sign independent semantic anchor.
cube('Living couch seat',(49,-7.0,1.4),(7.0,3.3,2.3),soft,'couch','prop',True,.15)
cube('Living couch back',(49,-8.25,3.2),(7.0,.9,3.0),soft,'couch','prop',True,.13)
cube('Living media console',(60,-7.7,1.4),(5.7,2.0,2.8),oak,'console','prop',True,.06)
cube('Living television bezel',(60,-7.7,5.1),(5.6,.35,3.3),black,'console','prop',True,.08)
cube('Living television screen',(60,-7.48,5.1),(5.31,.05,3.02),screen,'console','prop',False,.04)
cube('Living window',(52,-9.65,8.4),(4.3,.15,3.5),glass,'decor','prop',False,.04)
for x in (50,52,54):cube('Living window bar '+str(x),(x,-9.49,8.4),(.09,.11,3.55),trim,'decor','prop',False)
sign=empty('HELP sign physical grip anchor');prop_anchors['help_sign']=sign.name
p=cylinder('HELP sign upright pole',(0,0,0),.09,4.6,oak,'sign','prop',True);parent_local(p,sign,(0,0,1.95))
board=cube('HELP sign wood board',(0,0,0),(4.5,.18,1.75),white,'sign','prop',True,.05);parent_local(board,sign,(0,0,3.7))
# Text on board, authored Vietnamese title; original English word is source meaning only.
b.ops.object.text_add();lab=b.context.object;lab.name='Help sign Vietnamese paint';lab.data.body='CỨU VỚI!';fontp=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf');lab.data.font=b.data.fonts.load(str(fontp)) if fontp.is_file() else lab.data.font;lab.data.align_x='CENTER';lab.data.align_y='CENTER';lab.data.size=.79;lab.data.extrude=.006;lab.data.materials.append(red);lab.rotation_euler=(math.pi/2,0,0);parent_local(lab,sign,(0,-.103,3.7));artrec(lab,'sign','prop',False)
# Keyed cameras, portrait native; real room cameras never interpolate across cuts.
CAMS=[]
def cam(name,loc,target,lens):
 d=b.data.cameras.new(name);d.type='PERSP';d.lens=lens;d.sensor_fit='VERTICAL';d.sensor_height=36;d.clip_start=.05;d.clip_end=200
 o=b.data.objects.new(name,d);S.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler();CAMS.append(o.name);return o
C1=cam('Kitchen side wide',(16.5,3,9.2),(0,-2.4,4.7),30)
C2=cam('Kitchen strained reverse',(15.5,5.2,11.0),(.8,-.6,4.4),25)
C3=cam('Bath profile',(42,2.8,9.7),(27,-3.3,4.5),29)
C4=cam('Lounge frontal',(55,-18,9.6),(54,0,5.7),27)
C5=cam('Empty fridge reveal',(6,14.5,8.1),(0,-2.3,4.1),30)
# C4 looks from front and must not lie behind rear wall: keep rear lounge wall out of camera space.
# Mirror layout of lounge's rear wall to +Y, same side props then move behind actor +Y.
for o in list(S.objects):
 if o.name.startswith(('Lounge rear wall','Lounge rear skirting','Living couch','Living media','Living television','Living window')):
  o.location.y=-o.location.y
S.timeline_markers.clear()
for f,c in [(1,C1),(26,C2),(54,C3),(85,C4),(119,C5)]:
 m=S.timeline_markers.new('CUT '+c.name,frame=f);m.camera=c
S.camera=C1
# Motion: real native bones in world space. Parent rest unchanged and weak width offset source-specific.
def orient(name,worlddir):
 p=D.pose.bones[name]; want=(D.matrix_world.to_quaternion().inverted()@V(worlddir)).normalized()
 curr=p.matrix.to_quaternion(); old=(curr@V((0,1,0))).normalized(); delta=old.rotation_difference(want)
 target=delta@curr
 parent=p.parent
 rest=(parent.matrix.to_quaternion()@(parent.bone.matrix_local.to_quaternion().inverted()@p.bone.matrix_local.to_quaternion())) if parent else p.bone.matrix_local.to_quaternion()
 p.rotation_quaternion=rest.inverted()@target;b.context.view_layer.update()
def interp(keys,f):
 if f<=keys[0][0]:return keys[0][1]
 for (a,x),(z,y) in zip(keys,keys[1:]):
  if f<=z:
   t=(f-a)/(z-a);t=t*t*(3-2*t);return (1-t)*x+t*y
 return keys[-1][1]
def dp(x,y,z=0):return V((x,y,z))
def minz(obs):
 dg=b.context.evaluated_depsgraph_get();mn=1e9
 for o in obs:
  eo=o.evaluated_get(dg);mn=min(mn,*[(eo.matrix_world@V(v)).z for v in eo.bound_box])
 return mn
def loc_bone(name,world):
 p=D.pose.bones[name];return D.matrix_world@p.head
def palm(side):
 o=b.data.objects[side+' Hand | sculpt'];return o.matrix_world@V(((-1.49 if side=='Left' else 1.49),0,1.76))
def key_dad(f):
 D.keyframe_insert('location',frame=f);D.keyframe_insert('rotation_quaternion',frame=f)
 for p in D.pose.bones:
  p.keyframe_insert('rotation_quaternion',frame=f);p.keyframe_insert('location',frame=f)
def rest_dad():
 for p in D.pose.bones:p.rotation_quaternion=Quaternion();p.location=(0,0,0)
 # Original shoulder bone local x-axis, inward offset follows torso in pose only.
 D.pose.bones['Left Arm'].location.x=.68;D.pose.bones['Right Arm'].location.x=-.68
 b.context.view_layer.update()
def pose_arm(side,dir):orient(side+' Arm',dir);orient(side+' Hand',dir)
def aim_hand(side,target):
 shoulder=loc_bone(side+' Arm',True);v=V(target)-shoulder
 pose_arm(side,v)
def set_root(x,y,tilt=0):
 D.rotation_mode='QUATERNION';D.rotation_quaternion=Euler((tilt,0,0),'XYZ').to_quaternion();D.location=(x,y,.743);b.context.view_layer.update()
def plant():
 # Actual evaluated bounding boxes of body meshes, not assumed rig root; keep floor contact in each pose.
 D.location.z+=.025-minz(body_objs);b.context.view_layer.update()
def red_pose(f,x,y,az,arms,headtilt,legrot=None,rootz=None):
 R.location=(x,y,3*R.scale.z if rootz is None else rootz);R.rotation_euler=(0,0,az);R.keyframe_insert('location',frame=f);R.keyframe_insert('rotation_euler',frame=f)
 for nm in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg'):
  p=b.data.objects['Redhead '+nm];p.rotation_mode='XYZ';p.rotation_euler=(headtilt,0,0) if nm=='Head' else ((arms[0],0,arms[1]) if nm=='Left Arm' else ((arms[0],0,-arms[1]) if nm=='Right Arm' else ((legrot or {}).get(nm,(0,0,0)))));p.keyframe_insert('rotation_euler',frame=f)
# Evaluate pose at exact ordinals. Source four comic failures and cause; preserve rapid source cuts.
D.rotation_mode='QUATERNION'
for f in range(1,150):
 S.frame_set(f);rest_dad()
 if f<=53:
  # Let actor pull on static lower handle. Near-contact with actual grip mesh; no phantom door movement.
  seat=interp([(1,0),(31,0),(38,.93),(45,1),(53,1)],f)
  set_root(1.6,interp([(1,.92),(31,.92),(38,1.85),(53,2.15)],f),-.14*seat)
  orient('Torso',(0,-(.20+.022*math.sin(f*.45))*(1-seat),1))
  for side in ('Left','Right'):orient(side+' Leg',(0,-seat,-max(.13,1-seat)))
  orient('Head',(0,-.14,1))
  plant()
  if f<=31:
   # Preserve one primary right-side grip, opposite hand assisting just below.
   b.context.view_layer.update()
   trg=handle.matrix_world.translation
   aim_hand('Right',trg)
   aim_hand('Left',trg+V((-.25,.08,-.43)))
  else:
   v=interp([(32,-.1),(40,1),(53,.75)],f)
   pose_arm('Left',(-.2,-.60,v));pose_arm('Right',(.2,-.55,v))
  plant()
 elif f<=84:
  # Same Dad, new bathroom position. Tiny quivering forearm trying toothbrush.
  set_root(27, -.40,0)
  orient('Torso',(0,-.12,1));orient('Head',(0,-.16,1))
  for side in ('Left','Right'):orient(side+' Leg',(0,0,-1))
  plant()
  lift=interp([(54,0),(62,.06),(70,.015),(77,.08),(84,0)],f)
  # Position right hand on toothbrush anchor, left arm hangs weakly.
  aim_hand('Right',tooth.location+V((0,.45,lift)))
  pose_arm('Left',(-.04,-.08,-1));plant()
 elif f<=118:
  # Frontal sign joke. Sign stays anchored to real hand while the weak actor is dragged backward.
  fall=interp([(85,0),(95,0),(101,.24),(108,.84),(116,1),(118,1)],f)
  set_root(54,1.25*fall,-1.37*fall)
  orient('Torso',(0,fall*.95,max(.15,1-fall)))
  orient('Head',(0,.6*fall,max(.28,1-fall)))
  for side in ('Left','Right'):orient(side+' Leg',(0,-.45*fall,-max(.2,1-fall)))
  pose_arm('Left',(-.18,-.6,.55+fall*.72));pose_arm('Right',(.25,-.65,.4+fall*.7));plant()
  sign.location=palm('Left');sign.rotation_euler=(.55*fall,-.36*fall,.09*math.sin(f*.35)*(1-fall));sign.keyframe_insert('location',frame=f);sign.keyframe_insert('rotation_euler',frame=f)
 else:
  # Dad off-camera in another room, Jax unlocks/fridge already open at motivated cut.
  set_root(54,1.25,-1.37);orient('Torso',(0,.95,.15));orient('Head',(0,.6,.28));orient('Left Leg',(0,-.45,-.2));orient('Right Leg',(0,-.45,-.2));pose_arm('Left',(-.18,-.6,1.27));pose_arm('Right',(.25,-.65,1.1));plant()
 key_dad(f)
 if f==1:
  sign.location=(47,7,3.2);sign.rotation_euler=(0,0,0);sign.keyframe_insert('location',frame=f);sign.keyframe_insert('rotation_euler',frame=f)
 if f==84:
  sign.location=(47,7,3.2);sign.keyframe_insert('location',frame=f)
 if f<119:red_pose(f,60,3,0,(0,0),0) # offscreen in lounge, unobstructive
 else:
  az=interp([(119,0),(123,.15),(129,math.pi/2),(136,math.pi),(149,math.pi)],f)
  ar=interp([(119,0),(125,-.4),(136,-1.65),(149,-1.52)],f)
  # In-place two-step turn: shift root around a fixed planted foot, only free foot lifts.
  # Native leg length and original R6 pivots unchanged, no simultaneous sole sliding.
  first=V((1.65,-.45,0));ss=R.scale.x;half=.5*ss
  left_local=V((-half,0,0));right_local=V((half,0,0))
  def rot(v,a):return Quaternion((0,0,1),a)@v
  def toe_offset(phi):return V((0,-half*math.cos(phi)+2*ss*math.sin(phi),0))
  flat=toe_offset(0);left_anchor=first+left_local+flat
  midroot=left_anchor-rot(left_local,math.pi/2)-flat
  right_anchor=midroot+rot(right_local,math.pi/2)+rot(flat,math.pi/2)
  if f<=129:
   u=(f-119)/10;theta=.64*math.sin(math.pi*u);phi=min(theta,math.atan(.25))
   pos=left_anchor-rot(left_local,az)-toe_offset(phi)
   legrot={'Left Leg':(phi,0,-az),'Right Leg':(theta,0,0)}
  else:
   u=min(1,(f-129)/7);theta=.64*math.sin(math.pi*u);phi=min(theta,math.atan(.25))
   settle=interp([(130,0),(136,0),(142,1)],f);yaw=math.pi/2+settle*math.pi/2
   pos=right_anchor-rot(right_local,az)-rot(toe_offset(phi),yaw)
   legrot={'Right Leg':(phi,0,yaw-az),'Left Leg':(theta,0,0)}
  rootz=ss+2*ss*math.cos(phi)+half*math.sin(phi)+.001
  red_pose(f,pos.x,pos.y,az,(ar,.22),interp([(119,-.18),(133,.06),(149,-.11)],f),legrot,rootz)
 # fridge lower door only opens when source reveal shows already-open fridge.
 door.rotation_euler.z=math.radians(106 if f>=119 else 0);door.keyframe_insert('rotation_euler',frame=f)
# Hard cuts and no overshoot across dense native keys.
for action in b.data.actions:
 for fc in action.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT' if fc.data_path.endswith('hide_render') or fc.data_path.endswith('hide_viewport') else 'LINEAR'
# Conceal Jax until cut to kitchen reveal, and Dad only when in active room. Hidden rigs remain preserved.
for o in R.children_recursive:
 if o.type=='MESH':
  for f,v in [(1,True),(118,True),(119,False)]:o.hide_render=v;o.keyframe_insert('hide_render',frame=f)
for o in R.children_recursive:
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   if fc.data_path=='hide_render':
    for k in fc.keyframe_points:k.interpolation='CONSTANT'
# Use scene camera clip flags, native 1080 × 1920, 30 FPS.
S.frame_start=1;S.frame_end=149;S.render.resolution_x=1080;S.render.resolution_y=1920;S.render.resolution_percentage=100;S.render.fps=30;S.render.fps_base=1
S.render.engine='BLENDER_EEVEE_NEXT';S.eevee.taa_render_samples=48
S.world=b.data.worlds.new('DAD neutral world');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.34,.40,.46,1);S.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.45
S.view_settings.view_transform='AgX'
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
# Evidence from actual loaded state: no approval. Record donor identity and transforms.
assert dad_rest=={p.name:{'head':list(p.bone.head_local),'tail':list(p.bone.tail_local),'matrix':[list(r) for r in p.bone.matrix_local]} for p in D.pose.bones}
assert all(digest_geom(b.data.objects[n])==h for n,h in dad_basis.items())
# Explicit inventory every object. Roots already included, anchors separate.
covered=redparts|dadparts
for o in S.objects:
 if o not in covered and o.name not in ART and o.name not in CAMS and o.name not in prop_anchors.values():
  ART[o.name]={'category':'set','collision_check':False,'asset_id':'decor'}
inv={'actors':{'Redhead':actor_inv(redparts,'Redhead'),'DAD | R6':actor_inv(dadparts,'DAD | R6')},'art':ART,'cameras':CAMS,'prop_anchors':prop_anchors,'support_probes':[
 {'id':'dad_left_sole','object':'Left Leg | sculpt','local_point':[-.544,0,-.535],'distance':2},
 {'id':'dad_right_sole','object':'Right Leg | sculpt','local_point':[.544,0,-.535],'distance':2},
 {'id':'jax_left_sole','object':'Redhead | Left Leg','local_point':[0,0,-1.0],'distance':2},
 {'id':'jax_right_sole','object':'Redhead | Right Leg','local_point':[0,0,-1.0],'distance':2}]}
(OUT/'inventory.json').write_text(json.dumps(inv,indent=2))
# Camera/framing support diagnostics for every output ordinal from actual evaluated scene (not passes).
rows=[]
for f in range(1,150):
 S.frame_set(f);b.context.view_layer.update()
 camo=S.camera
 actor=D if f<119 else R
 obs=body_objs if f<119 else [o for o in R.children_recursive if o.type=='MESH' and not o.hide_render]
 points=[o.matrix_world@V(c) for o in obs for c in o.bound_box]
 co=[world_to_camera_view(S,camo,x) for x in points]
 row={'ordinal':f-1,'camera':camo.name,'active_actor':actor.name,'bounds_uv':[round(min(p.x for p in co),4),round(max(p.x for p in co),4),round(min(p.y for p in co),4),round(max(p.y for p in co),4)],'min_z':round(minz(obs),5),'root_world':[round(x,6) for x in actor.matrix_world.translation]}
 if f<=31:row['grip_center_distance']=round((palm('Right')-handle.matrix_world.translation).length,5)
 if 54<=f<=84:row['toothbrush_hand_center_distance']=round((palm('Right')-(tooth.location+V((0,.45,0)))).length,5)
 if 85<=f<=118:row['sign_grip_distance']=round((palm('Left')-sign.location).length,5)
 rows.append(row)
(OUT/'native_preflight.json').write_text(json.dumps({'status':'UNREVIEWED_MEASUREMENTS','source_sha256':'a9513999bad24335b1f974724e890994ce5ae5c1c7d3d234d8b86d756f27cef2','dad_source_sha256':sha(DAD),'red_donor_sha256':sha(SH/'Teacher_C6_EDITABLE.blend'),'dad_rest_unchanged':True,'dad_base_mesh_geometry_unchanged':True,'dad_weak_state':'same mesh topology, radial shape-key only and shoulder pose inward, source premise; independent QA required','red_misc_source_sha256':{str(i):sha(MISC/f'texture.{i:04d}.png') for i in [20,133]},'actual_frame_data':rows},indent=2))
S.frame_set(1);save_native()
print('DAD S01 V1.1 authoring saved',OUT/'native.blend','rendered_frames=0, independent_qa=NOT_STARTED')
