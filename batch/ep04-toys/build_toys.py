"""Native episode authoring only. No render. Use GitHub Actions for all images.
blender -b --python-exit-code 1 --python build_toys.py -- STAGE_ROOT REDHEAD DAD MISC PROPS v11 TOYS.blend
"""
import bpy as b, math as m, json, sys, random, hashlib, importlib.util, os
from pathlib import Path
from mathutils import Vector as V, Quaternion as Q
from math import pi, sin, cos, radians as rad
A,RED,DAD,FACES,PROPS,VERSION,OUT=sys.argv[sys.argv.index('--')+1:]
A,RED,DAD,FACES,PROPS,OUT=[Path(t).resolve() for t in [A,RED,DAD,FACES,PROPS,OUT]]
assert VERSION in ('v11','v12')
ART=VERSION=='v12'
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene; C=S.collection
S.name='Jax Family | For the Baby'; S.frame_start=1; S.frame_end=1200; S.render.fps=30;S.render.fps_base=1
S.render.resolution_x=1080;S.render.resolution_y=1920;S.render.resolution_percentage=100
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=12 if ART else 8;S.cycles.use_denoising=True;S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.compression=45
S.render.use_persistent_data=True
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.33 if ART else 0
S.world=b.data.worlds.new('Soft daylight');S.world.use_nodes=True
bg=S.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.52,.67,.90,1);bg.inputs[1].default_value=.36
S['authorization']='Production render only on owner GitHub Actions';S['episode']='EP04';S['stage']=VERSION;S['clock']='40 seconds, exact 30 fps 1200-frame cadence; owner-provided reference 2400 source frames at 60'
S['roles']='Redhead older narrator; DadTank father; BabySister toddler; WindowMom mother; responders separately distinct'
S['language_policy']='owner_vi_batch_20261231: Vietnamese voice/subtitle; authorized original source BGM/SFX where separation is truthful';S['qa']='Unapproved native authoring candidate. No render, UGC release, face-art or rights claim.'
B={}; M={}; rng=random.Random(11404)
def color(h):return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))
def mat(h,r=.68,metal=0,em=0):
 k=h,r,metal,em
 if k not in M:
  x=b.data.materials.new(h);x.use_nodes=True;x.diffuse_color=(*color(h),1)
  p=x.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=x.diffuse_color;p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=metal
  p.inputs['Emission Color'].default_value=x.diffuse_color;p.inputs['Emission Strength'].default_value=em
  M[k]=x
 return M[k]
def mesh(n,k,v,f,l,ma,parent=None):
 ma=mat(ma) if isinstance(ma,str) else ma
 k=(k,ma.name)
 if k not in B:
  d=b.data.meshes.new(n+' geometry');d.from_pydata(v,[],f);d.materials.append(ma);d.update();B[k]=d
 o=b.data.objects.new(n,B[k]);C.objects.link(o);o.parent=parent;o.location=l;return o
def empty(n,l=(0,0,0),p=None):
 o=b.data.objects.new(n,None);C.objects.link(o);o.parent=p;o.location=l;o.empty_display_size=.14;return o
def box(n,l,d,ma,p=None,r=0):
 x,y,z=[v/2 for v in d];o=mesh(n,('cube',d),[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],l,ma,p)
 if r:
  q=o.modifiers.new('Machined softened edge','BEVEL');q.width=r;q.segments=3 if ART else 2;o.modifiers.new('Weighted planar normals','WEIGHTED_NORMAL')
 return o
def ball(n,l,d,ma,p=None,N=14,K=10):
 x,y,z=d;v=[(0,0,z)]+[(x*sin(pi*i/K)*cos(2*pi*j/N),y*sin(pi*i/K)*sin(2*pi*j/N),z*cos(pi*i/K)) for i in range(1,K) for j in range(N)]+[(0,0,-z)]
 f=[(0,1+j,1+(j+1)%N) for j in range(N)]
 for i in range(K-2):
  for j in range(N):
   a=1+i*N+j;c=1+i*N+(j+1)%N;f.append((a,a+N,c+N,c))
 f += [(len(v)-1,len(v)-1-N+(j+1)%N,len(v)-1-N+j) for j in range(N)]
 o=mesh(n,('sphere',d,N,K),v,f,l,ma,p)
 for q in o.data.polygons:q.use_smooth=True
 return o
def line(n,a,c,w,ma,p=None):
 a,c=V(a),V(c);o=box(n,(a+c)/2,(w,w,(c-a).length),ma,p,min(w/4,.04));o.rotation_euler=(c-a).to_track_quat('Z','Y').to_euler();return o
ffont=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
FONT=b.data.fonts.load(str(ffont)) if ffont.is_file() else None
def text(n,s,l,size,ma,p):
 f=b.data.curves.new(n,'FONT');
 if FONT:f.font=FONT
 f.body=s;f.size=size;f.align_x='CENTER';f.align_y='CENTER'
 o=b.data.objects.new(n,f);C.objects.link(o);o.parent=p;o.location=l;o.rotation_euler.x=pi/2;f.materials.append(mat(ma));return o
def area(n,l,t,power,rgb,size):
 d=b.data.lights.new(n,'AREA');d.energy=power;d.color=rgb;d.shape='DISK';d.size=size
 o=b.data.objects.new(n,d);C.objects.link(o);o.location=l;o.rotation_euler=(V(t)-o.location).to_track_quat('-Z','Y').to_euler();return o
def f(t): return min(1200,max(1,round(t*30)+1))
def key(o,k,t,v):
 setattr(o,k,v);o.keyframe_insert(data_path=k,frame=f(t))
def anim(o,rows,kind='location'):
 for t,u in rows:key(o,kind,t,u)
def linear(o,ids=None,method='LINEAR'):
 if not (o.animation_data and o.animation_data.action):return
 for fc in o.animation_data.action.fcurves:
  if ids is not None and fc.data_path not in ids:continue
  for k in fc.keyframe_points:
   if k.interpolation=='CONSTANT':continue
   if method=='CLAMP':k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
   else:k.interpolation=method
def visible(root,t0,t1):
 for o in [root,*root.children_recursive]:
  if t0>0:key(o,'hide_render',0,True)
  key(o,'hide_render',t0,False)
  if t1<40:key(o,'hide_render',t1,True)
  linear(o,{'hide_render'},'CONSTANT')
def placement(o,t,p,yaw=0,pitch=0,roll=0):
 o.rotation_mode='QUATERNION';key(o,'location',t,p);key(o,'rotation_quaternion',t,Q((0,0,1),rad(yaw))@Q((1,0,0),rad(pitch))@Q((0,1,0),rad(roll)))
def place(o,rows):
 for t,x,y,z,yaw,*pr in rows:placement(o,t,(x,y,z),yaw,*pr)
 linear(o,method='CLAMP')
def limb(role,j): return b.data.objects[role+' '+j]
def eu(role,j,rows):
 for t,x,y,z in rows:key(limb(role,j),'rotation_euler',t,(rad(x),rad(y),rad(z)))
 linear(limb(role,j),method='CLAMP')
def append(path):
 with b.data.libraries.load(str(path),link=False) as (src,dst): dst.objects=src.objects
 for o in dst.objects:
  if o and o.name not in C.objects:C.objects.link(o)
  if o:o.animation_data_clear()
 return [o for o in dst.objects if o]
append(RED);append(DAD)
red=b.data.objects['Redhead'];dad=b.data.objects['DAD | R6'];red['family_actor_id']='Redhead';dad['family_actor_id']='DadTank'
stsp=importlib.util.spec_from_file_location('authorized_stage',A/'scripts/stage.py');st=importlib.util.module_from_spec(stsp);stsp.loader.exec_module(st)
st.S=S;st.C=C;st.cache={};st.mc={};st.B=st.color('110c17');st.W=st.color('ffffff')
def minor(n,hair,head,skin,cloth,scale,faceids):
 st.cache={};r=st.actor(n,(0,0,3*scale),scale,'normal',hair,None,cloth,head)
 h=b.data.objects[n+' | Head'];face=next(o for o in h.parent.children if o.name.startswith('Face'))
 for o in list(face.children):
  if o.name!=n+' hair': b.data.objects.remove(o,do_unlink=True)
 source=b.data.objects['Redhead | Head'].data.uv_layers.active.data
 for d,s in zip(h.data.uv_layers.active.data,source,strict=True):d.uv=s.uv
 r['family_actor_id']=n;r['authorized_native_r6_base']='jax/avatar.json'
 for ob in r.children_recursive:
  if ob.type=='MESH' and ob.name.startswith('Plate'):
   ob.data=ob.data.copy();ob.data.materials.clear();ob.data.materials.append(mat(skin))
 expressions(h,faceids,(*color(skin),1))
 return r
