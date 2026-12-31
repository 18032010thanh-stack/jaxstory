import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from storysets import *
def B():
 load_cast();backdrop();g=g_actor(0,5,-8,0 if VER==1 else -6)
 pose(g,0,RL=(79,0,0),LL=(78,0,0),H=(12,0,15),RA=(11,8,2),LA=(-82,-12,-7));face(g,0,1)
 carton=emp('Giant cereal carton',(-.48,-.30,-1.47),g['j']['Left Arm']);carton.rotation_euler=(R(73),R(8),R(-7))
 cube('Cereal sleeve',(0,0,.32),(.96,.40,1.44),'b94539',carton,.045)
 cube('Carton yellow sun',(0,-.221,.35),(.82,.04,.77),'f5bf45',carton,.05)
 text3('Carton brand',(0,-.256,.72),'OATS',.24,'6b3539',carton);cyl('Sun on printed carton',(.03,-.262,.31),.205,.02,'e08739',carton,24,(90,0,0));text3('Carton breakfast',(0,-.263,.08),'CRUNCH',.131,'9e4b3a',carton)
 spoonrig,bowl=spoon(g)
 for t,head,arm,other,mid in [(0,(12,0,12),(7,5,2),(-60,-8,3),1),(.56,(14,0,16),(6,5,-3),(-98,-14,2),1),(.96,(20,0,-12),(8,22,-7),(-111,-17,3),40),(1.48,(14,-2,-13),(11,25,7),(-86,-5,0),40),(2.00,(2,0,-7),(-44,19,-4),(-69,-9,0),2),(2.26,(-9,0,-4),(-76,25,-21),(-67,-12,0),11),(2.86,(-17,-7,7),(-109,21,-45),(-71,-11,0),2),(3.12,(-9,2,-4),(-94,12,-37),(-84,-6,0),29),(3.38,(5,8,18),(-7,-9,13),(-70,-8,0),30),(3.69,(17,-2,15),(-16,2,11),(-29,-8,0),119),(4.32,(7,0,-4),(-22,1,9),(-18,-7,0),62)]:
  pose(g,t,H=head,RA=arm,LA=other);face(g,t,mid)
 # Close a two-link reach on the GIANT'S MOUTH using the actual imported spoon, not just two camera cuts.
 spoonrig.rotation_mode='QUATERNION'
 for tt in [0,1.48,2.10,3.63,4.30]:key(spoonrig,tt,'rotation_quaternion',(1,0,0,0))
 for tt in [2.78,2.87,3.01]:two_link_meal(g,spoonrig,bowl,tt)
 # Derive the physical water surface from the actual deep point of the spoon, not the camera.
 S.frame_set(tfr(1.48));b.context.view_layer.update();low=bowl.matrix_world.translation.copy(); print('SCOOP_LOW',list(low))
 e=pool((low.x,low.y,low.z-.12))
 sw=actor('Swimmer','PD_BRO_03',.38,low.x,low.y,low.z-.75,8);wardrobe_color(sw,{'top':'ebaa63','pants':'bd5342'},'TALL-SWIMMER / red swim shorts');face(sw,0,11)
 pose(sw,0,RA=(-24,12,7),LA=(-51,-9,-7));pose(sw,1.4,RA=(-65,16,3),LA=(-39,-35,8));face(sw,1.55,102)
 # Water partly occludes legs, then the spoon supports swimmer. Spit throws him back toward the original pool.
 pos(sw['base'],0,(low.x-.31,low.y+.12,low.z-.63));pos(sw['base'],1.33,(low.x,low.y,low.z-.34))
 carry_actor(sw,bowl,1.51,3.01,(0,0,.01),(0,0,.03))
 last=point(tfr(3.01),bowl);ret=low+V((.82,-.28,.0));pos(sw['base'],3.15,last+V((1.1,-.7,1.2)));pos(sw['base'],3.52,(ret.x,ret.y,ret.z+.055));pos(sw['base'],3.65,(ret.x,ret.y,ret.z-.54));pos(sw['base'],4.31,(ret.x,ret.y,ret.z-.36))
 pose(sw,2.01,RA=(-125,18,-6),LA=(-128,-18,12));pose(sw,2.86,RA=(-72,24,11),LA=(-141,-23,3));pose(sw,3.18,RA=(-141,26,8),LA=(-122,-25,-1));pose(sw,4.26,RA=(-43,19,0),LA=(-23,-13,0))
 if VER==2:
  hoop=torus_prop('One O-shaped cereal piece doubles as a life buoy',(0,0,0),.65,.12,'d7a044')
  S.frame_set(tfr(.61));startp=carton.matrix_world@V((0,-.12,.89));scl(hoop,0,(0,0,0),'CONSTANT');scl(hoop,.61,(1,1,1),'CONSTANT');pos(hoop,.61,startp);pos(hoop,1.29,low+V((1.91,.15,.12)));pos(hoop,3.26,low+V((1.53,.09,.14)));pos(hoop,3.57,ret+V((.31,.03,.21)))
  for tt,dz in [(3.67,.06),(3.80,-.03),(4.06,.06),(4.31,0)]:
   z=ret.z-.32+dz;pos(sw['base'],tt,(ret.x,ret.y,z));pos(hoop,tt,(ret.x,ret.y,z+.76));rot(hoop,tt,(dz*80,-4+dz*48,8));pose(sw,tt,RA=(-74+dz*38,28,4),LA=(-77-dz*40,-30,-5))
  face(sw,3.78,89)
 # Actual cereal: small amber hoops fall in staggered arcs into pool after the carton tilts.
 for i in range(13):
  o=cyl('Golden oat',(.0,.0,.0),.092+.016*(i%3),.065,'dba04c',None,9)
  tt=.28+(i%7)*.09; from_=point(tfr(tt),carton,(0,-.10,.98)); dest=low+V((-.9+ (i%5)*.45,(i%3)*.12,.2));pos(o,0,from_);scl(o,0,(0,0,0),'CONSTANT');scl(o,tt,(1,1,1),'CONSTANT');pos(o,tt,from_);pos(o,tt+.64,dest);pos(o,3.3,dest+V((.13,.09,.0)))
 S.frame_set(tfr(2.25));b.context.view_layer.update();mid=bowl.matrix_world.translation.copy();gaze=at(g,'Head',(0,-.68,.55));scoop=tuple(low+V((0,0,.7)));close=tuple(mid+V((0,0,.51)));face_pos=(0,4,16.2)
 rows=[((-3.0,4,13.2),(-7,-27,4),43,'Cereal by the pool'),(scoop,(-1.5,-10.8,7.3),39,'The neighbor in the water'),(close,(4,-13,3.8),46,'A passenger on the spoon'),(close,(3.2,-9,1.5),47,'Swimmer notices'),(face_pos,(4,-22,-3.8),44,'Spoon goes to the giant'),((3.2,4.8,12.3),(12,-26,2.9),37,'Out of the mouth and back toward water')]
 alt=[((-3,5,13),(-9,-24,8),39,'Pour over the shoulder'),(scoop,(5,-8.4,4),39,'Swimmer POV below the spoon'),(close,(-4,-12,1.5),42,'Out of the bowl'),(close,(-2,-10,6),44,'Not an oat'),(face_pos,(-5,-17,-5),42,'Double take'),((3.3,4.7,12.1),(-8,-25,8),34,'Spit and splash')]
 shotseq([383,448,504,519,550,589],383,rows,VER==2,alt)
 marks=sorted(S.timeline_markers,key=lambda m:m.frame);sg=-1 if VER==2 else 1
 def aboard(f,u):return sw['base'].matrix_world.translation+V((0,0,.77))
 def first(f,u):return carton.matrix_world.translation*.55+low*.45+V((0,0,.25))
 def pooltop(f,u):return low+V((0,0,.62))
 def lastdrop(f,u):return aboard(f,u)*.57+pooltop(f,u)*.43
 track_motion(marks[0],1,65,first,(sg*6,-32,12),35)
 track_motion(marks[1],66,121,lambda f,u:pooltop(f,u)*.25+aboard(f,u)*.75,(sg*3.3,-12.5,6.4),36)
 track_motion(marks[2],122,136,aboard,(sg*2.1,-8.5,2.4),44)
 track_motion(marks[3],137,167,aboard,(-sg*1.8,-7.5,1.5),42)
 track_motion(marks[4],168,206,lambda f,u:g['j']['Head'].matrix_world@V((.08,-.38,.48)),(sg*4.4,-20.,1.6),40)
 track_motion(marks[5],207,261,lastdrop,(sg*3.9,-17.0,7.5),38)
 save()
