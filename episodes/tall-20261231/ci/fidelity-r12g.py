"""R12 Tall source art/shot correction. Episode extension only; native body pivots, face atlas and rig geometry not regenerated. User reference frames never appear on generated geometry or public storage."""
import bpy as b, math, random, hashlib, json, os, re, sys
from pathlib import Path as P
from mathutils import Vector as V, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view
from math import sin,cos,pi
D=P(os.environ['FIDELITY_D']);src=D
tag=os.getenv('TAG','A');v=int(os.getenv('VER','1'));sublane=os.getenv('SUBLANE','')
old=(src/sublane/f'TALL_{tag}_V{v}.blend') if sublane=='original-riding-prefix' else src/f'TALL_{tag}_V{v}.blend'
if sublane=='F-memory':old=src/'bounded'/f'F-memory-V{v}.blend'
if sublane=='G-arrival':old=src/'bounded'/f'G-arrival-V{v}.blend'
old=P(os.environ['FIDELITY_CANONICAL_A_INPUT']);assert tag=='A' and v==1 and not sublane and old.exists()
b.ops.wm.open_mainfile(filepath=str(old),load_ui=False,use_scripts=False);S=b.context.scene;S.frame_set(1);b.context.view_layer.update()
b.context.preferences.filepaths.save_version=0
C=b.data.collections.new('Fidelity R12 / separately authored episode overlays');S.collection.children.link(C)
def ln(o):C.objects.link(o);return o
def rgb(h):
 h=h.lstrip('#');arr=[int(h[i:i+2],16)/255 for i in (0,2,4)];return tuple(a/12.92 if a<.04045 else ((a+.055)/1.055)**2.4 for a in arr)
def bs(m):return next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if m.use_nodes else None
MC={}
def mat(name,h,rough=.42,metal=0,emit=0):
 key=(name,h,rough,metal,emit);m=MC.get(key)
 if m:return m
 m=b.data.materials.new('R12 / '+name);m.use_nodes=True;c=rgb(h);m.diffuse_color=(*c,1);p=bs(m);p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if emit:p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emit
 MC[key]=m;return m
def use(o,m):
 for slot in o.material_slots:slot.link='OBJECT';slot.material=m
def editcopy(o,slot):
 a=slot.material;m=a.copy();m.name='R12 source finish / '+a.name;slot.link='OBJECT';slot.material=m;return m
def emp(name,p=(0,0,0),pa=None):
 o=ln(b.data.objects.new('R12 '+name,None));o.parent=pa;o.location=p;return o
def mesh(name,verts,faces,m,pa=None,p=(0,0,0)):
 d=b.data.meshes.new('R12 '+name);d.from_pydata(verts,[],faces);d.materials.append(m);d.update();o=ln(b.data.objects.new('R12 '+name,d));o.parent=pa;o.location=p;return o
def cube(n,p,d,m,pa=None,bv=0):
 x,y,z=[a/2 for a in d];o=mesh(n,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,pa,p)
 if bv:
  mod=o.modifiers.new('R12 manufactured radius','BEVEL');mod.width=bv;mod.segments=4
 return o
def cyl(n,p,r,l,m,pa=None,nvert=24,axis=(0,0,1)):
 vv=[(r*cos(2*pi*k/nvert),r*sin(2*pi*k/nvert),z)for z in [-l/2,l/2] for k in range(nvert)];ff=[tuple(range(nvert-1,-1,-1)),tuple(range(nvert,nvert*2))]+[(i,(i+1)%nvert,(i+1)%nvert+nvert,i+nvert) for i in range(nvert)];o=mesh(n,vv,ff,m,pa,p);o.rotation_mode='QUATERNION';o.rotation_quaternion=V(axis).to_track_quat('Z','Y');return o
def rod(n,a,c,r,m,pa=None):
 va,vc=V(a),V(c);return cyl(n,(va+vc)/2,r,(vc-va).length,m,pa,12,vc-va)
def wedge(n,p,d,m,pa=None):
 x,y,z=d[0]/2,d[1]/2,d[2];return mesh(n,[(-x,-y,0),(x,-y,0),(0,-y,z),(-x,y,0),(x,y,0),(0,y,z)],[(0,1,2),(5,4,3),(2,5,3,0),(1,4,5,2),(3,4,1,0)],m,pa,p)
def ico(n,p,d,m,pa=None,sub=2,smooth=False):
 before=set(b.data.objects);b.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1);o=b.context.object
 for cc in list(o.users_collection):cc.objects.unlink(o)
 C.objects.link(o);o.parent=pa;o.location=p;o.scale=V(d)/2;o.name='R12 '+n;o.data.materials.append(m)
 if smooth:
  for f in o.data.polygons:f.use_smooth=True
 return o
def text(n,body,p,size,m,pa=None,rot=(pi/2,0,0),font=None,align='CENTER'):
 d=b.data.curves.new('R12 '+n,'FONT');d.body=body;d.align_x=align;d.align_y='CENTER';d.size=size;d.space_line=.91;d.extrude=.0006
 if font:
  try:d.font=b.data.fonts.load(font,check_existing=True)
  except:pass
 d.materials.append(m);o=ln(b.data.objects.new('R12 '+n,d));o.parent=pa;o.location=p;o.rotation_euler=rot;return o
def body(label,part):
 ls=[o for o in S.objects if o.type=='MESH' and o.name.startswith(label+' ::') and o.name.endswith(' | '+part)]
 assert len(ls)==1,(label,part,[o.name for o in ls]);return ls[0]
def et(label):return b.data.objects.get('Episode placement '+label)
def root(n):return b.data.objects.get(n)
def pts(thing,parts=None):
 if thing is None:return []
 if isinstance(thing,str):thing=root(thing)
 if thing is None:return []
 obs=([thing] if thing.type=='MESH' else [o for o in thing.children_recursive if o.type=='MESH' and not o.hide_render])
 return [o.matrix_world@V(p) for o in obs for p in o.bound_box]
def actor(label,partnames=None):
 r=et(label)
 if not r:return []
 if partnames:return [q for name in partnames for q in pts(body(label,name))]
 return pts(r)
def localbounds(o,pa):
 inv=pa.matrix_world.inverted();x=[inv@o.matrix_world@V(p)for p in o.bound_box];lo=V([min(a[i]for a in x)for i in range(3)]);hi=V([max(a[i]for a in x)for i in range(3)]);return lo,hi
def rng(name,cam,world,centerx,centery,h,di,lens,wmax=None):
 assert world,name
 lo=V([min(x[i]for x in world)for i in range(3)]);hi=V([max(x[i]for x in world)for i in range(3)]);mid=(lo+hi)/2;sz=(hi-lo).length;axis=V(di).normalized();cam.data.type='PERSP';cam.data.lens=lens;cam.data.shift_x=cam.data.shift_y=0
 aspect=S.render.resolution_x/S.render.resolution_y;k=lens/cam.data.sensor_height
 def pr(dist):
  pos=mid+axis*dist;pos.z=max(pos.z,.56);q=(mid-pos).normalized().to_track_quat('-Z','Y');inv=q.inverted();xyz=[inv@(p-pos)for p in world];rows=[(.5+k*w.x/(max(.0001,-w.z)*aspect),.5+k*w.y/max(.0001,-w.z),-w.z)for w in xyz];return (min(i[0]for i in rows),max(i[0]for i in rows),min(i[1]for i in rows),max(i[1]for i in rows)),min(i[2]for i in rows),pos,q
 a=max(.1,sz*.05);bb=max(12,sz*15)
 for _ in range(26):
  m=(a+bb)/2;r,depth,_,_=pr(m)
  if depth<=.07 or r[3]-r[2]>h or (wmax is not None and r[1]-r[0]>wmax):a=m
  else:bb=m
 r,_,loc,q=pr(bb);cam.location=loc;cam.rotation_mode='XYZ';cam.rotation_euler=q.to_euler();cam.data.shift_x=(((r[0]+r[1])/2)-centerx)*aspect;cam.data.shift_y=((r[2]+r[3])/2)-centery
 cam.matrix_world=Matrix.Translation(loc)@q.to_matrix().to_4x4();px=[world_to_camera_view(S,cam,w)for w in world];return [round(x,4)for x in [min(w.x for w in px),max(w.x for w in px),min(w.y for w in px),max(w.y for w in px)]]

def setcam(frame,cam,world,box,direction,lens):
 r=rng(tag+str(frame),cam,world,*box[:3],direction,lens,box[3] if len(box)>3 else None);cam.keyframe_insert('location',frame=frame);cam.keyframe_insert('rotation_euler',frame=frame)
 for prop in ['lens','shift_x','shift_y']:cam.data.keyframe_insert(prop,frame=frame)
 return r
def camera_shot(first,last,labels,getter,box,direction,lens,step=6):
 d=b.data.cameras.new('R12 source / '+labels);cam=ln(b.data.objects.new('R12 camera / '+labels,d));d.sensor_fit='VERTICAL';d.sensor_height=32;d.clip_start=.024;d.clip_end=3000;m=S.timeline_markers.new('R12 '+labels,frame=first);m.camera=cam
 for i in sorted(set([first,last,*range(first,last+1,step)])):
  S.frame_set(i);b.context.view_layer.update();world=getter();posed=setcam(i,cam,world,box,direction,lens)
  if i in (first,last):print('LANDMARK_FIT',tag,first,last,i,labels,posed,flush=True)
 for qs in [cam,d]:
  if qs.animation_data and qs.animation_data.action:
   for fc in qs.animation_data.action.fcurves:
    for p in fc.keyframe_points:p.interpolation='LINEAR'
def scr(cutlist):
 for t in list(S.timeline_markers):
  if t.camera:S.timeline_markers.remove(t)
 for k,(f,to,nam,get,box,di,l) in enumerate(cutlist):camera_shot(f,to,nam,get,box,di,l)
 S.frame_set(1);S.camera=min(S.timeline_markers,key=lambda m:m.frame).camera;b.context.view_layer.update()
def camera_retarget(first,last,labels,getter,box,di,lens):
 # Only replace within this exact source ordinal span.
 for m in list(S.timeline_markers):
  if m.camera and first<=m.frame<=last:S.timeline_markers.remove(m)
 camera_shot(first,last,labels,getter,box,di,lens)
def colorproc(name,h1,h2,scale,rough=.58,bump=.12):
 m=mat(name,h1,rough);nt=m.node_tree;p=bs(m)
 if not any(n.type=='TEX_NOISE' for n in nt.nodes):
  tex=nt.nodes.new('ShaderNodeTexCoord');nw=nt.nodes.new('ShaderNodeTexNoise');nt.links.new(tex.outputs['Object'],nw.inputs['Vector']);nw.inputs['Scale'].default_value=scale;nw.inputs['Detail'].default_value=3.;nw.inputs['Roughness'].default_value=.73
  cr=nt.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.22;cr.color_ramp.elements[0].color=(*rgb(h1),1);cr.color_ramp.elements[1].position=.79;cr.color_ramp.elements[1].color=(*rgb(h2),1);nt.links.new(nw.outputs['Fac'],cr.inputs[0]);nt.links.new(cr.outputs[0],p.inputs['Base Color']);bu=nt.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=bump;bu.inputs['Distance'].default_value=.038;nt.links.new(nw.outputs['Fac'],bu.inputs['Height']);nt.links.new(bu.outputs[0],p.inputs['Normal'])
 return m
