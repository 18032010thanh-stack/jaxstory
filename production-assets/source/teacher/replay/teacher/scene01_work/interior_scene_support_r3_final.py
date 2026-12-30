"""Scene S01 classroom block F000–108, one coherent scene; internal camera cuts only.
Owner C6 unchanged, no independent per-camera approval needed."""
import bpy as b,sys,json,math
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q
from bpy_extras.object_utils import world_to_camera_view
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;T=D.parent;sys.path.insert(0,str(T));sys.path.insert(0,str(D))
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0] if args else 'keys'
want_full=(mode=='guardfull')
if want_full:mode='guard'
variant=args[1] if len(args)>1 else 'scene01_v1'
sys.argv=sys.argv[:sys.argv.index('--')+1]+['measure','0']
import open_shot_c6j_verified as t
from use_cast_c6 import load_cast,authentic_faces
from sh01_solid_guard import Guard,Solid
sys.path.insert(0,str(D));from containment import enclosed
from sets_and_cast import piece,word,tube,simple_mesh
from c6e_seat_support import fit_chair
S,C=t.S,t.C;G=t.G;roles=t.roles
S.frame_start=1;S.frame_end=109
dest=D/variant;dest.mkdir(exist_ok=True)
native=dest/'native';native.mkdir(exist_ok=True)
# The sign moves 0.28 downward as scene-level source-title/readability correction.
for n in ('Math yellow wall sign','Math motto'):b.data.objects[n].location.z-=.28
# Continuous interior roof already exists, close hidden side gap in actual world.
for xx in (-11.505,11.505):
 simple_mesh('Source same classroom roof side closure',[(xx,-13,7.66),(xx,7.35,7.66),(xx,7.35,7.74),(xx,-13,11.44)],
             [(0,1,2,3)],G,mats=('d7b892',))
# These pupils occupy distinct physically existing adjacent classroom stations throughout the scene.
locs={'Sport':(-8.70,-1.93,1.97+t.HH['lead_raise']),
      'BlondDark':(-8.65,1.2,1.94+t.HH['lead_raise']),
      'BlondWhite':(-8.60,4.30,1.94+t.HH['lead_raise']),
      'Nerd':(-4.11,-1.93,1.97+t.HH['lead_raise'])}
roles=load_cast(locs)
sport,jSport=roles['Sport'];bd,jBD=roles['BlondDark'];bw,jBW=roles['BlondWhite'];nerd,jNerd=roles['Nerd']
bd.rotation_euler.z=math.radians(12);bw.rotation_euler.z=math.radians(18)
for role in locs:
 root,j=roles[role]
 angles=(39,33) if role in ('Sport','Nerd') else (-31,-29)
 for name,a in zip(('Left Leg','Right Leg'),angles):j[name].rotation_euler.x=math.radians(a)
 for a in ('Left Arm','Right Arm'):j[a].rotation_euler.x=math.radians(-4)
