# Episode-only extension for the authorized JAX Storytime studio branch.
# Run inside Blender 4.3.2. Public recipe does not contain any restricted mesh, image, source frames or audio.
import bpy as b, os, sys, math, json, random, hashlib
from pathlib import Path
from mathutils import Vector as V,Matrix,Euler
from math import radians as R, sin,cos,pi
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
P=Path(os.getenv('EP_ROOT',str(Path(__file__).resolve().parent.parent)))
COMMON=Path(os.getenv('JAX_COMMON',str(P.parent/'common')))
VER=int(os.getenv('EP_VER','1')); SEG=os.getenv('EP_SEG','A'); FULL=os.getenv('EP_QUALITY','review')
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene;S.name='TALL '+SEG+' V'+str(VER);C=S.collection
b.context.preferences.filepaths.save_version=0
S.render.engine=os.getenv('EP_ENGINE','CYCLES')
S.render.threads_mode='FIXED';S.render.threads=int(os.getenv('EP_THREADS','2'))
S.render.resolution_x=1080;S.render.resolution_y=1920;S.render.resolution_percentage=int(os.getenv('EP_PERCENT','25' if FULL!='master' else '100'))
S.render.fps=60;S.render.fps_base=1
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.compression=10
S.render.film_transparent=False;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.cycles.samples=int(os.getenv('EP_SAMPLES','4'));S.cycles.use_denoising=False;S.cycles.max_bounces=2;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=1;S.cycles.transparent_max_bounces=2;S.cycles.use_light_tree=True
S.render.use_persistent_data=True
try:S.eevee.taa_render_samples=int(os.getenv('EP_SAMPLES','2'));S.eevee.use_raytracing=False
except:pass
S.display.render_aa='FXAA'; sh=S.display.shading;sh.light='STUDIO';sh.color_type='TEXTURE';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='WORLD';sh.cavity_valley_factor=1.1;sh.show_specular_highlight=True;sh.background_type='WORLD'
w=b.data.worlds.new('High summer sky');S.world=w;w.color=(.28,.55,.84);w.use_nodes=True
nt=w.node_tree;bg=nt.nodes['Background']; bg.inputs[0].default_value=(.42,.62,.85,1);bg.inputs[1].default_value=.63
# Sky gradient visible to camera but independent of ambient.
tc=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Generated'],sep.inputs[0])
ramp=nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position=.0;ramp.color_ramp.elements[0].color=(.76,.86,.94,1);ramp.color_ramp.elements[1].position=.62;ramp.color_ramp.elements[1].color=(.062,.32,.73,1);nt.links.new(sep.outputs[2],ramp.inputs[0]);sky=nt.nodes.new('ShaderNodeBackground');nt.links.new(ramp.outputs[0],sky.inputs[0]);lp=nt.nodes.new('ShaderNodeLightPath');mix=nt.nodes.new('ShaderNodeMixShader');nt.links.new(lp.outputs['Is Camera Ray'],mix.inputs[0]);nt.links.new(bg.outputs[0],mix.inputs[1]);nt.links.new(sky.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],nt.nodes['World Output'].inputs[0])
L=b.data.lights.new('Sun: warm from screen left','SUN');L.energy=2.4;L.angle=R(8);L.color=(1,.88,.72);sun=b.data.objects.new('High summer sun',L);C.objects.link(sun);sun.rotation_euler=(R(34),R(-34),R(-30))
def link(o):C.objects.link(o);return o
def emp(n,p=(0,0,0),pa=None):
 o=link(b.data.objects.new(n,None));o.parent=pa;o.location=p;return o
MAT={};GEOM={}
def rgb(h):
 h=h.lstrip('#');return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))
def mat(h):
 if not isinstance(h,str):return h
 if h in MAT:return MAT[h]
 c=rgb(h);m=b.data.materials.new('Episode finish '+h);m.diffuse_color=(*c,1);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=.61
 MAT[h]=m;return m
def geom(n,vs,faces,h):
 d=b.data.meshes.new(n);d.from_pydata(vs,[],faces);d.materials.append(mat(h));d.update();return d
def obj(n,me,p=(0,0,0),pa=None):
 o=link(b.data.objects.new(n,me));o.parent=pa;o.location=p;return o
def cube(n,p,d,h,pa=None,bevel=0):
 key=('box',h,tuple(d),bevel)
 if key not in GEOM:
  x,y,z=[v/2 for v in d];vs=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
  GEOM[key]=geom(n,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],h)
 o=obj(n,GEOM[key],p,pa)
 if bevel:
  m=o.modifiers.new('rounded manufactured edge','BEVEL');m.width=bevel;m.segments=2
 return o