def brickmaterial(side='front'):
 m=mat('masonry white cement and glazed dark red brick '+side,'e12b23',.59);p=bs(m);n=m.node_tree;nw=n.nodes.new('ShaderNodeTexBrick');tex=n.nodes.new('ShaderNodeTexCoord');sep=n.nodes.new('ShaderNodeSeparateXYZ');cmb=n.nodes.new('ShaderNodeCombineXYZ')
 n.links.new(tex.outputs['Object'],sep.inputs[0]);n.links.new(sep.outputs['X' if side=='front' else 'Y'],cmb.inputs[0]);n.links.new(sep.outputs['Z'],cmb.inputs[1]);n.links.new(cmb.outputs[0],nw.inputs['Vector']);nw.inputs['Color1'].default_value=(*rgb('d21d19'),1);nw.inputs['Color2'].default_value=(*rgb('fa241b'),1);nw.inputs['Mortar'].default_value=(*rgb('d8cfbd'),1);nw.inputs['Scale'].default_value=1.7;nw.inputs['Mortar Size'].default_value=.013;nw.inputs['Brick Width'].default_value=.48;nw.inputs['Row Height'].default_value=.204;nw.offset=.5;nw.offset_frequency=2;n.links.new(nw.outputs['Color'],p.inputs['Base Color']);bu=n.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.17;bu.inputs['Distance'].default_value=.04;n.links.new(nw.outputs['Fac'],bu.inputs['Height']);n.links.new(bu.outputs[0],p.inputs['Normal']);return m
GR=colorproc('Local lush textured turf','24691d','529d24',20,.83,.21)
ASPH=colorproc('Blue-gray aggregate road','37475c','6d7588',40,.9,.13)
WHITE=mat('Clean warm off-white trim','efece1',.38)
TRIM=mat('Clean sunlit white','faf9f4',.32)
TEAL=mat('Reflective turquoise glazing','16a8ee',.19,.14,.10)
def setup_world():
 S.view_settings.view_transform='Standard';S.view_settings.look='None';S.view_settings.exposure=0.;S.view_settings.gamma=1.;S.render.engine='BLENDER_EEVEE_NEXT';S.eevee.taa_render_samples=8
 world=b.data.worlds.new('R12 luminous blue sky + separate neutral ambient');world.use_nodes=True;S.world=world;nt=world.node_tree;nt.nodes.clear();out=nt.nodes.new('ShaderNodeOutputWorld');mix=nt.nodes.new('ShaderNodeMixShader');lp=nt.nodes.new('ShaderNodeLightPath')
 a=nt.nodes.new('ShaderNodeBackground');a.inputs['Color'].default_value=(*rgb('fff5e6'),1);a.inputs['Strength'].default_value=.36
 sk=nt.nodes.new('ShaderNodeBackground');tc=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Normal'],sep.inputs[0]);mp=nt.nodes.new('ShaderNodeMapRange');mp.inputs['From Min'].default_value=-.35;mp.inputs['From Max'].default_value=.8;mp.inputs['To Min'].default_value=0;mp.inputs['To Max'].default_value=1;nt.links.new(sep.outputs['Z'],mp.inputs['Value']);cr=nt.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=(*rgb('2e92d6'),1);cr.color_ramp.elements[1].color=(*rgb('52caed'),1);nt.links.new(mp.outputs['Result'],cr.inputs[0]);noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=5.;noise.inputs['Detail'].default_value=3.5;noise.inputs['Roughness'].default_value=.63;nt.links.new(tc.outputs['Normal'],noise.inputs['Vector']);cl=nt.nodes.new('ShaderNodeValToRGB');cl.color_ramp.elements[0].position=.46;cl.color_ramp.elements[0].color=(0,0,0,1);cl.color_ramp.elements[1].position=.66;cl.color_ramp.elements[1].color=(1,1,1,1);nt.links.new(noise.outputs['Fac'],cl.inputs[0]);blend=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(cl.outputs[0],blend.inputs[0]);nt.links.new(cr.outputs[0],blend.inputs[1]);blend.inputs[2].default_value=(*rgb('d8edf1'),1);nt.links.new(blend.outputs[0],sk.inputs[0]);sk.inputs[1].default_value=1.
 nt.links.new(lp.outputs['Is Camera Ray'],mix.inputs[0]);nt.links.new(a.outputs[0],mix.inputs[1]);nt.links.new(sk.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],out.inputs['Surface'])
 for o in S.objects:
  if o.type=='LIGHT' and o.data.type=='SUN':
   o.data.energy=1.35;o.data.angle=math.radians(5);o.data.color=(1,.94,.82);o.rotation_euler=(math.radians(29),math.radians(-31),math.radians(-42))
 def area(n,pos,focus,power,size,color):
  d=b.data.lights.new('R12 '+n,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color;o=ln(b.data.objects.new('R12 '+n,d));o.location=pos;o.rotation_euler=(V(focus)-V(pos)).to_track_quat('-Z','Y').to_euler()
 area('Large warm frontal reflected key',(-8,-21,32),(0,5,15),7300,10,(1,.95,.87));area('Soft skyside reflection',(17,-1,31),(0,6,18),2300,17,(.79,.9,1))
def maps():
 cache={}
 for o in list(S.objects):
  if o.type!='MESH' or not any(c.name.startswith('T1 |') for c in o.users_collection):continue
  # Source native map file remains unmodified; only this episode instance chooses local material and visibility.
  if o.name=='North snow ridge':o.hide_render=True
  bb=[o.matrix_world@V(c)for c in o.bound_box]
  if any(q in o.name.lower()for q in ['tree','conifer','foliage','trunk','crown','pine','canopy']):o.hide_render=True
  for slot in o.material_slots:
   m=slot.material
   if not m:continue
   nm=m.name.lower()
   if 'grass' in nm:slot.link='OBJECT';slot.material=GR
   elif 'asphalt' in nm:slot.link='OBJECT';slot.material=ASPH
   elif any(t in nm for t in ['leaf','foliage','conifer','tree crown','needle']):
    key=m.name
    if key not in cache:
     mm=m.copy();p=bs(mm)
     if p:
      co=p.inputs['Base Color'].default_value;lum=max(co[:3]);p.inputs['Base Color'].default_value=(*rgb('248f39' if 'conifer' in nm else '46a62e'),1);p.inputs['Roughness'].default_value=.71
     cache[key]=mm
    slot.link='OBJECT';slot.material=cache[key]
 # Foreground source-like local grove: merged octagonal lantern trees and layered low-poly green conifers.
 ground=root('Town continuous ground');rng=random.Random(1235);vers=[];faces=[];mids=[]
 plants=[mat('Leaf sunlit lime','54bf2d',.78),mat('Leaf vivid spring','249b32',.77),mat('Evergreen mint lit','29a65d',.72),mat('Deep pine forest','087e47',.73),mat('Bark warm brown','80533b',.8)]
 def frustum(x,y,z,rr,r2,h,n,mid,phase=0):
  idx=len(vers)
  vers.extend([(x+cos(2*pi*k/n+phase)*r,y+sin(2*pi*k/n+phase)*r,z+zz)for zz,r in [(0,rr),(h,r2)]for k in range(n)])
  faces.extend([tuple(idx+k for k in range(n-1,-1,-1)),tuple(idx+n+k for k in range(n))]+[(idx+k,idx+(k+1)%n,idx+n+(k+1)%n,idx+n+k)for k in range(n)])
  mids.extend([mid]*(n+2))
 def grow(x,y,h,pine):
  z=.07
  if ground:
   inv=ground.matrix_world.inverted();a=inv@V((x,y,100));di=inv.to_3x3()@V((0,0,-1));ok,hit,*_=ground.ray_cast(a,di)
   if ok:z=(ground.matrix_world@hit).z
  if z<-.4:z=.08
  h=max(1,h);frustum(x,y,z,.19*h/3,.14*h/3,.4*h,7,4)
  if pine:
   for i in range(4):
    w=(.33-.058*i)*h;frustum(x,y,z+.19*h+i*.195*h,w,w*.53,.29*h,7,3 if i%2 else 2, .7*i)
  else:
   w=.37*h;frustum(x,y,z+h*.37,w*.61,w,.23*h,7,int(rng.random()>.6),rng.random());frustum(x,y,z+h*.6,w,w*.56,.31*h,7,int(rng.random()>.48),0.4)
 for row in range(4):
  for i in range(29):
   x=-88+i*6.15+rng.uniform(-1.5,1.5);y=22+row*11+rng.uniform(-3,3)
   if abs(x)<13 and y<23:continue
   grow(x,y,rng.uniform(3.4,6.8) if row<2 else rng.uniform(5.2,10.5),row>=2 or rng.random()<.32)
 for side in [-1,1]:
  for i in range(6):grow(side*(24+i*8),rng.uniform(-16,12),rng.uniform(3,5.7),False)
 d=b.data.meshes.new('R12 deterministic grove mesh');d.from_pydata(vers,[],faces);d.update()
 for m in plants:d.materials.append(m)
 for poly,mi in zip(d.polygons,mids):poly.material_index=mi
 ln(b.data.objects.new('R12 dense source palette grove, separate from map',d))
def make_actor_finishes():
 skin=mat('Exposed natural tan cuff','f1d6aa',.43)
 plainblack=colorproc('Black garment fabric subtle knots','050509','141b25',18,.31,.08)
 def sleeves(name,h,skin_h='f1d4a5'):
  m=mat(name,h,.35);nt=m.node_tree;p=bs(m)
  if not any(n.type=='VALTORGB' for n in nt.nodes):
   uv=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(uv.outputs['Generated'],sep.inputs[0]);r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.interpolation='CONSTANT';r.color_ramp.elements[0].position=0;r.color_ramp.elements[0].color=(*rgb(skin_h),1);r.color_ramp.elements[1].position=.24;r.color_ramp.elements[1].color=(*rgb(h),1);nt.links.new(sep.outputs['Z'],r.inputs[0]);nt.links.new(r.outputs[0],p.inputs['Base Color'])
  return m
 for o in list(S.objects):
  if o.type!='MESH' or ' :: ' not in o.name:continue
  nm=o.name;lab=nm.split(' :: ')[0];part=nm.rsplit(' | ',1)[-1].lower()
  if part=='head':
   for slot in o.material_slots:
    if not slot.material:continue
    m=editcopy(o,slot);p=bs(m)
    if p:p.inputs['Roughness'].default_value=.52;p.inputs['Specular IOR Level'].default_value=.15
    if p and p.inputs['Base Color'].is_linked:
     n=m.node_tree;old=p.inputs['Base Color'].links[0].from_socket;mult=n.nodes.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1.;mult.inputs[2].default_value=(.90,.88,.81,1);n.links.new(old,mult.inputs[1]);n.links.new(mult.outputs['Color'],p.inputs['Base Color'])
   continue
  if ('hair' in nm.lower() or 'crown' in nm.lower() or 'bun' in nm.lower()) and not any(x in nm.lower()for x in ['anchor','face']):
   for slot in o.material_slots:
    if not slot.material:continue
    m=editcopy(o,slot);p=bs(m)
    if p:p.inputs['Roughness'].default_value=.27;p.inputs['Coat Weight'].default_value=.22;p.inputs['Coat Roughness'].default_value=.21
   continue
  if ' | ' in nm and (part=='torso' or 'arm' in part or 'leg' in part):
   if lab in ['Lead','SmallJax','MemoryJax'] or 'SON_' in (o.material_slots[0].material.name if len(o.material_slots)and o.material_slots[0].material else ''):
    for slot in o.material_slots:
     if not slot.material:continue
     m=editcopy(o,slot);p=bs(m)
     if p:
      p.inputs['Roughness'].default_value=.22 if part=='torso' or 'arm' in part else .26;p.inputs['Specular IOR Level'].default_value=.42;p.inputs['Coat Weight'].default_value=.07;p.inputs['Coat Roughness'].default_value=.22
   elif lab=='Family' and tag in 'AC':
    if part=='torso':use(o,plainblack)
    elif 'arm' in part:use(o,sleeves('Family black tee with tan hands','08090c'))
    else:use(o,plainblack)
   elif lab=='Mom':
    for slot in o.material_slots:
     if not slot.material:continue
     m=editcopy(o,slot);p=bs(m)
     if p:
      p.inputs['Roughness'].default_value=.57
      if any(x in part for x in ('torso','arm')) and p.inputs['Base Color'].is_linked:
       nt=m.node_tree;prev=p.inputs['Base Color'].links[0].from_socket;mix=nt.nodes.new('ShaderNodeHueSaturation');mix.inputs['Hue'].default_value=.543;mix.inputs['Saturation'].default_value=1.53;mix.inputs['Value'].default_value=.97;nt.links.new(prev,mix.inputs['Color']);nt.links.new(mix.outputs['Color'],p.inputs['Base Color'])
   elif lab=='Tyler':
    if part=='torso':use(o,colorproc('Tyler true red jacket','ed1a11','a50505',11,.31,.10))
    elif 'arm' in part:use(o,sleeves('Tyler vivid red sleeves','ee2114','c18a55'))
    elif 'leg' in part:use(o,denim())
   elif lab=='Driver':
    if part=='torso':use(o,colorproc('Neon lime driver jersey','29ed04','33f20c',16,.48,.037))
    elif 'arm' in part:use(o,sleeves('Lime driver cuffs','33ed05','f6dfbf'))
    elif 'leg' in part:use(o,colorproc('Driver wine-pink trousers','70243d','9c375b',28,.65,.12))
   elif lab=='Teacher' and tag in ('E','H'):
    if part=='torso':use(o,colorproc('Teacher green torso sweater','226b26','428733',20,.52,.07))
    elif 'arm' in part:use(o,sleeves('Teacher warm white shirt sleeves','f7f4ef'))
    elif 'leg' in part:use(o,colorproc('Teacher school trouser','2b3d3b','596052',19,.64,.07))
 if et('Family') and tag in 'AC':
  t=body('Family','Torso');lo,hi=localbounds(t,t.parent);x=(lo.x+hi.x)/2;y=lo.y-.006;z=(lo.z+hi.z)/2
  text('Family graphic white tee','don’t\nmake\nme\nm ad'.replace('m ad','mad'),(x,y,z),.152,TRIM,t.parent)
 if et('Tyler'):
  old_af=root('Tyler fixed afro silhouette')
  if old_af:
   for a in old_af.children_recursive:
    if a.type=='MESH':a.hide_render=True
  h=body('Tyler','Head');pa=h.parent;lo,hi=localbounds(h,pa);w=hi-lo;cen=(lo+hi)/2;cen.z=hi.z+.22*w.z;ico('Source silhouette Tyler single rounded black afro',cen,(w.x*1.68,w.y*1.34,w.z*1.28),mat('Tyler satin dark brown-black hair','160a04',.24),pa,3,True)
  # Keep donor hair geometry unedited for locked recovery; source-specific afro is an attachment bound to the same original head.
  for o in [o for o in S.objects if o.type=='MESH' and o.name.startswith('Tyler ::') and any(x in o.name.lower()for x in ['hair','curl'])]:o.hide_render=True
def denim():
 m=mat('Indigo stonewashed jeans with sneaker cuffs','144e9e',.50);nt=m.node_tree;p=bs(m);tex=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tex.outputs['Generated'],sep.inputs[0]);no=nt.nodes.new('ShaderNodeTexNoise');nt.links.new(tex.outputs['Generated'],no.inputs[0]);no.inputs['Scale'].default_value=27;no.inputs['Detail'].default_value=4;col=nt.nodes.new('ShaderNodeValToRGB');col.color_ramp.elements[0].color=(*rgb('082b66'),1);col.color_ramp.elements[1].color=(*rgb('6494d4'),1);nt.links.new(no.outputs['Fac'],col.inputs[0]);mask=nt.nodes.new('ShaderNodeMath');mask.operation='LESS_THAN';mask.inputs[1].default_value=.22;nt.links.new(sep.outputs['Z'],mask.inputs[0]);mi=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(mask.outputs[0],mi.inputs[0]);nt.links.new(col.outputs[0],mi.inputs[1]);mi.inputs[2].default_value=(*rgb('f7f6f0'),1);nt.links.new(mi.outputs[0],p.inputs['Base Color']);return m
