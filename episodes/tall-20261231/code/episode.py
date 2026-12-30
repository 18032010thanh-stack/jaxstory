import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common_render import *
def coach(p,scale=1,detail=True):
 e=emp('District 8 school bus',p);e.scale=(scale,)*3
 cube('Rubber skirt',(0,0, .56),(6.55,2.24,.42),'282f39',e,.08)
 cube('Bus sunny body',(0,0,1.15),(6.57,2.2,1.17),'efa32a',e,.10)
 if detail:
  cube('Window rail',(0,0,2.02),(6.46,2.12,.97),'edb343',e,.10)
 else:
  cube('Open upper ledge',(0,0,2.44),(6.46,2.12,.13),'edb343',e,.045)
  for xx in [-3.12,3.12]:cube('End window post',(xx,0,2.06),(.18,2.12,.85),'dfa53c',e,.03)
 cube('Ivory roof',(0,0,2.58),(6.52,2.18,.20),'efd998',e,.09)
 for side in [-1,1]:
  dy=side*1.079
  for j in range(7):
   x=-2.74+j*.89
   if detail:cube('Tinted pane',(x,dy,2.05),(.70,.04,.62),'3f7384',e,.024)
   else:
    cube('Vertical divider',(x+.395,dy,2.06),(.083,.05,.75),'d49c37',e,.012)
    cube('Half-open tinted upper pane',(x,dy,2.381),(.72,.04,.11),'6497a2',e,.014)
   cube('Opening sash',(x,dy*1.017,(2.19 if detail else 2.31)),(.68,.02,.035),'91a8a8',e)
  for zz in [.92,1.10,1.43]:cube('Bus horizontal rub rail',(0,side*1.111,zz),(6.51,.058,.065),'363b40',e)
  for xx in [-2.13,2.14]:
   cyl('Rolling schoolbus tyre',(xx,side*1.06,.54),.51,.23,'242a33',e,20,(90,0,0));cyl('Wheel brushed hub',(xx,side*1.20,.54),.26,.09,'909c9d',e,16,(90,0,0))
 cube('Windscreen',(-3.292,0,2.03),(.04,1.98,.58),'588e9a',e,.02)
 for yy in [-.75,.75]:cube('Headlamp',(-3.307,yy,1.15),(.045,.42,.16),'f6f2c3',e,.026)
 return e
def phone_in_hand(a):
 # Actual CC0 smartphone from pinned project, dimensions normalized for a two-handed snapshot.
 p=P/'native/licensed-phone.glb';assert hashlib.sha256(p.read_bytes()).hexdigest()=='868e2d7b191defae7b7c8e2908d3cd41d1c7be1a940945737010590e89b35e90'
 before=set(b.data.objects);b.ops.import_scene.gltf(filepath=str(p));obs=set(b.data.objects)-before;me=[n for n in obs if n.type=='MESH']
 coords=[o.matrix_world@V(v) for o in me for v in o.bound_box];bb=[(min(v[i] for v in coords),max(v[i] for v in coords)) for i in range(3)];ctr=V([(a+b)/2 for a,b in bb]);dims=[b-a for a,b in bb];print('PHONE_NATIVE_BOUNDS',dims)
 from mathutils import Matrix
 dirs=sorted(range(3),key=lambda i:dims[i]);wi,dep,hei=dirs[1],dirs[0],dirs[2]
 parent=emp('CC0 smartphone transform',(.66,-.56,-1.17),a['j']['Right Arm'])
 # Join all imported primitives with their actual matrix into a device-sized mesh for stable hand contact.
 for o in me:
  da=o.data.copy(); mw=o.matrix_world.copy()
  for v in da.vertices:
   q=mw@v.co-ctr;v.co=(q[wi]/dims[wi]*.65,q[dep]/dims[dep]*.09,q[hei]/dims[hei]*1.08)
  new=obj('SmallB. phone '+o.name,da,(0,0,0),parent)
 for o in obs:b.data.objects.remove(o,do_unlink=True)
 # Position is relative to native R6 arm, follows all wrist motion without inventing a hand control.
 # A bright wrist-side case and leg-only diegetic photograph make the camera state legible in a silent wide shot.
 # The still inside the screen is independently authored vector-like 3D UI with the boot and grass, not a source frame.
 cube('Saffron bumper', (0,0,0),(.69,.089,1.12),'e3ae52',parent,.046)
 cube('Phone display border',(0,.059,0),(.63,.018,1.045),'18202a',parent,.034)
 cube('Live camera sky',(0,.075,.055),(.56,.014,.80),'91cfeb',parent,.015)
 cube('One trouser leg caught in view',(.045,.085,.12),(.36,.013,.65),'191f28',parent,.009)
 cube('Grass at bottom of shot',(0,.086,-.271),(.55,.013,.12),'7eb96c',parent)
 cyl('White shutter ring',(0,.083,-.439),.061,.018,'fff5e2',parent,20,(90,0,0))
 for xx in [-.235,.235]:
  for zz in [-.25,.35]:
   cube('Camera finder corner',(xx,.094,zz),(.040,.009,.018),'f8fbec',parent)
 # Face the screen back to the holder. The actual lens is on the opposite side.
 parent.rotation_euler=(R(87),0,0);return parent
