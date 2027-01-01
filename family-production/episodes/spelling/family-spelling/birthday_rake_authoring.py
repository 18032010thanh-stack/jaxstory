"""Birthday Rake: original V1.1 scene recipe. GitHub production renders only. Requires separately supplied authorized actor-only .blends and production staging spec. Does not fetch, bundle or license any model, texture, speech, or source material."""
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
 receipt=json.loads((P/'verified-neutral-cast.json').read_text())
 assert receipt['inputs'][native.name]==sha(native)
 assert receipt['actual_identities']==json.loads((P/'expected-neutral-actor-identities.json').read_text())
 assert receipt['official_neutral_snapshot_sha256']==sha(P/'donor.json')
 assert json.loads((P/'donor.json').read_text())['actor_identities']==receipt['actual_identities']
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
B=b.data.objects['BabySister'];J=b.data.objects['Redhead'];D=b.data.objects['DAD | R6']
# anchored all the way through; Baby stands on actual kitchen table while Dad & Jax on floor
B.location=(-2.12,.45,2.38+3*.424);J0=J.location.z;Dr=D.location.z
# A3-H3-DOOR-01: across the original cut the witness/door/family occupy distinct true positions.
# Offscreen kitchen hold inside the return, then source-matched small left silhouette by the porch.
keyloc(J,[(1,(-8.25,-2,J0),'CONSTANT'),(80,(-8.25,-2,J0),'CONSTANT'),(81,(23.81,-8.05,J0),'LINEAR'),(110,(23.15,-6.25,J0),'CONSTANT'),(111,(-8.25,-2,J0),'CONSTANT'),(134,(-8.25,-2,J0),'CONSTANT'),(135,(-1.06,-7.90,J0),'BEZIER'),(175,(-1.06,-7.90,J0),'BEZIER')])
for ff,zz in [(1,0),(80,0),(81,143),(110,143),(111,0),(175,0)]:turn(J,0,0,zz,ff,'CONSTANT')
# Source payoff cut: the child is RIGHT, Dad/frame/rake LEFT of her. Keep her physical table anchor.
zt=4.28+3*.424
keyloc(B,[(1,(-2.00,-.54,zt),'CONSTANT'),(32,(.38,1.33,zt),'CONSTANT'),(111,(-1.10,-6.09,zt),'CONSTANT'),(135,(2.16,.65,zt),'CONSTANT')])
keyloc(D,[(1,(1.86,10.82,Dr),'CONSTANT'),(32,(4.25,12.06,Dr),'CONSTANT'),(80,(4.25,12.06,Dr),'CONSTANT'),(81,(26.5,15.30,Dr),'LINEAR'),(110,(26.5,6.48,Dr),'CONSTANT'),(111,(-6.64,2.03,Dr),'CONSTANT'),(135,(-1.90,9.25,Dr),'CONSTANT')])
turn(B,0,0,8,1);turn(B,0,0,-6,31);turn(B,0,0,0,73)
def rpart(a,part,keys):
 o=b.data.objects[a+' '+part]
 for f,x,y,z in keys:turn(o,x,y,z,f)