def cyl(n,p,r,depth,h,pa=None,vertices=16,axes=None):
 key=('cyl',r,depth,h,vertices)
 if key not in GEOM:
  vs=[(r*cos(2*pi*i/vertices),r*sin(2*pi*i/vertices),z) for z in [-depth/2,depth/2] for i in range(vertices)]
  fs=[tuple(range(vertices-1,-1,-1)),tuple(range(vertices,vertices*2))]+[(i,(i+1)%vertices,(i+1)%vertices+vertices,i+vertices) for i in range(vertices)];GEOM[key]=geom(n,vs,fs,h)
 o=obj(n,GEOM[key],p,pa)
 if axes:o.rotation_euler=tuple(R(v) for v in axes)
 return o
def ball(n,p,d,h,pa=None):
 key=('ellip',h)
 if key not in GEOM:
  b.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1)
  oo=b.context.object;me=oo.data;me.materials.append(mat(h));GEOM[key]=me;b.data.objects.remove(oo,do_unlink=True)
 o=obj(n,GEOM[key],p,pa);o.scale=tuple(v/2 for v in d);return o
def rod(n,a,c,r,h,pa=None):
 v=V(c)-V(a);o=cyl(n,(V(a)+V(c))/2,r,v.length,h,pa);o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def text3(n,p,t,size,h,pa=None):
 f=b.data.curves.new(n,'FONT');f.body=t;f.align_x='CENTER';f.align_y='CENTER';f.size=size;f.space_line=.88;f.extrude=.002;f.materials.append(mat(h));o=obj(n,f,p,pa);o.rotation_euler.x=R(90);return o
def wedge(n,p,d,h,pa=None):
 x,y,z=d[0]/2,d[1]/2,d[2];vs=[(-x,-y,0),(x,-y,0),(0,-y,z),(-x,y,0),(x,y,0),(0,y,z)];fs=[(0,1,2),(5,4,3),(2,5,3,0),(1,4,5,2),(3,4,1,0)]
 return obj(n,geom(n,vs,fs,h),p,pa)
def key(o,t,path,value,interp='BEZIER'):
 f=max(1,round(t*60)+1);setattr(o,path,value);o.keyframe_insert(data_path=path,frame=f)
 a=o.animation_data.action if o.animation_data else None
 if a:
  for fc in a.fcurves:
   if fc.data_path==path:
    pt=fc.keyframe_points[-1]
    # Keyframes sometimes inserted out of numerical order.
    if abs(pt.co.x-f)>.1:pt=next((p for p in fc.keyframe_points if abs(p.co.x-f)<.1),pt)
    pt.interpolation=interp
    if interp=='BEZIER':pt.handle_left_type='AUTO_CLAMPED';pt.handle_right_type='AUTO_CLAMPED'
def pos(o,t,v,I='BEZIER'):key(o,t,'location',v,I)
def rot(o,t,v,I='BEZIER'):
 a=tuple(R(x) for x in v)
 if o.rotation_mode=='QUATERNION':key(o,t,'rotation_quaternion',Euler(a,'XYZ').to_quaternion(),I)
 else:key(o,t,'rotation_euler',a,I)
def scl(o,t,v,I='BEZIER'):key(o,t,'scale',v,I)
def house(n,p,pa=None,k=1):
 e=emp(n,p,pa);e.scale=(k,)*3;ww=2.04;dd=1.14;hh=.77
 cube('Hat cottage foundation',(0,0,.035),(ww+.09,dd+.08,.07),'9c8474',e,.018)
 cube('Butter yellow clapboard shell',(0,0,.44),(ww,dd,hh),'eac98b',e,.028)
 for z in [.14,.23,.32,.41,.50,.59,.68,.77]:
  cube('Narrow lap siding',(0,-dd/2-.005,z),(ww,.011,.012),'d9b575',e)
 wedge('White attic pediment',(0,0,.81),(ww,dd,.40),'f2dec0',e)
 for s in [-1,1]:
  roof=cube('Blue standing seam roof',(s*.53,0,1.007),(1.17,dd+ .17,.08),'367f97',e,.012);roof.rotation_euler.y=R(s*21)
  for j in [-.5,-.30,-.1,.1,.3,.5]:
   rr=cube('Raised roof seam',(s*.53,j,1.045),(1.16,.013,.018),'529bb1',e);rr.rotation_euler.y=R(s*21)
 cyl('Ridge flashing',(0,0,1.24),.042,dd+.18,'efac67',e,12,(90,0,0))
 for x in [-.99,.98]:cube('Ochre structural corner',(x,-.582,.44),(.07,.055,.78),'b66a33',e)
 for x in [-.59,.58]:
  cube('Window apricot surround',(x,-.584,.50),(.48,.06,.37),'9c603d',e,.011)
  cube('Sunlit window glass',(x,-.625,.50),(.40,.028,.29),'7caec2',e)
  for dz in [0]:cube('Window crossbar',(x,-.65,.50),(.406,.02,.027),'fff2d1',e)
  cube('Window upright',(x,-.65,.50),(.025,.02,.30),'fff2d1',e)
 cube('Door',(0,-.595,.33),(.33,.05,.59),'986a4c',e,.017);ball('Door brass handle',(.10,-.625,.33),(.03,.035,.03),'efd07a',e)
 return e