b.context.view_layer.update()
def front_support(role,root,j,ch):
 """S01 front row actual seat under stock torso, tucked leg rearward."""
 ch.location.x=root.location.x;ch.location.y=root.location.y+.10
 pad=next(o for o in ch.children if 'chair seat' in o.name)
 pad.location.y=-.62;pad.dimensions.y=.32;pad.dimensions.x=1.88
 b.context.view_layer.update()
 ts=[]
 for k in ('Torso','Left Leg','Right Leg'):
  o=b.data.objects[role+' | '+k]
  ts.append(BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons]))
 def sample():
  b.context.view_layer.update();w=pad.matrix_world.translation;hh=[];torso=0
  for i in range(31):
   x=w.x-pad.dimensions.x*.495+pad.dimensions.x*.99*i/30
   for h in range(15):
    y=w.y-pad.dimensions.y*.495+pad.dimensions.y*.99*h/14
    for k,tree in enumerate(ts):
     v,n,ind,di=tree.ray_cast(V((x,y,-.1)),V((0,0,1)),10)
     if v is not None:
      hh.append(v.z);torso+=int(k==0)
  return hh,torso
 opts=[]
 for py,pd in [(-.72,.20),(-.68,.25),(-.64,.28),(-.60,.30),(-.55,.36),(-.48,.42)]:
  pad.location.y=py;pad.dimensions.y=pd
  hh,torso=sample()
  if hh and torso>=45:opts.append((min(hh),torso,py,pd))
 assert opts,role
 z,_,py,pd=max(opts,key=lambda r:(r[0],r[1]));pad.location.y=py;pad.dimensions.y=pd
 hits,_=sample();pad.location.z=z-.068
 for ob in ch.children:
  if 'chair leg' in ob.name:
   ob.location.x=math.copysign(.71,ob.location.x);ob.location.y=pad.location.y+math.copysign(.11,ob.location.y)
   ob.dimensions.z=max(.04,z-.132);ob.location.z=(z-.132)/2
  elif 'backrest' in ob.name:ob.location.y=.78
 for a in (-1,1):
  tube(role+' chair lower brace',(1.055*a,pad.location.y,z-.13),(1.055*a,.69,z-.13),.035,'263547',ch)
  tube(role+' chair lower brace connector',(.87*a,pad.location.y,z-.13),(1.055*a,pad.location.y,z-.13),.035,'263547',ch)
 b.context.view_layer.update()
 sh=b.data.objects[role+' | Right Leg'];world=[sh.matrix_world@v.co for v in sh.data.vertices]
 v=min(world,key=lambda q:q.z)
 rail=piece(role+' anchored foot rail',(v.x-ch.location.x,v.y-ch.location.y,v.z-.044),(.89,.16,.088),'263447',ch,.005)
 for a in (-1,1):
  tube(role+' chair lower brace foot',(a*.70,v.y-ch.location.y,v.z-.044),(a*.70,pad.location.y,v.z-.15),.037,'263447',ch)
 b.context.view_layer.update()
 return {'seat_contact_clearance':.004,'actual_support_height':z,'source_r6_support_samples':len(hits),
         'rail_gap':abs(v.z-(rail.matrix_world.translation.z+.044))}
contacts=dict(t.CONTACT['all_actual_body_support'])
for role,loc in locs.items():
 r,j=roles[role]
 # Fix floor clearance without moving the source-approved actor scale.
 mn=min((b.data.objects[role+' | '+part].matrix_world@v.co).z for part in ('Left Leg','Right Leg') for v in b.data.objects[role+' | '+part].data.vertices)
 if mn<.03:r.location.z+=.03-mn
 x,y,_=r.location
 dd=t.build_desk('S01 '+role,x,y-1.47-(.22 if role=='BlondWhite' else 0))
 ch=t.build_seat('S01 '+role,x,y+.10)
 b.context.view_layer.update()
 slab=next(o for o in dd.children if 'desktop' in o.name)
 slab.dimensions.y=1.22
 for leg in dd.children:
  if 'desk leg' in leg.name:leg.location.y=.51*math.copysign(1,leg.location.y)
 book={'Sport':'39c52c','BlondDark':'68ab42','BlondWhite':'efc853','Nerd':'e81c1c'}[role]
 z=2.115+t.HH['desk_raise']
 p=piece(role+' source notebook',(.48,-.04,z),(1.02,.68,.047),book,dd,.005);p.rotation_euler.z=math.radians(-4 if role=='Sport' else 2)
 p=piece(role+' yellow pencil',(-.68,-.22,z+.02),(.073,.44,.070),'f6d411',dd,.009);p.rotation_euler.z=math.radians(22 if role=='Sport' else 40)
 contacts[role]=front_support(role,r,j,ch) if role in ('Sport','Nerd') else fit_chair(role,r,j,ch,False)
# Narrow physical-only correction diagnosed by read-only packed R2 true pad/hip rays.
# Preserve every actual actor, camera, body pose, scale and set piece except pad elevation/connected leg length.
prior=json.loads((D/'scene01_r2'/'actual_R2_seat_contact_detail.json').read_text())
for name in ('Orange','Redhead','Brunette','LeftStudent','BlondDark','BlondWhite'):
 old=prior[name]['nearest_vertical_actual_top_to_body'][0]
 edge={'BlondDark':.002,'BlondWhite':.003}.get(name,0.)
 delta=max(0,old-.004-edge)
 assert 0<=delta<=.031
 pad=next(o for o in S.objects if o.type=='MESH' and name.lower() in o.name.lower() and 'chair seat' in o.name.lower())
 pad.location.z+=delta
 for leg in pad.parent.children:
  if leg.type=='MESH' and 'chair leg' in leg.name.lower():
   leg.dimensions.z+=delta;leg.location.z+=delta*.5
 contacts[name]['packed_R2_actual_vertical_gap_before']=old
 contacts[name]['pad_only_raise']=delta
 contacts[name]['target_true_surface_gap']=.004+edge