def Cc():
 load_cast();backdrop();bus=coach((0,0,.15),1.36,detail=False);g=g_actor(0,0,3.72,0)
 kids=[actor('Pupil','PD_BRO_03',.42,-2,-1.25,1.13),actor('PupilB','PD_AP05_FOOTBALL',.39,.06,-1.25,1.19),actor('Classmate','PD_BRO_07',.42,2.42,-1.25,1.15)]
 for a in kids:
  a['base'].parent=bus
  # Shift to normalized bus local coordinates.
  a['base'].location.y=-.76;a['base'].location.z=.22;face(a,0,27);pose(a,0,RA=(-50,24,0),LA=(-65,-19,0))
 for t,x,z,roll in [(0,-4.6,.15,-.4),(.68,-3.8,.18,1.1),(1.9,-.5,.13,-1.2),(3.14,2.7,.18,1.8),(4.02,4.42,.14,-.6),(4.53,5.16,.15,.3),(5.2,5.32,.15,0)]:
  pos(bus,t,(x,0,z));rot(bus,t,(0,roll,0));actpos(g,t,(x,0,z+3.57),-5);pose(g,t,LA=(-15,-71+roll*4,2),RA=(-14,70-roll*4,-2),H=(12,-roll*2,-11+roll*4),LL=(3,0,0),RL=(-3,0,0))
 for i,a in enumerate(kids):
  for t,var in [(0,0),(1.1,.3),(1.7,.7),(2.4,.0),(3.25,.8),(4.3,.3),(5.2,1.)]:
   pose(a,t,H=(-13+17*var,6*var,(-8+i*7)*(1+var)),RA=(-50-70*var,19,0),LA=(-54-60*var,-15,0));face(a,t,27 if t<4.1 else 89)
 face(g,0,89);face(g,1.8,15);face(g,3.25,34)
 if VER==2:
  # Bank, a yellow lunch tin slides past two open windows, and the last kid catches it.
  box=emp('Slide-and-catch: lunch tin',(-2.21,-1.23,1.86),bus);cube('Lemon lunch tin',(0,0,0),(.55,.23,.30),'e6a546',box,.05);cube('Tin clasp',(0,-.128,.01),(.10,.03,.11),'eae6c6',box,.012)
  for tt,xx,zz,rr in [(0,-2.21,1.82,0),(1.15,-2.14,1.83,2),(1.72,-1.11,1.83,-3),(2.31,.23,1.86,7),(2.94,1.89,1.84,-5),(3.13,2.24,2.05,13),(3.38,2.31,1.93,-3),(5.18,2.29,1.96,0)]:pos(box,tt,(xx,-1.17,zz));rot(box,tt,(0,rr,0))
  for tt,roll in [(0,0),(.72,-2.5),(1.72,-4.8),(2.41,5.2),(3.15,3.3),(3.54,-2.2),(4.15,.6),(5.18,0)]:rot(bus,tt,(roll,.52*roll,0));pose(g,tt,LA=(-28,-62+3*roll,5),RA=(-22,55+2.4*roll,-4),RL=(-7-2.4*roll,0,0),LL=(-9+2.2*roll,0,0))
  pose(kids[2],2.78,RA=(-101,28,1),LA=(-92,-22,4));pose(kids[2],3.17,RA=(-115,18,5),LA=(-103,-31,-3));pose(kids[2],3.52,RA=(-83,25,4),LA=(-94,-28,2));face(kids[2],3.51,89)
 rows=[((-1,0,15.4),(13,-42,8),37,'The school bus becomes his skateboard'),((.0,-.7,2.67),(2,-8,1.0),44,'Passengers behind the rail'),((1.2,0,13.3),(-13,-34,-4),38,'Arms balance as bus rolls'),((1,0,14),(11,-44,8),36,'Bus rounds the corner'),((2,0,13),(-11,-42,7),39,'Skateboard in wide'),((5.0,-.8,2.68),(-4,-12,.6),46,'Terrified students start grinning')]
 alt=[((-1,0,9),(-15,-33,1),36,'Start at the rolling wheels, reveal the rider'),((0,-1,2.8),(4,-7.8,0),46,'Inside their moving bus'),((1,0,15),(16,-37,4),38,'Bank toward the curb'),((3,0,13),(16,-43,9),35,'Balance slips and recovers'),((3,0,14),(13,-40,-2),38,'Scale against the roof'),((4.8,0,2.7),(5.3,-11,2.1),44,'Panic turns into delight')]
 shotseq([644,749,817,852,857,898],644,rows,VER==2,alt)
 # Match the source's explicit ellipsis at global frame 898: they are now on the curb, in front of the *same* bus. Unchanged riding footage ends immediately before this cut.
 girl=actor('Family','PD_MOM',.42,5.05,-3.92,.13,-2);wardrobe_color(girl,{'hair':'6d4736','top':'648ca2','pants':'394955'},'C / brown-haired schoolgirl, open-arm cheer')
 for ob in girl['base'].children_recursive:
  if ob.type=='MESH':
   key(ob,0,'hide_render',True,'CONSTANT');key(ob,254/60,'hide_render',False,'CONSTANT')
 for j,kid in enumerate(kids):
  base=kid['base'];saved=base.location.copy();pos(base,0,saved,'CONSTANT');pos(base,253/60,saved,'CONSTANT')
  for f in range(255,316):
   S.frame_set(f);b.context.view_layer.update();u=(f-255)/60;wx=[3.48,4.36,6.34][j];wy=[-3.03,-2.59,-3.21][j];rise=max(0,sin((u-.1*j)*pi*1.7))*.10
   here=V((wx,wy,.13+rise));pos(base,(f-1)/60,bus.matrix_world.inverted()@here,'LINEAR')
  for tt,rr in [(254/60,(-65,17,-3)),(4.64,(-137,20,3)),(5.04,(-105,15,-1)),(5.23,(-121,17,2))]:pose(kid,tt,RA=rr,LA=(-99+8*j,-20,-1),H=(-8+j*2,0,4-j*7));face(kid,tt,89 if j!=1 else 2)
 for tt,h,la,ra,z in [(254/60,(-3,0,2),(-74,-28,-3),(-54,12,0),.13),(4.45,(-8,0,4),(-125,-25,-4),(-63,17,2),.20),(4.68,(-13,2,2),(-152,-29,-2),(-77,21,1),.29),(4.93,(-5,1,-4),(-115,-22,-5),(-63,16,3),.13),(5.23,(-8,-2,7),(-146,-24,1),(-72,18,0),.16)]:
  pose(girl,tt,H=h,LA=la,RA=ra);face(girl,tt,89);pos(girl['base'],tt,(5.08,-3.88,z))
 if VER==2:
  # Her classmate still has the lunch tin caught inside the bus, raises it as a trophy on the curb.
  press=emp('The catching pupil holds up the lunch tin',(.47,-.24,-1.36),kids[2]['j']['Right Arm'])
  for f in range(255,316):
   S.frame_set(f);b.context.view_layer.update();pos(box,(f-1)/60,bus.matrix_world.inverted()@press.matrix_world.translation,'LINEAR')
 marks=sorted(S.timeline_markers,key=lambda m:m.frame)
 track_motion(marks[-1],255,315,lambda f,u:(5.1,-3.48,1.53+.12*u),((1.58,-11.90,1.54) if VER==1 else (-3.63,-10.95,1.02)),36 if VER==1 else 35)
 save()