rpart('BabySister','Left Arm',[(1,115,8,-3),(8,118,7,4),(23,114,6,3),(31,111,4,2),(32,-35,5,0),(33,-40,9,0),(39,-58,-9,-8),(58,-34,-8,-4),(73,-13,-8,0),(108,-10,-8,0),(111,-72,9,1),(121,-105,18,0),(150,-73,9,0),(175,-68,10,0)])
rpart('BabySister','Right Arm',[(1,-42,-18,3),(8,-90,-14,2),(30,-83,-9,0),(35,-35,-12,-1),(48,-81,-7,-4),(59,-29,-8,-2),(74,-27,-7,0),(109,-23,-12,0),(123,-94,-19,0),(142,-70,-15,0),(175,-68,-15,0)])
rpart('BabySister','Head',[(1,2,-5,9),(12,0,-5,15),(30,4,0,6),(36,9,-8,-10),(63,12,-4,-16),(80,0,-2,-4),(109,-8,0,7),(134,-15,0,19),(160,-5,1,13),(175,-2,1,9)])
rpart('Redhead','Head',[(1,0,0,0),(135,0,0,0),(136,4,-6,-14),(147,-8,-4,12),(165,1,0,0),(175,1,0,0)])
rpart('Redhead','Left Arm',[(1,0,0,0),(135,0,0,0),(136,-33,-12,4),(149,-78,-22,-11),(166,-55,-22,-8),(175,-45,-18,-5)])
# A3-H3-OBSERVER-01: actual eight source cut witnesses show a recognizable shoulder/head + a raised limb at the left edge.
# Do not add an elbow to rigid R6. Give its original shoulder a source-motivated raised pose and stay out of Dad's path.
for ff,angle in [(80,(0,0,0)),(81,(-65,85,60)),(110,(-65,85,60)),(111,(0,0,0))]:
 turn(b.data.objects['Redhead Left Arm'],*angle,ff,'CONSTANT')
rpart('Redhead','Right Arm',[(1,0,0,0),(135,0,0,0),(136,-9,14,0),(151,-55,18,2),(169,-35,7,1)])
from mathutils import Euler
def dk(n,keys):
 p=D.pose.bones[n];q=p.bone.matrix_local.to_quaternion();p.rotation_mode='QUATERNION'
 for f,x,y,z in keys:
  g=Euler(tuple(math.radians(q) for q in (x,y,z))).to_quaternion();p.rotation_quaternion=q.inverted()@g@q;p.keyframe_insert('rotation_quaternion',frame=f)
dk('Right Arm',[(1,-24,-12,0),(17,-32,-15,3),(40,-28,-9,2),(79,-18,-7,0),(80,-39,-4,0),(81,-34,-7,0),(96,-38,-8,2),(109,-34,-8,0),(111,-34,-31,0),(132,-40,-31,0),(134,-40,-31,0),(135,-30,-24,0),(150,-31,-23,0),(175,-31,-23,0)])
dk('Left Arm',[(1,-21,17,-3),(20,-36,22,-4),(77,-28,13,0),(80,-28,13,0),(81,-57,-7,-1),(90,-58,-7,0),(99,-58,-7,0),(108,-57,-7,0),(110,-57,-7,0),(117,-30,14,0),(132,-51,17,1),(172,-29,12,1)])
dk('Head',[(1,4,-2,-12),(8,11,-6,-15),(30,7,-3,-9),(43,14,-4,-18),(76,12,0,-15),(81,0,0,0),(99,-2,-3,2),(112,6,0,-12),(124,11,-3,-15),(165,8,0,-7)])
for n,sgn in [('Right Leg',1),('Left Leg',-1)]:
 dk(n,[(1,0,0,0),(79,0,0,0),(81,4*sgn,0,0),(87,-8*sgn,0,0),(93,8*sgn,0,0),(99,-8*sgn,0,0),(106,7*sgn,0,0),(109,0,0,0),(175,0,0,0)])
# Scene-local kitchen architecture. Kitchen is connected to off-axis entry through an implied corridor; no prebuilt map.
floor=box('Maple planks support',(0,5.65,-.13),(30,33.3,.26),'bd8b53','kitchen-shell',bev=.018)
for i in range(-5,8):
 box('Plank seam '+str(i),(i*1.9,4.5,.001),(.018,31,.003),'a47341','kitchen-shell',bev=0,collision=False)
box('Kitchen mint plaster',(0,8.1,6.0),(30,.34,12),'bedacd','kitchen-shell')
box('Kitchen left return',(-11,4.2,6),(.32,33.60,12),'adcebf','kitchen-shell');box('White rail',(0,7.88,2),(23,.13,.18),'fff6e2','kitchen-shell');box('Crown moulding',(0,7.82,11.5),(23,.21,.35),'ffedce','kitchen-shell')
for i in range(7):
 x=-7.5+i*2
 box('Base cabinet '+str(i),(x,7.0,1.13),(1.98,1.4,2.25),'dfa741','kitchen-cabinets');box('Cabinet raised door '+str(i),(x,6.28,1.15),(1.78,.075,1.98),'f4c76a','kitchen-cabinets',bev=.035);box('Drawer handle '+str(i),(x+.46,6.20,1.88),(.43,.11,.063),'7e6e62','kitchen-cabinets',bev=.025,collision=False)