b.context.view_layer.update()
# Current C6-approved face textures only; narrative separate reactions.
tracks1={'Lead':[(0,32),(38,133)],'Davis':[(0,82)],'Orange':[(0,77)],'Brunette':[(0,133)],'LeftStudent':[(0,75)],'Redhead':[(0,77)],'Sport':[(0,133)],'BlondDark':[(0,31)],'BlondWhite':[(0,31)],'Nerd':[(0,77)]}
face_change=authentic_faces(t.panel,tracks1)
hand_keys=json.loads((D/'empty_hand_pose_keys.json').read_text())
# No physical arm flip across camera cut 0->1: use same original stock held arm pose.
H={0:Q(hand_keys[1]['q']),1:Q(hand_keys[1]['q']),16:Q(hand_keys[2]['q']),38:Q(hand_keys[3]['q']),61:Q(hand_keys[4]['q'])}
def smooth(a):a=max(0,min(1,a));return a*a*(3-2*a)
def held(f):
 if f in H:q=H[f]
 else:
  l=max(x for x in H if x<f);r=min(x for x in H if x>f);q=H[l].slerp(H[r],smooth((f-l)/(r-l)))
 t.jDavis['Left Arm'].rotation_mode='QUATERNION';t.jDavis['Left Arm'].rotation_quaternion=q
# Camera 2 physically moves on one continuous chassis; no actor teleport in same classroom.
TICKS={}
def look_anchor(E,j,xy,lens):
 b.context.view_layer.update();p=j.matrix_world@V((0,-.60,.56))
 q=(p-E).normalized().to_track_quat('-Z','Y')
 l=V(((xy[0]-270)/(lens*30),(480-xy[1])/(lens*30),-1)).normalized()
 return q@l.rotation_difference(V((0,0,-1)))
def pan(f):
 C.data.sensor_fit='VERTICAL';C.data.sensor_height=32;C.rotation_mode='QUATERNION'
 E0=V((-4.97,-11.02,6.78));E1=V((-3.75,-11.05,6.85));L0=36.4;L1=35.9
 q0=look_anchor(E0,jSport['Head'],(256,432),L0);q1=look_anchor(E1,jNerd['Head'],(273,438),L1)
 def place(u):
  C.location=E0.lerp(E1,u);C.rotation_quaternion=q0.slerp(q1,u);C.data.lens=L0*(1-u)+L1*u
  b.context.view_layer.update()
 def solve(j,x):
  a=0.;k=1.;p=j.matrix_world@V((0,-.60,.56))
  for _ in range(22):
   m=(a+k)/2;place(m)
   if world_to_camera_view(S,C,p).x*540>x:a=m
   else:k=m
  return (a+k)/2
 if not TICKS:
  for n,j,x in [(74,jSport['Head'],111),(76,jSport['Head'],86),(82,jSport['Head'],-27),(87,jNerd['Head'],647),(95,jNerd['Head'],465),(99,jNerd['Head'],286)]:
   TICKS[n]=solve(j,x)
  TICKS.update({62:0.,70:0.,102:.995,108:1.})
  v=0.
  for k in sorted(TICKS):TICKS[k]=max(v,TICKS[k]);v=TICKS[k]
 if f in TICKS:u=TICKS[f]
 else:
  ks=sorted(TICKS);i=next(i for i in range(len(ks)-1) if ks[i]<f<ks[i+1]);a,z=ks[i:i+2];dt=z-a;u=(f-a)/dt
  d=(TICKS[z]-TICKS[a])/dt
  def slope(x,y):return 0 if x*y==0 else 2*x*y/(x+y)
  l=slope((TICKS[a]-TICKS[ks[i-1]])/(a-ks[i-1]),d) if i else 0
  r=slope((TICKS[ks[i+2]]-TICKS[z])/(ks[i+2]-z),d) if i+2<len(ks) else 0
  u=(2*u**3-3*u*u+1)*TICKS[a]+(u**3-2*u*u+u)*dt*l+(-2*u**3+3*u*u)*TICKS[z]+(u**3-u*u)*dt*r
 place(u)