def D():
 load_cast();backdrop();g=g_actor(0,6,.15,-2);r=actor('Reporter','PD_MOM',.47,1.0,-4.2,.16,105);wardrobe_color(r,{'hair':'dac481','top':'9fc8e3','pants':'d7c39a'},'TALL-REPORTER: blonde with blue microphone jacket; named independently from the mother')
 # The microphone is represented by a small mounted studio capsule and square broadcaster flag; no branded markings.
 j=r['j']['Right Arm'];rod('Broadcast mic handle',(.45,-.19,-1.17),(.45,-.2,-2.07),.11,'2d3641',j);cube('Press mic flag',(.45,-.2,-1.85),(.37,.32,.33),'3b7592',j,.032);ball('Mesh mic cap',(.45,-.20,-2.08),(.34,.30,.30),'605e60',j)
 for t,rotH,mid in [(0,(14,0,2),34),(.85,(13,-2,-4),5),(1.71,(15,0,-12),5),(2.60,(21,3,10),5),(3.32,(7,-4,2),15),(3.68,(-16,0,0),29),(3.95,(26,5,0),27),(4.19,(7,-1,4),15),(4.89,(11,0,-8),114)]:pose(g,t,H=rotH,LA=(-12,-7,0),RA=(-25+rotH[0]/3,10,1));face(g,t,mid)
 pose(r,0,H=(-27,0,-5),RA=(-52,15,0));face(r,0,34);pose(r,2.32,H=(-29,1,-6),RA=(-93,11,0));pose(r,3.46,H=(-23,2,-2),RA=(-110,13,-7));pose(r,3.97,H=(-14,1,-6),RA=(-61,17,-7),LA=(-93,-19,8));pose(r,4.88,H=(-9,0,22),RA=(-21,17,-10),LA=(-117,-18,2));face(r,3.94,102)
 if VER==2:
  # A late, unplanned umbrella: the reporter shields her live microphone with her own clipboard.
  clip=emp('Reporter raises her notes as an umbrella',(-.48,-.15,-1.42),r['j']['Left Arm'])
  cube('Rainbeaten blue clipboard',(0,-.06,0),(1.6,.095,1.94),'326c89',clip,.045);cube('Press sheet',(0,-.12,0),(1.43,.015,1.74),'f0edcc',clip,.015);cube('Copper spring clip',(0,-.15,.83),(.5,.04,.16),'ce9759',clip,.015)
  for tt,rr in [(0,(3,0,0)),(3.79,(3,0,0)),(4.18,(15,-2,1)),(4.50,(65,-4,0)),(4.91,(70,3,-2))]:rot(clip,tt,rr)
  for tt,pp in [(3.79,(-20,-5,-3)),(4.05,(-84,-20,6)),(4.39,(-151,-24,0)),(4.91,(-149,-22,-4))]:pose(r,tt,LA=pp)
 for i in range(39):
  x=sin(i*2.4);yy=cos(i*1.8);start=3.84+(i%7)*.031;end=start+.61+.07*(i%3)
  o=ball('The sneeze becomes localized rain',(0,0,0),(.14+.045*(i%3),.12,.28+.1*(i%2)),'82cdd9');p=V((0,2.0,23.6));q=V((1+x*2.0,-4.1+yy*1.2,1.4+(i%4)*.14))
  actual=o.scale.copy();scl(o,0,(0,0,0),'CONSTANT');scl(o,start,actual,'CONSTANT');pos(o,start,p);pos(o,start+.14,p+V((x*1.25,-2.4+yy*.4,1.15)));pos(o,end,q);scl(o,end+.08,(0,0,0),'CONSTANT')
 rows=[((0,5.,22),(3,-27,-5),39,'News van cannot frame the giant'),((0,5,24.5),(2,-14,-5),50,'All they get is a nose'),((1,-4.2,1.6),(3,0,.20),42,'Reporter raises the microphone'),((0,5.1,24),(-1,-20,-7),40,'Hows the weather up there'),((0,2,15),(6,-31,-6),36,'Cloudburst on a clear day')]
 alt=[((0,1.8,14),(-8,-33,-1),33,'Reporters dilemma from the ground'),((0,4.5,24.5),(-4,-16,-7),45,'Their lens only fits his nose'),((1,-4.2,1.65),(-2.7,-.95,.0),41,'Goes live'),((0,4.6,23.8),(7,-23,-4),43,'The boy inhales'),((.5,-2,11),(3,-28,-7),35,'His answer falls as rain')]
 shotseq([959,1024,1090,1132,1198],959,rows,VER==2,alt)
 marks=sorted(S.timeline_markers,key=lambda m:m.frame)
 def drenched(f,u):
  nose=g['j']['Head'].matrix_world@V((0,-.55,.43)); reporter=r['j']['Head'].matrix_world.translation;v=min(1,u*1.9);v=v*v*(3-2*v);return nose*(1-v)+reporter*v
 def weather_off(f,u):
  v=min(1,u*1.9);v=v*v*(3-2*v);return V((4 if VER==1 else -5,-24,0))*(1-v)+V((3.5 if VER==1 else -3.4,-7.,.62))*v
 track_motion(marks[-1],240,297,drenched,weather_off,39)
 save()