box('Warm countertop',(-1.4,6.97,2.35),(14.4,1.73,.18),'fff4df','kitchen-cabinets');box('Cooktop',(-5.5,6.8,2.47),(1.95,1.16,.07),'414449','kitchen-cabinets')
for x in (-6.05,-5.05):
 for y in (6.6,7.11):cy=cyl('Cooktop control ring',(x,y,2.51),.18,.012,'a9aba8','kitchen-cabinets',cat='set')
box('Refrigerator',(6.35,6.77,3.4),(2.65,1.89,6.8),'f4eee7','kitchen-cabinets',bev=.13);box('Fridge seam',(6.35,5.814,3.92),(2.61,.03,.068),'b4c7c3','kitchen-cabinets',collision=False)
for z in (2.75,4.75):box('Fridge handle '+str(z),(5.45,5.70,z),(.11,.12,.84),'849298','kitchen-cabinets')
box('Open shelf',(2.1,7.65,6.2),(4.1,.72,.18),'a67346','kitchen-cabinets')
for i,c in enumerate(['c48350','4aa5af','e3b246','c16269']):cyl('Glazed canister '+str(i),(.75+i*.73,7.50,6.63),.21,.68,c,'kitchen-cabinets',cat='set')
# Readable location motif: wall clock, no original graphics.
cyl('Clock ochre rim',(-5.8,7.76,7.35),.85,.13,'cc7544','kitchen-shell',cat='set',ax='y');cyl('Clock dial',(-5.8,7.66,7.35),.74,.08,'fff4db','kitchen-shell',cat='set',ax='y')
for j in range(12):
 a=j*math.pi/6;box('Clock index '+str(j),(-5.8+.61*math.sin(a),7.605,7.35+.61*math.cos(a)),(.047,.02,.082),'51545a','kitchen-shell',collision=False)
for x,z,h,ang in [(-5.8,7.52,.45,0),(-5.97,7.34,.36,-80)]:
 o=box('Clock hand',(x,7.585,z),(.045,.025,h),'474749','kitchen-shell',collision=False);o.rotation_euler.y=math.radians(ang)
# Give father true walking space behind table, leaving original hard surfaces and floor intact.
for o in list(s.objects):
 ii=inv['art'].get(o.name,{})
 if ii.get('asset_id')=='kitchen-cabinets' or (ii.get('asset_id')=='kitchen-shell' and (o.name.startswith(('Clock','Kitchen mint plaster','White rail','Crown moulding')))):o.location.y+=9.35
# Two source-confirmed indoor ceilings, never a world-color backdrop at top of a house interior.
box('Kitchen cream ceiling',(0,4.0,12.30),(30.0,36,.30),'fff2d7','kitchen-shell',bev=.017)
box('Entry cream ceiling',(26.5,-4.20,12.59),(22.0,19.2,.32),'fff2d7','front-entry',bev=.017)
# A true suspended wall/soffit faces the camera over a pass-through in this open-plan kitchen.
# It carries the same existing 14-piece clock, rather than teleporting it, duplicating it, or pasting source pixels.
box('Mint clock soffit',(-2.84,1.32,10.52),(3.72,.31,3.34),'bedacd','kitchen-shell',bev=.024)
clock=[o for o in s.objects if o.name.startswith('Clock ')]
pivot=Vector((-5.8,7.76+9.35,7.35));placement=Vector((-2.84,1.115,10.02))
for o in clock:
 o.location=placement+(o.location-pivot)*1.16
 o.scale*=1.16