def hat():
 old=root('The whole house, worn as a hat')
 if not old:return
 for o in list(old.children_recursive):
  if o.type=='MESH':o.hide_render=True
 white=mat('Hat white limewashed walls','f6e9c5',.59);orange=mat('Hat orange vertical timber','e87821',.48);blue=mat('Hat bright cyan tile roof','0badea',.44);glow=mat('Hat warm glowing windows','ffda18',.30,0,.55);brown=mat('Hat chocolate doors','8f4426',.51);dark=mat('Hat charcoal footings','353a47',.71);rim=mat('Hat window charcoal borders','342116',.35)
 # The source gabled box rises on screen-left, right wing lower; exact attachment is unchanged.
 deck=cube('House hat stone platform',(0,0,.015),(2.11,1.2,.10),dark,old,.02)
 for x,w,h in [(-.64,.80,1.06),(.40,1.25,.76)]:
  cube('Hat wing facade',(x,0,h*.5+.07),(w,1.0,h),white,old,.014)
  for q in [-w/2+.028,w/2-.028]:cube('Hat orange corners',(x+q,-.53,.07+h/2),(.09,.10,h),orange,old,.01)
  y=-.54;crown=h+.07
  wedge('Hat orange gable inset',(x,0,crown),(w+.05,1.08,.23),orange,old)
  for sign in [-1,1]:
   rr=cube('Hat cyan folded roof',(x+sign*w*.265,0,crown+.12),(w*.60,1.19,.067),blue,old,.008);rr.rotation_euler.y=math.atan2(.23,w*.5)*sign
  if x<0:
   cube('Hat side-entry front door',(x,-.56,.345),(.33,.052,.55),brown,old,.015)
   circ=(x,-.565,.96);cyl('Circular dark trim',circ,.144,.018,rim,old,32,(0,1,0));cyl('Circular yellow attic pane',(x,-.578,.96),.111,.027,glow,old,32,(0,1,0));cube('Circular window crossbar',(x,-.597,.96),(.206,.014,.025),rim,old);cube('Circular upright',(x,-.597,.96),(.025,.014,.206),rim,old)
  else:
   for dx in [-.30,.30]:
    cube('Hat square dark glazing surround',(x+dx,-.57,.47),(.27,.034,.30),rim,old,.012);cube('Hat lit golden glazing',(x+dx,-.593,.47),(.225,.016,.248),glow,old,.009);cube('Cross muntin',(x+dx,-.603,.47),(.226,.014,.026),rim,old);cube('Vertical muntin',(x+dx,-.603,.47),(.025,.014,.249),rim,old)
 cube('Hat short orange chimney',(-.38,.16,1.382),(.12,.13,.24),orange,old,.009)
def lamp(p):
 dark=mat('Classic lamp black cast iron','1b2330',.35,.30);glow=mat('Warm glass street lantern','ffe245',.35,0,.25);pa=emp('Street lamp',p);cyl('Lamppost', (0,0,1.58),.063,3.16,dark,pa,14);cyl('Lamp curb base',(0,0,.10),.15,.20,dark,pa,16);wedge('Lamp pointed lid',(0,0,3.65),(.43,.43,.22),dark,pa);cube('Lamp warm pane',(0,0,3.35),(.30,.30,.58),glow,pa,.036)
 for x in [-.16,.16]:
  for y in [-.16,.16]:rod('Lamp metal frame',(x,y,3.05),(x*.80,y*.80,3.64),.015,dark,pa)
 return pa
def car_build(pa,finish='112a2f'):
 # Original sedan rig parent carries all keyframed car/flattened transformations. New shape is a source-like non-branded vintage body.
 m=mat('Convertible deep black green enamel',finish,.18,.27);rub=mat('Black tires','0b1013',.75);chrome=mat('Polished metal','dadede',.17,.73);glass=mat('Convertible windshield sky reflections','74b9d7',.15,.12,.08);seat=mat('Convertible warm beige interior','cdb987',.56);black=mat('Dark recessed cabin','1c2326',.33)
 for o in list(pa.children_recursive):
  if o.type=='MESH':o.hide_render=True
 cube('Rounded long convertible body',(0,0,.64),(4.42,1.86,.69),m,pa,.28)
 cube('Long rounded bonnet',(-1.26,0,.95),(1.95,1.75,.35),m,pa,.19);cube('Rounded trunk deck',(1.58,0,.97),(1.10,1.76,.31),m,pa,.16)
 cube('Open recessed cockpit',(.43,0,.99),(1.43,1.41,.17),black,pa,.09)
 for y in [-.37,.37]:cube('Upholstered front seat',(.37,y,1.16),(.54,.54,.38),seat,pa,.12)
 cube('Dark folding rear seat',(1.0,0,1.18),(.37,1.29,.30),seat,pa,.08)
 for x in [-1.32,1.35]:
  for side in [-1,1]:
   y=.94*side;cyl('Whitewall road tire',(x,y,.43),.455,.24,rub,pa,40,(0,1,0));cyl('Distinct whitewall', (x,y+side*.132,.43),.385,.028,TRIM,pa,40,(0,1,0));cyl('Wheel dark central ring',(x,y+side*.152,.43),.282,.027,rub,pa,36,(0,1,0));cyl('Chrome hubcap',(x,y+side*.171,.43),.206,.025,chrome,pa,32,(0,1,0))
 for y in [-1,1]:
  cube('Thin body side chrome strip',(0,y*.94,.61),(3.28,.030,.036),chrome,pa,.012)
  cyl('Vintage round headlight',(-2.15,y*.62,.79),.208,.06,chrome,pa,28,(1,0,0));cyl('Cream lamp lens',(-2.19,y*.62,.79),.165,.04,TRIM,pa,28,(1,0,0))
 cube('Front silver grille',(-2.19,0,.62),(.058,.93,.32),chrome,pa,.06)
 for y in [-.68,.68]:rod('Windshield thin side frame',(-.60,y,1.04),(-.22,y,1.66),.034,chrome,pa)
 wind=cube('Raked open-cockpit windshield',(-.41,0,1.36),(.026,1.35,.71),glass,pa,.025);wind.rotation_euler.y=.55
 rod('Windshield upper frame',(-.22,-.69,1.66),(-.22,.69,1.66),.024,chrome,pa)