def camera(n,focus,offset,lens=42):
 d=b.data.cameras.new(n);o=link(b.data.objects.new(n,d));d.lens=lens;d.sensor_fit='VERTICAL';d.sensor_height=32;d.clip_start=.035;d.clip_end=3000
 def aim(p,off):o.location=V(p)+V(off);o.rotation_euler=(V(p)-o.location).to_track_quat('-Z','Y').to_euler()
 aim(focus,offset);return o
def cut(t,name,focus,off,lens=42,end=None,focus2=None,off2=None,lens2=None):
 o=camera(name,focus,off,lens);m=S.timeline_markers.new(name,frame=round(t*60)+1);m.camera=o
 if not S.camera:S.camera=o
 if end is not None:
  pos(o,t,V(focus)+V(off),'LINEAR');key(o,t,'rotation_euler',o.rotation_euler.copy(),'LINEAR');o.data.keyframe_insert('lens',frame=round(t*60)+1)
  q=V(focus2 or focus);loc=q+V(off2 or off);pos(o,end,loc,'LINEAR');key(o,end,'rotation_euler',(q-loc).to_track_quat('-Z','Y').to_euler(),'LINEAR');o.data.lens=lens2 or lens;o.data.keyframe_insert('lens',frame=round(end*60)+1)
 return o
# R6 six source pivots and geometry are unmodified; character location and story condition scale are controlled by an episode-space parent.
actors={}; packs={}; atlas_ids=json.loads((P/'native/atlas/index.json').read_text());registry=json.loads((COMMON/'native_cast/docs/PickDad-registry.json').read_text())['identities']
def load_cast():
 path=COMMON/'native_cast/Pick-Dad-D-Hydrated-private.blend'
 with b.data.libraries.load(str(path),link=False) as (src,dst):dst.objects=[n for n in src.objects]
 for o in dst.objects:
  if o:packs[o.name]=o