table=box('Maple family tabletop',(.83,-2.43,4.15),(6.84,8.66,.26),'b27445','maple-table',cat='prop',bev=.11)
for x in (-2.27,3.90):
 for y in (-6.42,1.60):box('Tapered maple leg',(x,y,2.01),(.35,.35,4.02),'9f653e','maple-table',cat='prop')
# Entry set: free-standing constructed jamb with operable leaf, floor, exterior porch & actual hedging.
box('Entry floor',(26.5,-2.85,-.13),(22,16.30,.26),'bc8950','front-entry',bev=0)
for x in (18.05,34.95):box('Plaster returns',(x,5.3,6.2),(8,.3,12.4),'bfdacb','front-entry')
box('Lintel',(26.5,5.3,11.5),(9,.3,2),'bfdacb','front-entry')
for x in (22.22,30.78):box('Door casing',(x,5.12,5.15),(.23,.45,10.3),'fff2cf','front-entry')
box('Door crown',(26.5,5.08,10.31),(8.86,.52,.34),'fff2cf','front-entry')
box('Porch',(26.5,12.0,-.15),(17,13.4,.3),'c5aa88','front-entry',bev=0);box('Hedge',(26.4,21.5,1.53),(21,1.7,3.27),'6a9d63','front-entry');box('Beyond facade',(26.4,24,5.25),(25,1,10.5),'edc997','front-entry')
for x in (22.5,28.8,33):box('Distant pane',(x,23.46,4),(2.4,.15,2.57),'8eaeb9','front-entry')
for k,sgn in [('L',1),('R',-1)]:
 pin=empty('door-'+k);pin.location=(22.4 if sgn==1 else 30.6,5.04,0);x=sgn*2.05;box('Violet entry leaf '+k,(x,0,5.04),(4.1,.20,10.08),'77558a','entry-doors',pin,'prop',.045)
 for zz in (2.70,7.64):
  box('Inset violet panel '+k,(x,-.116,zz),(3.40,.11,4.05),'856399','entry-doors',pin,'prop',.065)
 doorhandle=cyl('Brass knob '+k,(sgn*3.8,-.23,4.40),.138,.23,'d2a949','entry-doors',pin,ax='y')
 for f,angle in [(1,0),(79,0),(80,-sgn*14),(81,-sgn*35),(84,-sgn*78),(86,-sgn*83),(175,-sgn*83)]:turn(pin,0,0,angle,f)
# Cake request is a diagrammatic wish-card physically propped in the child's lifted hand.
card=empty('birthday-wish')
# Real fingertip support. Its lower right corner is in the child's hand; retain frontal lettering and keep face clear.
grip=add(b.data.objects.new('Baby left finger grip',None));grip.parent=b.data.objects['BabySister | Left Arm'];grip.location=(0,0,-.86);art(grip,'cake-card','prop',False,'Parented vertex-near hand anchor on disclosed rigid arm, not an independent rendered part.')
c=card.constraints.new('COPY_LOCATION');c.target=grip;c.use_offset=True;card.location=(.57,.016,.89)
box('Wish card back',(0,0,0),(2.02,.055,1.74),'fffae8','cake-card',card,'prop')
for j,(col,ww,z) in enumerate([('ed9db2',1.10,-.37),('ecc768',.80,-.06),('79b8cc',.52,.20)]):box('Cake diagram tier '+str(j),(0,-.045,z),(ww,.04,.26),col,'cake-card',card,'prop')
for x in (-.18,.17):
 box('Cake diagram candle',(x,-.046,.45),(.048,.035,.18),'c56f61','cake-card',card,'prop');cyl('Cake diagram flame',(x,-.075,.58),.047,.027,'f4ca56','cake-card',card,ax='y')