def episode_A():
 hat()
 # Restore source seated opening reaction and own-role sibling placement without changing locked bone/pivot geometry.
 def bone(label,suffix):
  return next(o for o in S.objects if o.type=='EMPTY' and o.name.startswith(label+' ::') and o.name.endswith(' '+suffix) and ' | ' not in o.name)
 for lab,part,keys in [('Lead','Right Arm',[(1,(-108,-31,8)),(23,(-119,-27,6)),(44,(-111,-31,7)),(45,(-8,6,0))]),('Lead','Left Arm',[(1,(-106,33,-8)),(23,(-116,31,-7)),(44,(-108,33,-8)),(45,(-8,-8,0))]),('Family','Right Arm',[(164,(-91,21,2)),(205,(-118,24,-2)),(242,(-111,22,2)),(265,(-118,22,0)),(294,(-105,22,-2))])]:
  o=bone(lab,part)
  for f,angles in keys:
   S.frame_set(f);r=Euler(tuple(math.radians(x)for x in angles))
   if o.rotation_mode=='QUATERNION':o.rotation_quaternion=r.to_quaternion();o.keyframe_insert('rotation_quaternion',frame=f)
   else:o.rotation_euler=r;o.keyframe_insert('rotation_euler',frame=f)
 for f in [1,8,16,24,32,43]:
  rotate_limb_to('Lead','Left Arm',f,(-.19,.32,.91));rotate_limb_to('Lead','Right Arm',f,(.19,.32,.91))
 fam=et('Family');fam.location.x=7.5;fam.location.y=-2.1
 # Actor positions are episode blocking, not alteration of approved rest/native proportions.

 pad=mat('Concrete lightly warm pad','b0b9bf',.85);cube('Source lawn foreground',(0,7,.14),(74,36,.08),GR);cube('Source gray pad under giant',(0,3.2,.19),(13.4,15.3,.1),pad);cube('Narrow connecting family footpath',(3.3,-3.3,.196),(2.0,7.4,.11),pad)
 bus=root('District 8 school bus')
 if bus:
  for o in bus.children_recursive:
   if o.type=='MESH':o.hide_render=True;o.keyframe_insert('hide_render',frame=1);o.hide_render=True;o.keyframe_insert('hide_render',frame=293);o.hide_render=False;o.keyframe_insert('hide_render',frame=294)
 car=emp('White sedan parked on road',(-9,-5.0,.20));car.scale=(1.1,)*3;car_build(car,'dce8ef');lam=lamp((-4.0,-4.3,.14));ico('Source lime foreground garden shrub',(7.8,-1.2,.64),(2.4,2.2,1.3),mat('Faceted shrub','36bf34',.76))
 # Source first shot seated, second street eye-level, third waist-up, fourth low mother's view, fifth family boy by foot.
 g=lambda:actor('Lead')
 head=lambda:actor('Lead',['Head'])+pts(root('The whole house, worn as a hat'))
 torsohead=lambda:actor('Lead',['Head','Torso','Left Arm','Right Arm'])+pts(root('The whole house, worn as a hat'))
 def a4():return actor('Lead',['Torso','Left Leg','Right Leg'])
 def family():return actor('Family')
 def mother():return actor('Mom')
 if v==1:
  scr([(1,44,'A1 establishing full seated plus source valley',g,(.51,.51,.65),( .40,-1,.26),40),(45,88,'A2 road low giant lamp white car',g,(.57,.58,.81),(.24,-1,-.37),42),(89,163,'A3 hat upper body with source air above',torsohead,(.50,.35,.65,.90),(.04,-1,.10),44),(164,241,'A4 giant legs viewed from mother',g,(.39,.72,1.31),(-.13,-1,-.26),39),(242,294,'A5 actual sibling beside giant foot',family,(.73,.23,.39),(.10,-1,-.02),45),(295,332,'A6 low mother face in summer street',mother,(.52,.40,.82),(.96,-.33,-.13),42),(333,383,'A7 low giant full hat, school reaction',torsohead,(.50,.48,.86),(.10,-1,-.27),45)])
 else:
  # Distinct shot development retains original action in a shared scene.
  scr([(1,52,'A1 source-scale family then low reveal',g,(.51,.51,.67),(-.35,-1,.23),42),(53,160,'A2 eye line to crooked hat',torsohead,(.50,.44,.78),(.37,-1,.1),45),(161,241,'A3 over shoulder photo leg',g,(.42,.67,1.21),(-.22,-1,-.23),38),(242,294,'A4 sibling physical gag not held phone',family,(.67,.24,.44),(.21,-1,-.04),46),(295,332,'A5 mom admonishes from curb',mother,(.48,.43,.83),(.86,-.44,-.11),43),(333,383,'A6 apprehensive giant',torsohead,(.50,.47,.90),(-.27,-1,-.28),40)])
# Source-grounded episode corrections beyond A. Object naming and rig hierarchy inherited from R10.
def rotate_limb_to(label,part,frame,desired):
 S.frame_set(frame);b.context.view_layer.update();me=body(label,part);o=me.parent;c=sum((me.matrix_world@V(p)for p in me.bound_box),V())/8.;actual=(c-o.matrix_world.translation);want=V(desired).normalized()
 if actual.length<1e-5:return
 dq=actual.normalized().rotation_difference(want);q0=o.rotation_quaternion.copy() if o.rotation_mode=='QUATERNION' else o.rotation_euler.to_quaternion();qw=o.matrix_world.to_quaternion();q1=q0@qw.inverted()@dq@qw
 if o.rotation_mode=='QUATERNION':o.rotation_quaternion=q1;o.keyframe_insert('rotation_quaternion',frame=frame)
 else:o.rotation_euler=q1.to_euler(o.rotation_mode,o.rotation_euler);o.keyframe_insert('rotation_euler',frame=frame)
def bbox_points(center,dims):
 return [V(center)+V((x,y,z))for x in [-dims[0]/2,dims[0]/2]for y in [-dims[1]/2,dims[1]/2]for z in [-dims[2]/2,dims[2]/2]]
def objlike(word):
 return next((o for o in S.objects if word.lower() in o.name.lower()),None)
def school_art(existing=None,loc=(5.4,13.5,.15)):
 r=existing or emp('Source brick school exterior',loc);brick=brickmaterial('front');brick2=brickmaterial('side');dark=mat('Roof glazed black shingle','252e2c',.52)
 if not existing:
  cube('Source school long front',(0,0,2.75),(14.5,7.9,5.5),brick,r,.025)
  wedge('Gabled black school roof',(0,0,5.51),(15,8.5,1.4),dark,r)
  for side in (-1,1):
   cube('White school fascia',(0,side*4.01,5.44),(14.9,.15,.22),TRIM,r)
   for z in (1.10,3.55):
    for j in range(5):
     x=-5.8+j*2.88;cube('Exterior white frame',(x,side*4.02,z),(2.43,.13,1.20),TRIM,r,.024);cube('School sky-glass',(x,side*4.10,z),(2.20,.06,.98),TEAL,r,.01);cube('Wide white rail',(x,side*4.16,z),(2.2,.025,.065),TRIM,r)
  for xx in [-7.25,7.25]:
   for z in [2.35,4.6]:cube('White school wrap stripe',(xx,0,z),(.06,8.05,.16),TRIM,r)
  for z in [2.35,4.63]:cube('White school wrap stripe',(0,-4.06,z),(14.58,.07,.14),TRIM,r)
  text('Actual school label','School',(0,-4.09,5.11),.43,TRIM,r)
 else:
  for o in list(r.children_recursive):
   if o.type!='MESH':continue
   nam=o.name.lower()
   if 'brick' in nam or 'bay pier' in nam or 'mortar' in nam:
    if 'mort' in nam: o.hide_render=True
    elif 'structural wall' in nam or 'brick course' in nam or 'bay pier' in nam:use(o,brick2 if ('left 'in nam or 'right'in nam) else brick)
   elif 'stone window' in nam or 'middle rail' in nam or 'casement' in nam or 'cornice' in nam:use(o,TRIM)
   elif 'glazing' in nam:use(o,TEAL)
   elif 'roof cap' in nam or 'rain cap' in nam:use(o,dark)
  for z in [2.28,4.87]:cube('Source white horizontal brick fascia',(0,-4.19,z),(14.84,.08,.13),TRIM,r)
  for xx in [-7.52,7.52]:
   for z in [2.28,4.87]:cube('Source wrapped white brick fascia',(xx,0,z),(.08,8.16,.13),TRIM,r)
  if tag=='H':
   for q in [o for o in r.children_recursive if o.type=='FONT' and 'Campus name'in o.name]:q.data.body='School'
 return r
def color_label():
 pa=root('Giant cereal carton')
 if pa:
  olds=[o for o in pa.children_recursive if o.type=='MESH' or o.type=='FONT']
  oldmain=root('Cereal sleeve')
  if oldmain:
   lo,hi=localbounds(oldmain,pa);cx,cy,cz=(lo+hi)/2;wx,wy,wz=hi-lo;oldmain.hide_render=True;cube('Rich red cereal carton',(cx,cy,cz),(wx,wy,wz),mat('R12 bright red cereal box surface','e82716',.48),pa,.008)
   for o in olds:
    if o is not oldmain and o.type=='FONT':o.hide_render=True
   front=lo.y-.010;blue=mat('Navy cereal front printing','143889',.54);red=mat('Crimson cereal banner','ed3b20',.50);yellow=mat('Golden corn printing','ffce19',.49);black=mat('Dark ink cereal','241a11',.6)
   cube('Printed navy front field',(cx,front,cz),(wx*.95,.008,wz*.91),blue,pa)
   cube('Printed crimson upper stripe',(cx,front-.006,cz+wz*.33),(wx*.94,.008,wz*.20),red,pa)
   text('Cereal title real packaged printing',"CAP’N\nOOF",(cx,front-.012,cz+wz*.25),min(wx*.21,wz*.15),WHITE,pa)
   ico('Source cereal box cheery golden bowl illustration',(cx,front-.018,cz-wz*.16),(wx*.58,.021,wz*.42),yellow,pa,2,True)
   for dx in [-1,1]:
    ico('Friendly cereal illustration eye',(cx+dx*wx*.11,front-.031,cz-wz*.13),(wx*.057,.014,wz*.056),black,pa,2,True)
   text('Small cereal lower lettering','CRUNCH',(cx,front-.030,cz-wz*.39),min(wx*.15,wz*.10),WHITE,pa)
 sp=root('Kenney utensil-spoon')
 if sp:
  sp.scale.z*=.49;use(sp,mat('Cool polished silver spoon','cadae7',.20,.21))
  # Actual CC0 utensil mesh unchanged, source profile appearance via thickness setting only.
  sp.data=sp.data.copy()
  for po in sp.data.polygons:po.use_smooth=True
 water=root('Satin swimming pool surface')
 if water:use(water,colorproc('Wavy rich blue pool water','0967c1','379fe5',36,.24,.18))
 for o in S.objects:
  if 'white stone coping' in o.name.lower():use(o,colorproc('Pool ash gray textured coping','9d9a96','d6d1c7',26,.72,.22))
  if 'surface ripple glint' in o.name.lower():o.hide_render=True
