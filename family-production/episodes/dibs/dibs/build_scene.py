"""Construct first complete coherent stage V1.1 beat, no Blender rendering."""
from pathlib import Path
import bpy as b,math,json,sys,hashlib
from mathutils import Vector as V,Quaternion as Q
import os
P=Path(os.environ['JAX_DIBS_STAGE']);CODE=Path(__file__).resolve().parent;REPO=Path(os.environ['JAX_CANONICAL_REPO']);SL=Path(os.environ['JAX_SLIPPER_STAGE']);RH=Path(os.environ['JAX_REDHEAD_STAGE'])
donormode='--donor' in sys.argv; scene=b.context.scene
assert scene.name=='DIBS_prelock_private'
dst=(P/'donor') if donormode else P;dst.mkdir(exist_ok=True)
import shutil
dep=dst/'deps';dep.mkdir(exist_ok=True)
actorsrc={'Mom':SL/'Family-Mom-Actor-Only.blend','Brother':SL/'Family-Brother-Actor-Only.blend','Redhead':RH/'Family-Redhead-Actor-Only.blend'}
for nm,srcf in actorsrc.items(): shutil.copyfile(srcf,dep/(nm+'.blend'))
geo=b.data.objects.new('AuthoredHouseUnits',None);scene.collection.objects.link(geo);geo.scale=(2.8,)*3
for o in list(scene.objects):
 if o!=geo and not o.parent:o.parent=geo
scene.unit_settings.scale_length=1/2.8;b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(dst/'native.blend'),compress=True)
def append_actor(who):
 with b.data.libraries.load(str(dep/(who+'.blend')),link=False,relative=True) as (a,d):
  d.objects=a.objects
  if who=='Redhead':d.images=a.images
 for o in d.objects:scene.collection.objects.link(o)
 if who=='Redhead':
  for im in d.images:
   if im:im.use_fake_user=True
 return b.data.objects[who]
append_actor('Redhead')
for mr in list(scene.timeline_markers):
 if mr.frame>114:scene.timeline_markers.remove(mr)
r=b.data.objects['Redhead']; keep=set([r,*r.children_recursive,geo,*[m.camera for m in scene.timeline_markers]])|{o for o in scene.objects if o.name.startswith('Living.')}
for o in list(scene.objects):
 if o not in keep:b.data.objects.remove(o,do_unlink=True)
objects={'Redhead':r}
for prefix,who in [('Mother','Mom'),('YoungerBrother','Brother')]:
 objects[prefix]=append_actor(who)
root,br,mo=objects['Redhead'],objects['YoungerBrother'],objects['Mother']
for p in objects.values():
 for o in (p,*p.children_recursive):
  if o.animation_data:o.animation_data_clear()
scene.frame_start=1;scene.frame_end=114;scene.frame_set(1)
# Exact actor scale untouched. Center soles on actual surface. Root rotation is placement, not rest topology.
root.location=(1.79,1.45,2.61+.037*2.8);br.location=(-1.79,1.52,2.76+.037*2.8);mo.location=(0,5.11,2.85+.037*2.8)
rad=math.radians
root.rotation_euler=(0,0,rad(-44));br.rotation_euler=(0,0,rad(46));mo.rotation_euler=(0,0,0)
if not donormode:
 torso=b.data.objects['Brother | Torso'];slot=torso.active_material.copy();slot.name='Dibs: younger original front-print shirt';torso.material_slots[0].material=slot
 n=next(n for n in slot.node_tree.nodes if n.type=='TEX_IMAGE');im=b.data.images.load(str(P/'younger-dibs-shirt.png'));im.pack();n.image=im
# Original receiver correctly isolated from room. Embedded source CC0 GLB verified by asset-proof.
imp=set(scene.objects);b.ops.import_scene.gltf(filepath=str(P/'remote.glb'));rem=list(set(scene.objects)-imp)
assert len(rem)==1 and rem[0].type=='MESH';remote=rem[0];remote.name='SharedRemote.BodyAndKeys'
def empty(n):
 o=b.data.objects.new(n,None);scene.collection.objects.link(o);return o