def E():
 load_cast();backdrop();sk,roof=school((3,0,.18),True);g=g_actor(-4.2,8,-.9,5)
 teacher=actor('Teacher','PD_CLASSROOM_WOMAN',.45,1.8,2.25,.50,180);face(teacher,0,15)
 kids=[actor('Pupil','PD_BRO_02',.41,0.5,-.5,.48,165),actor('PupilB','PD_BRO_08',.39,3.8,1.8,.48,-160)]
 for a in kids:
  pose(a,0,LL=(-77,0,0),RL=(-77,0,0),H=(-16,1,0),RA=(-56,7,0),LA=(-56,-6,0));face(a,0,1)
  pose(a,2.12,H=(-29,2,24),RA=(-99,9,0),LA=(-57,-12,2));face(a,2.17,102)
 # Giant lowers head outside the classroom first; fixed roof lifts rather than the entire building scaling.
 for t,loc,h,arms,mid in [(0,(-4.2,8,-8.7),(17,6,-10),(-12,5,0),40),(.65,(-4.2,8,-9.1),(24,9,-15),(-40,7,-1),15),(1.44,(-3.6,7.3,-6.5),(29,5,-11),(-75,13,-25),5),(2.12,(-3.3,7.3,-4.7),(32,5,-10),(-109,21,-39),34),(2.60,(-3.3,7.3,-4.5),(33,6,-6),(-113,21,-35),5),(3.42,(-3.2,7.4,-4.6),(31,8,-9),(-109,20,-36),40)]:
  actpos(g,t,loc,6);pose(g,t,H=h,RA=arms,LA=(-10,-8,0),LL=(68,1,0),RL=(67,0,0));face(g,t,mid)
 # Hingeless roof raises about an actual edge and stays held, giving a full line of sight to the pop quiz.
 p0=roof.location.copy();pos(roof,0,p0);rot(roof,0,(0,0,0));pos(roof,1.36,p0);rot(roof,1.36,(0,0,0));pos(roof,1.98,(p0.x-1.8,p0.y+.65,p0.z+4.18));rot(roof,1.98,(14,-19,4));pos(roof,2.45,(p0.x-2.3,p0.y+.84,p0.z+5.32));rot(roof,2.45,(19,-23,4));pos(roof,3.43,(p0.x-2.27,p0.y+.81,p0.z+5.29))
 # Opening: from inside the classroom the viewer sees a huge human eye through one genuine opening.
 actpos(g,0,(.79,-8.05,-20.55),179);actpos(g,.68,(.80,-7.97,-20.40),180);actpos(g,1.425,(.83,-7.94,-20.35),180)
 actpos(g,1.44,(-3.6,7.3,-6.5),6)
 # The same corner touches the actual native right palm throughout the lift.
 sleeve=emp('R6 grip for school roof corner',(.49,-.27,-1.4),g['j']['Right Arm'])
 for tt in [1.48,1.97,2.45,3.40]:
  S.frame_set(tfr(tt));b.context.view_layer.update();grab=roof.matrix_world@V((1.5,2.52,.51));orient_weld(g['j']['Right Arm'],sleeve,grab,tt);err=grab-sleeve.matrix_world.translation;current=g['base'].location.copy();pos(g['base'],tt,current+err);S.frame_set(tfr(tt));b.context.view_layer.update();print('ROOF_TO_PALM',tt,(grab-sleeve.matrix_world.translation).length)
 pose(teacher,0,H=(-3,0,0),RA=(-68,8,0),LA=(-11,-5,0));pose(teacher,1.97,H=(-31,0,27),RA=(-102,22,3),LA=(-35,-11,0));face(teacher,2.02,29)
 rows=[((.7,-3.7,2.9),(.1,-11,1.1),48,'Window too small for his face'),((.7,2,8.7),(10,-24,10),38,'Removing the roof like a lunch box lid'),((3,1.4,3.1),(.7,-8,7.5),43,'Quiz and student gaze inside the open class')]
 alt=[((.2,-4.3,2.8),(-3,-9.2,1.9),43,'His reflection fills the window'),((.7,.2,7.9),(-10,-20,7.4),36,'The roofs shadow lifts'),((3,1.7,3.1),(2.8,-8,8.6),40,'Reveal the quiz over tiny desks')]
 shotseq([1256,1344,1415],1256,rows,VER==2,alt)
 marks=sorted(S.timeline_markers,key=lambda m:m.frame);sg=1 if VER==1 else -1
 track_motion(marks[0],1,88,lambda f,u:(.94,-4.65,3.88),lambda f,u:(sg*.18,.01+4.0-u*.19,.04),33)
 track_motion(marks[2],160,207,lambda f,u:(3.14,3.65,3.16+u*.06),lambda f,u:(sg*(.36-.20*u),-7.23+u*.15,.58-.10*u),24)
 save()