def expressions(h,states,skin=None):
 # Preserve the canonical *active* lighting stack and only replace the genuine
 # facial texture feed. Redhead renders with Emission/AO/HueSat, unlike Dad and Baby.
 original=h.data.materials[0];ma=original.copy();ma.use_nodes=True;h.data.materials[0]=ma
 n=ma.node_tree;pr=next(x for x in n.nodes if x.type=='BSDF_PRINCIPLED')
 output=[x for x in n.nodes if x.type=='OUTPUT_MATERIAL' and x.is_active_output and x.target in {'ALL','CYCLES'}]
 assert len(output)==1 and len(output[0].inputs['Surface'].links)==1,h.name
 surface=output[0].inputs['Surface'].links[0].from_node
 previous=None
 if surface.type=='EMISSION':
  assert h.name=='Redhead | Head'
  previous=next(x for x in n.nodes if x.type=='TEX_IMAGE' and x.image and x.image.name=='Redhead Misc 18')
  legacy=[k for k in previous.outputs['Color'].links if k.to_node.type=='HUE_SAT' and k.to_socket.name=='Color']
  assert len(legacy)==1,h.name
  sink=legacy[0].to_socket
  image=previous.image;p,q=tuple(image.size)
  corners=[tuple(image.pixels[(x+y*p)*4:(x+y*p)*4+4]) for x,y in ((0,0),(p-1,0),(0,q-1),(p-1,q-1))]
  assert all(c==corners[0] for c in corners) and corners[0]==tuple(original.diffuse_color),(h.name,corners)
  skin=corners[0]
 else:
  assert surface==pr,(h.name,surface.type)
  sink=pr.inputs['Base Color']
  if skin is None:skin=tuple(sink.default_value)
 for lk in list(sink.links):n.links.remove(lk)
 root=n.nodes.new('ShaderNodeRGB');root.outputs[0].default_value=skin;pix=root.outputs[0]
 for mid in sorted(set(x for _,x in states)):
  im=b.data.images.load(str(FACES/('texture.%04d.png'%mid)),check_existing=True)
  if not im.packed_file:im.pack()
  tx=n.nodes.new('ShaderNodeTexImage');tx.image=im;tx.label='Verified original Misc '+str(mid);tx.extension='EXTEND'
  if previous is not None:
   tx.interpolation=previous.interpolation;tx.projection=previous.projection;tx.extension=previous.extension
   for l in previous.inputs['Vector'].links:n.links.new(l.from_socket,tx.inputs['Vector'])
  layer=n.nodes.new('ShaderNodeMixRGB');n.links.new(tx.outputs['Alpha'],layer.inputs[0]);n.links.new(tx.outputs['Color'],layer.inputs[2]);layer.inputs[1].default_value=skin
  sel=n.nodes.new('ShaderNodeMixRGB');sel.name='Misc%04d'%mid;n.links.new(pix,sel.inputs[1]);n.links.new(layer.outputs[0],sel.inputs[2]);pix=sel.outputs[0]
  for t,q in states:
   sel.inputs[0].default_value=float(mid==q);sel.inputs[0].keyframe_insert('default_value',frame=f(t))
 for fc in n.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
 n.links.new(pix,sink);ma['authorized_misc_ids']=sorted(set(x for _,x in states))
 ma['actual_misc_source_path']='active canonical shader via same legacy texture socket'
 if previous is not None:ma.diffuse_color=skin

expressions(b.data.objects['Redhead | Head'],[(0,47),(4.1666667,32),(6.1333333,102),(7.3333333,47),(10.9,20),(12.46,17),(14.05,39),(15.68,98),(18.5,20),(21.82,18),(23.5,47),(26.25,52),(27.6,113),(29.65,102),(35.3,20),(38.22,18),(39.26,102)],(*color('ffe0b2'),1))
expressions(b.data.objects['R6 | Head'],[(0,59),(4.1666667,39),(5.7,59),(9.18,24),(10.05,18),(12.55,5),(17.65,31),(20.99,135),(22.10,102),(31.07,32),(33.0,18),(36.87,31),(38.67,5)])
baby=minor('BabySister','rosa','e6eff7','9cbfda','262337',.403,[(0,44),(7.4,18),(12.59,23),(16.53,17),(17.75,102),(19.55,99),(21.1,18),(35.31,18),(36.95,17),(38.3,18)])
for s in ('Left','Right'):
 thigh=b.data.objects['BabySister | '+s+' Leg'];thigh.data=thigh.data.copy();thigh.data.materials.clear();thigh.data.materials.append(mat('f7eee2'))
mom=minor('WindowMom','mom','e8e5e8','efbdab','78afcd',.82,[(0,18),(27,20),(27.43,102)])
ff1=minor('RespondingFirefighterA','dad','674b42','efb78a','364255',.75,[(0,18),(34.3,5)])
ff2=minor('RespondingFirefighterB','mom','393649','c08860','364255',.71,[(0,18),(34.4,5)])
walkers=[minor('Commuter'+str(i),'dad' if i%2 else 'rosa','4c4239','d79e79',c,.72+i*.04,[(0,20)]) for i,c in enumerate(('a05d39','315464','586843'))]
for a in [red,baby,mom,ff1,ff2,*walkers]:
 a.rotation_mode='QUATERNION'
 for o in [a,*a.children_recursive]:
  if o.type=='EMPTY':
   o['native_rest_matrix_basis_json']=json.dumps([[float(v) for v in q] for q in o.matrix_basis])
   o['native_parent_name_at_intake']=o.parent.name if o.parent else ''
   o['native_rotation_mode_at_intake']=o.rotation_mode
for o in [mom,ff1,ff2,*walkers]:
 o['scene_support_actor']=True
if path:=os.getenv('TOYS_DONOR_SNAPSHOT'):
 # Same cast input in a true independently reloadable cast-only native file. It is
 # a neutral baseline, not an outfit approval or publication of the packed rig.
 tmp=b.data.cameras.new('Neutral cast evidence camera data'); ca=b.data.objects.new('Neutral cast evidence camera',tmp);C.objects.link(ca)
 ca.location=(0,-18,7);ca.rotation_euler=(V((0,0,2.9))-ca.location).to_track_quat('-Z','Y').to_euler();S.camera=ca
 b.context.preferences.filepaths.save_version=0
 S.frame_set(1);b.context.view_layer.update()
 b.ops.file.pack_all();b.ops.wm.save_as_mainfile(filepath=str(Path(path).resolve()),compress=True)
 if os.getenv('TOYS_DONOR_ONLY')=='1':
  print('TOYS_NATIVE_DONOR_ONLY: independently reopenable neutral baseline, NO RENDER');raise SystemExit(0)
 b.data.objects.remove(ca,do_unlink=True);b.data.cameras.remove(tmp)

# Distinct locations authored from blank geometry on one stage; no complete map import.
FLOOR='a88467'; ivory='f0dbcc'; oak='a5664a'; dark='685244'; blush='e2aab8'; rose='b15664'; moss='789f53'; asphalt='626b76'; sky='9ccbe3'
entry=empty('SET Entry and stairless hall')
box('Entry maple floor',(0,1,-.15),(15,16,.3),FLOOR,entry)
# The open doorway is structural negative space, never a painted rectangle through a performer.
box('Entry west wall',(-5.2,8,3.8),(5.1,.27,7.6),ivory,entry)
box('Entry east wall',(4.9,8,3.8),(5.7,.27,7.6),ivory,entry)
box('Entry seam header',(-.3,8,7.22),(4.1,.30,.8),ivory,entry)
for x in (-2.52,2.5):
 box('Door clear stained casing',(x,7.93,3.43),(.17,.45,6.85),oak,entry,.035)