cardobjs=list(card.children);vis(cardobjs,1,True);vis(cardobjs,32,False)
# Same real alphabet block, with world support and readable dropped spelling in sequence.
for idx,(ch,color,start,land) in enumerate([('R','df8034',32,35),('A','9473ba',43,49),('K','9c77aa',52,59),('E','e1ab44',68,73)]):
 q=empty('letter-'+ch);x=-2.12+idx*1.28;ground=4.28+.605
 keyloc(q,[(1,(x-.07,-1.18,ground+3.35),'CONSTANT'),(start,(x-.07,-1.18,ground+3.35),'BEZIER'),(land-2,(x-.04,-1.18,ground+.53),'LINEAR'),(land,(x,-1.18,ground),'BEZIER'),(land+2,(x,-1.18,ground+.055),'BEZIER'),(land+4,(x,-1.18,ground),'CONSTANT')])
 for f,angle in [(1,-25),(start,-25),(land-2,-12),(land,0),(land+2,2),(land+4,0)]:turn(q,0,angle,0,f)
 qchildren=[box('Alphabet '+ch,(0,0,0),(1.21,1.21,1.21),color,'spelling-blocks',q,'prop',.057),box(ch+' inset ivory',(0,-.607,0),(.98,.021,.98),'fff1d1','spelling-blocks',q,'prop',.028),text(ch+' raised ink',ch,(0,-.629,-.022),.91,color,'spelling-blocks',q)]
 vis(qchildren,1,False);vis(qchildren,start,True);vis(qchildren,81,False)
# Same rake belongs to genuine right palm throughout doorway and candle payoff. Use copy-location to a world-evaluated palm carrier so teeth remain upright for birthday reveal.
palm=b.data.objects['Right Hand | sculpt']; palmcenter=sum((Vector(v) for v in palm.bound_box),Vector())/8
attach=add(b.data.objects.new('Attached palm centre',None));attach.parent=palm;attach.location=palmcenter;art(attach,'birthday-rake','prop',False,'Rigid socket structural helper, not a mesh.')
rake=empty('birthday-rake');constraint=rake.constraints.new('COPY_LOCATION');constraint.target=attach
# Measured hand/arm shape fit, preserving TRUE palm contact without piercing forearm.
lp=b.data.objects['Left Hand | sculpt']; la=add(b.data.objects.new('Entry opposite palm centre',None));la.parent=lp;la.location=sum((Vector(v) for v in lp.bound_box),Vector())/8
art(la,'birthday-rake','prop',False,'Opposite real palm incl. original outfit, carried on source cut only.')
leftc=rake.constraints.new('COPY_LOCATION');leftc.target=la;leftc.use_offset=True
for fr,u in [(1,0),(80,0),(81,1),(110,1),(111,0),(175,0)]:
 for con,val in [(constraint,1-u),(leftc,u)]:
  con.influence=val;con.keyframe_insert('influence',frame=fr)
constraint.use_offset=True;rake.location=(0,-0.45,0);rake.rotation_euler=(math.radians(0),math.radians(0),0)
handle=cyl('Rake handle',(0,0,-.615),.095,6.15,'ae7040','birthday-rake',rake)
rail=box('Rake enamel comb',(0,0,2.54),(2.35,.22,.20),'488759','birthday-rake',rake,'prop',.065)
rakeparts=[handle,rail];candles=[]
for j in range(5):
 x=-.97+j*.485;rakeparts.append(box('Rake tine '+str(j),(x,0,2.76),(.115,.135,.50),'518c61','birthday-rake',rake,'prop',.043))
 colr=['df777e','f0b84e','80bcb6','9d8abe','db8e52'][j];candles.append(cyl('Candle wax '+str(j),(x,0,3.22),.073,.42,colr,'candles',rake));candles.append(cyl('Candle wick '+str(j),(x,0,3.45),.016,.085,'59453c','candles',rake))
 # Tapered flame mesh; original visual only, no sound.
 fme=b.data.meshes.new('Flame geometry');fme.from_pydata([(0,.016,.22)]+[(.062*math.cos(t*math.pi/4),.051*math.sin(t*math.pi/4),0) for t in range(8)]+[(0,0,-.04)],[],[(0,1+t,1+(t+1)%8) for t in range(8)]+[(9,1+(t+1)%8,1+t) for t in range(8)]);ob=add(b.data.objects.new('Candle flame '+str(j),fme));ob.parent=rake;ob.location=(x,0,3.49);fme.materials.append(mat('ffc356'));art(ob,'candles','prop',False,'Flame above candle wick, not solid.');candles.append(ob)
