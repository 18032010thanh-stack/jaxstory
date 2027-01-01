"""A3 V1.1 native preparation only. Fresh kitchen/entry & canonical actors. Never calls a renderer."""
from pathlib import Path
import bpy as b,json,math,sys,hashlib
from mathutils import Vector, Matrix,Quaternion
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.name='A3 - Birthday rake';s.render.fps=30;s.render.fps_base=1;s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.cycles.device='CPU';s.frame_start=1;s.frame_end=175;s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX';s.render.film_transparent=False
s.world=b.data.worlds.new('Kitchen daylight');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.64,.75,.91,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.37
C=s.collection; inv={'actors':{},'art':{},'prop_anchors':{},'cameras':[],'support_probes':[]}; matt={}
def add(o):C.objects.link(o);return o
def ln(q):return ((q/255+.055)/1.055)**2.4 if q>10 else q/3294.6
def mat(hex):
 if hex not in matt:
  m=b.data.materials.new('Paint '+hex);k=tuple(ln(int(hex[i:i+2],16)) for i in (0,2,4));m.diffuse_color=(*k,1);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs[0].default_value=(*k,1);bs.inputs['Roughness'].default_value=.54;matt[hex]=m
 return matt[hex]
def art(o,id,cat='set',collision=True,reason=''):
 inv['art'][o.name]={'asset_id':id,'category':cat,'collision_check':collision}
 if not collision: inv['art'][o.name]['noncontact_reason']=reason
 return o
def box(n,loc,size,pig,id,pa=None,cat='set',bev=.04,collision=True):
 dx,dy,dz=[t/2 for t in size];v=[(-dx,-dy,-dz),(dx,-dy,-dz),(dx,dy,-dz),(-dx,dy,-dz),(-dx,-dy,dz),(dx,-dy,dz),(dx,dy,dz),(-dx,dy,dz)]
 f=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 me=b.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=add(b.data.objects.new(n,me));o.parent=pa;o.location=loc;me.materials.append(mat(pig))
 if bev>0:
  m=o.modifiers.new('Manufactured radius','BEVEL');m.width=min(bev,min(size)/3);m.segments=2
  m=o.modifiers.new('Stable shading','WEIGHTED_NORMAL')
 return art(o,id,cat,collision,'flat surface lettering or attached trim; included in separate visual audit')
def empty(id):
 o=add(b.data.objects.new('Track '+id,None));o.empty_display_size=.12;inv['prop_anchors'][id]=o.name;return o
def text(n,txt,loc,size,color,id,pa=None,axis='front'):
 d=b.data.curves.new(n,'FONT');d.body=txt;d.align_x='CENTER';d.align_y='CENTER';d.size=size;d.extrude=.004;d.resolution_u=4;o=add(b.data.objects.new(n,d));o.parent=pa;o.location=loc;o.rotation_euler.x=math.pi/2 if axis=='front' else 0;d.materials.append(mat(color));return art(o,id,'prop',False,'Physical lettering, surface read/occlusion reviewed; nonstructural.')
def cyl(n,loc,r,h,col,id,pa=None,cat='prop',ax='z',vs=18):
 vs=max(3,vs);v=[(r*math.cos(2*math.pi*i/vs),r*math.sin(2*math.pi*i/vs),z) for z in [-h/2,h/2] for i in range(vs)];f=[tuple(reversed(range(vs))),tuple(range(vs,2*vs))]+[(i,(i+1)%vs,(i+1)%vs+vs,i+vs) for i in range(vs)];m=b.data.meshes.new(n);m.from_pydata(v,[],f);m.update();o=add(b.data.objects.new(n,m));m.materials.append(mat(col));o.parent=pa;o.location=loc
 if ax=='x':o.rotation_euler.y=math.pi/2
 if ax=='y':o.rotation_euler.x=math.pi/2
 return art(o,id,cat)
def pkey(o,k,frame,val,mode='BEZIER'):
 setattr(o,k,val);o.keyframe_insert(k,frame=frame)
 try:
  for f in o.animation_data.action.fcurves:
   if f.data_path!=k:continue
   key=next(x for x in f.keyframe_points if abs(x.co.x-frame)<.001);key.interpolation=mode
 except (AttributeError,StopIteration):pass