grip=empty('SharedRemote.anchor');remote.parent=grip
# Determine actual Blender local major axis and rotate long axis to horizontal X, button face uppermost for tabletop remote. Blender imported glTF +Y to +Z; original button face +Z usually becomes -Y.
remote.rotation_euler=(0,rad(90),rad(0));remote.scale=(.54,.54,.54);remote.location=(0,0,0)
# Original author set, practical foreground deck (no preassembled maps). East/upstage door and unobstructed room entry.
def box(name,pt,sz,rgb):
 b.ops.mesh.primitive_cube_add(size=1,location=pt);o=b.context.object;o.name=name;o.dimensions=sz;b.ops.object.transform_apply(location=False,rotation=False,scale=True);m=materials.get(rgb)
 if not m:m=b.data.materials.new(name+' Material');m.diffuse_color=(*rgb,1);materials[rgb]=m
 o.data.materials.append(m);return o
materials={}
# Wall outside the camera-transparent natural window: graphic trees, yard, fence, skyline real depth rather than flat card. Shapes authored individually.
box('Exterior.Garden',(-1,15,-.20),(26,8,.5),(.17,.42,.20));box('Exterior.FenceRail',(0,14,2.22),(18,.22,.32),(.40,.28,.17))
for i in range(8):box('Exterior.FencePicket',(-8+i*2.2,14,1.4),(.16,.24,2.8),(.43,.31,.19))
for x,y,z in [(-5,16,1.65),(3.1,18,1.9),(6.4,17.2,1.35)]:
 box('Exterior.TreeTrunk',(x,y,z),(.48,.44,2*z),(.29,.18,.10));b.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=(x,y,z*2.36));o=b.context.object;o.name='Exterior.TreeCrown';o.scale=(2.2,1.75,1.9);m=b.data.materials.new('Foliage');m.diffuse_color=(.14,.43,.22,1);o.data.materials.append(m)
# Clock appears above the family, matches story location not copied bitmap.
b.ops.mesh.primitive_cylinder_add(vertices=64,radius=.48,depth=.11,rotation=(rad(90),0,0),location=(-4.35,9.97,6.35));clock=b.context.object;clock.name='Living.Clock';mm=b.data.materials.new('Clock porcelain');mm.diffuse_color=(.91,.86,.71,1);clock.data.materials.append(mm)
box('Living.ClockMinute',(-4.35,9.893,6.49),(.030,.035,.29),(.16,.11,.11));box('Living.ClockHour',(-4.46,9.886,6.37),(.22,.034,.037),(.16,.11,.11))
# Lighting for genuine Cycles surface shading; flat material viewport parameters explicitly translated to Principled shader where necessary.
for mat in b.data.materials:
 if not mat.use_nodes:
  col=tuple(mat.diffuse_color);mat.use_nodes=True;pr=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');pr.inputs['Base Color'].default_value=col; pr.inputs['Roughness'].default_value=.75
for name,pt,en,sz,look in [('WindowSoft',(7,4,9),750,5,(0,3,3)),('CameraSoft',(-5,-7,7.5),1000,6,(0,2,3)),('HairRim',(0,7,8),600,3,(0,2,3))]:
 ld=b.data.lights.new(name,'AREA');ld.energy=en;ld.shape='DISK';ld.size=sz;o=b.data.objects.new(name,ld);scene.collection.objects.link(o);o.location=pt;o.rotation_euler=(V(look)-o.location).to_track_quat('-Z','Y').to_euler()
scene.world=b.data.worlds.new('Daylight');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.67,.76,.85,1);bg.inputs['Strength'].default_value=.36
scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=True;scene.render.film_transparent=False;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
def arm(name,side):return b.data.objects[name+' '+side+' Arm']
ra=arm('Redhead','Left');ba=arm('Brother','Right');Y=V((0,-1,0))
for o in [ra,ba]:o.rotation_mode='QUATERNION';o.rotation_quaternion=(1,0,0,0)
def key_e(o,vec,f):o.rotation_mode='XYZ';o.rotation_euler=vec;o.keyframe_insert('rotation_euler',frame=f)
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def axisvec(x):return V((x*.50,0,-1.34))
def bind(j,p,q,f):
 loc=j.matrix_world.translation;par=j.parent.matrix_world;delta=par.to_3x3().inverted()@(p-loc)
 j.rotation_quaternion=q.rotation_difference(delta);j.keyframe_insert('rotation_quaternion',frame=f)