def episode_B():
 color_label();sculpt_smooth_spoon()
 par=root('Back garden pool')
 if par:
  floor=mat('Dark forest lawn terrace','2b7f19',.72);cube('Pool surrounding grass',(0,0,-.39),(14.6,11.6,.11),GR,par)
 g=lambda:actor('Lead');gupper=lambda:actor('Lead',['Head','Torso','Left Arm','Right Arm']);sw=lambda:actor('Swimmer');sp=lambda:pts(root('R12 Real concave oval source spoon bowl'))+pts(root('R12 Rounded long spoon handle'));pc=lambda:pts(par)
 box=lambda:pts(root('Giant cereal carton'))
 if v==1:scr([(1,65,'B cereal side and physical pool',lambda:gupper()+box(),(.50,.52,.84,.96),(.8,-1,.08),40),(66,121,'B pool aerial before scoop',pc,(.48,.37,.73),(.33,-1,1.25),42),(122,137,'B actual passenger in the spoon',lambda:sp()+sw(),(.50,.48,.58,.77),(.21,-1,.36),41),(138,167,'B swimmer to face',lambda:sp()+sw(),(.48,.46,.65,.83),(.22,-1,.23),42),(168,206,'B mouth and physical spoon passenger',lambda:actor('Lead',['Head'])+sw(),(.52,.58,.69,.85),(.12,-1,.15),44),(207,261,'B spit out pool returns',g,(.53,.50,.83),(.12,-1,-.17),39)])
 else:scr([(1,65,'B alternate cereal question',lambda:gupper()+box(),(.50,.52,.84,.96),(-.54,-1,.12),39),(66,121,'B pool overhead alternate',pc,(.46,.39,.76),(-.34,-1,1.00),39),(122,167,'B swimmer rides spoon',sw,(.49,.42,.32),(-.15,-1,.29),44),(168,206,'B near mouth alternate',lambda:actor('Lead',['Head'])+sw(),(.52,.56,.69,.85),(-.2,-1,.11),42),(207,261,'B safety float return',g,(.53,.48,.86),(-.26,-1,-.13),38)])
def buslook():
 bus=root('District 8 school bus')
 if not bus:return
 yellow=mat('Source school bus vivid yellow','f4bd00',.38,.05);dark=mat('School bus black stripes','101d21',.35);win=mat('School bus blue glazing','267695',.19,.14);red=mat('School bus safety red','bb2225',.46)
 for o in bus.children_recursive:
  if o.type!='MESH':continue
  n=o.name.lower()
  if any(x in n for x in ['sunny body','window rail','roof','vertical divider','upper ledge','window post','sash']):use(o,yellow)
  elif any(x in n for x in ['rub rail','rubber skirt']):use(o,dark)
  elif any(x in n for x in ['glazed','pane','windscreen']):use(o,win)
 # The front cowl, grille, paired mirrors and stop sign match real source silhouettes without changing wheels/roof support.
 cube('School bus long front bonnet',(-3.61,0,1.18),(.86,2.04,.65),yellow,bus,.14);cube('School bus front black grille',(-4.02,0,1.20),(.06,1.01,.40),dark,bus,.03);cube('Front black low bumper',(-4.04,0,.65),(.13,2.08,.19),dark,bus,.035)
 for side in [-1,1]:
  rod('Bus front mirror stalk',(-3.38,side*1.10,1.95),(-3.54,side*1.53,2.00),.029,dark,bus);cube('Schoolbus rectangular mirror',(-3.56,side*1.54,2.0),(.12,.09,.33),dark,bus,.033)
  cyl('Stop sign octagon',(-1.95,side*1.145,1.78),.225,.036,red,bus,8,(0,1,0))
  if side<0:text('Source stop lettering','STOP',(-1.95,-1.171,1.78),.12,WHITE,bus)
def episode_C():
 buslook();bus=root('District 8 school bus');g=et('Lead')
 # Solve actual fixed shoulder and leg direction at native sample keys. Foot support uses the existing bus roof surface, no stretch.
 for f in range(1,255,5):
  S.frame_set(f);b.context.view_layer.update();u=sin(f*.075);rotate_limb_to('Lead','Left Arm',f,(-.97,-.04,-.09+.11*u));rotate_limb_to('Lead','Right Arm',f,(.97,-.04,-.10-.09*u));rotate_limb_to('Lead','Left Leg',f,(-.26,-.02,-1));rotate_limb_to('Lead','Right Leg',f,(.28,.01,-1));S.frame_set(f);b.context.view_layer.update()
  feet=actor('Lead',['Left Leg','Right Leg']);roof=max(p.z for p in pts(bus));# bus now includes mirror and cowl, roof is the highest of its real mesh.
  diff=roof-min(p.z for p in feet);g.location.z+=diff;g.keyframe_insert('location',frame=f)
 rider=lambda:actor('Lead')+pts(bus)
 kid=lambda:actor('Pupil')
 kidb=lambda:actor('PupilB')
 kids=lambda:actor('Pupil')+actor('PupilB')+actor('Classmate')+actor('Family')
 if v==1:scr([(1,105,'C split-leg balance riding on schoolbus',rider,(.50,.54,.88),(.16,-1,.25),40),(106,173,'C pupil frightened through side glazing',kid,(.51,.40,.55),(.05,-1,.05),44),(174,208,'C second pupil reacts inside',kidb,(.50,.37,.55),(0,-1,.04),43),(209,213,'C brief bus turn',rider,(.51,.52,.90),(.5,-1,-.03),41),(214,254,'C giant continues riding',rider,(.52,.54,.87),(.58,-1,-.05),39),(255,315,'C pupils outside beside bus, happy',kids,(.50,.40,.72),(0,-1,.14),44)])
 else:scr([(1,105,'C alternate side-follow balance',rider,(.50,.55,.88),(-.42,-1,.14),42),(106,174,'C alternate passengers and sliding lunch',kid,(.49,.41,.53),(-.16,-1,.04),43),(175,254,'C turn and source-size street bus',rider,(.52,.54,.87),(-.61,-1,-.06),40),(255,315,'C curb cheering, catch payoff',kids,(.51,.41,.72),(-.18,-1,.12),42)])
def episode_D():
 # Keep two native characters but restore visible bus nose, school brick and saturated sky composition. Reporter in source has blonde blue wardrobe; a second auburn plaid bystander is in foreground.
 skole=school_art(None,(-14,14,.15));bus=emp('Parked bus from last scene',(-9.5,-2.0,.14));m=mat('Bus source yellow','efb600',.38);cube('Parked bus lower chassis',(0,0,.76),(7.7,2.20,.90),m,bus,.14);cube('Parked bus visible upper wall',(0,0,1.90),(7.5,2.15,1.4),m,bus,.11)
 for i in range(5):
  for side in [-1,1]:cube('Parked bus blue pane',(i*.93-2.2,side*1.09,1.99),(.78,.03,.85),TEAL,bus)
 for side in [-1,1]:cube('Parked bus black belt',(0,side*1.11,1.13),(7.5,.05,.09),mat('Bus black belt','15232a',.45),bus)
 for x in [-2.45,2.48]:
  for y in [-1.08,1.08]:cyl('Bus rubber road tire',(x,y,.52),.50,.25,mat('Bus black tire','14181c',.75),bus,24,(0,1,0))
 for i,o in enumerate([o for o in S.objects if o.type=='MESH' and 'droplet'in o.name.lower()]):
  use(o,mat('Sneeze cartoon blue droplet','88ccee',.27,.04))
 g=lambda:actor('Lead');up=lambda:actor('Lead',['Torso','Head','Right Arm','Left Arm']);head=lambda:actor('Lead',['Head'])
 if v==1:scr([(1,65,'D framed bus nose reporter looking upward',g,(.59,.65,1.11),(.28,-1,-.26),41),(66,131,'D low source face prepares sneeze',up,(.52,.54,.89),(.08,-1,-.37),42),(132,174,'D nose close',head,(.46,.51,.58),(.25,-1,-.22),44),(175,239,'D reaches up about to sneeze',up,(.52,.56,.90),(.03,-1,-.30),44),(240,297,'D full rainy drop and people under giant',g,(.53,.64,1.06),(.06,-1,-.19),40)])
 else:scr([(1,65,'D reporters and bus establish',g,(.56,.63,1.02),(-.22,-1,-.20),40),(66,145,'D alternate low sneeze anticipation',up,(.52,.58,.91),(-.22,-1,-.32),43),(146,239,'D close swelling nose before rainy burst',head,(.47,.53,.67),(-.16,-1,-.19),45),(240,297,'D reporter shielding after drops',g,(.52,.66,1.03),(-.12,-1,-.16),41)])
def episode_E():
 sc=root('School, Gym and class / one continuous world');school_art(sc)
 # Local source classroom interior cream upper, royal-blue lower panel, warm floor; leave real opening in the actual facade.
 cream=mat('Source classroom warm ivory upper','efe7ba',.73);royal=mat('Source classroom royal blue lower panel','133dc9',.62);wood=colorproc('Classroom textured warm oak','8b6137','c29a62',17,.67,.12)
 for o in list(sc.children):
  if o.type=='MESH' and 'Floor slab' in o.name:use(o,wood)
 # Use actual interior wall plane around the real window. Opening remains an actual hole; face is seen through it.
 wall=emp('Two-part source classroom window surround',(-2.07,-3.86,3.69),sc)
 # Front y=-4.08 actual source opening at i=2 x=-2.07. Surround inside thickness extends within whole class.
 for p,d in [((0,0,-2.63),(5.6,.055,2.20)),((-2.08,0,-.26),(2.53,.055,2.53)),((2.08,0,-.26),(2.53,.055,2.53)),((0,0,1.13),(5.6,.055,1.21))]:cube('Cream plaster around original open window',p,d,cream,wall)
 cube('Royal-blue lower classroom panel',(0,.035,-2.76),(5.6,.052,1.60),royal,wall)
 for x in [-.80,.80,0]:cube('Distinct white window mullion',(x,.01,0),(.09,.09,1.24),TRIM,wall)
 for z in [-.55,.55]:cube('Actual white horizontal window frame',(0,.02,z),(1.71,.13,.10),TRIM,wall)
 board=root('Quiz board');pup=lambda:actor('Pupil')+actor('PupilB')+actor('Teacher');face=lambda:actor('Lead',['Head']);scpts=lambda:pts(sc)
 # Opening camera inside faces real opening; maintain existing native giant face behind it.
 marker=min(S.timeline_markers,key=lambda z:z.frame);cam=marker.camera
 for f in range(1,89,5):
  S.frame_set(f);p=sc.matrix_world@V((-2.07,-3.52,3.56));q=sc.matrix_world@V((-2.07,1.10,3.56));cam.location=q;cam.rotation_mode='XYZ';cam.rotation_euler=(p-q).to_track_quat('-Z','Y').to_euler();cam.data.lens=31;cam.data.shift_x=0;cam.data.shift_y=-.06;cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
  for k in ['lens','shift_x','shift_y']:cam.data.keyframe_insert(k,frame=f)
 if v==1:
  camera_retarget(89,159,'E actual lifted roof and red school',lambda:pts(root('School removable roof'))+actor('Lead',['Head','Right Arm']),(.50,.51,.79),(.79,-1,.15),39)
  camera_retarget(160,207,'E source classroom pop quiz underneath giant',lambda:pts(board)+pup(),(.50,.30,.69),(0,-1,.16),37)
 else:
  camera_retarget(89,159,'E roof lifted alternate elevated',lambda:pts(root('School removable roof'))+actor('Lead',['Head','Right Arm']),(.50,.53,.78),(-.77,-1,.19),39)
  camera_retarget(160,207,'E alternate classroom consequence',lambda:pts(board)+pup(),(.49,.32,.74),(.17,-1,.16),41)