def F():
 load_cast();backdrop();B2=(VER==2)
 # Stable native stock R6 with explicit one-time Tyler styling; never re-rig for the held horizontal gag.
 g=g_actor(0,5.45,.14,-5);ty=actor('Tyler','PD_AP05_FOOTBALL',.65,5.4,-2.3,.14,19);classm=actor('Classmate','PD_BRO_03',.39,7.0,-2.05,.14,-34)
 # The source makes Tyler's oversized, rounded Afro load-bearing for the toothbrush joke. It is a fixed episode hair shell on the native head; donor anatomy/pivots stay untouched.
 wardrobe_color(ty,{'top':'c4433c','pants':'36546d'},'TALL-TYLER / fixed red shirt, dark jeans, large afro');he=ty['j']['Head'];cape=emp('Tyler fixed afro silhouette',(0,.02,.92),he);ball('Dark chestnut afro crown',(0,0,.38),(2.25,1.71,1.48),'35251e',cape)
 for j in range(10):
  a=j*.628;ball('Curled perimeter',(.78*cos(a),.54*sin(a),.14+.11*sin(2*a)),(.70,.69,.67),'412e23' if j%3==0 else '35251e',cape)
 # Flagpole has a colored pennant rather than captions. Same physical pole throughout.
 pole=(9.,5.6);pp=cyl('Playground flagpole',(pole[0],pole[1],8.55),.082,17.1,'c8d2ce');ball('Brass finial',(pole[0],pole[1],17.24),(.30,.30,.32),'e0b367')
 for j in range(6):
  strip=cube('Striped flag',(pole[0]+.8,pole[1],16.90-j*.105),(1.59,.035,.12),'b85352' if j%2==0 else 'ece3ca');strip.rotation_euler.x=R(j*.8-2)
 cube('Flag canton',(pole[0]+.31,pole[1]-.06,16.79),(.60,.04,.38),'456b86')
 for t,h,ra,mid in [(0,(8,0,0),(-4,5,0),5),(1.25,(13,0,-13),(-13,7,-4),5),(2.33,(16,3,-16),(-17,12,-6),15),(3.77,(9,0,-9),(-21,30,-9),5),(4.31,(6,0,-7),(-75,31,-27),34),(5.41,(9,4,-16),(-89,39,-25),5),(6.35,(10,-1,-9),(-88,37,-28),5),(7.15,(1,2,-4),(-111,37,-48),34),(8.15,(-7,0,-6),(-119,34,-64),89),(8.65,(-4,-3,-9),(-112,39,-52),89),(9.37,(-7,2,-8),(-123,32,-64),89),(9.79,(0,1,-8),(-112,35,-53),89),(10.15,(5,0,-11),(-111,37,-51),62),(10.81,(12,3,-13),(-98,33,-30),62),(11.29,(10,0,-12),(-83,27,-20),5),(12.11,(5,-1,-17),(-77,18,12),34),(12.77,(7,-1,-14),(-69,7,22),5),(13.16,(5,1,-15),(-32,4,29),5)]:
  pose(g,t,H=h,RA=ra,LA=(-13,-10,-2));face(g,t,mid)
 for t,jh,arms,mid in [(0,(2,0,6),(-57,32,13),5),(1.01,(2,0,-12),(-72,29,7),5),(2.3,(-9,-2,29),(-57,25,3),95),(3.45,(-11,3,-17),(-77,19,2),95),(4.2,(-20,3,-17),(-100,19,6),102),(5.65,(-14,-2,13),(-84,11,1),30),(6.69,(-21,3,-10),(-88,17,6),95),(7.8,(-24,6,3),(-119,24,3),29),(9.26,(9,2,-8),(-126,18,2),29),(10.12,(-4,2,-14),(-76,19,2),5),(11.26,(-9,3,7),(-88,20,3),5),(12.59,(-17,-5,20),(-138,22,2),102),(13.15,(-21,0,19),(-128,18,0),102)]:
  pose(ty,t,H=jh,RA=arms,LA=(-35 if t<3 else -86,-17,8));face(ty,t,mid)
 pose(classm,0,H=(-2,0,-19),LA=(-26,-8,1));pose(classm,1.3,H=(-14,-1,-26),LA=(-43,-12,1));pose(classm,3.6,H=(-16,3,26),LA=(-72,-23,1));face(classm,0,1);face(classm,3.13,102)
 a=emp('Giant native palm Tyler contact',(.49,-.49,-1.39),g['j']['Right Arm'])
 for tt in [7.62,8.16,8.64,9.37,9.77]:
  S.frame_set(tfr(tt));b.context.view_layer.update();aim=g['j']['Head'].matrix_world@V((.48,-.62,.40));orient_weld(g['j']['Right Arm'],a,aim,tt)
 standing=g['base'].location.copy();pickup=V((5.40,-2.3,.14));contact=point(tfr(4.53),a);delta=pickup-contact;
 pos(g['base'],0,standing);pos(g['base'],4.08,standing);pos(g['base'],4.51,standing+delta);pos(g['base'],4.60,standing+delta);pos(g['base'],5.25,standing);pos(g['base'],12.0,standing);
 pose(g,4.08,LL=(0,0,0),RL=(1,0,0));pose(g,4.51,LL=(-67,0,0),RL=(-61,0,0));pose(g,4.60,LL=(-60,0,0),RL=(-60,0,0));pose(g,5.25,LL=(0,0,0),RL=(0,0,0));s0=point(tfr(4.53),a);s1=point(tfr(12.39),a)
 pos(ty['base'],0,(5.4,-2.3,.14));pos(ty['base'],4.44,(5.4,-2.3,.14));pos(ty['base'],4.53,s0)
 carry_actor(ty,a,4.54,12.33,(0,-.04,-.03))
 # Rigid stock actor rotates as a single object. Hands remain native six-part geometry.
 for t,rr in [(0,(0,0,19)),(3.82,(0,0,19)),(4.25,(6,-4,23)),(6.6,(-9,1,-30)),(7.27,(0,18,2)),(8.1,(0,-79,-11)),(9.21,(0,-84,-19)),(9.97,(-5,-72,0)),(10.53,(0,8,18)),(11.82,(0,1,21)),(12.4,(0,-7,-17)),(12.62,(5,-6,-34)),(13.15,(3,-3,-21))]:rot(ty['base'],t,rr)
 pos(g['base'],12.33,standing);pos(g['base'],12.64,standing+V((-3.45,1.10,0)));pos(g['base'],13.15,standing+V((-7.8,2.6,0)));pose(g,12.68,RL=(-24,2,2),LL=(17,-1,-2));pose(g,13.15,RL=(14,-1,-1),LL=(-14,1,2))
 pos(ty['base'],12.53,(pole[0]+.05,pole[1],17.18));pos(ty['base'],13.17,(pole[0]+.05,pole[1],17.18))
 # Source punchline: the small boy's breath recoils INTO the giant's face (not blowing him away).
 for i in range(8):
  o=ball('Gag breath puff',(0,0,0),(.48+.07*i,.36,.36+.04*i),'8dad68');s=10.0+(i%4)*.065;start=point(tfr(s),ty['j']['Head'],(0,-.54,.5));end=point(tfr(s+.65),g['j']['Head'],(.10,-.58,.46))
  scl(o,0,(0,0,0),'CONSTANT');pos(o,s,start);scl(o,s,(.2,.16,.2));pos(o,s+.53,end+V((sin(i*2)*.45,0,cos(i*2)*.34)),'LINEAR');scl(o,s+.52,(1.,.63,.8));scl(o,s+.65,(0,0,0))
 hand1=point(tfr(5.45),a); near=point(tfr(8.57),a); hs=point(tfr(4.78),a);fq=(0,5,24);ground=(5.5,-2.3,2.45);pol=(pole[0],pole[1],17.3)
 # Three brief insert cuts are the original bully flashback, using the same cast ID; only scale story state changes inside this flashback.
 young=actor('Pupil','PD_SON_JUDGE',.42,4.16,-1.25,.14,-31);face(young,0,27);pos(young['base'],0,(4.16,-1.25,-11),'CONSTANT');pos(young['base'],2.39,(4.16,-1.25,.14),'CONSTANT');pos(young['base'],4.56,(4.16,-1.25,-11),'CONSTANT');pose(young,2.4,H=(-11,0,6),LA=(-30,-16,0));pose(young,3.6,H=(15,-2,-19),LA=(-70,-9,0));  
 rows=[(ground,(3.3,-8,2.0),44,'Tyler at recess'),((5.9,-1.9,2.2),(-4.5,-8.8,1.1),40,'Tallest kid postures'),((5.7,-1.5,2.15),(3,-8.2,1.0),43,'Years of teasing'),((5.4,-1.6,2.25),(-1.9,-6.1,.7),43,'Pointing at the shorter boy'),((5.1,-1.6,2.1),(3.2,-6.4,.8),41,'His earlier target'),((5.3,-2.1,2.2),(-.9,-6.2,.8),43,'Last flash of teasing'),(tuple(hs),(4,-19,4),37,'Tables turn at the lift'),(tuple(hand1),(2,-8,2.1),43,'Tiny boy keeps insulting him'),((1.2,1.0,20),(12,-28,6),38,'Size against the head'),(tuple(near),(3.4,-12,1.8),45,'Toothbrush-sized rival'),((0,4.2,24),(2,-16,-3),44,'The breath lands on its owner'),((3.1,3.2,17),(-10,-26,3),38,'Removing the smelly toothbrush'),(pol,(4,-18,5),40,'On the top of the flagpole')]
 alt=[(ground,(-5.0,-7.75,1),40,'Hair fills the horizon'),((5.0,-1.9,2.3),(4.7,-8.3,.4),39,'Posture'),((5.9,-1.5,2.7),(-4,-7.5,.8),44,'Then he was taller'),((5.4,-1.6,2.4),(3,-7,1.1),42,'Taunt'),((5.1,-1.6,2.1),(-3.2,-6.4,.8),41,'Shorter kid'),((5.3,-2.1,2.2),(1.9,-6.2,.8),42,'A memory'),(tuple(hs),(-5,-16,2),38,'Now a palm lifts him'),(tuple(hand1),(-2,-8.8,1.8),42,'Undeterred'),((1.8,2.3,19),(-11,-24,4),37,'Outsized opponent'),(tuple(near),(-4,-12,2),45,'Bristling brush'),((0,4.2,24),(-2,-16,-4),42,'Toxic rebuttal'),((3.1,2.7,16),(8,-23,3),38,'He needs somewhere to put him'),(pol,(-5,-16,-2),40,'Perched at last')]
 shotseq([1463,1544,1608,1697,1711,1725,1738,1787,1844,1949,2048,2137,2212],1463,rows,VER==2,alt)
 marks=sorted(S.timeline_markers,key=lambda m:m.frame);sg=1 if VER==1 else -1
 def guy(f,u):return ty['j']['Head'].matrix_world.translation+V((0,0,-.32))
 track_motion(marks[6],276,324,guy,(sg*3.5,-14.,3.2),38)
 track_motion(marks[7],325,381,guy,(-sg*1.6,-7.6,1.0),40)
 track_motion(marks[9],487,585,lambda f,u:guy(f,u)*.46+(g['j']['Head'].matrix_world@V((0,-.4,.43)))*.54,(sg*3.45,-15.6,1.60),37)
 track_motion(marks[-1],750,792,lambda f,u:(9.17,5.60,18.29),((8,-6.9,1.70) if VER==1 else (9,-3.8,.22)),41)
 save()