box('Door stained lintel',(0,7.93,6.94),(5.18,.45,.18),oak,entry,.035)
d=empty('Entry door swung away from hand path',(2.52,8,0),entry);d.rotation_euler.z=rad(-112)
box('Door real thickness',(2.13,0,3.36),(4.24,.19,6.69),'924c37',d,.08)
for zz in (1.33,4.39):box('Door inset panel',(2.11,-.11,zz),(3.76,.09,2.15),'b06a4a',d,.08)
ball('Bronze knob',(3.95,-.19,3.27),(.13,.11,.13),'d0a565',d)
cs=importlib.util.spec_from_file_location('ep04_entry_clearance',Path(__file__).resolve().with_name('entry_clearance.py'))
clearance=importlib.util.module_from_spec(cs);cs.loader.exec_module(clearance);clearance.apply(b.data.objects)
box('Entry hall inner panel',(-7.46,1,3.75),(.19,15,7.5),ivory,entry)
box('Entry hall outer panel',(7.46,1,3.75),(.19,15,7.5),ivory,entry)
box('Entry rug',(0,.31,.018),(8,8,.036),'a54848',entry,.06)
for i in (-3.75,3.75):box('Hall rug selvedge',(i,.31,.04),(.11,7.79,.012),'ebb189',entry)
room=empty('SET playroom',(29,0,0))
box('Playroom herringbone base',(0,1,-.15),(18,16,.3),'ba8d68',room)
box('Playroom back uninterrupted',(0,8,3.84),(18,.20,7.7),'ddc4ab',room)
box('Playroom west wall',(-9,1,3.84),(.18,14,7.7),'e2c8b4',room)
box('Playroom east wall',(9,1,3.84),(.18,14,7.7),'e2c8b4',room)
box('Playroom circular rug mat',(0,.64,.023),(11,8.1,.045),'798b9e',room,.16)
box('Room sofa warm back',(-5,5.1,1.36),(5.1,1.15,2.50),'c8917e',room,.28)
box('Room sofa warm seat',(-5,4.0,.88),(5.1,2.55,.72),'dba38d',room,.23)
for side in (-1,1):box('Sofa crafted arm',(-5+side*2.56,4.07,1.23),(.45,2.55,1.76),'c78d76',room,.23)
box('Room toy cupboard',(5.9,6.1,2.05),(3.21,1.30,4.1),'8b5f51',room,.10)
for z in (.76,1.91,3.05):box('Toy cabinet shelf',(5.9,5.41,z),(3.13,.10,.11),'e2b592',room)
nursery=empty('SET moonlit nursery',(58,0,0))
box('Nursery floor',(0,1,-.16),(16,16,.32),'a78989',nursery)
box('Nursery pink back',(0,8,3.63),(16,.23,7.4),blush,nursery)
box('Nursery pink side',(-8,.3,3.63),(.25,15,7.4),blush,nursery)
box('Nursery dark window inset',(-3.6,7.82,4.68),(4.5,.20,3.92),'3c5075',nursery,.07)
for x in (-5.83,-3.6,-1.37):box('Nursery painted mullion',(x,7.67,4.68),(.14,.14,4.16),'efcad1',nursery,.024)
ball('Distant night moon token',(-4.75,7.69,5.48),(.30,.021,.30),mat('e6d3ab',.7,em=.35),nursery)
crib=empty('Baby private toy barricade crib',(0,2.5,0),nursery)
box('Crib support platform',(0,0,.71),(6.25,3.5,.35),'f2e7dc',crib,.085)
box('Crib padded cover',(0,0,.93),(6.02,3.29,.18),'c8bde2',crib,.10)
for y in (-1.85,1.85):
 for k in range(12):
  x=-3.01+k*.549;box('Crib standing rail',(x,y,1.81),(.11,.13,2.25),'f6eadd',crib,.03)
 box('Crib cap',(0,y,2.97),(6.36,.24,.22),'f6eadd',crib,.045)
for x in (-3.17,3.17):
 for y in (-1.85,1.85):box('Crib corner base',(x,y,1.51),(.25,.26,3.0),'efddd4',crib,.045)
street=empty('SET front walk and bus stop',(115,0,0))
box('Street residential ground',(0,4,-.26),(54,54,.50),moss,street)
box('Empty morning road',(0,1,.01),(51,11,.12),asphalt,street,.10)
box('Pedestrian pavement',(0,7,.100),(49,2.7,.15),'c7bba8',street,.10)
for x in range(-22,24,5):box('Road lane inset paint',(x,1,.079),(2.15,.063,.009),'ded8a7',street)
bs=empty('Hand-built blue-roof bus shelter',(4.1,9.1,0),street)
for x in (-2.34,2.34):
 for y in (-1.26,1.26): box('Shelter metal post',(x,y,2.62),(.19,.20,5.24),'586579',bs,.034)
box('Shelter seating',(0,.70,.99),(4.57,.72,.23),'a5917c',bs,.10)
box('Shelter blue fascia',(0,0,5.36),(5.4,3.24,.28),'355d87',bs,.12)
box('Shelter bus sign plaque',(0,-1.66,5.28),(2.58,.12,.56),'234567',bs,.11)
text('Shelter text','BUS STOP',(0,-1.735,5.28),.29,'fff1de',bs)
window=empty('SET window-cut interior',(85,0,0))
box('Window room floor',(0,0,-.15),(14,14,.3),'b18872',window)
for x in (-5.1,5.1):box('Window opening wall sides',(x,4,3.7),(4.1,.28,7.4),'e7d0b4',window)
box('Window sill half-wall',(0,4,1.19),(6.2,.28,2.4),'e7d0b4',window)
box('Window lintel',(0,4,6.7),(6.2,.31,1.37),'e7d0b4',window)
for x in (-2.94,0,2.94):box('Window frame upright',(x,3.84,4.33),(.15,.28,4.06),'f2ded0',window,.04)
box('Sill ledge',(0,3.78,2.42),(6.33,.60,.16),'ebcab9',window,.06)
cur=[]
for side in (-1,1):
 c=empty('Curtain on rail '+str(side),(side*1.43,3.58,0),window);cur.append(c)
 for i in range(12):
  q=(i-5.5)*.22;box('Pleated curtain narrow',(q,.065*cos(i*1.75),4.31),(.25,.19,3.8),'a94f52' if i%2==0 else 'b85a5a',c,.075)
 key(c,'location',27.01,(side*1.43,3.58,0));key(c,'location',27.69,(side*2.67,3.58,0))
box('Window distant scenic exterior',(0,11,4.63),(28,.10,11.7),'92b7c3',window)
lawn=empty('SET family lawn and neighborhood',(159,0,0))
box('Fenced family field',(0,1,-.23),(54,63,.46),'7b9e53',lawn)
box('House lavender siding',(4.2,21,3.9),(19,10,7.8),'94809c',lawn,.15)
box('Outdoor toy reveal walk',(0,-4.68,.013),(3.07,30.9,.026),'b6afa3',lawn,.023)
box('House field side landing',(4,15.5,.19),(9,2.8,.38),'b7aa9e',lawn,.10)
def roof(n,l,w,d,h,ma,p):
 x,y=w/2,d/2
 return mesh(n,('gable',w,d,h),[(-x,-y,0),(x,-y,0),(x,y,0),(-x,y,0),(0,-y,h),(0,y,h)],[(0,3,2,1),(0,1,4),(0,4,5,3),(4,1,2,5),(3,5,2)],l,ma,p)
roof('House cut-ridge slate roof',(4.2,21,7.83),19.7,10.65,2.94,'60566c',lawn)
box('House front entry',(1.55,15.94,1.79),(2.46,.14,3.58),'a4635b',lawn,.06)
for x in (-2.07,6.9,10.5):
 box('Lavender house broad window',(x,15.93,4.57),(2.68,.13,2.64),'d4c8c8',lawn,.10)
 box('House front blue light glazing',(x,15.85,4.57),(2.34,.08,2.30),'83a9c2',lawn,.04)
 box('Window muntin',(x,15.78,4.57),(.102,.09,2.29),'ecddda',lawn)
for x in range(-23,23,2):
 box('Property fence picket',(x,25,1.07),(.23,.19,2.15),'ccb7a1',lawn,.06)
for z in (.61,1.51):box('Property fence rail',(0,25,z),(46,.12,.13),'c6b39c',lawn)
for x,y in [(-21,15),(-18,21),(17,20),(21,22),(-13,25),(13,26)]:
 box('Scenic native trunk',(x,y,1.83),(.34,.39,3.7),'72574b',lawn,.13)
 for dx,dy,dz in ((1,0,0),(-1,.6,.3),(0,-.3,1.1)):ball('Scenic round leaf masses',(x+dx,y+dy,3.9+dz),(1.62,1.50,1.70),'72914d',lawn)
if ART:
 for i in range(19):
  box('V1.2 entry warm maple strip',(-7.32+.77*i,1,.002),(.025,15,.004),'896a57',entry)
 for i in range(13):
  box('V1.2 exterior shallow siding reveal',(4.2,15.997,.42+i*.58),(18.8,.010,.018),'887391',lawn)
 for i in range(90):
  x,y=rng.uniform(-25,25),rng.uniform(-28,25)
  if abs(x)>18 or abs(y)>21:ball('V1.2 grass rounded patch',(x,y,.015),(rng.uniform(.22,.67),rng.uniform(.21,.65),.018),'678c49',lawn)
for p,c,h in [(0,(1,.89,.79),(0,2,2)),(29,(1,.90,.80),(0,1,2)),(58,(.56,.68,1),(0,2,1)),(85,(.80,.91,1),(0,3,2)),(115,(.94,.97,1),(0,1,0)),(159,(1,.94,.80),(0,0,1))]:
 area('Distinct sequence key '+str(p),(p-4,-3,10),(p+h[0],h[1],h[2]),1100 if p<90 else 3500,c,9)
 area('Broad soft fill '+str(p),(p+4,3,7),(p,0,2),700 if p!=58 else 210,(.82,.89,1),8)
 if ART:area('V1.2 warm bounce '+str(p),(p+4,6,5),(p,0,1),220,(1,.78,.55),8)