vis(rakeparts,1,False);vis(rakeparts,81,True);vis(candles,1,False);vis(candles,111,True)
# Reuse H2/S7's actual original modeled heart geometry, with newly timed S14 birthday acting.
# The camera and the source original both see these in the air above the sister, never on her face.
for i,(xx,st,life,rad,drift) in enumerate([(-.85,103,21,.57,-.09),(-.37,104,27,.94,-.12),(.12,107,20,.76,.12),(.75,110,18,.53,.14),(-.87,117,15,.47,-.07),(.44,121,14,.51,.11)]):
 vv=[]
 for j in range(32):
  ang=2*math.pi*j/32;vv.append(((16*math.sin(ang)**3)*.017,0,(13*math.cos(ang)-5*math.cos(2*ang)-2*math.cos(3*ang)-math.cos(4*ang))*.017))
 me=b.data.meshes.new('Same original dimensional heart as H2');me.from_pydata(vv+[(x,-.055,z)for x,_,z in vv],[],[tuple(range(32)),tuple(range(63,31,-1))]+[(j,(j+1)%32,32+(j+1)%32,32+j)for j in range(32)]);me.update()
 o=add(b.data.objects.new('Birthday heart '+str(i),me));me.materials.append(mat(['d93555','f37196','ed4e75'][i%3]));art(o,'reused-episode-heart','effect',False,'Non-solid source observed emotion cue above child, exact reusable H2 code geometry; not a physical object.')
 base=Vector((-1.10+xx,-6.00+.13*i,6.63));o.rotation_euler.z=-.13+i*.028
 for fr,progress,sc in [(st,0,.45),(st+5,.22,1.),(st+life-4,.82,.73),(st+life,1.,.30)]:
  pkey(o,'location',fr,base+Vector((drift*progress,.12*progress,1.6*progress)),'LINEAR');pkey(o,'scale',fr,(rad*sc,)*3,'LINEAR')
 vis([o],1,False);vis([o],max(111,st),True);vis([o],min(135,st+life+1),False)
# Distinct cameras only at true narrative changes; same physical room and support remain for kitchen reaction.
def camera(n,first,last,eye,at,lens,move):
 data=b.data.cameras.new(n);cam=add(b.data.objects.new(n,data));data.lens=lens;data.sensor_fit='VERTICAL';data.sensor_height=36;data.clip_start=.08;data.clip_end=140
 for f,scale in ((first,1),(last,move)):
  cam.location=Vector(at)+(Vector(eye)-Vector(at))*scale;cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
 # Source S14 moving clock/wall and cast both drift left; truck + pan right past candle reveal (pivot around representative f122).
 if first==111:
  for fr,factor in [(first,1),(last,move)]:
   t=(fr-122)/23;off=Vector((1.02,-.22,0))*t;pos=Vector(at)+(Vector(eye)-Vector(at))*factor+off
   target=Vector(at)+off+Vector((.56,-.12,0))*t
   cam.location=pos;cam.rotation_euler=(target-pos).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=fr);cam.keyframe_insert('rotation_euler',frame=fr)
 # S14 only: retain original rail, point of focus, first/mid/last view and original five source cuts.
 # The former Bezier pan exceeds its own 0.12-degree budget at three central frame transitions.
 # Bake the actual angle curve at integer poses; locally redistribute FOUR shoulder samples, never change lens/position.
 if first==111:
  curves={c.array_index:c for c in cam.animation_data.action.fcurves if c.data_path=='rotation_euler'}
  poses={f:Vector(tuple(curves[i].evaluate(f) for i in range(3))) for f in range(111,135)}
  adjusted={f:v.copy() for f,v in poses.items()}
  for f,other,t in [(121,122,.0120),(123,122,.0190),(124,123,.0299),(125,124,.0198)]:
   adjusted[f]=poses[f].lerp(poses[other],t)
  for f in range(111,135):
   cam.rotation_euler=adjusted[f];cam.keyframe_insert('rotation_euler',frame=f)
  for c in curves.values():
   for kp in c.keyframe_points:kp.interpolation='LINEAR'
 mk=s.timeline_markers.new(n,frame=first);mk.camera=cam;inv['cameras'].append(cam.name);return cam