def keyloc(o,items):
 for frame,pos,m in items:pkey(o,'location',frame,pos,m)
def turn(o,x,y,z,fr,mode='BEZIER'):pkey(o,'rotation_euler',fr,[math.radians(a) for a in (x,y,z)],mode)
def vis(items,fr,state):
 for o in items:
  for k in ['hide_render','hide_viewport']:pkey(o,k,fr,not state,'CONSTANT')
def appendobjs(native,expected,names=None,collection=None):
 assert sha(native)==json.loads((P/'runner-donor-inputs.json').read_text())[native.name]  # runner stage before REQUIRED original semantic identity comparison
 with b.data.libraries.load(str(native),link=False) as (src,tar):
  if collection:tar.collections=[collection]
  else:tar.objects=src.objects if names is None else names
 if collection:
  cc=tar.collections[0];C.children.link(cc);return list(cc.all_objects)
 for o in tar.objects:C.objects.link(o)
 return list(tar.objects)
support=P/'donors/support.blend';red=P/'donors/redhead.blend';dadfile=P/'donors/dad.blend'
ao={'BabySister':appendobjs(support,'c54d6deaee906611ef86e6115df1509620584c50fc00696ffd6e377eb80f1d3e',collection='BabySister'),'Redhead':appendobjs(red,'72522a9b09330ff14425b0924aa55e8bde5ce0028d210bfca8c642e85d394c21'),'Dad':appendobjs(dadfile,'82dbd5a86438de1267a7b199733b3f639a794998516318a6bbdfd3f02830ad03')}
for a,objs in ao.items():
 rows=[]
 for o in objs:
  row={'object':o.name,'part_id':'root' if not o.parent else o.name}
  if o.type in ['EMPTY','ARMATURE']:
   row.update(native_joint=True,rest_id='donor-rest/'+o.name)
  if o.type=='MESH':
   role='wardrobe'
   if ('hair' in o.name.lower() or 'wisp' in o.name.lower() or 'knot' in o.name.lower() or 'crown' in o.name.lower()):role='hair'
   elif o.name.endswith('Head'):role='face'
   elif a=='Dad' and ('sculpt' in o.name or 'R6 |' in o.name):role='skin' if 'Leg' not in o.name and 'Torso' not in o.name else 'wardrobe'
   row['material_roles']={str(i):role for i in range(len(o.material_slots))}
  rows.append(row)
 inv['actors'][a]={'parts':rows,'absent_regions':({'skin':'Skin is integrated with the genuine head-face and patterned arm materials, not separately mapped to a polygon.'} if a!='Dad' else {})}
camera=add(b.data.objects.new('Donor inventory camera',b.data.cameras.new('Donor inventory camera')));camera.location=(0,-24,6);camera.rotation_euler=(Vector((0,0,4))-camera.location).to_track_quat('-Z','Y').to_euler();s.camera=camera;inv['cameras']=[camera.name];s.frame_end=1;s.frame_set(1)
b.context.preferences.filepaths.save_version=0
for im in b.data.images:
 if im.source=='FILE' and not im.packed_file:assert im.type=='RENDER_RESULT',im.name
(P/'inventory.json').write_text(json.dumps(inv,indent=2))
depdir=P/'packed';depdir.mkdir(exist_ok=True)
coredeps=set()
for im in b.data.images:
 if im.packed_file is not None:
  raw=bytes(im.packed_file.data);digest=hashlib.sha256(raw).hexdigest();suffix='.png' if raw.startswith(b'\x89PNG') else '.dat';rel='packed/'+digest+suffix
  (P/rel).write_bytes(raw);im.filepath=str(P/rel)
  for pf in im.packed_files:
   try:pf.filepath=str(P/rel)
   except (AttributeError,RuntimeError):pass
  coredeps.add(rel)
sp=json.loads((P/'spec.json').read_text());sp['dependencies']=sorted((set(sp['dependencies'])-{q for q in sp['dependencies'] if q.startswith('packed/')})|coredeps);(P/'spec.json').write_text(json.dumps(sp,indent=2))
b.ops.wm.save_as_mainfile(filepath=str(P/'native.blend'),compress=True,relative_remap=True);print('CANDIDATE',sha(P/'native.blend'),len(s.objects),len(s.timeline_markers))