def G():
 load_cast();backdrop();g=g_actor(0,4.9,.1,-3);car=sedan((3.43,4.2,.11));driver=actor('Driver','PD_AP06',.43,-.1,.38,.11,-30);face(driver,0,133)
 # Reference-specific, stable white-haired elder with a blue-green shirt; keep existing R6 anatomy.
 wardrobe_color(driver,{'top':'388b78','pants':'466875'},'TALL-DRIVER / silver hair, green-blue shirt, flattened depth')
 hx=next((o for n,o in packs.items() if n.lower()=='brother 03 hair'),None)
 if hx:
  hj=packs[registry['PD_BRO_03']['role_object']+' Head'];hair=hx.copy();hair.animation_data_clear();hair.data=hx.data.copy();hair.data.materials.clear();hair.data.materials.append(mat('e8e5d4'));hair.name='Driver silver side-part, approved donor hairstyle';C.objects.link(hair);hair.hide_render=False;hair.hide_set(False);hair.parent=driver['j']['Head'];hair.matrix_parent_inverse.identity();hair.matrix_basis=hj.matrix_world.inverted_safe()@hx.matrix_world
 else:raise RuntimeError('Source hairstyle unavailable; do not substitute basic geometry')
 # Heel-to-roof and compressed body as two consequences, not a cut to an unrelated flat model.
 for t,foot,h in [(0,(-28,-1,0),(-15,0,2)),(.51,(-54,0,0),(-6,0,0)),(.94,(-9,0,0),(10,0,-6)),(1.08,(0,0,0),(17,-1,-8)),(1.40,(-26,0,0),(12,0,-9)),(1.85,(-47,0,0),(15,-2,-6)),(2.42,(-39,0,0),(8,-3,1)),(3.64,(-22,0,0),(4,2,-3))]:
  pose(g,t,RL=foot,H=h,LL=(0,0,0),LA=(-12,-9,0),RA=(-15,14,0))
 # The actual offending foot moves fully PAST the squashed sedan; leave an unobstructed aftermath, not an eye-level black wall.
 g0=g['base'].location.copy();pos(g['base'],0,g0+V((-5.9,-.4,.06)));pos(g['base'],.43,g0+V((-3.42,.10,.20)));pos(g['base'],.87,g0+V((-.35,.02,.12)));pos(g['base'],1.08,g0);pos(g['base'],1.56,g0+V((-1.9,1.05,.03)));pos(g['base'],2.23,g0+V((-7.9,3.4,.02)));pos(g['base'],3.63,g0+V((-9.2,3.5,0)))
 for tt,where in [(0,(3.40,4.1,-.58)),(1.05,(3.40,4.1,-.50)),(1.40,(3.25,3.7,.15)),(1.93,(2.56,2.63,.12)),(2.36,(2.41,2.03,.12)),(3.65,(2.41,2.03,.12))]:pos(driver['base'],tt,where)
 p0=car.scale.copy();scl(car,0,p0);scl(car,.89,p0);scl(car,1.07,(1.06,1.11,.19));scl(car,1.22,(1.06,1.12,.18));scl(car,3.65,(1.06,1.12,.18))
 ds=driver['base'].scale.copy();scl(driver['base'],0,ds);scl(driver['base'],.91,ds);scl(driver['base'],1.10,(ds.x,ds.y*.16,ds.z*.88));pose(driver,0,LL=(-73,0,0),RL=(-75,0,0));pose(driver,1.12,LL=(-73,0,0),RL=(-75,0,0));pose(driver,1.57,LL=(-18,0,0),RL=(-24,0,0));pose(driver,1.94,LL=(0,0,0),RL=(0,0,0));front=17 if VER==1 else -17;profile=108 if VER==1 else 73;rot(driver['base'],1.12,(0,0,front));rot(driver['base'],2.35,(0,0,front));rot(driver['base'],2.68,(0,0,front+(profile-front)*.5));rot(driver['base'],2.97,(0,0,profile));rot(driver['base'],3.14,(0,0,profile));rot(driver['base'],3.58,(0,0,front));
 for t,r,mid in [(0,(-35,12,0),133),(1.26,(-62,16,1),29),(1.72,(-104,21,0),30),(2.34,(-130,15,-4),30),(2.76,(-94,19,3),40),(3.55,(-110,8,1),34)]:pose(driver,t,RA=r,H=(-9,2,18),LA=(-17,-12,2));face(driver,t,mid)
 rows=[((3.1,4.,1.5),(3.8,-10,1.6),38,'Tire-level impact'),((3.1,4.2,.85),(3.0,-9.7,2.6),41,'Flattened car after foot lifts'),((.25,.65,1.2),(1.8,-5.55,.45),42,'Its owner is flat but perfectly fine')]
 alt=[((2.9,4.,1.25),(-3.4,-9.1,.7),38,'Roof shadow moves first'),((3.25,4.0,.75),(-4.3,-8.3,3.5),39,'Four flat tires'),((.2,1,1.16),(-3.3,-5.75,.8),39,'Fine, really')]
 shotseq([2255,2320,2396],2255,rows,VER==2,alt)
 marks=sorted(S.timeline_markers,key=lambda m:m.frame);sg=1 if VER==1 else -1
 track_motion(marks[0],1,65,lambda f,u:(3.3,4.04,1.25),lambda f,u:(sg*(8.5-.75*u),-8.6,4.1-.48*u),35)
 track_motion(marks[1],66,141,lambda f,u:(3.30,4.0,.58),lambda f,u:(sg*(4.9-.45*u),-12.2,3.1-.35*u),37)
 track_motion(marks[2],142,221,lambda f,u:driver['j']['Head'].matrix_world.translation*.66+V((3.43,4.15,.32))*.34,(sg*4.32,-9.55,3.08),38)
 save()