sunb=b.data.lights.new('Exterior sun','SUN');sunb.color=(1,.94,.88);sunb.energy=.58 if ART else .66
sun=b.data.objects.new('Exterior sun',sunb);C.objects.link(sun);sun.rotation_euler=(rad(43),rad(-19),rad(-28))
# Each specialty mesh is a unique, licensed asset intake before any manually made set dressing.
manifest=json.loads((Path(__file__).resolve().parent/'prop_sources.json').read_text())
GLB={}
for n,meta in manifest.items():
 p=PROPS/(n+'.glb');assert hashlib.sha256(p.read_bytes()).hexdigest()==meta['sha256'],n
 old=set(b.data.objects);b.ops.import_scene.gltf(filepath=str(p));objs=[o for o in b.data.objects if o not in old]
 b.context.view_layer.update()
 meshes=[(o.data,o.matrix_world.copy()) for o in objs if o.type=='MESH']
 coords=[mx@V(c) for d,mx in meshes for c in [tuple(v.co) for v in d.vertices]]
 mn=V(tuple(min(v[i] for v in coords) for i in range(3)));mx=V(tuple(max(v[i] for v in coords) for i in range(3)))
 for o in objs:b.data.objects.remove(o,do_unlink=True)
 GLB[n]=(meshes, V(((mn.x+mx.x)/2,(mn.y+mx.y)/2,mn.z)),mx-mn)
def glb(n,asset,d,l=(0,0,0),p=None,tint=None):
 parts,base,sz=GLB[asset];o=empty(n,l,p);o['asset_url']=manifest[asset]['license_evidence'];o['asset_sha256']=manifest[asset]['sha256'];o['asset_license']='CC0'
 mul=d/max(sz.xy) if asset!='plane' else d/max(sz)
 for i,(dat,tr) in enumerate(parts):
  q=b.data.objects.new(n+' mesh '+str(i),dat if tint is None else dat.copy());C.objects.link(q);q.parent=o
  q.matrix_local=tr.copy();q.location=(tr.translation-base)*mul;q.scale*=mul
  if tint:
   for j,ma in enumerate(q.data.materials):
    if not ma or not ma.use_nodes:continue
    sh=next((k for k in ma.node_tree.nodes if k.type=='BSDF_PRINCIPLED'),None)
    if not sh:continue
    rgb=tuple(sh.inputs['Base Color'].default_value)[:3];nam=ma.name.lower()
    if ('car' in nam or 'body' in nam or 'paint' in nam or (max(rgb)-min(rgb)>.17 and max(rgb)>.20)) and 'glass' not in nam and 'window' not in nam:
     q.data.materials[j]=mat(tint,.31,.10)
  if ART:q['v12_art_only']='Original licensed component retained; no anchor or geometry movement between versions'
 return o
toy=glb('P01 unique carry-size fire engine','toy-firetruck',2.15)
toy['absolute_scale_rule']='carryable toy by a single parent, separate licensed mesh from actual street pumper'
train=glb('P02 red and honey wooden engine','toy-train',1.8)
engine=glb('P08 actual street fire pumper','firetruck',8.75,p=lawn)
engine['absolute_scale_rule']='full-size truck grounded on w h e e l s; separate licensed mesh from carried toy'
plane=glb('P09 full passenger-scale aircraft','plane',14.8,p=lawn)
# In-world legible signs localized per owner Vietnamese batch override; exact story function remains.
def sign(name,words,l=(0,0,0),p=None):
 s=empty(name,l,p);box(name+' lacquered placard',(0,0,0),(3.58,.134,1.56),'f0e4c8',s,.105)
 box(name+' print border',(0,-.070,0),(3.32,.016,1.33),'ddbb92',s,.082)
 box(name+' neutral print',(0,-.081,0),(3.19,.013,1.22),'f1e5cf',s,.075)
 lines=words.split('|')
 for i,w in enumerate(lines):text(name+' word row '+str(i),w,(0,-.097,(len(lines)-1)*.20-i*.40),min(.4,4.82/max(1,len(w))), '333945',s)
 return s
for_baby=sign('First claim sign','CHO|EM BÉ!')
not_yet=sign('First gate sign','CHƯA!|ĐANG THỬ!')
train_sign=sign('Second claim sign','CHO|EM BÉ!')
rating=sign('Older brother sharing report','CHIA SẺ:|F')
still=sign('Repeated punchline sign','VẪN|ĐANG THỬ')
# Original decorative geometries, not substitutes for licensed specialty props.
def ring(n,l,r,R,W,ma,p=None):
 v=[]
 for i in range(36):
  a=2*pi*i/36
  for j in range(8):
   u=2*pi*j/8;v.append(((r+R*cos(u))*cos(a),(r+R*cos(u))*sin(a),W*sin(u)))
 fs=[(i*8+j,i*8+(j+1)%8,((i+1)%36)*8+(j+1)%8,((i+1)%36)*8+j) for i in range(36) for j in range(8)]
 return mesh(n,('ring',r,R,W),v,fs,l,ma,p)
for scale in (1.0,.88): ring('Room perimeter train steel rail',(0,1,.087),2.55*scale,.050,.064,'7f6b50',room)
for i in range(36):
 a=i*2*pi/36;o=box('Wooden short gauge sleeper',(2.42*cos(a),1+2.42*sin(a),.054),(.38,.17,.078),'b17e50',room,.032);o.rotation_euler.z=a
for i in range(27):
 x=rng.uniform(-7.4,7.1);y=rng.uniform(3.4,6.0);h=rng.uniform(.44,.78)
 o=box('Friday collecting pile original block',(x,y,h*.5),(h,h*.85,h),('d57d4b','e4b763','6b9cac','a06d7b','95a766')[i%5],room,min(h*.11,.09))
 o.rotation_euler.z=rng.uniform(-1,1);visible(o,10.833,19.533)
for i in range(18):
 x=rng.uniform(-2.48,2.48);y=rng.uniform(-1.55,1.55);h=rng.uniform(.42,.66)
 o=box('Barricade recovered toy block',(x,y,1.14+h*.5),(h,h*.79,h),('d57d4b','e4b763','6b9cac','a06d7b','95a766')[i%5],crib,.069)
 o.rotation_euler.z=rng.uniform(-1,1);visible(o,20.0,23.17)