def actor(label,rid,scale,x,y,z,yaw=0):
 re=registry[rid]; donor=packs[re['role_object']]; elig=set(re['mesh_names']); remap={}
 selection=[donor]+list(donor.children_recursive)
 for orig in selection:
  if orig.type=='MESH' and orig.name not in elig:continue
  if orig.type not in ['EMPTY','MESH']:continue
  if any(n in orig.name.lower() for n in ['audition card','source audition','lanyard whistle','straw','gavel']):continue
  c=orig.copy();c.animation_data_clear();c.name=label+' :: '+orig.name;C.objects.link(c);remap[orig]=c
  c.hide_render=False;c.hide_viewport=False;c.hide_set(False)
  if orig.type=='MESH' and orig.name.endswith(' | Head'):
   c.data=c.data.copy();a=c.data.uv_layers.active
   a2=c.data.uv_layers.new(name='Episode / genuine Misc 5x5')
   uvs=[tuple(w.uv) for w in a.data]; 
   for q,uv in zip(a2.data,uvs):q.uv=(uv[0]/5,uv[1]/5)
   for i,u in enumerate(c.data.uv_layers):u.active_render=(u==a2)
   c.data.uv_layers.active=a2;c.data.materials.clear();m=b.data.materials.new(label+' authentic Misc sequence');m.use_nodes=True;m.diffuse_color=(.9,.72,.55,1);nt=m.node_tree;node=nt.nodes.new('ShaderNodeTexImage');node.image=b.data.images.load(str(P/'native/atlas'/(label+'.png')),check_existing=True);node.image.pack();node.extension='EXTEND';uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map=a2.name;nt.links.new(uv.outputs[0],node.inputs[0]);nt.links.new(node.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color']);nt.nodes.active=node;c.data.materials.append(m)
   mod=c.modifiers.new('Numbered native Misc state','UV_WARP');mod.uv_layer=a2.name
   c['source_part']=orig.name
 for orig,c in remap.items():
  if orig==donor:continue
  c.parent=remap.get(orig.parent);c.matrix_parent_inverse=orig.matrix_parent_inverse;c.matrix_basis=orig.matrix_basis
 root=remap[donor];e=emp('Episode placement '+label,(x,y,z));e.scale=(scale,)*3;e.rotation_euler.z=R(yaw);root.parent=e;root.location=(0,0,3*donor.scale.z);root.rotation_euler=(0,0,0)
 joints={k:remap[packs[re['role_object']+' '+k]] for k in ['Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg']}
 head=remap[packs[re['role_object']+' | Head']];a={'base':e,'root':root,'j':joints,'f':head.modifiers.get('Numbered native Misc state'),'label':label,'rid':rid}
 actors[label]=a;face(a,0,47);return a
def face(a,t,num):
 m=a['f'];i=atlas_ids.index(num);m.offset=(i%5/5,(4-i//5)/5);m.keyframe_insert('offset',frame=max(1,round(t*60)+1))
 fc=m.id_data.animation_data.action if m.id_data.animation_data else None
 if fc:
  for c in fc.fcurves:
   for p in c.keyframe_points:p.interpolation='CONSTANT'
def pose(a,t,**kw):
 for k,angles in kw.items():rot(a['j'][{'H':'Head','T':'Torso','LA':'Left Arm','RA':'Right Arm','LL':'Left Leg','RL':'Right Leg'}[k]],t,angles)
def actpos(a,t,p,yaw=None):
 pos(a['base'],t,p); 
 if yaw is not None:rot(a['base'],t,(0,0,yaw))
def at(a,j,xyz=(0,0,0)):
 return a['j'][j].matrix_world@V(xyz)
def wrist(a,side):return at(a,side+' Arm',((.5 if side=='Right' else -.5),-.18,-1.38))
def source_map():
 # Link unchanged native environment for town. Only the original visible/peripheral
 # geometry needed by these street shots is instanced, avoiding editing the source map.
 pin=COMMON/'map/maps/T1-original/T1-town-houses.blend'
 assert hashlib.sha256(pin.read_bytes()).hexdigest()=='67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19'
 with b.data.libraries.load(str(pin),link=False) as (dt,ds):
  names=list(dt.objects);sel=[]
  for n in names:
   if n.startswith('T1 H') or 'carriageway' in n or 'sidewalk' in n.lower() or 'avenue' in n.lower() or 'neighborhood connector' in n.lower() or 'terrain' in n.lower() or 'valley hills' in n.lower() or 'ridge' in n.lower() or 'ground' in n.lower() or 'woodland hills' in n.lower() or 'pedestrian crossing' in n.lower():sel.append(n)
   elif ('trunk' in n.lower() or 'foliage' in n.lower() or 'conifer' in n.lower() or 'crown' in n.lower() or 'tree' in n.lower()) and sum(n.encode())%9==0:sel.append(n)
  ds.objects=list(dict.fromkeys(sel))
 mc=b.data.collections.new('T1 | original unmodified geometry');C.children.link(mc);nkeep=0
 for o in ds.objects:
  if not o or o.type!='MESH':continue
  vs=[o.matrix_world@V(q) for q in o.bound_box];ctr=sum(vs,V())/8
  if o.name.startswith('T1 H') and (abs(ctr.x)>99 or ctr.y < -34 or ctr.y>107):continue
  if any(q in o.name.lower() for q in ['trunk','foliage','conifer','crown','tree']) and not (abs(ctr.x)<230 and -90<ctr.y<260):continue
  mc.objects.link(o);nkeep+=1
 print('T1_VISIBLE_ORIGINALS',nkeep)
def save():
 S.frame_start=1;S.frame_end=int(os.getenv('EP_FRAMES', str(383 if SEG=='A' else 2924)))
 S.render.filepath='//renders/'
 S.frame_set(S.frame_start); b.context.view_layer.update()
 for o in b.data.objects:
  if o.type in {'MESH','EMPTY'} and not o.users_collection and o.users==0:pass
 b.data.orphans_purge(do_recursive=True)
 for im in b.data.images:
  if im.source=='FILE' and not im.packed_file:
   try:im.pack()
   except:pass
 fn=P/'native'/('TALL_'+SEG+'_V'+str(VER)+'.blend');b.ops.wm.save_as_mainfile(filepath=str(fn),compress=True)
 print('EP_NATIVE_SAVED',fn)