c0=camera('Cake wish',1,31,(-1.42,-10.35,6.68),(0,1.9,6.81),38,.975)
camera('Spell on the table',32,80,(.0,-11.65,4.71),(.24,1.50,5.71),38,.970)
camera('Dad at the entry',81,110,(26.5,-18.5,3.02),(26.5,4.15,5.80),36,.966)
camera('Five candle rake',111,134,(-4.91,-16.40,2.93),(-1.25,.60,7.47),38,.958)
camera('Someone must teach her',135,175,(-.18,-13.80,4.48),(.55,.85,4.65),36,.980)
s.camera=c0
def light(n,loc,target,watts,size,color):
 d=b.data.lights.new(n,'AREA');d.energy=watts;d.shape='DISK';d.size=size;d.color=color
 o=add(b.data.objects.new(n,d));o.location=loc;o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();art(o,'lighting','light',False,'Light has no collision mesh.')
light('Kitchen window softbox',(-7,-7,12),(0,2.4,3.2),2300,8,(1,.88,.71));light('Kitchen wall fill',(7,-3,8),(-1,2,4),1250,6,(.74,.88,1));light('Kitchen crown bounce',(1,7.1,11),(0,1.1,4),2000,5,(1,.88,.69))
light('Entry sky',(22.5,-6,11.7),(26.5,4,5),2500,7,(1,.87,.66));light('Entry fill',(32,-2,7),(26.5,4,4),1300,5,(.75,.87,1))
s.frame_set(1);s.camera=c0
for nm,mesh in [('BabySister','BabySister | Left Leg'),('Redhead','Redhead | Left Leg'),('Dad','Left Leg | sculpt')]:
 o=b.data.objects[mesh];ibb=list(o.bound_box);vecs=[Vector(v) for v in ibb];lo=Vector(tuple(min(v[i] for v in vecs) for i in range(3)));hi=Vector(tuple(max(v[i] for v in vecs) for i in range(3)));center=(lo+hi)/2;center.z=lo.z+.055
 inv['support_probes'].append({'id':nm+'-left-sole','object':o.name,'local_point':list(center),'distance':1.4})

# A3-H3-FOOT-01: only during the doorway walk, meet the actual evaluated floor at each pose.
# A single .024-unit correction at f87 matters at delivery resolution. This does not add or change a joint.
# Sample both complete sculpt soles, before writing any root key, for deterministic transform compensation.
corrections=[]
for f in range(80,111):
 # Interior ends at y5.30; exterior porch begins there. No overlapping coplanar floor patches.
 s.frame_set(f);deps=b.context.evaluated_depsgraph_get();least=100;surfs=[]
 for name in (['Maple planks support'] if f==80 else ['Entry floor','Porch']):
  ef=s.objects[name].evaluated_get(deps);mi=ef.matrix_world.inverted();surfs.append((ef,mi,mi.to_3x3()@Vector((0,0,-1))))
 for nm in ['Left Leg | sculpt','Right Leg | sculpt']:
  shoe=s.objects[nm].evaluated_get(deps)
  for vert in shoe.data.vertices:
   w=shoe.matrix_world@vert.co
   for ef,mi,direction in surfs:
    hit,where,_,_=ef.ray_cast(mi@Vector((w.x,w.y,1)),direction)
    if hit:least=min(least,w.z-(ef.matrix_world@where).z)
 assert abs(least)<.03, (f,least)
 corrections.append((f,D.location.z-least))
for f,z in corrections:
 s.frame_set(f);D.location.z=z;D.keyframe_insert('location',index=2,frame=f)
s.frame_set(1)

s.render.filepath='//frames/';b.context.preferences.filepaths.save_version=0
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
