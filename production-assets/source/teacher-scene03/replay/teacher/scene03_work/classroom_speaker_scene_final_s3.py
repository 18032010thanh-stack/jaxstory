"""S03 speaker broadcast and continuous classroom whip pan F512–577. Exact previous classroom and C6 role identities."""
from pathlib import Path
import sys,json,math,bpy as b
from mathutils import Vector as V,Quaternion as Q
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work'),str(D)]
import sets_and_cast as kit
from sets_and_cast import st,empty,piece,word,ellipse,cyl,tube,simple_mesh
from use_cast_c6 import load_cast,authentic_faces,audit,reg
from c6e_seat_support import fit_chair
from sh01_solid_guard import Solid,Guard
from containment import enclosed,inside
from singing_fx import signs,show
args=sys.argv[sys.argv.index('--')+1:];mode=args[0] if args else 'keys';O=D/(args[1] if len(args)>1 else 'scene03_r1');O.mkdir(exist_ok=True);N=O/'native';N.mkdir(exist_ok=True)
# Local exact previous approved classroom snapshot. No re-posing prior cast scale or source body geometry.
base=T/'scene01_work/scene01_r3/snapshots/S01_Interior_0108.blend';b.ops.wm.open_mainfile(filepath=str(base),use_scripts=False);S=b.context.scene;C=S.camera;st.S=S;st.cam=C;st.C=S.collection;st.mc={};st.cache={}
S.frame_start=513;S.frame_end=578;S.render.resolution_x=540;S.render.resolution_y=960;S.render.fps=60
sl=b.context.preferences.studio_lights.load(str(T/'ClassScreenSoft.sl'),type='STUDIO');S.display.shading.studio_light=sl.name
G=b.data.objects['SH01 class set | locally built']
oldfx=b.data.objects.get('Roasted student · dry visual metaphor')
if oldfx:
 for ob in tuple(oldfx.children_recursive):b.data.objects.remove(ob,do_unlink=True)
 b.data.objects.remove(oldfx,do_unlink=True)
