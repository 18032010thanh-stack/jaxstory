from pathlib import Path
import bpy as b,math,json,numpy as np
from mathutils import Vector as V,Quaternion as Q
P=Path(__import__('os').environ['FAMILY_EPISODE_WORK']).resolve();S=b.context.scene
dad=b.data.objects['DAD | R6'];kid=b.data.objects['Redhead'];rad=math.radians
S.render.engine='CYCLES';S.cycles.samples=12;S.cycles.use_denoising=True;S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=1080,1920,100
S.render.fps=30;S.render.fps_base=1;S.frame_start,S.frame_end=1,191;S.render.image_settings.file_format='PNG';S.world=b.data.worlds.new('Overcast bounce');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.40,.52,.65,1);S.world.node_tree.nodes['Background'].inputs[1].default_value=.4
def mat(n,col,metal=0,em=0):
 old=b.data.materials.get(n)
 if old:return old
 m=b.data.materials.new(n);c=tuple(int(col[j:j+2],16)/255 for j in (0,2,4));lin=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c]
 m.diffuse_color=(*lin,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*lin,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=.56;p.inputs['Emission Color'].default_value=(*lin,1);p.inputs['Emission Strength'].default_value=em;return m
art={};camnames=[];colcat={}
def reg(o,asset,cat='set',coll=True):art[o.name]={'asset_id':asset,'category':cat,'collision_check':coll};return o
def box(n,loc,size,mt,asset='home-shell',cat='set',bev=.03,coll=True):
 b.ops.mesh.primitive_cube_add(size=1,location=loc);o=b.context.object;o.name=n
 for v in o.data.vertices:v.co[:]=[p*q for p,q in zip(v.co,size)]
 o.data.materials.append(mt)
 if bev:
  md=o.modifiers.new('Rounded edges','BEVEL');md.width=bev;md.segments=3;md=o.modifiers.new('Crisp normals','WEIGHTED_NORMAL')
 return reg(o,asset,cat,coll)
mint=mat('Pistachio plaster','b3caba');coral=mat('Terracotta linen','bd6048');wood=mat('Quarter-sawn honey oak','a65c38');pale=mat('Painted cream','f1dfbf');slate=mat('Blue-black metal','203342');oak2=mat('Honey edge grain','cd8f60')
box('Oak floor under family',(-.5,-1,-.18),(28,29,.36),oak2)
for i in range(-6,7):box('Pencil floor joint',(-.5+i*1.85,-1,.002),(.012,29,.005),wood,coll=False,bev=0)
box('Mint rear load-bearing wall',(0,7.55,5.55),(27,.40,11.1),mint);box('Door side return',(12.8,-1.,5.6),(.4,18,11.2),pale);box('Left wall with framed art',(-12.3,2.5,5.6),(.3,10,11.2),mint)
box('West skirting',(0,7.20,.24),(26,.13,.48),pale);box('Rear cornice',(0,7.18,10.85),(26,.2,.28),pale)
# Native small framed art and window read as depth cues; no complete imported environments.
for x,w,h,c in [(-7.4,2.3,2.0,'678db1'),(-4.3,1.4,2.35,'d89e63'),(4.6,3.2,2.5,'88b8c0')]:
 box('Picture – maple frame',(x,7.,6.65),(w,.19,h),wood,'family-furniture','furniture')
 box('Picture – print',(x,6.87,6.65),(w-.18,.05,h-.18),mat('Pigment '+c,c),'family-furniture','furniture',.015)
 box('Picture – horizon',(x,6.835,6.25),(w-.19,.023,.21),pale,'family-furniture','furniture',.01)
for x in [-7.0,-3.8]:
 box('Sofa seat',(x,4.5,1.3),(3.12,2.2,.72),coral,'family-furniture','furniture',.19)
box('Sofa back',(-5.4,5.55,2.22),(6.83,.46,2.50),coral,'family-furniture','furniture',.22)
for x in [-8.88,-1.93]:box('Sofa arm',(x,4.58,1.62),(.5,2.25,1.62),coral,'family-furniture','furniture',.14)
# Flat story work desk. Local working space allows father & child behind, screen turned toward them.
deskz=4.25; box('Desk actual desktop',(2.8,-2.30,deskz-.115),(5.8,2.42,.23),wood,'workdesk','furniture',.07)
for x in [.23,5.37]:
 for y in [-3.22,-1.34]:box('Desk support',(x,y,2.08),(.21,.22,4.16),slate,'workdesk','furniture',.05)
for x in [0.2,5.38]:box('Side desk stretcher',(x,-2.3,.53),(.17,2.0,.19),slate,'workdesk','furniture',.04)
def bbox(o):
 g=o.evaluated_get(b.context.evaluated_depsgraph_get());ps=[g.matrix_world@V(i) for i in g.bound_box];return V([min(p[i] for p in ps) for i in range(3)]),V([max(p[i] for p in ps) for i in range(3)])
def gl(n,file,x,y,z,w,angle):
 before=set(b.data.objects);b.ops.import_scene.gltf(filepath=str(P/'props'/file));items=[o for o in set(b.data.objects)-before if o.type=='MESH'];assert items; b.ops.object.select_all(action='DESELECT'); [v.select_set(True) for v in items]; b.context.view_layer.objects.active=items[0]; b.ops.object.join(); ob=b.context.object;ob.name=n;ob.rotation_euler.z=angle;b.context.view_layer.update();l,h=bbox(ob);k=w/(h.x-l.x);ob.scale*=k;b.context.view_layer.update();l,h=bbox(ob);ob.location+=V((x-(h.x+l.x)/2,y-(h.y+l.y)/2,z-l.z));b.context.view_layer.update();reg(ob,n,'prop');return ob
kb=gl('Kenney keyboard','keyboard.glb',2.18,-1.70,deskz,2.20,math.pi);scr=gl('Kenney monitor','screen.glb',3.60,-2.84,deskz,3.65,0)
# Screen-attached program UI panels shift when the camera is on the monitor insert. Camera-facing side = +Y.
sl,sh=bbox(scr);screenY=sh.y+.018;panelZ=deskz+(sh.z-sl.z)*.58
panel=box('Anonymous profile display',(3.60,screenY,panelZ),(3.38,.025,1.89),mat('Screen deep navy','142433',em=.35),'comment-ui','semantic_prop',.046)
def label(n,txt,loc,sz,mt,screen,center=True):
 from mathutils.geometry import delaunay_2d_cdt
 gg=json.loads((P/'S01/glyph-outlines.json').read_text())[txt]
 rings=[]; vv=[];edges=[]
 for a in gg:
  if a[-1]==a[0]:a=a[:-1]
  ring=[]
  for pt in a:
   if not ring or abs(pt[0]-ring[-1][0])+abs(pt[1]-ring[-1][1])>1e-9:ring.append(pt)
  if len(ring)<3:continue
  idx=len(vv);vv.extend([V(x) for x in ring]);edges.extend([(idx+y,idx+(y+1)%len(ring)) for y in range(len(ring))]);rings.append(ring)
 def within(x,y):
  inside=False
  for ring in rings:
   for a,b0 in zip(ring,ring[1:]+ring[:1]):
    if (a[1]>y)!=(b0[1]>y) and x< a[0]+(y-a[1])*(b0[0]-a[0])/(b0[1]-a[1]):inside=not inside
  return inside
 ov,oe,of,*_=delaunay_2d_cdt(vv,edges,[],0,1e-8);fs=[]
 for f in of:
  mid=sum((ov[i] for i in f),V((0,0)))/len(f)
  if within(*mid):fs.append(f)
 assert fs;ww=max(v[0] for v in ov)-min(v[0] for v in ov);limit=3.2 if screen else len(txt)*sz*.62+.32;k=min(sz,limit/ww)
 mesh=b.data.meshes.new(n+' actual type');mesh.from_pydata([(q.x*k,q.y*k,0)for q in ov],[],fs);mesh.update();o=b.data.objects.new(n,mesh);S.collection.objects.link(o);o.location=loc;o.rotation_euler=(math.pi/2,0,math.pi if screen else 0);o.data.materials.append(mt);o['story_text']=txt;return reg(o,'comment-ui','effect',False)
iv=mat('Warm display ink','fff1d9',em=.45);amber=mat('Orange accent ink','ffc367',em=.5)
for j,(t,size) in enumerate([('UNKNOWN ACCOUNT',.24),('Name:   ?',.27),('Picture:   none',.24),('Friends:   0',.24)]):
 label('Profile line '+str(j),t,(3.60,screenY+.023,panelZ+.60-j*.38),size,amber if j==0 else iv,True)
def switch(objects,ranges):
 for o in objects:
  for s,e in ranges:
   for frame,hide in [(1,True),(s,False),(e+1,True)]:
    o.hide_render=hide;o.keyframe_insert('hide_render',frame=frame)
  if o.animation_data:
   for fc in o.animation_data.action.fcurves:
    for k in fc.keyframe_points:k.interpolation='CONSTANT'
def bubble(n,txt,at,sz,tim,color):
 x,y,z=at;v=box(n+' bubble',(x,y,z),(len(txt)*sz*.62+.56,.19,sz*1.75),mat('Chat '+color,color,em=.23),'comment-ui','effect',.18,False);tx=label(n+' words',txt,(x,y-.112,z),sz,iv,False);switch([v,tx],[tim]);return v
bubble('Heckle1','BOOO!',(-.85,1.4,8.75),.45,(4,31),'bf393e');bubble('Heckle2','SO FAKE',(2.1,1.3,9.04),.45,(20,55),'c76e27');bubble('Heckle3','NICE TRY',(-.60,1.38,8.65),.44,(39,55),'683a8e')
bubble('Heckle4','PILLOWS?',(.3,-.25,7.53),.48,(127,150),'bd3445')
# Indirect broad area lighting. Lighting/test is not final V1.2.
def area(name,pos,target,power,scale,rgb):
 d=b.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=scale;d.color=rgb;o=b.data.objects.new(name,d);S.collection.objects.link(o);o.location=pos;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler();reg(o,'illumination','light',False)
area('Soft window key',(-7,-7,11),(0,1,4.6),1700,8.5,(1,.86,.71));area('Sky card',(8,-5,10),(.5,1,4),1650,8,(.70,.84,1));area('Hair rim',(0,5.8,10.2),(-1,.5,4.5),1900,5.6,(1,.86,.6))
# Father in a low chair: native hip hinges with a visible supporting stool low enough for the authentic rigid legs (no retopology).
def joint(o,bone,xyz,f):
 pb=o.pose.bones[bone];q=pb.bone.matrix_local.to_quaternion();x,y,z=map(rad,xyz);pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q.inverted()@Q((0,0,1),z)@Q((0,1,0),y)@Q((1,0,0),x)@q;pb.keyframe_insert('rotation_quaternion',frame=f)
def childjoint(n,xyz,f):
 o=b.data.objects['Redhead '+n];o.rotation_euler=tuple(map(rad,xyz));o.keyframe_insert('rotation_euler',frame=f)
# Tightly motivated poses: scan, wince, turn to accuser, offer bicep, opposite hand reaches and checks it.
poses=[(1,[0,-3,-14],[-42,-24,0],[-39,16,0],[-2,-4,15],[0,0,0]),(12,[5,0,-10],[-50,-19,0],[-43,18,1],[1,0,2],[-6,0,0]),(32,[0,-4,-4],[-53,-15,0],[-46,19,1],[-8,-3,-15],[-53,0,3]),(55,[-4,1,-12],[-48,-22,0],[-42,17,0],[-7,2,-19],[-42,2,0]),(70,[10,0,12],[-46,-19,0],[-40,16,0],[-6,3,14],[-33,0,1]),(87,[0,-3,14],[-48,-24,0],[-43,19,0],[-9,3,15],[-61,-6,0]),(104,[-7,-4,-5],[-59,-24,3],[-48,20,0],[-9,3,23],[-38,-3,0]),(118,[-2,0,-12],[-51,-26,0],[-39,22,0],[-11,0,21],[-25,0,0]),(128,[-4,3,-23],[-58,-29,5],[-65,39,-9],[-6,3,19],[-9,1,0]),(145,[0,5,-34],[-63,-36,5],[-72,48,-10],[-7,-1,24],[-3,0,0]),(151,[8,3,-38],[-65,-39,3],[-71,49,-11],[-4,-3,23],[-12,1,0]),(162,[15,4,-46],[-79,-45,4],[-84,54,-14],[-6,1,27],[-15,2,0]),(181,[22,9,-47],[-76,-42,4],[-91,60,-15],[-9,4,17],[-9,0,0]),(191,[20,10,-45],[-75,-43,4],[-92,60,-15],[-7,3,18],[-9,0,0])]
for f,h,l,r,kh,ka in poses:
 joint(dad,'Head',h,f);joint(dad,'Left Arm',l,f);joint(dad,'Right Arm',r,f);joint(dad,'Right Hand',(0,20,22),f);joint(dad,'Left Hand',(0,-13,-20),f);joint(dad,'Left Leg',(-27,-3,0),f);joint(dad,'Right Leg',(-31,4,0),f)
 childjoint('Head',kh,f);childjoint('Right Arm',ka,f);childjoint('Left Arm',(-8,-4,4),f)
# Desk chair placement from native not generic character scale.
S.frame_set(1);b.context.view_layer.update()
leftleg=b.data.objects['Left Leg | sculpt'];rightleg=b.data.objects['Right Leg | sculpt'];support=min(bbox(o)[0].z for o in (leftleg,rightleg));dad.location.z-=support;b.context.view_layer.update()
box('Dad chair support cushion',(.7,2.60,3.60),(3.15,1.9,.34),mat('Chair dark teal canvas','3e5d62'),'family-furniture','furniture',.14)
for x in [-.62,2.02]:
 for y in [2.0,3.18]:box('Chair ash leg',(x,y,1.75),(.22,.20,3.50),wood,'family-furniture','furniture',.035)
box('Chair curved back',(0.7,3.45,4.65),(3.2,.23,2.10),mat('Chair dark teal canvas','3e5d62'),'family-furniture','furniture',.15)
def cam(n,f0,f1,loc0,loc1,tgt0,tgt1,lens):
 d=b.data.cameras.new(n);d.lens=lens;d.sensor_fit='VERTICAL';d.sensor_height=32;d.clip_start=.04;d.clip_end=120;o=b.data.objects.new(n,d);S.collection.objects.link(o);camnames.append(n)
 for fr,loc,tgt in [(f0,loc0,tgt0),(f1,loc1,tgt1)]:
  o.location=loc;o.rotation_mode='QUATERNION';o.rotation_quaternion=(V(tgt)-V(loc)).to_track_quat('-Z','Y');o.keyframe_insert('location',frame=fr);o.keyframe_insert('rotation_quaternion',frame=fr)
 mk=S.timeline_markers.new(n,frame=f0);mk.camera=o;return o
cam('A01 insult two shot',1,55,(-.1,-23,7.7),(.28,-21.8,7.55),(-.94,1.1,5.0),(-.91,1.08,5.0),37)
cam('A02 unknown sender insert',56,86,(4.2,1.5,6.35),(4.03,1.38,6.31),(3.6,screenY,panelZ),(3.6,screenY,panelZ),38)
cam('A03 wounded reaction',87,118,(-6.7,-14.6,8.4),(-6.25,-13.9,8.5),(-.5,1.0,5.50),(-.37,.95,5.68),40)
cam('A04 the allegation',119,151,(-3.5,-12.5,6.3),(-3.2,-11.9,6.4),(.23,1.24,6.15),(.25,1.26,6.20),41)
cam('A05 inspect real arm',152,191,(4.3,-9.6,8.5),(3.9,-9.0,8.65),(.56,.75,6.7),(.43,.7,6.62),39)
S.camera=b.data.objects[camnames[0]];S.frame_set(1);b.context.view_layer.update()
for ob in b.data.objects:
 if ob.type=='MESH' and ob.name.startswith('R6 |') and ob.name!='R6 | Head':assert ob.hide_render
for i in b.data.images:
 if i.has_data and not i.packed_file and i.source=='FILE':i.pack()
def inv(oo):
 result=[]
 for o in oo:
  if o is None:continue
  idn='root' if o in (kid,dad) else o.name
  item={'object':o.name,'part_id':idn}
  if o.type=='MESH':
   def mrole(k):
    if 'hair' in k.lower():return 'hair'
    if k in ('R6 | Head','Redhead | Head'):return 'face'
    if k.startswith('Redhead | '):return 'wardrobe'
    if 'leg' in k.lower() or 'stringer' in k:return 'wardrobe'
    return 'skin'
   item['material_roles']={str(i):mrole(o.name) for i in range(len(o.material_slots))}
  result.append(item)
 return {'parts':result}
inventory={'actors':{'Redhead':inv([kid]+list(kid.children_recursive)),'Dad':inv([dad]+list(dad.children_recursive))},'art':art,'cameras':camnames}
(P/'S01/inventory.json').write_text(json.dumps(inventory,indent=1))
b.ops.wm.save_as_mainfile(filepath=str(P/'S01/native.blend'),compress=True)
print('S01 assembled, no render called.')