# Target center = two spheres' intersection, each centered at shoulder offset by the two physical grip points. This solves fixed wrist/palm equality without changing limb length.
for f in range(1,115):
 scene.frame_set(f);k=f-1;t=k/30
 # Younger wrestles for possession, mother's warning stops siblings. No extra steps or root slides.
 m=smooth((k-60)/23); headA=rad(-8*math.sin(t*3.2)+m*17);headB=rad(8*math.sin(t*3.2)-m*21)
 for name,ang in [('Redhead',headA),('Brother',headB)]:
  key_e(b.data.objects[name+' Head'],(rad(2+5*(1-m)),0,ang),f)
 key_e(b.data.objects['Mom Head'],(rad(6-5*m),0,rad(14*math.sin(t*1.1))),f)
 warn=smooth((k-48)/35);drop=smooth((k-98)/14)
 key_e(arm('Mom','Right'),(rad(-17-57*warn+27*drop),rad(-10-18*warn),0),f)
 key_e(arm('Mom','Left'),(rad(-10-36*warn+22*drop),rad(10+18*warn),0),f)
 key_e(arm('Redhead','Right'),(rad(-6-31*math.sin(t*3)**2*(1-m)),rad(-7),0),f)
 key_e(arm('Brother','Left'),(rad(-12-25*math.cos(t*3)**2*(1-m)),rad(8),0),f)
 b.context.view_layer.update()
 # Right-side older grips right end; left-side younger grips the left end. Local grip vectors refer to existing end of original arm geometry.
 offset=.40;v1=axisvec(-1);v2=axisvec(1);R1=v1.length*root.scale.x;R2=v2.length*br.scale.x
 A=ra.matrix_world.translation-V((offset,0,0));B=ba.matrix_world.translation+V((offset,0,0));dif=B-A;dist=dif.length;assert abs(R1-R2)<dist<R1+R2
 ex=dif.normalized();d0=(R1**2-R2**2+dist**2)/(2*dist);hh=math.sqrt(max(0,R1**2-d0*d0));base=A+d0*ex;ey=(Y-Y.dot(ex)*ex).normalized();ez=ex.cross(ey).normalized()
 ang=rad(27+7*math.sin(t*5.3)*(1-m));cen=base+hh*(ey*math.cos(ang)-ez*math.sin(ang))
 bind(ra,cen+V((offset,0,0)),v1,f);bind(ba,cen-V((offset,0,0)),v2,f)
 grip.location=cen;grip.keyframe_insert('location',frame=f)
 # After Mom takes over frame, younger releases; remote remains with Redhead at same 3D anchor, no duplicated prop.
 if k>=80:
  factor=smooth((k-80)/14);ba.rotation_quaternion=ba.rotation_quaternion.slerp(Q((1,0,0,0)),factor*.92);ba.keyframe_insert('rotation_quaternion',frame=f)
# Establishing setup -> true mother's closeup after interference. Camera placement is authored in world units under the original HouseUnits transform.
s4=next(m.camera for m in scene.timeline_markers if m.frame==79);s4.animation_data_clear();s4.data.lens=35
for frame,loc,tar in [(79,(-.82,1.93,4.57),(0,5.11,4.25)),(114,(-.74,2.05,4.59),(.02,5.11,4.33))]:
 s4.location=V(loc)/2.8;s4.rotation_euler=(V(tar)-V(loc)).to_track_quat('-Z','Y').to_euler();s4.keyframe_insert('location',frame=frame);s4.keyframe_insert('rotation_euler',frame=frame)