def H():
 load_cast();backdrop();sc,roof=school((0,4.3,.16));g=g_actor(0,6.,3.7,-4);tr=actor('Teacher','PD_CLASSROOM_WOMAN',.4,1.4,-.25,.15,-8)
 kp=[actor('Pupil','PD_BRO_02',.45,-3.6,-3.2,.15,2),actor('PupilB','PD_AP05_FOOTBALL',.46,-1.73,-3.0,.15,-14),actor('Classmate','PD_BRO_07',.43,-.35,-3.45,.15,20)]
 # The building remains in place. One lasting pancaked state follows the weight, and the teacher crawls out, not the entire school vanishing.
 for t,p,h,base,mid in [(0,0,(-15,2,-6),6.03,27),(.71,0,(-8,-1,-4),5.91,27),(1.29,-18,(4,0,7),5.70,113),(1.69,-52,(11,3,-4),2.4,15),(1.95,-76,(3,-2,2),-.22,15),(2.42,-79,(2,2,2),-.30,5),(3.5,-80,(7,2,-5),-.27,5),(7.46,-80,(3,-1,-2),-.27,5)]:
  actpos(g,t,(0,6,base),-4);pose(g,t,H=h,RL=(p,0,0),LL=(p-2,0,0),LA=(-14,-10,0),RA=(-18,10,0));face(g,t,mid)
 scl(sc,0,(1,1,1));scl(sc,1.48,(1,1,1));scl(sc,1.97,(1.026,1.04,.57));scl(sc,2.30,(1.03,1.04,.53))
 for i,a in enumerate(kp):
  pose(a,0,H=(-17,0,-12+i*9),RA=(-18,8,0),LA=(-22,-6,0));pose(a,2.28,H=(-24,3,-14),RA=(-44,7,0),LA=(-47,-10,0));face(a,2.44,2)
  for j in range(4):
   tt=2.58+j*.38+i*.035;x=-3.6+i*1.66; y=-3.15-i*.13
   pos(a['base'],tt,(x,y,.15));pos(a['base'],tt+.16,(x+.07,y,.5));pos(a['base'],tt+.32,(x+.10,y,.15));pose(a,tt+.15,RA=(-131,19,-4),LA=(-128,-20,6),H=(-11,-4,7));pose(a,tt+.31,RA=(-84,18,-2),LA=(-88,-19,3),H=(-8,1,-6))
 # Teacher's flat position just outside the low wall and small sign emerge sequentially.
 pos(tr['base'],0,(1.4,1.45,.15));rot(tr['base'],0,(0,0,-6));pos(tr['base'],2.17,(1.4,.3,.13));rot(tr['base'],2.17,(76,0,0));pos(tr['base'],3.25,(1.4,-.11,.12));rot(tr['base'],3.25,(76,0,0));pos(tr['base'],4.39,(1.4,-.45,.11));rot(tr['base'],4.39,(76,0,0));face(tr,3.26,133);pose(tr,3.4,H=(-61,0,0),RA=(-106,9,2),LA=(-89,-16,1));pose(tr,4.95,H=(-64,2,5),RA=(-127,14,6),LA=(-80,-8,-3));face(tr,5.88,5)
 hand=emp('Actual prone teacher right hand',(.49,-.22,-1.38),tr['j']['Right Arm']);now=point(tfr(5.8),hand);sx,sy=now.x,now.y
 sign=school_sign((sx,sy,-2.8));pos(sign,0,(sx,sy,-2.8));pos(sign,4.84,(sx,sy,-2.67));pos(sign,5.08,(sx,sy,-1.78));pos(sign,5.38,(sx,sy,-.15));pos(sign,5.54,(sx,sy,-.36));pos(sign,5.75,(sx,sy,-.29));rot(sign,4.70,(9,-4,-6));rot(sign,5.51,(-1,2,0));rot(sign,5.86,(0,0,0));rot(sign,7.41,(0,0,0))
 if VER==2:
  # Their first paper airplane of vacation lands on the teacher's homework sign.
  wing=emp('Class vacation paper plane',(-2,-3,1.8));geo=geom('Folded school page',[(0,1.0,0),(-.62,-.54,.05),(0,-.21,-.22),(.62,-.54,.05),(0,-.67,.02)],[(0,1,2),(0,2,3),(1,4,2),(3,2,4)],'eee8d2');obj('Folded white paper wings',geo,(0,0,0),wing)
  scl(wing,0,(0,0,0),'CONSTANT');scl(wing,2.56,(.64,.64,.64),'CONSTANT')
  for tt,p,rr in [(2.56,(-2.0,-3.0,1.8),(-22,18,-61)),(2.89,(-2.1,-2.98,1.83),(-28,15,-61)),(3.38,(-1.32,-3.20,3.1),(-13,4,-68)),(4.2,(2.95,-2.98,3.56),(5,-6,-97)),(4.82,(4.10,-2.55,2.70),(8,-9,146)),(5.45,(sx+1.30,sy-.15,2.3),(6,-4,83)),(5.72,(sx+.82,sy-.19,2.25),(2,5,78)),(7.44,(sx+.82,sy-.19,2.25),(2,5,78))]:pos(wing,tt,p);rot(wing,tt,rr)
  pose(kp[1],2.58,RA=(-107,16,12));pose(kp[1],2.91,RA=(-39,8,-9));pose(kp[1],3.17,RA=(-77,12,2))
 rows=[((0,5,28),(3,-23,-7),42,'The giant yawns'),((0,4.8,13),(15,-41,10),37,'He sits down on school'),((-1.9,-3.2,1.8),(2,-9,1.1),40,'Summer starts early'),((1.15,-.6,1.20),(1.4,-6.47,.65),45,'A teacher is still under there'),((0,5,15.5),(-10,-33,3.5),40,'The school under the giant'),((1.25,-.9,1.15),(1.3,-5.8,1.1),43,'Teacher pushes something out'),((.58,-.82,1.33),(.9,-6,.5),43,'A small sign emerges'),((.43,-.8,1.59),(.4,-6,.45),45,'The due date survives'),((.13,-.84,1.74),(0,-5.7,.15),46,'Homework due Friday'),((.13,-.84,1.74),(0,-5.7,.15),46,'Hold the payoff')]
 alt=[((0,5,27),(-5,-20,-7),43,'Yawn from below'),((0,4.3,12),(-14,-35,12),34,'School beneath him'),((-1.9,-3.2,1.7),(-4,-8,.4),41,'Cheering spreads across the yard'),((1.15,-.6,1.2),(-2,-6,.7),42,'A hand scrabbles out'),((0,5,15.2),(11,-33,4),39,'One teacher still working'),((1.24,-.8,1.25),(-1.5,-6,.46),44,'Notice about to appear'),((.6,-.8,1.43),(-.8,-5.7,.63),43,'Notice rises'),((.4,-.85,1.53),(-.5,-5.6,.45),45,'School is not out'),((.13,-.84,1.74),(0,-5.4,.2),46,'Friday, no exceptions'),((.13,-.84,1.74),(0,-5.4,.2),46,'Hold original punchline')]
 shotseq([2476,2558,2630,2670,2719,2767,2793,2840,2886,2912],2476,rows,VER==2,alt)
 marks=sorted(S.timeline_markers,key=lambda m:m.frame);sg=1 if VER==1 else -1
 def teacherread(f,u):return tr['j']['Head'].matrix_world.translation+V((0,0,-.1))
 def notice(f,u):return sign.matrix_world@V((0,0,2.16))
 track_motion(marks[3],195,243,teacherread,(2.1,-5.8,.64),43)
 track_motion(marks[5],292,317,teacherread,(2.7,-6.,1.3),41)
 track_motion(marks[6],318,364,lambda f,u:teacherread(f,u)*.34+notice(f,u)*.66,(2.25,-7.1,1.05),38)
 track_motion(marks[7],365,410,notice,(sg*.82,-7.66,.42),39)
 track_motion(marks[8],411,436,notice,(sg*.18,-7.32,.24),40)
 track_motion(marks[9],437,448,notice,(sg*.14,-7.27,.22),40)
 save()
frames={'B':261,'C':315,'D':297,'E':207,'F':792,'G':221,'H':448}
if __name__=='__main__':
 os.environ['EP_FRAMES']=str(frames[SEG]);{'B':B,'C':Cc,'D':D,'E':E,'F':F,'G':G,'H':H}[SEG]()