def playground(x,y):
 pa=emp('Source colorful playground zone',(x,y,0));red=mat('Playground red tube','eb5530',.42);yellow=mat('Playground golden bars','f5c515',.44);green=mat('Playground green slide','30bb2f',.5);gravel=colorproc('Playground gravel safety floor','bda574','e4dbba',28,.83,.13);cube('Play area actual pea-gravel base',(0,0,.08),(10.6,6.5,.16),gravel,pa)
 for xx in [-4.25,3.82]:
  for yy in [-2.25,2.25]:cyl('Painted red playground supports',(xx,yy,1.75),.105,3.5,red,pa,16)
  for i in range(7):rod('Yellow ladder bars',(xx,-2.25,.38+i*.45),(xx,2.25,.38+i*.45),.047,yellow,pa)
 for yy in [-2.25,2.25]:rod('Playground top beam',(-4.25,yy,3.5),(3.82,yy,3.5),.099,red,pa)
 for xx in [-2.8,1.4]:
  for dx in [-.25,.25]:rod('Swing chain',(xx+dx,0,.87),(xx+dx,0,3.46),.027,mat('Swing chain steel','434d4a',.5),pa)
  cube('Rubber swing seat',(xx,0,.83),(.64,.55,.093),green,pa,.027)
 return pa
def episode_F():
 playground(10.5,8.2);lamp((2.2,-1.9,.14))
 if not sublane:
  for o in et('Lead').children_recursive:
   if o.type=='MESH' and not o.hide_render:o.hide_render=True;o.keyframe_insert('hide_render',frame=1);o.hide_render=True;o.keyframe_insert('hide_render',frame=81);o.hide_render=False;o.keyframe_insert('hide_render',frame=82)
  # Source close low-angle original: after releasing the bully the giant opens his right arm away from flag and face.
  for f in range(751,793,5):rotate_limb_to('Lead','Right Arm',f,(.34,.17,-1))

 # Source actual bully/victim relative size; hide the standing giant behind flashback only in existing bounded retake, not all shot files.
 g=lambda:actor('Lead',['Head','Torso','Right Arm','Left Arm']);ty=lambda:actor('Tyler');head=lambda:actor('Lead',['Head']);fl=lambda:pts(objlike('playground flagpole'))
 if sublane=='F-memory':
  mem=[o for o in S.objects if o.type=='EMPTY' and o.name.startswith('Episode placement')];print('MEMORY_ROLES',[(o.name)for o in mem],flush=True)
  # Keep previous locked low-scale Jax memory insert while matching source warm sepia view and foreground Tyler.
  a=next((o.name.split('Episode placement ')[1]for o in mem if 'memory' in o.name.lower()or 'small' in o.name.lower()or 'past' in o.name.lower()),None)
  if a:
   combo=lambda:actor(a)+ty();camera_retarget(146,234,'F memory close low-angle side OTS',combo,(.52,.45,.91),(.38,-1,.035),43);camera_retarget(235,275,'F memory target close side',combo,(.50,.43,.93),(-.32,-1,.03),44)
  # Existing warm sepia treatment remains physically staged and not a source raster.
  return
 for a,bx,name,get,box,di,l in [(1,81,'F playground bully with red hoodie',ty,(.50,.43,.77),(.12,-1,.05),44),(82,145,'F Tyler turns toward classmates',ty,(.38,.42,.67),(.40,-1,.045),42),(276,324,'F giant hand around small bully',ty,(.54,.47,.80),(.15,-1,-.065),44),(325,381,'F tiny yelling from palm',ty,(.51,.47,.83),(.25,-1,-.11),47),(382,486,'F head and Tyler toothbrush close',lambda:head()+ty(),(.51,.55,.86),(.81,-1,.06),42),(487,585,'F extreme cheek foreground red Tyler',head,(.53,.51,1.02),(.04,-1,.04),44),(586,674,'F Jax reacts teeth disgust and Tyler',lambda:head()+ty(),(.50,.52,.97),(.08,-1,.03),44),(675,749,'F eyebrow and bully before flag',lambda:head()+ty(),(.52,.52,.88),(.19,-1,.03),43),(750,792,'F source Jax FACE plus flag and Tyler',lambda:head()+ty()+pts(root('Flag canton')),(.51,.48,.70,.93),(.78,-1,-1.65),40)]:
  if v==2:di=(-di[0]*.65,di[1],di[2]+.035)
  camera_retarget(a,bx,name,get,box,di,l)
def episode_G():
 sedan=root('Dark green sedan');car_build(sedan)
 school_art(None,(5.3,15.5,.12));lamp((.2,1.45,.12))
 cube('Green-wine source foreground yard',(3.5,-7.4,.13),(22,9.3,.12),GR);cube('Actual pale raised curb where driver stands',(3.5,1.85,.17),(24,2.65,.17),mat('Sun gray curb','c4c9cc',.86))
 driver=et('Driver')
 # Original animated driver ends on intended curb at y2.03. Preserve exact source flattened transformation and path.
 def stablecar():
  c=sedan.matrix_world.translation.copy();c.z=.85;return bbox_points(c,(4.65,2.05,1.8))
 d=lambda:actor('Driver')
 if v==1:scr([(1,65,'G source low intact dark convertible whitewalls',stablecar,(.48,.43,.39),(-.55,-1,.07),41),(66,141,'G crushed body persists, owner emerges',stablecar,(.53,.38,.39),(.76,-1,.07),41),(142,221,'G source driver fills foreground PAPER THIN side',d,(.57,.41,.68),(.08,-1,.12),43)])
 else:scr([(1,65,'G wheel and source intact car alternate',stablecar,(.50,.42,.42),(.61,-1,.08),43),(66,141,'G flattened car and curb reveal',stablecar,(.53,.38,.39),(-.73,-1,.07),41),(142,221,'G alternate close unmistakable thin driver',d,(.57,.41,.69),(-.19,-1,.12),43)])
def episode_H():
 sc=root('School, Gym and class / one continuous world');school_art(sc);playground(-8,6);lamp((-6.6,-1.8,.12))
 cube('School source green grass playground foreground',(0,-3.6,.134),(35,11.1,.115),GR)
 # School facade in source is rich red actual brick block; adult crouches on genuine grass, not on road.
 sign=root('Teachers homework placard')
 if sign:
  for o in list(sign.children_recursive):
   if o.type in ('MESH','FONT') and 'staff'not in o.name.lower():o.hide_render=True
  cube('White simple source placard',(0,0,2.16),(2.67,.10,1.15),WHITE,sign,.017);font='/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf';text('Source red emphatic homework handwritten style','HOMEWORK\nDUE FRIDAY',(0,-.064,2.16),.34,mat('Red hand-lettering paint','d11819',.57),sign,font=font)
 g=lambda:actor('Lead');teacher=lambda:actor('Teacher');kid=lambda:actor('Pupil')+actor('PupilB')+actor('Classmate')
 # Source ends with sign on left and teacher partly cropped to the lower right. Use same true sign/teacher objects and room-scale camera.
 if v==1:scr([(1,82,'H giant tired yawn at full source scale',g,(.51,.55,.88),(.09,-1,.08),41),(83,154,'H sits directly on school roof, broad source scale',lambda:actor('Lead')+pts(sc),(.52,.53,.77),(.33,-1,.26),40),(155,194,'H schoolchild vacation celebration',kid,(.49,.43,.74),(.20,-1,.14),43),(195,243,'H prone adult teacher grass foreground',teacher,(.52,.37,.58),(.13,-1,.52),45),(244,291,'H original school view through small yard',lambda:actor('Lead')+pts(sc),(.52,.54,.78),(.19,-1,.17),40),(292,317,'H source teacher prone close hands',teacher,(.61,.33,.53),(.04,-1,.40),45),(318,364,'H tiny teacher pushes placard',teacher,(.65,.25,.46),(.06,-1,.33),44),(365,436,'H source punchline white sign on left teacher partly cropped',lambda:pts(root('R12 White simple source placard')),(.52,.42,.32,.78),(.13,-1,.15),42),(437,448,'H final notice with source edge of teacher',lambda:pts(root('R12 White simple source placard')),(.52,.42,.32,.78),(.13,-1,.15),42)])
 else:scr([(1,82,'H alternate yawn from curb',g,(.51,.55,.87),(-.15,-1,.075),43),(83,154,'H alternate seated on roof',lambda:actor('Lead')+pts(sc),(.52,.53,.78),(-.30,-1,.25),40),(155,194,'H playground celebration with paper airplane',kid,(.50,.40,.73),(-.19,-1,.14),42),(195,243,'H grass teacher reveal alternate',teacher,(.52,.37,.58),(-.12,-1,.52),45),(244,291,'H school exterior alternate',lambda:actor('Lead')+pts(sc),(.51,.53,.78),(-.19,-1,.17),40),(292,364,'H teacher hands push notice',teacher,(.64,.30,.53),(-.04,-1,.41),45),(365,448,'H alternate sign crop, source Friday',lambda:pts(root('R12 White simple source placard')),(.52,.42,.32,.78),(-.14,-1,.15),42)])


# Original source-project accessory assets, authenticated at exact studio revision. Mesh topology/UV direct from asset; only source-required color dressing and attachment.
def source_hair(label,donor,colors):
 if not et(label):return
 h=body(label,'Head');pa=h.parent;lo,hi=localbounds(h,pa);center=(lo+hi)/2
 folder=D/'source-assets'/(donor if donor!='jax' else '');raw=(folder/'avatar.json').read_bytes()
 import hashlib
 if donor=='jax':expected='ad3208ce41c21d042b13e917b6f7557e339c2986d89a0075d32d0b59f5cf6edf'
 else:expected=json.loads((D/'source-assets/aux-approved-source-assets.json').read_text())[donor]['avatar_sha256']
 if donor=='jax':expected='ad3208ce41c21d042b13e917b6f7557e339c2986d89a0075d32d0b59f5cf6edf'
 assert hashlib.sha256(raw).hexdigest()==expected
 a=json.loads(raw)['accessories'][0];impath=folder/a['texture'];expected_tex='3d279ca32556626d8e84256744eddcc764fa54e4ae19ea17477449fb03d9562d' if donor=='jax'else json.loads((D/'source-assets/aux-approved-source-assets.json').read_text())[donor]['texture_sha256'];assert hashlib.sha256(impath.read_bytes()).hexdigest()==expected_tex
 m=mat('Pinned accessory '+label+' '+str(a['id']),colors[0],.29);nt=m.node_tree;p=bs(m);img=nt.nodes.new('ShaderNodeTexImage');img.image=b.data.images.load(str(impath),check_existing=True)
 if not img.image.packed_file:img.image.pack()
 gray=nt.nodes.new('ShaderNodeRGBToBW');nt.links.new(img.outputs[0],gray.inputs[0]);r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.05;r.color_ramp.elements[0].color=(*rgb(colors[0]),1);r.color_ramp.elements[1].position=.90;r.color_ramp.elements[1].color=(*rgb(colors[1]),1);nt.links.new(gray.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],p.inputs['Base Color']);p.inputs['Specular IOR Level'].default_value=.50;p.inputs['Coat Weight'].default_value=.13
 o=mesh('Exact studio '+donor+' accessory '+str(a['id'])+' / '+label,[(q[0],q[2],q[1])for q in a['verts']],[list(reversed(f))for f in a['faces']],m,pa,(center.x,center.y,center.z+.075))
 o.scale=(1.02,)*3;uv=o.data.uv_layers.new(name='Source accessory original UV')
 for lp in o.data.loops:
  x,y=a['uvs'][lp.vertex_index];uv.data[lp.index].uv=(x,1-y)
 for po in o.data.polygons:po.use_smooth=True
 # Do not modify donor mesh data. Old hair mesh/pose hierarchy remains available under render-only episode visibility.
 for q in list(S.objects):
  nm=q.name.lower()
  if q is o or q.type!='MESH':continue
  if q.name.startswith(label+' ::') and any(w in nm for w in ('hair','bun','fringe','crown','strand','bang','temple','outer flyaway')):q.hide_render=True
  if label=='Driver' and ('driver silver side-part'in nm or (q.name.startswith(label+' ::') and ('eyewear' in nm or 'spectacle' in nm or 'glasses'in nm))):q.hide_render=True
  if label=='Teacher' and q.name.startswith(label+' ::') and ('bun ridge'in nm or 'high auburn bun'in nm):q.hide_render=True
 o['source_pin']='80a4d152e7f34c38513b5b0d8279552b41dc468f';o['source_accessory']=str(a['id']);o['source_texture_sha256']=expected_tex
 print('EXACT_ACCESSORY',label,donor,a['id'],len(a['verts']),len(a['faces']),flush=True)