roles={};rev={v['id']:k for k,v in audit.items()}
for root in tuple(o for o in S.objects if o.get('cast_id')):
 if not root.get('cast_id'):continue
 n=rev[root['cast_id']]
 if n=='Davis':
  for ob in tuple(root.children_recursive):b.data.objects.remove(ob,do_unlink=True)
  b.data.objects.remove(root,do_unlink=True);continue
 jj={k:b.data.objects[n+' | '+k].parent for k in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')}
 roles[n]=(root,jj);kit.JART[n]=(root,jj);reg.DIRECT[n]=(root,jj)
# Source pan reveals the previously unseen right side and front of the same room; add true window openings,
# never hide an opaque wall just because a camera is passing through.
for nm in ('Right classroom wall',):
 b.data.objects.remove(b.data.objects[nm],do_unlink=True)
# Enclosed front wall and window wall below existing continuous ceiling.
piece('Front classroom wall', (0,-12.90,5.64),(23,.22,11.28),'d7b991',G,0)
piece('Front classroom blue wainscot',(0,-12.76,1.14),(23,.08,2.28),'5089b2',G,0)
piece('Front classroom white rail',(0,-12.70,2.32),(23,.085,.109),'fff8e8',G,.003)
winys=(-8.75,-3.95,.86,5.67);lo=2.56;hi=6.27;x=11.47;wy=3.68
piece('Right classroom lower wall with real window openings',(x,-2.80,lo/2),(.22,20.45,lo),'d7b892',G,0)
piece('Right classroom blue lower wainscot',(x-.13,-2.80,1.14),(.08,20.45,2.28),'548bb4',G,0)
piece('Right classroom white chair trim',(x-.19,-2.80,2.32),(.08,20.45,.109),'fff9ec',G,.003)
# Fill the upper wall in matching sloped-edge segments beneath previous classroom roof.
for i in range(14):
 ya=-13+i*1.455;yb=min(7.35,ya+1.455);ht=7.74+(7.35-(ya+yb)/2)*.1824
 piece('Right classroom high wall coping',(x,(ya+yb)/2,(hi+ht)/2),(.22,yb-ya,ht-hi),'d7b892',G,0)
prev=-13
for y in winys:
 a=y-wy/2;z=y+wy/2
 if a>prev:piece('Right classroom actual solid window jamb pier',(x,(prev+a)/2,(lo+hi)/2),(.22,a-prev,hi-lo),'d7b892',G,0)
 # Actual four-sided ivory window frame and opening; real modeled exterior behind, no pasted backdrop.
 for yy in (a+.08,z-.08):piece('Window ivory upright mullion',(x-.105,yy,(lo+hi)/2),(.29,.16,hi-lo),'fffdf1',G,.010)
 for zz in (lo+.08,hi-.08):piece('Window cream top and sill',(x-.15,y,zz),(.32,wy,.16),'fff9eb',G,.013)
 piece('Window center mullion',(x-.16,y,(lo+hi)/2),(.29,.12,hi-lo),'fdf8ef',G,.009)
 piece('Window deep white sill',(x-.24,y,lo-.02),(.51,wy+.22,.16),'f3eadc',G,.009)
 tree=empty('Self-built exterior tree beyond classroom window',(13.8,y+.28,0),G)
 piece('Exterior tree visible warm trunk',(0,0,2.48),(.39,.45,4.96),'846442',tree,.02)
 ellipse('Exterior rounded leafy green canopy',(0,0,5.35),(1.40,1.75,1.72),'6ca46a',tree,26,15)
 prev=z
if prev<7.35:piece('Right classroom end window jamb pier',(x,(prev+7.35)/2,(lo+hi)/2),(.22,7.35-prev,hi-lo),'d7b892',G,0)
piece('Distant blue sky visible outside actual window apertures',(16.8,-2.8,5.7),(.11,25,14),'94cceb',G,0)
piece('Real grass beyond school windows',(13.9,-2.8,-.06),(4.2,26,.12),'85ba65',G,0)
# Actual front classroom whiteboard and no-phone plaque beneath mounted PA speaker.
board=empty('Front math board and speaker established mount',(5.3,-12.70,5.45),G)
piece('Whiteboard silver wall frame',(0,0,0),(7.82,.19,3.62),'bdbdb9',board,.018)
piece('Matte white math board face',(0,.112,0),(7.58,.055,3.38),'fffdf7',board,.009)
def front_text(n,t,xyz,size,col,pa):
 ob=word(n,t,xyz,size,col,pa);ob.rotation_euler.x=math.pi/2;ob.rotation_euler.z=math.pi;return ob
front_text('Hand authored math board heading','MR. DAVIS · MATH',(0,.149,1.26),.48,'1959c3',board)
for text,z,col,sz in [('3x + 7 = 22',.43,'1a150e',.51),('x = 5',-.14,'c82625',.47),('A² + B² = C²',-.83,'171617',.43)]:
 front_text('Math demonstration text',text,(.2,.152,z),sz,col,board)
sp=empty('School PA loudspeaker physically mounted',(5.38,-12.60,8.25),G)
piece('PA speaker ivory square aluminum mount',(0,0,0),(1.47,.18,1.47),'d7d5c6',sp,.023)
for dx in (-.60,.60):
 for dz in (-.60,.60):
  o=cyl('Speaker visible screw face',(dx,.10,dz),.041,.026,'9fa3a1',sp,16);o.rotation_euler.x=math.pi/2
for n,rad,depth,col,y in [('Actual black speaker surround',.57,.06,'182028',.121),('Gray paper speaker cone',.43,.041,'727b80',.16),('Black speaker dust cap',.165,.04,'172027',.191)]:
 q=cyl(n,(0,y,0),rad,depth,col,sp,48);q.rotation_euler.x=math.pi/2
sg=empty('Source no phones plaque',(9.75,-12.71,5.56),G)
piece('No phones white poster',(0,0,0),(1.75,.08,2.50),'fffdf5',sg,.008)
piece('Red rule banner',(0,.055,.89),(1.75,.02,.54),'c92b25',sg,.005)
front_text('No phones red banner text','NO PHONES',(0,.071,.89),.28,'fffaf1',sg)
front_text('In class sign label','IN CLASS',(0,.071,.32),.28,'d52324',sg)
piece('Rule illustration phone case',(0,.06,-.45),(.44,.03,.89),'132735',sg,.033);piece('Rule illustration blue display',(0,.082,-.45),(.35,.012,.69),'a8d9f4',sg,.01)
bar=piece('No phone red diagonal prohibition slash',(0,.104,-.45),(.12,.014,1.15),'ed3124',sg,.008);bar.rotation_euler.y=math.radians(-35)
# Three owner-approved C6 pupils occupy right row, using genuine chair support. Old empty desk remains for Auburn.
new={'CatBlack':(7.36,-.50,2.79),'AuburnPlaid':(7.36,2.87,2.77),'SkyBlue':(7.36,6.05,2.79)}
roles=load_cast(new)
# load_cast returns previous roles too: stable same original role rigs.
wood=b.data.objects['Lead pale oak desktop'].active_material
def mkdesk(name,x,y):
 d=empty(name,(x,y,0),G)
 # Exact existing desk form. Use same packed material and UV layout.
 src=b.data.objects['Lead pale oak desktop'];o=src.copy();o.data=src.data.copy();S.collection.objects.link(o);o.name=name+' pale oak desktop';o.parent=d;o.location=(0,0,src.location.z-.13);o.dimensions=(3.17,1.29,.13)
 lift=o.location.z-.065
 for a in (-1,1):
  for c in (-1,1):piece(name+' desk leg',(a*1.463,c*.535,lift/2),(.113,.12,lift),'273343',d,.010)
 return d
def mkchair(name,x,y):
 ch=empty(name+' locally molded chair',(x,y,0),G)
 piece(name+' chair seat',(0,.42,1.8),(2.24,.68,.128),'c77732',ch,.030)
 piece(name+' chair backrest',(0,.77,2.40),(1.55,.104,.70),'bf7739',ch,.033)
 for a in (-1,1):
  for c in (-1,1):piece(name+' chair leg',(a*1.065,.42+c*.287,.85),(.107,.107,1.70),'303b43',ch,.009)
 return ch
contacts={}
for n,(x,y,z) in new.items():
 root,j=roles[n]
 for s in ('Left Leg','Right Leg'):j[s].rotation_euler.x=math.radians(-28.)
 for s in ('Left Arm','Right Arm'):j[s].rotation_euler.x=math.radians(-9.)
 b.context.view_layer.update()
 if n=='AuburnPlaid':
  d=b.data.objects['Empty Right'];ch=b.data.objects['Empty Right locally modeled chair']
  # preserve preexisting empty desk physical architecture. Assign to correct pupil identity.
  d.name='S03 AuburnPlaid original empty right desk';ch.name='S03 AuburnPlaid original empty right chair'
  d.location.x=x;d.location.y=y-1.65;ch.location.x=x;ch.location.y=y+.1
 else:
  d=mkdesk('S03 '+n,x,y-1.65);ch=mkchair('S03 '+n,x,y+.1)
  zz=next(q for q in d.children if 'desktop' in q.name).location.z+.084
  piece(n+' school notebook',(0,-.05,zz),(.96,.67,.039),'45bc39' if n=='CatBlack' else 'e7322e',d,.010)
  piece(n+' yellow pencil',(-.64,-.21,zz+.012),(.053,.42,.055),'f3d322',d,.005).rotation_euler.z=.40
 contacts[n]=fit_chair(n,root,j,ch,False)
# Targeted same-scene physical correction based on measured true packed chair/stock underside rays.
# No role or camera changes; raise only the three new pads and their connected legs.
details={'CatBlack': {'nearest_vertical_actual_top_to_body': [0.02951979637145996]}, 'AuburnPlaid': {'nearest_vertical_actual_top_to_body': [0.02881532907485962]}, 'SkyBlue': {'nearest_vertical_actual_top_to_body': [0.029520273208618164]}}
for role in new:
 parent=next(ob for ob in S.objects if ob.type=='EMPTY' and 'chair' in ob.name.lower() and role.lower() in ob.name.lower())
 seat=next(ob for ob in parent.children if 'chair seat' in ob.name.lower())
 delta=max(0,details[role]['nearest_vertical_actual_top_to_body'][0]-.004)
 assert 0<delta<.04
 seat.location.z+=delta
 for ob in parent.children:
  if ob.type=='MESH' and 'chair leg' in ob.name.lower():
   ob.dimensions.z+=delta;ob.location.z+=.5*delta
 contacts[role]['packed_true_gap_prior']=details[role]['nearest_vertical_actual_top_to_body'][0];contacts[role]['actual_pad_and_leg_only_raise']=delta
b.context.view_layer.update()
# Remove old map references to off-screen teacher. All 12 student rigs kept immutable.
assert len(roles)==12,roles.keys()
tracks={'Lead':[(0,19)],'Orange':[(0,18)],'Redhead':[(0,18)],'Brunette':[(0,102)],'LeftStudent':[(0,20)],'Sport':[(0,25)],'BlondDark':[(0,19)],'BlondWhite':[(0,102)],'Nerd':[(0,18)],'CatBlack':[(0,52)],'AuburnPlaid':[(0,23)],'SkyBlue':[(0,25)]}
change=authentic_faces((0,0,{}),tracks)
base_head={n:j['Head'].rotation_euler.copy() for n,(r,j) in roles.items()}
FX=empty('Original 3D PA floating eye-catching notes');icons=signs(14,FX)
rings=[]
for i in range(4):
 r=empty('Original symbolic broadcast expansion ring',(5.38,-12.32,8.25),FX)
 # Real narrow golden torus segments, simple icon of school announcement (not audio signal model).
 k=64;pts=[(math.cos(t*math.tau/k),-.0,math.sin(t*math.tau/k)) for t in range(k)]
 for a,bb in zip(pts,pts[1:]+pts[:1]):tube('Broadcast gold circular stroke',a,bb,.028,'d6b83c',r)
 rings.append(r)
def smooth(u):u=max(0,min(1,u));return u*u*(3-2*u)
def ctr(o):return o.matrix_world@(sum((V(v) for v in o.bound_box),V())/8)
def camq(E,P,xy,lens):
 q=(P-E).to_track_quat('-Z','Y');v=V(((xy[0]-270)/(lens*30),(480-xy[1])/(lens*30),-1)).normalized();return q@v.rotation_difference(V((0,0,-1)))
def frame(f):
 S.frame_set(f+1);change(f)
 for i,(n,(root,j)) in enumerate(roles.items()):
  start=538+(i*3)%13;u=smooth((f-start)/12);p=base_head[n].copy()
  # Independent listeners lift their gaze toward the loudspeaker, then look uncertainly at peers; seated bodies unchanged.
  if n=='Lead':p.x=math.radians(-9*u);p.z=math.radians(-2*u)
  elif n=='CatBlack':p.x=math.radians(-13*u);p.z=math.radians(11*u)
  else:p.x+=math.radians(-4-(i%5)*u);p.z+=math.radians((-1)**i*(2+i%4)*u)
  j['Head'].rotation_euler=p
 b.context.view_layer.update()
 L=ctr(b.data.objects['Lead | Head']);Cat=ctr(b.data.objects['CatBlack | Head'])
 path=[(512,V((6.2,-8.60,8.32)),V((5.38,-12.41,8.25)),(270,385),22.8),(537,V((6.18,-8.61,8.29)),V((5.38,-12.41,8.25)),(270,385),23.0),
       (541,V((6.0,-8.35,7.96)),V((7.72,-12.54,6.67)),(260,460),26.5),
       (544,V((5.64,-7.9,7.80)),V((10.4,-12.10,5.94)),(280,480),27.5),
       (546,V((5.24,-7.7,7.75)),V((11.24,-3.90,4.52)),(255,470),27.5),
       (549,V((3.85,-7.55,8.03)),Cat,(348,403),32),
       (552,V((2.12,-9.72,8.34)),L,(267,411),34.1),
       (577,V((2.03,-9.58,8.21)),L,(272,407),34.3)]
 ie=next((i for i in range(len(path)-1) if path[i][0]<=f<=path[i+1][0]),len(path)-2)
 a,Ea,Pa,xya,la=path[ie];z,Eb,Pb,xyb,lb=path[ie+1];u=smooth((f-a)/(z-a));C.location=Ea.lerp(Eb,u);C.rotation_mode='QUATERNION';C.rotation_quaternion=camq(Ea,Pa,xya,la).slerp(camq(Eb,Pb,xyb,lb),u);C.data.lens=la*(1-u)+lb*u
 for i,o in enumerate(icons):
  u=((f-512)*.021+i/14)%1.;ang=math.tau*(i/14)+u*.48;o.location=(5.38+math.cos(ang)*(1.1+u*2.4),-12.23+.12*u,8.20+math.sin(ang)*(1.1+u*1.8)-u*.4)
  # Face the actual front wall camera (which faces -Y) while preserving depth.
  o.rotation_euler.z=math.pi;o.rotation_euler.y=.28*math.sin(i+u*6);k=.57+.25*math.sin(math.pi*u);o.scale=(k,k,k);show(o,f<=547)
 for i,r in enumerate(rings):
  u=((f-512)*.036+i/4)%1.;k=.52+u*2.8;r.scale=(k,k,k);show(r,f<=541)
 b.context.view_layer.update()
 return
Gd=Guard(roles,G,contacts) if mode=='guard' else None
frames=range(512,578) if mode in ('full','guard') else [512,537,541,544,546,549,552,560,577] if mode!='snap' else [512,544,549,552,577]
records=[];gg=[]
for f in frames:
 frame(f);records.append({'f':f,'pts':f/60,'cam':list(C.location),'lens':C.data.lens,'same_cast':{n:r[0]['cast_id'] for n,r in roles.items()}})
 if mode=='guard':
  Gd.frame(f)
  by={n:[Solid(o) for o in p] for n,p in Gd.parts.items()};bad=[]
  keys=list(by)
  for i,n in enumerate(keys):
   for k in keys[i+1:]:
    for a in by[n]:
     for q in by[k]:
      if enclosed(a,q):bad.append([a.name,q.name])
  cams=[]
  for q,_ in Gd.static:
   if 'ceiling soffit' not in q.name.lower() and all(v[0]+.001<C.location[i]<v[1]-.001 for i,v in enumerate(q.b)) and inside(q.tree,C.location):cams.append(q.name)
  for pp in by.values():
   for q in pp:
    if 'ceiling soffit' not in q.name.lower() and all(v[0]+.001<C.location[i]<v[1]-.001 for i,v in enumerate(q.b)) and inside(q.tree,C.location):cams.append(q.name)
  roofz=7.74+(7.35-C.location.y)*.1824;assert C.location.z<roofz-.1;gg.append({'f':f,'containment':bad,'camera_inside_actual_solid':cams,'actual_ceiling_clearance':roofz-C.location.z})
 elif mode=='snap':
  for im in b.data.images:
   if not im.packed_file and im.has_data and im.type not in ('RENDER_RESULT','COMPOSITING'):
    try:im.pack()
    except RuntimeError:pass
  out=O/'snapshots';out.mkdir(exist_ok=True);S.render.filepath='//S03_classroom_native.png';b.ops.wm.save_as_mainfile(filepath=str(out/f'S03_Classroom_{f:04d}.blend'),compress=True)
 else:
  S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
(O/f'classroom_{mode}_poses.json').write_text(json.dumps(records,indent=2))
if mode=='guard':
 Gd.save(O/'classroom_guard.json');(O/'classroom_extra_guard.json').write_text(json.dumps(gg,indent=2))
print('S03 classroom whole speaker reaction',mode,len(list(frames)),flush=True)