# Backfill a little stationary toy mixture; geometry not placed on paths that actors use.
for i in range(11):
 x=(i%6-2.5)*.56;y=5.7+(i//6)*.61
 o=ball('Collectible toy simple ball decorative only',(x,y,.26),(.26,.26,.26),('d9916d','e7bf68','8e9e93','7687a2')[i%4],room)
 visible(o,10.833,19.533)
hat=empty('Unique removable engineer cap')
ball('Engineer cap crown',(0,0,.105),(.60,.49,.30),'707b8a',hat);box('Engineer cap brim',(0,-.22,.036),(1.15,.68,.075),'686c76',hat,.084)
box('Engineer cap stripe',(0,-.44,.118),(.65,.12,.16),'aba8a5',hat,.053)
bear=glb('P03 withheld licensed teddy bear','plush',1.25)
visible(bear,12.50,14.05)
collection=[]
for row,(c,x) in enumerate(zip(('b54847','c58642','d1ad4d','779e52','547aa8','8a638b'),(-14,-8.4,-2.8,2.8,8.4,14),strict=True)):
 for i in range(5):
  a=('car','van','small-truck','car','van')[i]
  p=glb('Lawn aligned vehicle %02d-%02d'%(row,i),a,3.72,(x,-6+i*4.65,0),lawn,c)
  p.rotation_euler.z=rad(2 if row%2==0 else -2);collection.append(p);visible(p,27.80,31.03)
for i,r in enumerate(walkers):
 wheel=empty('Original walk-home steering wheel '+str(i));r['source_role']='commuter who has lost vehicle'
 ring('Steering wheel rim',(0,0,0),.40,.070,.06,'4c4b51',wheel).rotation_euler.x=pi/2
 for ang in (0,pi/3,-pi/3):
  o=box('Steering wheel spoke',(0,0,0),(.94,.085,.075),'5c5961',wheel,.03);o.rotation_euler.y=ang
 p0=(112+i*3.0,5.97,2.05);p1=(115.2+i*3.0,5.35,2.05)
 place(wheel,[(26.20,*p0,0),(27.0,*p1,0)]);visible(wheel,26.20,27.0)
 place(r,[(26.20,p0[0],6.32,3*r.scale.z,-76),(27,p1[0],5.71,3*r.scale.z,-76)])
 visible(r,26.20,27)
 for side,p in [('Left',1),('Right',-1)]:
  eu(r.name,side+' Arm',[(26.20,-51,0,p*12),(26.59,-53,0,p*12),(27,-51,0,p*12)])
  eu(r.name,side+' Leg',[(26.20,-19*p,0,0),(26.45,23*p,0,0),(26.72,-21*p,0,0),(27,14*p,0,0)])
# A physical chain established in world space. The floor-supported toy and the real engine do not share any root.
redz=2.610;dscale=dad.scale.copy();dad.scale*=.81;dz=dad.location.z*.81
# Off-camera relocations are hard cuts with continuity preserved inside these location blocks.
redloc=[
 (0,-3.56,2.12,redz,-17),(1.48,-3.56,2.12,redz,27),(2.31,-3.51,2.08,redz,27),(3.00,-3.47,2.11,redz,47),
 (5.68,2.89,1.94,redz,-13),(7.30,2.89,1.91,redz,-17),(7.33,163.0,2.22,redz,-14),(8.94,163.01,2.21,redz,-18),
 (8.97,25.5,2.75,redz,-17),(10.81,25.5,2.75,redz,-14),(10.84,25.53,2.77,redz,-9),(14.0,25.53,2.77,redz,25),
 (15.70,25.53,2.77,redz,13),(16.51,25.53,2.77,redz,7),(16.54,55.1,.84,redz,-10),(17.63,55.11,.85,redz,-13),
 (17.66,25.53,2.77,redz,9),(19.51,25.53,2.77,redz,31),(19.54,-3.1,2.31,redz,35),(20.29,-3.1,2.31,redz,34),
 (20.32,55.13,1.84,redz,19),(20.93,55.12,1.84,redz,23),(20.96,26.58,3.50,redz,21),(23.11,26.58,3.50,redz,26),
 (23.15,112.2,8.54,redz,-26),(24.91,112.24,8.53,redz,-12),(26.96,112.25,8.53,redz,-24),
 (27.0,83.73,1.44,redz,154),(27.77,83.82,1.46,redz,157),(27.80,147.9,13.52,redz,-14),(29.64,147.9,13.52,redz,-14),
 (29.67,148.75,11.55,redz,-12),(31.02,148.76,11.55,redz,-12),(31.04,155.15,5.13,redz,-12),(38.2,155.15,5.13,redz,-10),
 (38.23,156.22,-1.66,redz,-7),(39.78,156.22,-1.66,redz,-7),(39.97,156.22,-1.66,redz,-10)]
place(red,redloc)
dadloc=[
 (0,0,8.61,dz,0),(0.30,0,7.98,dz,0),(.76,.02,7.11,dz,0),(1.04,.02,6.58,dz,0),(1.44,.02,6.22,dz,0),
 (1.47,.02,5.92,dz,-7),(2.14,.29,5.91,dz,-10),(2.98,.30,5.92,dz,-10),
 (3.02,.58,4.51,dz,-20),(3.28,.65,4.17,dz,-19,45),(3.57,.83,3.84,dz,-22,58),(4.12,.59,4.09,dz,-17,4),
 (4.15,.4,4.65,dz,-13),(5.66,.36,4.68,dz,-13),(5.70,-.93,3.61,1.18,0,87),(7.29,-.85,3.54,1.18,0,88),
 (7.33,159.1,4.72,dz,-17),(8.94,159.11,4.72,dz,-18),(8.97,30.28,4.46,1.18,0,85),(9.98,30.33,4.39,1.18,0,85),
 (10.0,30.33,4.39,1.18,0,85),(10.80,30.33,4.38,1.18,0,84),(10.83,29.9,2.89,dz,-14),(12.49,29.89,2.86,dz,-15),
 (12.51,29.2,2.34,dz,-13),(13.98,29.15,2.34,dz,-15),(14.02,29.91,4.22,dz,-12),(17.64,29.91,4.22,dz,-12),
 (17.67,30.13,4.62,2.07,-17,63),(19.50,30.14,4.62,2.06,-17,63),(19.53,.2,5.0,dz,9),(20.95,.2,5.0,dz,9),
 (20.98,30.25,4.18,1.16,-9,86),(22.04,30.25,4.19,1.16,-9,88),(23.13,30.25,4.17,1.16,-9,88),
 (23.17,159,-1.6,1.18,0,88),(31.03,159,-1.6,1.18,0,88),(32.6,159,-1.87,1.18,0,88),(33.87,159,-2.2,1.18,0,88),
 (33.90,159,-2.25,1.18,0,88),(36.84,159,-2.25,1.18,0,88),(36.87,159,.66,dz,-9),(38.19,159,.68,dz,-9),
 (38.22,159.1,3.40,dz,-6),(38.64,159.13,3.42,dz,-6),(39.22,159.13,3.43,dz,-9),(39.96,159.13,3.43,dz,-8)]
place(dad,dadloc)
# Native per-bone rotations in original basis; preserve shoulder lengths, hand axes, rest and geometry.
def dp(j,t,x=0,y=0,z=0):
 pb=dad.pose.bones[j];pb.rotation_mode='QUATERNION';key(pb,'rotation_quaternion',t,Q((0,0,1),rad(z))@Q((0,1,0),rad(y))@Q((1,0,0),rad(x)))
def dhead(rows):
 for t,y,p in rows:dp('Head',t,p,y)
def arms(rows):
 for t,l,r,spread in rows:
  dp('Left Arm',t,-l,0,-spread);dp('Right Arm',t,-r,0,spread)
  dp('Left Hand',t,-8 if l>55 else 0);dp('Right Hand',t,-8 if r>55 else 0)
dhead([(0,-8,3),(.76,2,-4),(1.47,9,8),(2.25,-7,4),(3.02,-13,-12),(3.56,1,-28),(4.16,4,-5),(5.35,-6,11),(5.73,7,32),(6.5,-7,23),(7.33,10,7),(8.97,13,27),(9.77,-8,31),(10.81,-13,11),(11.65,-6,2),(12.5,-13,18),(13.82,-13,3),(17.67,5,27),(19.53,-4,2),(20.97,-8,22),(22.1,13,20),(23.14,7,16),(31.03,7,30),(32.67,-9,28),(36.87,-8,8),(38.64,4,16),(39.23,-8,-16)])
arms([(0,56,56,14),(.75,57,57,15),(1.42,58,57,15),(1.47,74,72,18),(2.35,74,73,16),(3.00,8,14,8),(3.24,9,25,12),(3.53,13,46,18),(3.72,22,66,20),(4.16,62,104,19),(5.14,56,106,19),(5.70,62,62,18),(6.11,71,82,19),(6.54,74,89,18),(6.97,65,68,14),(7.33,77,77,16),(8.94,73,77,16),(8.97,68,75,18),(9.36,70,82,20),(9.78,63,77,15),(10.01,62,63,13),(10.42,63,72,16),(10.83,16,57,-23),(11.43,52,60,-31),(12.49,40,42,-20),(12.51,63,63,19),(13.1,70,73,17),(13.94,61,63,16),(17.67,15,55,-17),(19.55,31,22,2),(20.97,65,38,15),(21.66,55,49,10),(22.05,55,32,10),(23.15,49,52,10),(30.98,57,58,13),(31.21,77,77,13),(32.62,91,91,19),(33.48,96,97,14),(36.87,74,73,18),(38.18,74,73,19),(38.22,60,60,14),(38.71,96,98,9),(39.21,127,131,5),(39.98,131,131,6)])
for side,sg in [('Left',1),('Right',-1)]:
 for i in range(14):
  t=i/13*1.44; fade=min(i,13-i,2)*.5
  rest=dad.pose.bones[side+' Leg'].bone.matrix_local.to_quaternion()
  pb=dad.pose.bones[side+' Leg'];pb.rotation_mode='QUATERNION';key(pb,'rotation_quaternion',t,rest.inverted()@Q((1,0,0),sg*rad(17)*sin(i*.82)*fade)@rest)
 dp(side+' Leg',1.45)
 for t,ang in [(3.03,3),(3.42,11),(4.14,0),(5.70,8),(6.4,-5),(7.33,0),(8.97,6),(9.64,-4),(10.84,0),(17.67,13),(19.55,0),(20.97,3),(22.16,-5),(31.03,4),(32.39,-8),(33.18,5),(36.87,0),(38.22,0)]:dp(side+' Leg',t,sg*ang)
linear(dad,method='CLAMP')
# Narrative observer and toddler visually act before any audio lane is added.
eu('Redhead','Head',[(0,4,0,23),(1.17,-8,0,16),(2,2,0,-22),(3.1,17,0,-29),(4.2,-12,4,12),(5.75,13,0,22),(7.3,8,-5,-14),(8.2,13,0,-12),(10.8,5,0,14),(11.71,-7,3,29),(12.9,10,0,-31),(14.03,10,0,14),(15.72,-3,-1,-8),(16.53,6,3,16),(17.1,21,0,10),(18.51,3,-5,-11),(19.24,-5,5,3),(20.42,15,0,21),(22.09,11,-8,34),(23.16,-5,10,18),(24.20,2,-7,-22),(25.67,8,3,10),(26.27,-9,-3,-25),(27.05,4,0,22),(27.59,-7,1,6),(29.70,-4,3,25),(30.86,2,0,-18),(33.06,-3,2,17),(35.37,20,2,-18),(38.23,2,0,-7),(39.10,1,2,19),(39.78,-6,-6,-14)])
eu('Redhead','Left Arm',[(0,0,0,7),(1.55,-7,0,11),(3.2,-26,0,14),(5.7,3,0,3),(7.33,-12,0,22),(10.81,1,0,5),(12.6,-17,10,19),(14.0,-5,0,7),(15.47,-20,8,11),(15.72,-73,-7,-24),(16.51,-74,-7,-24),(17.64,0,0,4),(18.53,-24,10,10),(19.24,-28,7,9),(19.52,-8,0,4),(23.16,-2,0,4),(24.7,-38,5,12),(26.22,-34,4,13),(27.0,-45,9,12),(27.72,-62,8,21),(29.66,0,1,4),(30.12,-37,12,24),(31.02,-24,1,10),(38.22,-3,-2,8),(38.58,-43,9,20),(39.23,-23,5,24),(39.95,-13,0,9)])
eu('Redhead','Right Arm',[(0,-12,0,-13),(1.46,1,0,-8),(3.1,-13,0,-11),(4.22,-43,0,-35),(5.70,-3,0,-8),(7.33,-10,0,-8),(11.4,-30,6,-17),(12.9,-2,0,-8),(14.02,-13,4,-8),(15.43,-25,5,-9),(15.72,-72,4,22),(16.51,-73,4,23),(17.64,0,0,-3),(18.52,-33,4,-30),(20.94,-10,2,-12),(23.16,-7,0,-7),(24.12,-14,0,-12),(25.74,-18,0,-14),(27.04,-52,5,-22),(27.72,-54,6,-25),(29.65,-1,0,-5),(38.21,-3,0,-4),(38.54,-23,-5,-22),(39.11,-38,0,-27),(39.96,-9,2,-8)])
bsz=3*baby.scale.z
babyloc=[
 (0,1.31,3.05,bsz*.73,-19,-12),(.75,1.32,3.03,bsz*.73,-17,-12),(1.48,1.30,2.99,bsz*.73,13,-12),(2.83,1.25,2.91,bsz*.73,20,-12),
 (3.03,1.29,2.60,bsz*.73,6,-10),(3.43,1.04,2.41,bsz*.73,-15,2),(3.73,1.03,2.41,bsz*.73,-17,4),(4.13,1.05,2.48,bsz*.73,-18,-13),
 (5.69,1.35,2.0,bsz*.73,-15,-10),(7.31,1.35,2.02,bsz*.73,-17,-10),(7.33,156.99,1.91,bsz*.73,11,-12),(8.95,156.97,1.91,bsz*.73,14,-10),
 (8.98,31.59,2.28,bsz*.73,14,-12),(12.49,31.6,2.3,bsz*.73,12,-12),
 (12.51,31.05,1.27,bsz*.74,23,-12),(13.99,31.03,1.26,bsz*.74,24,-11),(14.02,31.13,1.75,bsz*.73,13,-8),(16.50,31.12,1.76,bsz*.73,13,-8),
 (16.53,59.35,2.98,bsz*.73+1.02,0,-11),(17.63,59.31,2.97,bsz*.73+1.02,0,-12),(17.65,31.51,1.34,bsz*.75,0,-9),
 (18.49,31.20,1.16,bsz*.74,-12,-12),(19.51,31.26,1.48,bsz*.74,7,-9),(19.53,-.54,3.91,bsz*.65,0,37),(19.91,-.47,2.87,bsz*.64,-1,43),(20.29,-.42,1.65,bsz*.62,-4,39),
 (20.32,59.48,2.51,bsz*.74+1.02,-12,-10),(20.94,59.48,2.50,bsz*.74+1.02,-17,-9),
 (20.97,31.08,1.16,bsz*.73,-18,-9),(21.31,30.92,1.46,bsz*.78,-48,5),(21.73,30.88,1.50,bsz*.74,-45,-7),(22.04,31.10,1.20,bsz*.73,-24,-15),(23.13,31.08,1.17,bsz*.73,-22,-13),
 (23.16,160.7,5.33,bsz*.74,-14,-9),(35.29,160.7,5.33,bsz*.74,-14,-9),(35.31,160.7,-2.45,bsz*.60,13,42),
 (35.78,160.99,-3.11,bsz*.61,14,44),(36.36,161.29,-4.04,bsz*.62,15,43),(36.85,161.42,-4.34,bsz*.71,17,11),
 (36.88,161.22,-.54,bsz*.73,-10,-11),(38.18,161.24,-.53,bsz*.73,-10,-11),(38.23,159.3,-2.24,bsz*.74,-10,-11),(39.96,159.3,-2.24,bsz*.74,-11,-12)]
place(baby,babyloc)
eu('BabySister','Head',[(0,-5,0,12),(1.7,4,7,23),(3.07,15,-4,-19),(3.61,-14,-4,16),(4.17,-14,-3,15),(5.76,3,7,-12),(7.33,2,3,16),(8.82,-5,0,10),(12.52,-12,8,-24),(13.12,10,3,-21),(16.55,12,-4,21),(17.02,-18,4,-16),(17.65,-13,3,3),(19.53,-24,-3,14),(20.05,-19,-1,-5),(20.34,10,0,12),(21.08,-17,-3,-37),(21.61,8,7,10),(22.06,14,5,6),(35.31,-23,3,-12),(36.25,-21,1,15),(36.88,1,3,-15),(38.23,-9,4,12)])
for s,zs in [('Left',1),('Right',-1)]:
 eu('BabySister',s+' Leg',[(0,-61,0,zs*7),(3.4,-53,0,zs*11),(4.16,-65,0,zs*9),(7.33,-63,0,zs*9),(16.53,-62,0,zs*8),(19.53,4*zs,0,4),(19.73,-22*zs,0,3),(19.93,22*zs,0,3),(20.14,-22*zs,0,3),(20.33,-62,0,zs*10),(35.31,8*zs,0,3),(35.56,-22*zs,0,3),(35.85,22*zs,0,3),(36.13,-22*zs,0,3),(36.48,21*zs,0,2),(36.88,-62,0,zs*8)])
 eu('BabySister',s+' Arm',[(0,-31,0,16*zs),(2.96,-26,0,9*zs),(3.10,-55,0,19*zs),(3.40,-84,0,13*zs),(3.65,-80,0,14*zs),(3.80,-39,0,27*zs),(4.15,-35,0,16*zs),(7.33,-32,0,15*zs),(12.49,-33,0,20*zs),(12.86,-90,0,23*zs),(13.73,-76,0,24*zs),(14.02,-34,0,19*zs),(16.53,-67,0,18*zs),(16.99,-102,0,25*zs),(17.34,-69,0,14*zs),(17.69,-101,0,18*zs),(19.53,-89,0,9*zs),(20.29,-79,0,12*zs),(20.34,-60,0,19*zs),(21,-41,0,20*zs),(21.27,-77 if s=='Left' else -131,0,19*zs),(21.63,-52,0,15*zs),(22.05,-35,0,15*zs),(35.31,-76,0,7*zs),(35.61,-94 if s=='Left' else -71,0,8*zs),(35.9,-74 if s=='Left' else -95,0,8*zs),(36.19,-100 if s=='Left' else -67,0,8*zs),(36.49,-90,0,9*zs),(36.88,-45,0,16*zs),(38.23,-35,0,12*zs)])
place(mom,[(27,86.18,1.79,3*mom.scale.z,187),(27.75,86.24,1.9,3*mom.scale.z,180)])
visible(mom,27,27.80)
eu('WindowMom','Left Arm',[(27,-24,0,-21),(27.22,-83,12,-24),(27.66,-89,6,-28),(27.8,-71,6,-24)])
eu('WindowMom','Right Arm',[(27,-12,0,12),(27.30,-84,-5,17),(27.61,-99,5,29),(27.8,-89,2,22)])
for x,ff in [(157.85,ff1),(160.44,ff2)]:
 place(ff,[(33.9,x,-5.13,5.76,11),(35.28,x,-5.13,5.76,9),(35.3,x,-5.13,5.76,10),(38.2,x,-5.13,5.76,10)])
 visible(ff,33.9,38.22)
 for t,ang in [(33.9,-56),(34.17,-126),(34.41,-114),(34.57,-139),(34.73,-107),(34.91,-131),(35.12,-75),(35.30,-24)]:
  key(limb(ff.name,'Right Arm'),'rotation_euler',t,(rad(ang),0,rad(-20+8*sin(t*19))))
 helmet=ball('Responder protective bump cap',(0,0,1.48),(.77,.71,.34),'d6ab50',limb(ff.name,'Head'))
 visible(helmet,33.9,38.22)
# Native support solve; evaluate every 3rd frame plus all edited keys. No sampling of deferred renders.
def support(o,parts,clear,times):
 cache=[]
 for t in sorted(set(times)):
  S.frame_set(f(t)); dg=b.context.evaluated_depsgraph_get()
  z=min((e.matrix_world@V(q)).z for p in parts for e in [p.evaluated_get(dg)] for q in e.bound_box)
  cache.append((t,o.location.z+clear(t)-z))
 for t,z in cache:
  o.location.z=z;o.keyframe_insert('location',index=2,frame=f(t))
 linear(o,{'location'},'LINEAR')
stones={round(t,6) for t,*_ in redloc+dadloc+babyloc}
def stance_times(step,a=0,end=40):return set(round(i/30,6) for i in range(round(a*30),round(end*30),step))|{q for q in stones if a<=q<=end}
support(red,[b.data.objects['Redhead | '+s+' Leg'] for s in ('Left','Right')],lambda t: .045 if 0<=t<7.31 or 7.33<=t<16.52 or 17.66<=t<19.52 or 20.97<=t<23.15 else .182 if 23.15<=t<27 else .001,stance_times(5))
dadbody=[x for x in dad.children_recursive if x.type=='MESH']
standing_dad_shell=[x for x in dadbody if x.name not in {'Left Arm | sculpt','Right Arm | sculpt','Left Hand | sculpt','Right Hand | sculpt'}]
support(dad,standing_dad_shell,lambda t:.05 if t<23.15 else .001,stance_times(1))
support(baby,[x for x in baby.children_recursive if x.type=='MESH'],
 lambda t:1.02 if 16.53<=t<17.65 or 20.31<=t<20.97 else .036 if t<23.15 else .006,stance_times(2))
# Solve native shoulders from real prop/contact targets. Playback does not require a script handler.
def aim_dad(side, world):
 pb=dad.pose.bones[side+' Arm']
 parent=pb.parent.matrix@pb.parent.bone.matrix_local.inverted()
 basis=dad.matrix_world@parent@pb.bone.matrix_local
 d=basis.inverted()@V(world)
 pb.rotation_quaternion=V((0,1,0)).rotation_difference(d)
def aim_range(a,c,fn,ss=('Left','Right'),floor=None):
 for fr in range(f(a),f(c)+1,2):
  t=(fr-1)/30;S.frame_set(fr);b.context.view_layer.update()
  for side in ss:
   p=dad.pose.bones[side+' Arm'];target=V(fn(t,side));aim_dad(side,target)
   if floor is not None:
    for _ in range(4):
     b.context.view_layer.update();ev=b.context.evaluated_depsgraph_get()
     mesh=[o.evaluated_get(ev) for o in dadbody if o.name.startswith((side+' Arm',side+' Hand'))]
     z=min((o.matrix_world@V(q)).z for o in mesh for q in o.bound_box)
     if z>=floor-.005:break
     target.z+=max(.07,(floor-z)*.65);aim_dad(side,target)
   p.keyframe_insert('rotation_quaternion',frame=fr)
linear(dad,method='LINEAR')
aim_range(0,1.39,lambda t,s:((-.89 if s=='Left' else .89),dad.location.y-1.37,3.83-min(1,t)*.15))
aim_range(3.43,4.14,lambda t,s:(.91,2.61+max(0,t-3.60)*1.2,.75+max(0,t-3.50)*5.9),('Right',),.055)
aim_range(5.70,7.30,lambda t,s:((-.60 if s=='Left' else .60)-.90,-.35-max(0,t-5.73)*.50,1.49),floor=.055)
aim_range(8.97,10.79,lambda t,s:(30.10+(-.72 if s=='Left' else .83),-.43-.14*sin(t*7),1.36+.050*sin(t*3)),floor=.055)
aim_range(20.97,23.13,lambda t,s:(30.29+(-.93 if s=='Left' else .91),-.70+.1*sin(t*4),1.73),floor=.055)
aim_range(31.04,33.87,lambda t,s:(159+(-.95 if s=='Left' else .95),-3.54-max(0,t-32.60)*.33,1.44),floor=.006)

def D(side):return dad.matrix_world@dad.pose.bones[side+' Hand'].matrix@V((-.261 if side=='Right' else .261,.270,-.027))
def palm(role,side):
 a=limb(role,side+' Arm');o=next(x for x in a.children if x.type=='MESH')
 return a.matrix_world@(o.location+V((0,0,-.83)))
def on(o,start,end,fn,pitch=0,yaw=0,step=2):
 inv=o.parent.matrix_world.inverted() if o.parent else None
 for fr in range(f(start),f(end)+1,step):
  t=(fr-1)/30;S.frame_set(fr);b.context.view_layer.update();p=V(fn(t))
  placement(o,t,inv@p if inv else p,yaw,pitch)
 linear(o,{'location'},'LINEAR')
def mid(a,c):return (a+c)*.5
def dsign(t):return mid(D('Left'),D('Right'))+V((0,-.22,.22))
def rsign(t):return mid(palm('Redhead','Left'),palm('Redhead','Right'))+V((0,-.24,.18))
b.context.view_layer.update()
on(toy,0,1.39,lambda t:mid(D('Left'),D('Right'))+V((0,-.18,-.13)),yaw=-14)
# Same same-toy state persists across close-up, excuse, reaching and blocked contact.
S.frame_set(f(1.39));pp=toy.location.copy()
for t,p,y,px in [(1.39,pp,-14,0),(1.46,(.64,2.58,.053),-13,0),(3.19,(.64,2.58,.053),-13,0),(3.50,(.64,2.58,.053),-13,0)]:
 placement(toy,t,p,y,px)
def latch_toy(t):
 u=max(0,min(1,(t-3.50)/.28));u=u*u*(3-2*u)
 return V((.64,2.58,.053)).lerp(D('Right')+V((-.33,-.16,-.24)),u)
on(toy,3.53,5.66,latch_toy,yaw=-19)
placement(toy,5.7,(-.88,-1.05,.047),3);placement(toy,6.96,(-.83,-1.91,.047),8);placement(toy,7.31,(-.82,-1.96,.047),8)
placement(toy,19.53,(-.49,2.56,.034),-12);placement(toy,20.29,(-.40,.67,.034),-5);placement(toy,20.32,(58.13,2.41,1.06),3);placement(toy,20.95,(58.13,2.41,1.06),3)
visible(toy,0,7.33)
# This is the same animated object reappearing after the overnight toy handoff.
for ob in [toy,*toy.children_recursive]:
 key(ob,'hide_render',19.53,False);key(ob,'hide_render',20.97,True);linear(ob,{'hide_render'},'CONSTANT')
linear(toy,{'location'},'LINEAR')
on(for_baby,1.47,3.00,dsign,yaw=-6);visible(for_baby,1.47,3.03)
on(not_yet,4.15,5.68,lambda t:D('Left')+V((-.22,-.20,.24)),yaw=2);visible(not_yet,4.15,5.70)
on(train_sign,7.33,8.95,dsign,yaw=-6);visible(train_sign,7.33,8.97)
on(rating,15.57,16.50,rsign,yaw=1);visible(rating,15.57,16.53)
on(still,36.87,38.20,dsign,yaw=-6);visible(still,36.87,38.23)
placement(train,7.33,(158.76,.98,.045),0);placement(train,8.93,(158.76,.98,.045),0)
for i in range(15):
 t=8.97+i*.125;a=pi*.82+i*.121;placement(train,t,(29+2.42*cos(a),1+2.42*sin(a),.054),90+a*180/pi)
visible(train,7.33,10.82)
on(bear,12.50,14.0,lambda t:mid(D('Left'),D('Right'))+V((0,-.11,-.31)),yaw=1)
def dad_hat(t):return dad.matrix_world@dad.pose.bones['Head'].matrix@V((0,1.38,-.03))
on(hat,10,10.78,dad_hat,yaw=-7)
for o in (hat,*hat.children_recursive):
 key(o,'hide_render',0,True);key(o,'hide_render',10,False);key(o,'hide_render',10.82,True);key(o,'hide_render',20.97,False);key(o,'hide_render',23.15,True);linear(o,{'hide_render'},'CONSTANT')
on(hat,20.97,21.27,dad_hat,yaw=-7)
on(hat,21.30,23.13,lambda t:palm('BabySister','Right')+V((0,-.12,.06)),yaw=-12)
# Real vehicle rolling plane is the visible lawn. Source-style push translates a short distance, without scaling.
for t,p,y in [(31.03,(0,-7.76,.002),0),(32.57,(0,-7.76,.002),0),(33.89,(.02,-8.08,.002),0),(38.21,(.02,-8.08,.002),0)]:
 placement(engine,t,p,y)
visible(engine,31.03,40)
# Dad is absent from the street/curtain setup; he is revealed on the lawn only when source establishes him.
for o in [dad,*dad.children_recursive]:
 key(o,'hide_render',0,False);key(o,'hide_render',23.15,True);key(o,'hide_render',31.03,False);key(o,'hide_render',33.90,True);key(o,'hide_render',36.87,False);linear(o,{'hide_render'},'CONSTANT')
def plane_underhand(t):
 p=mid(D('Left'),D('Right'))
 return (p.x,p.y+.32,p.z-.01)
on(plane,38.22,39.98,plane_underhand,pitch=4,yaw=28)
visible(plane,38.22,40)
# Captions are rendered later from owner-language timing. Screens/signs are geometric, not fake picture layers.
# Frames are exact source-clock rounded presentation boundaries, never one interpolation through a cut.
specs=[
 ('01A Arrival silhouette',0,.7667,(6.4,-4.3,3.70),(.19,6.92,3.16),(5.86,-3.53,3.65),(.35,6.64,3.10),32),
 ('01B Carryable toy register',.7667,1.4667,(2.07,1.88,4.37),(.14,5.85,3.38),(1.46,2.29,4.14),(.15,5.46,3.18),37),
 ('01C Dad announces recipient',1.4667,3.0167,(3.5,-2.1,3.95),(-.33,4.00,2.85),(3.03,-1.88,3.86),(-.4,4.03,2.72),32),
 ('01D Small hand intercepted',3.0167,4.15,(2.21,-1.16,2.11),(.86,2.78,1.24),(2.17,-.92,2.06),(.78,3.15,1.66),30),
 ('01E Excuse sign and lifted toy',4.15,5.7,(-.80,-5.78,4.90),(.45,3.52,3.82),(-.56,-5.54,4.79),(.50,3.59,3.78),33),
 ('01F Prone push below eye level',5.7,7.3167,(4.83,-5.58,2.17),(.95,.6,1.46),(4.58,-5.34,2.08),(.55,.53,1.46),31),
 ('02A New red engine comes out',7.3167,8.9667,(165.86,-5.34,4.79),(159.29,2.93,2.52),(165.54,-4.73,4.59),(159.45,2.85,2.50),32),
 ('02B New toy same behavior',8.9667,10,(34.06,-3.82,2.18),(29.96,1.90,1.10),(33.74,-4.12,2.21),(30.04,1.72,1.17),31),
 ('02C Engineer hat irony',10,10.8167,(32.88,-6.60,2.94),(30.28,-1.55,1.78),(32.71,-6.28,2.82),(30.22,-1.60,1.77),33),
 ('02D Collector weekend spread',10.8167,12.5167,(34.10,-5.93,5.19),(29.54,3.80,3.26),(33.80,-4.76,5.23),(29.36,3.72,3.02),32),
 ('02E Teddy withheld',12.5167,14.0167,(33.54,-3.72,3.12),(29.86,1.98,2.30),(33.21,-3.11,3.14),(29.88,1.87,2.28),35),
 ('02F Reaction before grade',14.0167,15.7167,(26.34,-2.1,3.74),(25.75,2.60,3.56),(26.18,-1.82,3.61),(25.63,2.57,3.51),47),
 ('02G Physical report card',15.7167,16.5333,(25.73,-2.38,3.90),(25.45,2.45,2.86),(25.70,-2.26,3.86),(25.45,2.41,2.80),38),
 ('03A Crib no toys complaint',16.5333,17.65,(61.8,-4.75,4.98),(58.80,2.7,2.80),(61.44,-4.48,4.79),(58.87,2.66,2.64),36),
 ('03B Dad surrounded',17.65,18.5,(34.80,-4.70,4.37),(30.01,1.98,1.71),(34.54,-4.40,4.37),(30.06,2.04,1.74),34),
 ('03C Narrator anticipates test',18.5,19.5333,(26.85,-3.35,4.01),(26.55,2.49,3.43),(26.72,-3.11,3.96),(26.49,2.46,3.44),35),
 ('03D Baby takes actual toy',19.5333,20.3167,(3.39,-3.85,2.28),(-.53,2.88,1.03),(3.28,-4.07,2.22),(-.42,1.87,.94),35),
 ('03E Toys behind physical rails',20.3167,20.9667,(63,-4.24,4.16),(58.77,2.50,2.02),(62.79,-4.18,4.08),(58.82,2.52,2.0),32),
 ('03F Child takes Dad’s hat',20.9667,22.0333,(34.97,-2.56,2.58),(30.69,1.58,1.14),(34.45,-2.48,2.54),(30.62,1.58,1.12),34),
 ('03G Bare floor sulk',22.0333,23.15,(27.1,-7.02,3.53),(30.20,1.23,1.93),(27.23,-6.64,3.37),(30.21,1.16,1.85),32),
 ('04A Where did everyone go',23.15,24.95,(102.3,1.9,5.78),(111.12,8.14,3.16),(103.6,2.35,5.49),(112.18,8.38,2.98),28),
 ('04B Nobody arrives',24.95,26.2167,(120.00,2.68,4.49),(116.05,8.26,3.10),(118.83,2.62,4.26),(115.27,8.31,2.92),32),
 ('04C Walking wheels irony',26.2167,27.0,(113.7,-2.1,3.62),(116.07,6.02,2.24),(117.17,-1.93,3.72),(118.08,5.63,2.25),30),
 ('04D Curtain reveal',27.0,27.8,(84.87,-5.18,4.73),(85.14,3.3,3.20),(85.03,-4.75,4.70),(85.18,3.5,3.27),30),
 ('05A Outdoor collection scale',27.8,29.65,(180.8,-17.0,32.1),(159.0,4.7,2.50),(177.8,-14.6,29.0),(159.0,4.4,2.10),36),
 ('05B A vehicle in every row',29.65,31.0333,(141.67,-2.4,4.93),(148.81,10.47,2.67),(142.11,-1.97,4.8),(149.17,11.6,2.60),36),
 ('05C Same posture as the toy',31.0333,32.6,(163.44,-7.40,3.23),(158.63,-4.22,2.20),(163.29,-7.50,3.08),(158.60,-4.24,2.17),31),
 ('05D Real truck punchline',32.6,33.9,(165.54,-1.52,4.04),(159.02,-6.45,2.10),(165.89,-1.78,4.07),(159.01,-6.58,2.0),31),
 ('05E Real firefighters consent',33.9,35.3,(167.15,-10.53,7.8),(159.24,-5.25,5.45),(166.74,-10.26,7.69),(159.14,-5.15,5.43),37),
 ('05F Toddler reclaims test',35.3,36.8667,(166.17,-12.0,2.73),(160.19,-5.19,1.59),(165.89,-11.46,2.63),(160.57,-5.31,1.57),29),
 ('05G Denied all over again',36.8667,38.2167,(163.79,-7.83,4.1),(159.52,-.15,2.68),(163.27,-7.34,4.03),(159.51,-.19,2.63),31),
 ('05H Dad found a bigger toy',38.2167,40,(149.39,-13.21,6.76),(157.82,1.11,4.61),(149.73,-12.84,6.91),(157.82,1.26,4.97),32),
]
def cam(n,t0,t1,p0,x0,p1,x1,lens):
 d=b.data.cameras.new(n);d.lens=lens;d.sensor_fit='HORIZONTAL';d.clip_start=.06;d.clip_end=180
 o=b.data.objects.new(n,d);C.objects.link(o);o.rotation_mode='QUATERNION'
 for t,p,look in [(t0,p0,x0),(max(t0,t1-.0334),p1,x1)]:
  key(o,'location',t,p);key(o,'rotation_quaternion',t,(V(look)-V(p)).to_track_quat('-Z','Y'))
 linear(o,method='LINEAR')
 mk=S.timeline_markers.new(n,frame=f(t0));mk.camera=o
 return o
S.camera=None
for s in specs:
 c=cam(*s)
 if S.camera is None:S.camera=c
for a in [red,baby,dad,mom,ff1,ff2,*walkers]:
 a['visual_lock_current_state']='Unreviewed native draft; original rest preserved; changes only via keyed native rotations and intentional world placement'
if hp:=os.getenv('TOYS_TANK_PLANT_SOLVER'):
 sp=importlib.util.spec_from_file_location('ep04_opening_physics_r11',Path(__file__).resolve().with_name('opening_physics_r11.py'))
 ph=importlib.util.module_from_spec(sp);sp.loader.exec_module(ph);diagnostics=ph.attach(hp)
 OUT.with_suffix('.opening_physics.json').write_text(json.dumps(diagnostics,indent=2)+'\n')
 sp=importlib.util.spec_from_file_location('ep04_opening_choreography',Path(__file__).resolve().with_name('opening_choreography.py'))
 new=importlib.util.module_from_spec(sp);sp.loader.exec_module(new)
 corrected=new.attach()
 OUT.with_suffix('.opening_choreography.json').write_text(json.dumps(corrected,indent=2)+'\n')
 S['physical_candidate']='R19 original-equivalent native actor basis and local physical repair; independent current provider review required'
 sp=importlib.util.spec_from_file_location('ep04_r23_opening',Path(__file__).resolve().with_name('r23_opening.py'))
 new=importlib.util.module_from_spec(sp);sp.loader.exec_module(new)
 visual_fix=new.apply(globals())
 OUT.with_suffix('.r23_opening_authoring.json').write_text(json.dumps(visual_fix,indent=2)+'\n')
 for name in ('r24_tight_light','r24_palm_custody','r26_prone_motion'):
  sp=importlib.util.spec_from_file_location(name,Path(__file__).resolve().with_name(name+'.py'))
  mod=importlib.util.module_from_spec(sp);sp.loader.exec_module(mod)
  mod.apply()
 sp=importlib.util.spec_from_file_location('ep04_r26_threshold_walk',Path(__file__).resolve().with_name('r26_threshold_walk.py'))
 rr=importlib.util.module_from_spec(sp);sp.loader.exec_module(rr)
 gait=rr.apply(hp)
 OUT.with_suffix('.native_threshold_swing_authoring.json').write_text(json.dumps(gait,indent=2)+'\n')

S.frame_set(1);b.context.view_layer.update()
b.context.preferences.filepaths.save_version=0
b.ops.file.pack_all()
b.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True)
print('TOYS_BUILD_ONLY: %d frames, %d cameras, %d objects; NO RENDER'%(S.frame_end,len(specs),len(S.objects)))