def better_vegetation():
 # Restore richer palette and real grass granularity independently of exposure; source T1 original texture remains packed.
 for o in list(S.objects):
  if o.name=='R12 dense source palette grove, separate from map':
   for i,co in enumerate(['65ce28','31b23c','36c67c','13995c','8b5938']):
    if i<len(o.data.materials):
     p=bs(o.data.materials[i]);p.inputs['Base Color'].default_value=(*rgb(co),1);p.inputs['Emission Color'].default_value=(*rgb(co),1);p.inputs['Emission Strength'].default_value=.10
 # Use the actual project's packed CC0 leafy-grass bitmap as a high-frequency subtle surface map.
 raw=b.data.images.get('leafy_grass_diff_1k.jpg')
 n=GR.node_tree;p=bs(GR);cr=next((i for i in n.nodes if i.type=='VALTORGB'),None)
 if cr:
  cr.color_ramp.elements[0].color=(*rgb('328421'),1);cr.color_ramp.elements[1].color=(*rgb('67b938'),1)
 if raw:
  tex=next((o for o in n.nodes if o.type=='TEX_COORD'),None);im=n.nodes.new('ShaderNodeTexImage');im.image=raw;im.extension='REPEAT';vec=n.nodes.new('ShaderNodeVectorMath');vec.operation='SCALE';vec.inputs['Scale'].default_value=.82;n.links.new(tex.outputs['Object'],vec.inputs[0]);n.links.new(vec.outputs[0],im.inputs[0]);im.projection='BOX';im.projection_blend=.25;old=p.inputs['Base Color'].links[0].from_socket;m=n.nodes.new('ShaderNodeMixRGB');m.blend_type='MULTIPLY';m.inputs[0].default_value=.24;n.links.new(old,m.inputs[1]);n.links.new(im.outputs[0],m.inputs[2]);n.links.new(m.outputs[0],p.inputs['Base Color'])
 # Source has broadleaf forms up to person height and denser green tiers. Add separate instanced crown lumps under original valley line.
 r=random.Random(125);lm=[mat('Sunlit spring polygon canopy','5ccf23',.8),mat('Bright midgreen polygon canopy','39ad28',.8),mat('Emerald tree side shade','1d9e39',.8)];wood=mat('Small distinct warm brown trunk','85543b',.8)
 from mathutils.bvhtree import BVHTree
 root_map=root('Town continuous ground');cache={};phi=(1+math.sqrt(5))/2;iv=[(-1,phi,0),(1,phi,0),(-1,-phi,0),(1,-phi,0),(0,-1,phi),(0,1,phi),(0,-1,-phi),(0,1,-phi),(phi,0,-1),(phi,0,1),(-phi,0,-1),(-phi,0,1)];iv=[tuple(V(a).normalized())for a in iv];it=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
 if root_map:tree=BVHTree.FromObject(root_map,b.context.evaluated_depsgraph_get());inv=root_map.matrix_world.inverted();rx=inv.to_3x3()@V((0,0,-1))
 for i in range(40):
  x=-54+(i%20)*5.65+r.uniform(-1,1);y=14+(i//20)*9+r.uniform(-1.6,2.2)
  if abs(x)<16 and y<20:continue
  z=.10
  if root_map:
   hh,no,ix,dd=tree.ray_cast(inv@V((x,y,100)),rx)
   if hh is not None:z=(root_map.matrix_world@hh).z
  z=max(z,.05);size=r.uniform(2.9,4.8);cyl('Visible tree grounded trunk',(x,y,z+size*.30),size*.055,size*.60,wood,None,9)
  material=lm[i%3]
  if i%3 not in cache:
   d=b.data.meshes.new('R12 shared polygon broadleaf '+str(i%3));d.from_pydata(iv,[],it);d.materials.append(material);d.update();cache[i%3]=d
  for dx,dy,dz,sz in [(-.19,0,.73,.66),(.20,.05,.78,.65),(0,-.12,.94,.71)]:
   o=ln(b.data.objects.new('R12 Rounded source broadleaf',cache[i%3]));o.location=(x+dx*size,y+dy*size,z+dz*size);o.scale=(sz*size/2,sz*size/2,sz*.73*size/2)
def tudor_house(p):
 pa=emp('Source mother white Tudor background',p);pl=mat('Warm cream white plaster','f8e9da',.7);beam=mat('Dark Tudor timber','5a2220',.55);roof=mat('Red brown Tudor roof','7d1a16',.48);glow=mat('Yellow lamp interior window','ffc422',.4,0,.40)
 cube('White Tudor house main structure',(0,0,2.6),(6.7,4.6,5.2),pl,pa,.015);wedge('Dark house gable',(0,0,5.15),(6.8,4.8,1.9),pl,pa)
 for side in [-1,1]:
  q=cube('Deep crimson roof',(side*1.72,0,6.10),(3.85,4.9,.19),roof,pa,.02);q.rotation_euler.y=math.atan2(1.9,3.4)*side
 for x in [-3.25,0,3.25]:cube('Visible dark facade beam',(x,-2.34,2.58),(.16,.13,5.10),beam,pa)
 for z in [.3,2.63,5.1]:cube('Dark Tudor horizontal beam',(0,-2.34,z),(6.60,.13,.16),beam,pa)
 for xx in [-1.65,1.65]:
  cube('Dark deep window frame',(xx,-2.37,3.94),(1.15,.13,1.62),beam,pa,.02);cube('Warm yellow-glass window',(xx,-2.46,3.94),(.84,.04,1.24),glow,pa);cube('Window vertical Tudor pane',(xx,-2.50,3.94),(.07,.028,1.25),beam,pa);cube('Window cross Tudor pane',(xx,-2.50,3.94),(.84,.028,.07),beam,pa)
 return pa

def add_distant_forest():
 plants=[mat('Source far pine bright mint','4acb89',.75),mat('Source far pine teal','168c58',.78),mat('Source grove anchor brown','72533b',.76)];verts=[];fs=[];mids=[];rr=random.Random(17)
 from mathutils.bvhtree import BVHTree
 dep=b.context.evaluated_depsgraph_get()
 terrain=[]
 for n in ['Town continuous ground','North woodland hills','West valley hills','East valley hills','South valley hills']:
  o=root(n)
  if o:
   tree=BVHTree.FromObject(o,dep);terrain.append((tree,o.matrix_world.copy(),o.matrix_world.inverted()))
 def yheight(x,y):
  zs=[]
  for tree,m,inv in terrain:
   hit,normal,ix,dd=tree.ray_cast(inv@V((x,y,350)),inv.to_3x3()@V((0,0,-1)))
   if hit is not None:zs.append((m@hit).z)
  return max(zs)if zs else None
 def section(x,y,z,r1,r2,h,mi,phase):
  n=7;k=len(verts)
  verts.extend([(x+cos(2*pi*i/n+phase)*r,y+sin(2*pi*i/n+phase)*r,z+p)for p,r in [(0,r1),(h,r2)]for i in range(n)]);fs.extend([tuple(k+i for i in range(n-1,-1,-1)),tuple(k+n+i for i in range(n))]+[(k+i,k+(i+1)%n,k+(i+1)%n+n,k+i+n)for i in range(n)]);mids.extend([mi]*(2+n))
 for j,y0 in enumerate([55,81,111,145,181,220,264]):
  for i in range(39):
   x=-185+i*9.6+rr.uniform(-2,2);y=y0+rr.uniform(-4,4);z=yheight(x,y)
   if z is None or z<-.3:continue
   h=rr.uniform(7.,11.)*(1+j*.08);section(x,y,z,h*.044,h*.025,h*.39,2,.2)
   for k in range(4):
    radius=h*(.24-.045*k);section(x,y,z+h*(.17+.21*k),radius,.42*radius,h*.29,k%2,.43*k)
 d=b.data.meshes.new('R12 distant pine anchored mesh');d.from_pydata(verts,[],fs);d.update()
 for m in plants:d.materials.append(m)
 for p,i in zip(d.polygons,mids):p.material_index=i
 ln(b.data.objects.new('R12 dense layered source valley pine field',d))
def sculpt_smooth_spoon():
 old=root('Kenney utensil-spoon')
 if not old:return
 par=old.parent;old.hide_render=True;matte=mat('Thin polished source spoon cool white','d9e9f6',.23,.13)
 # Original grip and bowl center from original CC0 spoon native. Oval thin shell follows it exactly and retains physically supported passenger anchor.
 n=40;vs=[(0,-1.48,-.033)];ff=[]
 for j in range(1,7):
  r=j/6
  for k in range(n):
   q=2*pi*k/n;vs.append((.33*r*cos(q),-1.48+.37*r*sin(q),-.033+.090*r*r))
 for i in range(n):ff.append((0,1+i,1+(i+1)%n))
 for j in range(1,6):
  a=1+(j-1)*n;bb=a+n
  for i in range(n):ff.append((a+i,bb+i,bb+(i+1)%n,a+(i+1)%n))
 o=mesh('Real concave oval source spoon bowl',vs,ff,matte,par)
 for po in o.data.polygons:po.use_smooth=True
 sol=o.modifiers.new('Thin spoon metal thickness','SOLIDIFY');sol.thickness=.018;sol.offset=-1
 rod('Rounded long spoon handle',(0,0,-.012),(0,-1.21,.004),.052,matte,par);ico('Spoon rounded grip terminal',(0,-.08,-.008),(.14,.20,.045),matte,par,2,True)



def fixedcam(first,last,name,loc,foc,lens,shift=(0,0)):
 for m in list(S.timeline_markers):
  if m.camera and first<=m.frame<=last:S.timeline_markers.remove(m)
 d=b.data.cameras.new('R12 source fixed view '+name);c=ln(b.data.objects.new('R12 '+name,d));d.sensor_fit='VERTICAL';d.sensor_height=32;d.lens=lens;d.clip_start=.025;d.clip_end=3000;d.shift_x,d.shift_y=shift;c.location=V(loc);c.rotation_euler=(V(foc)-V(loc)).to_track_quat('-Z','Y').to_euler();m=S.timeline_markers.new('R12 '+name,frame=first);m.camera=c
 return c
def clear_keys_interval(o,paths,lo,hi):
 if not o.animation_data or not o.animation_data.action:return
 for fc in o.animation_data.action.fcurves:
  if fc.data_path not in paths:continue
  for k in range(len(fc.keyframe_points)-1,-1,-1):
   kp=fc.keyframe_points[k]
   if lo<=kp.co.x<=hi:fc.keyframe_points.remove(kp,fast=True)
  fc.update()
def force_source_classroom_window():
 g=et('Lead');sc=root('School, Gym and class / one continuous world');roof=root('School removable roof')
 # The previous original graph had conflicting root keys even within 1..88. Match the actual source face outside same physical opening throughout this initial cut, before roof-lift begins.
 S.frame_set(1);glo=g.location.copy();grot=g.rotation_euler.copy()if g.rotation_mode!='QUATERNION'else g.rotation_quaternion.copy();clear_keys_interval(g,['location','rotation_euler','rotation_quaternion'],1,88)
 for f,t in [(1,0),(43,.5),(88,1)]:
  g.location=glo+V((.06*t,.065*t,.12*t));g.keyframe_insert('location',frame=f)
  if g.rotation_mode=='QUATERNION':g.rotation_quaternion=grot;g.keyframe_insert('rotation_quaternion',frame=f)
  else:g.rotation_euler=grot;g.keyframe_insert('rotation_euler',frame=f)
  # Small correctly aligned native head tilt, not a new face.
 # Build actual interior fully lit cream+blue two-part wall around the opening and actual white mullion.
 pa=root('R12 Two-part source classroom window surround')
 if pa:
  old=[o for o in pa.children_recursive if o.type=='MESH']
  for o in old:o.hide_render=True
  cream=mat('Source classroom final cream upper','efeacc',.75);blue=mat('Source classroom final cobalt panel','183bc4',.60)
  # Window is in physical front wall center. Interior panel geometry leaves a real hole and no black backdrop.
  for x in [-2.11,2.11]:cube('Cream plaster left and right of open window',(x,0,.13),(2.58,.065,2.82),cream,pa)
  cube('Cream header',(0,0,.95),(1.7,.065,.75),cream,pa);cube('Cream below window',(0,0,-1.08),(1.7,.071,.95),cream,pa)
  cube('Strong blue lower classroom wall',(0,.05,-2.62),(6.65,.09,2.20),blue,pa);cube('Cool offwhite ceiling above',(0,0,1.65),(6.65,.07,.40),WHITE,pa)
  for x in [-.80,.0,.80]:cube('Source real broad white mullion',(x,.065,0),(.08,.10,1.23),TRIM,pa)
  cube('Window white sill',(0,.10,-.63),(1.91,.19,.10),TRIM,pa);cube('Window top white header',(0,.075,.59),(1.75,.12,.09),TRIM,pa)
 d=b.data.lights.new('R12 physical classroom broad warm luminaire','AREA');d.energy=400;d.shape='RECTANGLE';d.size=4.6;d.size_y=2.7;d.color=(1,.97,.91);o=ln(b.data.objects.new('R12 classroom overhead soft light',d));o.location=(2.5,.0,4.65);o.rotation_euler=(V((1,-4.0,3.1))-o.location).to_track_quat('-Z','Y').to_euler()
 win=(.93,-3.76,3.84);fixedcam(1,88,'E exact interior royal-blue wall and giant face',(.92,-.81,3.70),win,32,(0,-.12))
 # The final source shot is inside the class, not through the building facade; giant face bends down and roof is held off-frame.
 offset={};forframes=list(range(160,208,5))+[207]
 for f in forframes:
  S.frame_set(f);offset[f]=g.location.copy()
 clear_keys_interval(g,['location'],160,207)
 grip=root('R6 grip for school roof corner')
 for f in forframes:
  S.frame_set(f);g.location=offset[f]+V((3.4,-1.05,-4.0));g.keyframe_insert('location',frame=f);b.context.view_layer.update()
  if grip and roof:
   aim=roof.matrix_world@V((1.5,2.52,.51));j=grip.parent;before=grip.matrix_world.translation-j.matrix_world.translation;target=aim-j.matrix_world.translation
   if before.length>1e-6 and target.length>1e-6:
    dq=before.normalized().rotation_difference(target.normalized());q0=j.rotation_euler.to_quaternion()if j.rotation_mode!='QUATERNION'else j.rotation_quaternion.copy();qw=j.matrix_world.to_quaternion();q1=q0@qw.inverted()@dq@qw
    if j.rotation_mode=='QUATERNION':j.rotation_quaternion=q1;j.keyframe_insert('rotation_quaternion',frame=f)
    else:j.rotation_euler=q1.to_euler(j.rotation_mode,j.rotation_euler);j.keyframe_insert('rotation_euler',frame=f)
    b.context.view_layer.update();error=grip.matrix_world.translation-aim
    # preserve exact native hand-to-roof grip using same authored roof asset and active parent.
    new=roof.location.copy()+sc.matrix_world.inverted().to_3x3()@error;roof.location=new;roof.keyframe_insert('location',frame=f)
 fixedcam(160,207,'E inside classroom open sky and POP QUIZ',(3.15,-2.80,2.58),(3.18,3.82,5.50),28,(0,-.04))
 S.frame_set(1);S.camera=min(S.timeline_markers,key=lambda m:m.frame).camera


def set_native_face_tile(label,frame,tile):
 h=body(label,'Head');mod=h.modifiers.get('Numbered native Misc state');assert mod and 0<=tile<25
 mod.offset=(tile%5/5,(4-tile//5)/5);mod.keyframe_insert('offset',frame=frame)
 if h.animation_data and h.animation_data.action:
  for c in h.animation_data.action.fcurves:
   if 'offset' in c.data_path:
    for p in c.keyframe_points:p.interpolation='CONSTANT'
def remove_old_face_keys(label,lo,hi):
 h=body(label,'Head')
 if h.animation_data and h.animation_data.action:
  for fc in h.animation_data.action.fcurves:
   if 'Numbered native Misc state'not in fc.data_path or 'offset'not in fc.data_path:continue
   for i in range(len(fc.keyframe_points)-1,-1,-1):
    k=fc.keyframe_points[i]
    if lo<=k.co.x<=hi:fc.keyframe_points.remove(k,fast=True)
   fc.update()
def final_A_source_actions():
 g=et('Lead');rl=body('Lead','Right Leg').parent;ll=body('Lead','Left Leg').parent
 S.frame_set(13);gseated=g.location.copy();rotseated={}
 for o in (rl,ll):rotseated[o.name]=o.rotation_quaternion.copy()if o.rotation_mode=='QUATERNION'else o.rotation_euler.copy()
 clear_keys_interval(g,['location'],45,88)
 for o in (rl,ll):clear_keys_interval(o,['rotation_euler','rotation_quaternion'],45,88)
 for f in [45,70,88]:
  g.location=gseated+V((0,.03*(f-45)/43,.03*(f-45)/43));g.keyframe_insert('location',frame=f)
  for o in [rl,ll]:
   vals=rotseated[o.name]
   if o.rotation_mode=='QUATERNION':o.rotation_quaternion=vals;o.keyframe_insert('rotation_quaternion',frame=f)
   else:o.rotation_euler=vals;o.keyframe_insert('rotation_euler',frame=f)
 # Source is still seated in the low street reveal, then hard source cut 88 to standing upper half. Exact same rig, no interpolation through the cut.
 S.frame_set(94);gstand=g.location.copy()
 gstand.z=.13;g.location=gstand;g.keyframe_insert('location',frame=89)
 for o in (rl,ll):
  if o.rotation_mode=='QUATERNION':o.rotation_quaternion=Euler((0,0,0)).to_quaternion();o.keyframe_insert('rotation_quaternion',frame=89)
  else:o.rotation_euler=(0,0,0);o.keyframe_insert('rotation_euler',frame=89)
 # Remove old plate hold at F242–293: true child waves with source grin, mom sees and reacts.
 remove_old_face_keys('Family',1,383);remove_old_face_keys('Mom',295,332);remove_old_face_keys('Lead',333,383)
 for f in [1,164,242,263,285,294,383]:set_native_face_tile('Family',f,7 if f>=164 else 0)
 for f in [295,317,332]:set_native_face_tile('Mom',f,14)
 for f in [333,359,383]:set_native_face_tile('Lead',f,19)
 # Low source street shot keeps big car in left foreground and original street lamp at center.
 oldcar=root('R12 White sedan parked on road')
 if oldcar:
  oldcar.location=(-4.8,-8.0,.14);oldcar.rotation_euler.z=pi/2
  p=oldcar
  cube('Modern white roofed sedan cabin',(.08,0,1.29),(1.73,1.52,.69),mat('Source white car paint','dee6ee',.24,.10),p,.22)
  cube('Source modern sedan windshield',(-.73,0,1.29),(.11,1.39,.48),mat('Frosty blue black windscreen','49738b',.18,.13),p,.08)
  for o in oldcar.children:
   if o.type=='MESH' and ('Convertible windshield' in o.name or 'front seat'in o.name.lower()or 'folding rear seat'in o.name.lower()):o.hide_render=True
  for m in oldcar.children:
   if m.type=='MESH'and 'thin body side' in m.name.lower():m.hide_render=True
 lp=root('R12 Street lamp')
 if lp:lp.location=(.8,-5.9,.14);lp.scale=(1.21,)*3
 lawn=root('R12 Source lawn foreground')
 if lawn:lawn.location.y=10.;lawn.scale.y*=.75
 # Refit low view after corrected seated action, followed by fixed camera over the real mother's shoulder.
 if v==1:
  camera_retarget(45,88,'A2 low paved street seated giant with source landmarks',lambda:actor('Lead'),(.51,.61,.71),(.16,-1,-.42),36)
  fixedcam(164,241,'A4 actual low mother over shoulder to giant foot',(-1.36,-6.70,2.66),(-.2,5.80,11.40),21)
 else:
  camera_retarget(53,160,'A2 alternate seated then hat as source',lambda:actor('Lead',['Head','Torso','Left Arm','Right Arm'])+pts(root('The whole house, worn as a hat')),(.50,.48,.72,.94),(.24,-1,-.16),44)
  fixedcam(161,241,'A3 alternate mother shoulder source leg',(-1.92,-6.65,2.55),(.4,5.9,11.30),21)
 S.frame_set(1);S.camera=min(S.timeline_markers,key=lambda m:m.frame).camera


setup_world();maps();make_actor_finishes()
better_vegetation();add_distant_forest()
for nm in ('Lead','MemoryJax','SmallJax','LittleJax','PastJax','JaxMemory'):
 if et(nm):source_hair(nm,'jax',('050509','151c27'))
if tag=='A':
 source_hair('Family','ben',('07090b','111118'));tudor_house((-12,6,.15))
if tag=='G':source_hair('Driver','remy',('a7c2d4','eff5fb'))
if tag in ('E','H'):source_hair('Teacher','remy',('3a170d','784325'))
if tag=='C' and et('PupilB'):source_hair('PupilB','ben',('050709','15171b'))

if tag=='A':episode_A()
else:globals()['episode_'+tag]()
if tag=='E':force_source_classroom_window()
if tag=='A':final_A_source_actions()
# Future setup uses this identical source art pass; native placement controls are never scaled by camera.
S.render.resolution_x=1080;S.render.resolution_y=1920;S.render.resolution_percentage=25;S.render.fps=60;S.frame_set(1);b.context.view_layer.update()
dir=D/'native-r12g';dir.mkdir(exist_ok=True);lane=(('--'+sublane)if sublane else '');fn=dir/f'TALL_{tag}_V{v}{lane}_R12.blend';b.ops.wm.save_as_mainfile(filepath=str(fn),compress=True)
print('Fidelity revision native saved',fn,flush=True)
frames=[int(s)for s in os.getenv('WITNESS','').split(',')if s];out=D/'witness'/f'{tag}{v}';out.mkdir(parents=True,exist_ok=True)
for f in frames:
 assert 1<=f<=S.frame_end;S.frame_set(f);b.context.view_layer.update();S.render.filepath=str(out/f'{f-1:04d}.png');b.ops.render.render(write_still=True);print('WITNESS_RENDER',tag,v,f-1,flush=True)