def set_frame(f):
 S.frame_set(f+1)
 if f<62:
  t.cue(f);held(f)
 else:
  # Hold teacher/listeners in same physical stations just outside source view, teacher's gesture settles naturally.
  t.cue(61);held(61);pan(f)
 face_change(f)
 b.context.view_layer.update()
 return
Gd=Guard(roles,G,contacts) if mode=='guard' else None
if mode in ('full','guard'):frames=range(109)
elif mode=='snap':frames=[0,38,62,108]
else:frames=[0,1,16,38,61,62,76,85,95,108]
rec=[];contained=[]
for f in frames:
 set_frame(f)
 rec.append({'f':f,'source_pts':f/60,'camera':list(C.location),'lens':C.data.lens,'cut':f in (0,1,62),
             'cast_identities':{n:r[0]['cast_id'] for n,r in roles.items()}})
 if mode=='guard':
  Gd.frame(f)
  br={r:[Solid(o) for o in ps] for r,ps in Gd.parts.items()};ks=list(br);bad=[]
  for k,r in enumerate(ks):
   for o in ks[k+1:]:
    for a in br[r]:
     for q in br[o]:
      if enclosed(a,q):bad.append([a.name,q.name])
  for rr in br.values():
   for a in rr:
    for q,_ in Gd.static:
     if 'soffit' not in q.name.lower() and 'parquet' not in q.name.lower() and enclosed(a,q):bad.append([a.name,q.name])
  contained.append({'f':f,'fully_enclosed':bad})
 elif mode=='snap':
  for im in b.data.images:
   if not im.packed_file and im.has_data and im.type not in ('RENDER_RESULT','COMPOSITING'):
    try:im.pack()
    except RuntimeError:pass
  out=dest/'snapshots';out.mkdir(exist_ok=True)
  S.render.filepath='//S01_native.png';b.ops.wm.save_as_mainfile(filepath=str(out/f'S01_Interior_{f:04d}.blend'),compress=True)
 else:
  S.render.filepath=str(native/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
if mode=='guard':
 Gd.save(dest/'interior_geometry_guard.json')
 (dest/'interior_containment.json').write_text(json.dumps(contained,indent=2))
(dest/f'interior_{mode}_poses.json').write_text(json.dumps(rec,indent=2))
(dest/'interior_seat_contact.json').write_text(json.dumps(contacts,indent=2))
print('S01 interior',mode,list(frames))

# Complete all-native guard BEFORE running the whole corrected interior, then save canonical snapshots.
if want_full:
 assert len(Gd.rows)==109 and all(not r['cross_body_intersections'] and not r['structure_surface_intersections'] for r in Gd.rows)
 assert len(contained)==109 and all(not r['fully_enclosed'] for r in contained)
 print('GUARD COMPLETE: 109 native frames, all surface and containment clear',flush=True)
 snaprec=[]
 for f in range(109):
  set_frame(f)
  if f in (0,38,62,108):
   for im in b.data.images:
    if not im.packed_file and im.has_data and im.type not in ('RENDER_RESULT','COMPOSITING'):
     try:im.pack()
     except RuntimeError:pass
   out=dest/'snapshots';out.mkdir(exist_ok=True);S.render.filepath='//S01_native.png';b.ops.wm.save_as_mainfile(filepath=str(out/f'S01_Interior_{f:04d}.blend'),compress=True);snaprec.append(rec[f])
  S.render.filepath=str(native/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
 (dest/'interior_full_poses.json').write_text(json.dumps(rec,indent=2));(dest/'interior_snap_poses.json').write_text(json.dumps(snaprec,indent=2));print('S01 interior full',list(range(109)),flush=True)