for fc in s4.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
# Perform expression switching on the genuine native head surface, no recreated faces.
import runpy
install=runpy.run_path(str(CODE/'actor_expression.py'))['install'];proof={};misc=RH/'donor/Misc'
install('Mom',[98,18],[(1,62),(62,None)],misc,proof)
install('Redhead',[102],[(68,None)],misc,proof);install('Brother',[102],[(80,None)],misc,proof)
(dst/'native-expression-proof.json').write_text(json.dumps(proof,indent=2))
scene.frame_set(1); b.context.view_layer.update(); b.context.preferences.filepaths.save_version=0
actors={};covered=set()
for role,p in objects.items():
 rows=[];held=[p,*p.children_recursive];covered.update(o.name for o in held)
 for o in sorted(held,key=lambda o:o.name):
  nm=o.name.lower();q={'object':o.name,'part_id':'root' if o==p else o.name}
  if o.type=='EMPTY':q.update(native_joint=True,rest_id='original donor '+o.name+' parent '+(o.parent.name if o.parent else 'none'))
  if o.type=='MESH':
   if ' | head' in nm:cat='face'
   elif any(x in nm for x in ('hair','curl','fringe','curtain','crop')):cat='hair'
   elif any(x in nm for x in ('sunglasses','optical','link.')):cat='accessory'
   else:cat='wardrobe'
   q['material_roles']={str(i):cat for i in range(len(o.material_slots))}
  rows.append(q)
 actors[role]={'parts':rows,'absent_regions':{'skin':'No separate skin-only material in canonical native: head skin matte is protected by hash of the entire packed genuine face atlas; hand skin is baked into canonical arm atlas. Only the distinct younger torso (which contains garment only) was modified. No head, arm, or skin pixel changed.'}}
camera=[m.camera.name for m in scene.timeline_markers];anchors={'remote':grip.name}
art={};
for o in scene.objects:
 if o.name in covered or o.name in camera or o==grip:continue
 cat='prop' if o==remote else ('light' if o.type=='LIGHT' else 'set')
 if o.type=='MESH' and o.name.startswith(('Exterior.','Living.Clock')):cat='environment' if o.name.startswith('Exterior.') else 'prop'
 art[o.name]={'category':cat,'collision_check':o.type=='MESH','asset_id':('mint-remote' if o==remote else 'original-house' if cat in ('set','environment') else 'original-clock' if cat=='prop' else 'light')}
if donormode:assert set(expected:=set(actors))=={'Redhead','Mother','YoungerBrother'}
inventory={'actors':actors,'art':art,'cameras':camera,'prop_anchors':anchors,'support_probes':[{'id':role+'-sole','object':p.name+' | Left Leg','local_point':[0,0,-.997],'distance':2.5} for role,p in objects.items()]}
sp=json.loads((REPO/'production-v1-system/stylized-spec.example.json').read_text());sp.update(episode='family-four-dibs',scene='s01-house-rule',attempt='try-02',backend='github-actions-linux-x64-cycles-cpu',resolution=[1080,1920],engine='CYCLES',output_ordinals=[0,0 if donormode else 113],blender_first_frame=1,dependencies=[])
dst=(P/'donor') if donormode else P;dst.mkdir(exist_ok=True)
(dst/'spec.json').write_text(json.dumps(sp,indent=2));(dst/'inventory.json').write_text(json.dumps(inventory,indent=2))
if donormode:
 import shutil;shutil.copyfile(P/'source-clock.json',dst/'source-clock.json')
b.data.orphans_purge(do_recursive=True)
for im in b.data.images:
 if not im.packed_file:continue
 raw=bytes(im.packed_file.data);h=hashlib.sha256(raw).hexdigest();ext='.jpg' if raw[:3]==b'\xff\xd8\xff' else '.png' if raw[:4]==b'\x89PNG' else '.bin';n=h+ext
 (dep/n).write_bytes(raw);im.filepath='//deps/'+n
 for ip in im.packed_files:ip.filepath='//deps/'+n
sp['dependencies']=sorted('deps/'+x.name for x in dep.iterdir() if x.is_file())
(dst/'spec.json').write_text(json.dumps(sp,indent=2))
b.ops.file.make_paths_relative();b.ops.wm.save_as_mainfile(filepath=str(dst/'native.blend'),compress=True,relative_remap=False)