def sky_cloud(n,p,scale):
 o=emp('Cumulus bank '+str(n),p)
 for j,(dx,dy,dz,sz) in enumerate([(-1.6,0,0,1.6),(-.7,.06,.35,1.8),(.26,.2,.17,2.3),(1.4,-.1,.1,1.5),(2.3,.1,-.1,1.1)]):
  ball('Soft-edged distant cloud',(dx*scale,dy*scale,dz*scale),(sz*scale,sz*.62*scale,sz*.62*scale),'eef6fb',o)
 return o
def backdrop():
 source_map()
 # Additional summer tree silhouettes, clear sky, warm window landmarks, sidewalks on native original support.
 for i,(x,y,z,sc) in enumerate([(-50,65,45,3.5),(22,82,34,5.6),(43,100,56,4.0),(-3,110,45,2.5),(-80,90,73,7),(80,75,70,6)]):sky_cloud(i,(x,y,z),sc)
def segA():
 load_cast();backdrop()
 V2=(VER==2)
 g=actor('Lead','PD_SON_JUDGE',5.35,0,5.9,.13,(-8 if not V2 else -18))
 m=actor('Mom','PD_MOM',.49,-.9,-3.8,.15,160 if not V2 else 145)
 sib=actor('Family','PD_AP05_FOOTBALL',.44,3.3,-2.5,.15,18 if not V2 else 8)
 # Source relative is generic dark-haired family member rather than muscular father; native stock cast only.
 h=house('The whole house, worn as a hat',(0,.035,1.22),g['j']['Head'],1.01)
 # Phone and bus both exist throughout every angle. Wrist swings from recording to pointing at the waiting ride.
 phone=phone_in_hand(m)
 bus=coach(((8.4 if V2 else 10.8),1.29,.13),.89);bus.rotation_euler.z=R(-8)
 # Distance to native road and everyday-scale family sells size without text.
 pose(g,0,H=(-9,0,-2),RA=(-2,2,0),LA=(0,-2,0),RL=(-78,0,0),LL=(-80,0,0));face(g,0,27)
 pos(g['base'],0,(0,5.9,-8.35));pose(g,.47,RL=(-75,0,0),LL=(-78,0,0));pos(g['base'],.47,(0,5.9,-8.02));pose(g,44/60,RL=(0,0,0),LL=(0,0,0));pos(g['base'],44/60,(0,5.9,.13))
 pose(g,.27,H=(-16,-2,7),RA=(-18,16,2),LA=(-18,-12,-1))
 pose(g,.68,H=(3,2,-12),RA=(-9,3,0),LA=(-2,-9,1));face(g,.62,102)
 pose(g,1.20,H=(10,-3,-8),RA=(-9,3,0),LA=(-5,-13,2))
 pose(g,1.48,H=(8,-5,13),RA=(-12,-5,-3),LA=(-12,-12,0));face(g,1.47,40)
 pose(g,1.99,H=(-8,-3,16),RA=(-113,-36,7),LA=(-20,-10,1))
 pose(g,2.30,H=(-5,2,3),RA=(-133,-36,11),LA=(-18,-7,2))
 pose(g,2.65,H=(9,1,-11),RA=(-32,3,1),LA=(-3,-3,0));face(g,2.65,15)
 pose(g,3.15,H=(11,-2,-13),RA=(-10,2,2),LA=(-1,-2,0))
 pose(g,4.65,H=(13,-1,-17),RA=(-11,3,0),LA=(-3,-1,0))
 pose(g,5.24,H=(16,-2,12),RA=(-21,7,1),LA=(-7,-5,0))
 pose(g,5.53,H=(4,0,21),RA=(-5,5,0),LA=(-3,-2,0));face(g,5.48,15)
 pose(g,5.94,H=(10,-4,21),RA=(-11,4,0),LA=(-8,-4,0))
 pose(g,6.48,H=(19,-4,-12),RA=(-28,4,0),LA=(-18,-10,2));face(g,6.24,30)
 pose(m,0,H=(-15,0,2),RA=(-18,3,2),LA=(-10,-3,-6));face(m,.03,2)
 pose(m,1.55,H=(-24,-2,-4),RA=(-26,5,1),LA=(-12,-4,-8))
 pose(m,2.34,H=(-22,2,-8),RA=(-79,8,0),LA=(-45,-27,0))
 pose(m,2.87,H=(-30,0,-1),RA=(-93,10,0),LA=(-78,-34,0))
 pose(m,3.63,H=(-21,1,3),RA=(-82,5,0),LA=(-71,-25,0));face(m,3.65,34)
 pose(m,4.02,H=(13,-2,6),RA=(-66,16,0),LA=(-36,-12,1));face(m,4.22,40)
 pose(m,4.61,H=(17,1,-9),RA=(-45,15,-5),LA=(-27,-8,0))
 rot(m['base'],4.27,(0,0,150 if not V2 else 137));rot(m['base'],4.89,(0,0,75))
 pose(m,4.86,H=(-16,0,-22),RA=(-49,18,0),LA=(-29,-18,-5));face(m,4.9,133)
 pose(m,5.11,H=(-24,4,-14),RA=(-38,22,0),LA=(-73,-39,-20))
 pose(m,5.68,H=(-14,0,-28),RA=(-38,21,-5),LA=(-99,-34,-12))
 pose(m,6.43,H=(-25,1,-22),RA=(-31,17,-3),LA=(-92,-37,-10))
 pose(sib,0,H=(-18,4,11),LA=(-6,-4,0),RA=(-16,4,0));face(sib,0,89)
 pose(sib,2.51,H=(-30,-1,8),RA=(-67,13,6))
 pose(sib,3.2,H=(-20,0,-8),RA=(-87,-6,-3))
 pose(sib,3.7,H=(-22,0,-5),RA=(-76,15,6))
 pose(sib,4.28,H=(-28,-2,9),RA=(-86,-1,-3))
 pose(sib,5.0,H=(-9,0,-20),RA=(-34,6,1))
 pose(sib,6.4,H=(-11,1,-23),RA=(-14,4,0))
 if not V2:
  cut(0,'01 / whole house and tiny family',(0,5.0,11),(17,-44,14),38,43/60,(0,5.2,13), (16,-44.8,12))
  cut(44/60,'02 / giant against the sky',(0,5.7,22),(5,-28,-11),43,87/60,(0,5.7,23.4),(4,-27,-12))
  cut(88/60,'03 / the house-hat',(0,5.9,26),(-6,-28,1),44,162/60,(0,5.9,26.3),(-5.2,-27,1))
  cut(163/60,'04 / family snapshot gets just the legs',(-.80,-2.97,2.29),(-2.6,-5.75,.49),35,240/60,(-.77,-2.90,2.17),(-2.53,-5.55,.52))
  cut(241/60,'04b / just one leg fits',(1.60,1.6,2.50),(1.7,-10.6,.35),33,293/60,(1.85,1.9,2.65),(2,-10.2,.3))
  cut(294/60,'05 / mum keeps the schedule',(-.9,-3.8,1.40),(3.3,-.72,.17),40,5.43,(-.9,-3.8,1.38),(3.1,-.55,.16))
  cut(332/60,'06 / school still starts at nine',(0,5.6,23.7),(2.8,-21,-6.1),48,6.48,(.1,5.6,23.3),(2.0,-20,-6))
 else:
  cut(0,'01 / mailbox-height reveal',(-.65,1.8,4.6),(-8,-18,-2),33,.85,(0,5.9,24.8),(-10,-35,-12))
  cut(.87,'02 / crooked roof and guilty glance',(-.5,5.8,26.2),(7,-25,7),43,2.49,(0,5.7,24.5),(5,-24,5))
  cut(2.50,'03 / shoulder and oversized shoes',(-.3,3.2,3.7),(-3.8,-14,-.8),39,3.67,(-.4,2.1,2.4),(-3.7,-12,-.6))
  cut(4.28,'04 / mum lowers the camera',(-.75,-3.7,1.6),(-2.2,2.45,.16),42,4.89,(-.85,-3.62,1.4),(-2.5,2.5,.1))
  cut(4.90,'05 / follow her arm to the bus',(3.5,-.3,1.7),(-10,-13,2.7),35,5.57,(4.8,.0,1.86),(-10.2,-13,2.6))
  cut(5.58,'06 / uphill look to the reluctant giant',(0,5.5,23.0),(-7,-21,-10),42,6.48,(0,5.5,23.4),(-5.4,-20,-9))
 # Ground mother physically points *at* the actual bus during the reaction.
 for ff in range(300,336,3):
  S.frame_set(ff);b.context.view_layer.update();j=m['j']['Left Arm'];v=bus.matrix_world.translation+V((0,0,1.9))-j.matrix_world.translation
  dv=(j.parent.matrix_world.to_quaternion().inverted()@v).normalized();q=V((-.49,-.13,-1.4)).normalized().rotation_difference(dv)
  if ff<=312:q=__import__('mathutils').Quaternion((1,0,0),R(-55)).slerp(q,(ff-299)/13)
  key(j,(ff-1)/60,'rotation_quaternion',q,'LINEAR')
 from photo_insert import phone_proof
 phone_proof(phone,g,bus,(3.24 if V2 else 241/60),(4.28 if V2 else 294/60))
 S['episode_source_frames']='0..382; source ordinal zero-based.';S['invariant']='House hat, family photograph only fits a leg, mother still sends her giant son to school.'
 save()
if __name__=='__main__':
 if SEG=='A':segA()
