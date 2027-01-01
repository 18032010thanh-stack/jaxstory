"""Build EP01 native source, V1.1 in progress. Does not render any image.

The 60fps private reference is not needed for runner assembly. Archive no donor,
reference RGB/audio, or .blend on a public artifact; only safe receipts/images.
"""
import argparse,hashlib,json,math,sys
import numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from strength_core import *
from source_motion import s01_reveal, s01_release_sign
from source_footwork import door_feet
from source_stance_subframes import keep_doorstance_between_frames
from source_integer_transfers import nudge_integer_transfers
from strength_sets import kitchen,bath,living,park,placard,truck
from strength_cast import Dad,support,expressions,face,native_weak_shape,exact_palm_target,dad_original_hair_response,dad_original_warm_skin_response
p=argparse.ArgumentParser()
p.add_argument('dad',type=Path);p.add_argument('misc',type=Path);p.add_argument('props',type=Path);p.add_argument('output',type=Path)
p.add_argument('--stage',choices=['V1.1'],default='V1.1')
p.add_argument('--portable',action='store_true',help='Top-level private stage job must own Dad donor and all source dependency data')
p.add_argument('--cast-neutral',type=Path,help='Optional pre-animation protected evidence native; never publicly upload')
p.add_argument('--act',default='full',choices=['full','s01-home','s02-park','s03-baby','s04-bananas','s05-pond-bench','s06-payoff'],
               help='Keep one coherent job range; disjoint off-camera zones and definitely unused props excluded at build')

arg=p.parse_args(sys.argv[sys.argv.index('--')+1:])
arg.output=arg.output.resolve()
arg.dad=arg.dad.resolve()
if arg.portable:
    assert arg.dad.is_relative_to(arg.output.parent/'deps') and arg.dad.is_file()

assert b.app.version==(4,3,2)
assert len(S.objects)==15 and 'Redhead' in S.objects
S.name='EP01 Strength | V1.1 | native portrait'
r=S.render;r.engine='CYCLES';r.fps=30;r.fps_base=1;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=100;r.pixel_aspect_x=r.pixel_aspect_y=1
r.use_border=r.use_multiview=r.use_sequencer=False;r.film_transparent=False
S.cycles.samples=12;S.cycles.device='CPU';S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.075;S.cycles.max_bounces=4
S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2
try:S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.use_denoising=True
except TypeError:S.cycles.samples=24;S.cycles.use_denoising=False
S.use_nodes=False;S.view_settings.view_transform='AgX';S.render.image_settings.file_format='PNG'
S.world=b.data.worlds.new('Soft sky gradient');S.world.use_nodes=True
S.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(*color('cadbec'),1)
S.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.46
for mark in list(S.timeline_markers):S.timeline_markers.remove(mark)
D=Dad(arg.dad);R=b.data.objects['Redhead']
Dhead=b.data.objects['R6 | Head']
assert 'Dad Misc 5' in {n.image.name for n in Dhead.active_material.node_tree.nodes if n.type=='TEX_IMAGE' and n.image}, 'expected owner-approved Dad active neutral, not provisional Tank'
assert b.data.objects.get('Dad | charcoal stringer') is None, 'no provisional overlay on owner-approved Dad'
dad_original_hair_response()
assert R.get('family_role')=='OLDER_BROTHER_MAIN'
assert R['family_identity_upstream_sha256']=='e746369df2286098d4d48a17bb28948dd803257b1d404d13b0479870e87d8bdb'
B2,bhead=support(R,'Brother_Shield',('201e26','edca91','222029'),'f3d39a','17151c',.82,'slick')
SIS,shead=support(R,'Baby_Sister',('24212e','22212c','eae5de'),'fff0dd','ebe8ef',.43,'baby')
KAR,khead=support(R,'Karen_Blue',('75a5d8','81a7d7','e5e8e2'),'eac8ad','edd69b',.89,'bob')
SELL,vhead=support(R,'Banana_Seller',('6692aa','e2d3b7','394652'),'dfb17c','456781',.91,'cap')
PLY1,phead=support(R,'Park_Player_Red',('ac4645','aa484b','404f63'),'bb845e','211d1e',.85,'short')
PLY2,p2head=support(R,'Park_Player_Blue_Plaid',('526f9b','6184a8','353e4a'),'f2d2ac','d4b476',.86,'short')
for o,hd,ids,skin,keep in [
    (R,b.data.objects['Redhead | Head'],(18,24,20,102,135),color('ffe0b2'),True),
    (D,b.data.objects['R6 | Head'],(5,18,24,31,32,102,135),tuple(b.data.objects['R6 | Head'].active_material.diffuse_color[:3]),True),
    (B2,bhead,(134,24,20,87),color('f3d39a'),False),(SIS,shead,(52,114,128),color('fff0dd'),False),
    (KAR,khead,(67,18,102,87),color('eac8ad'),False),(SELL,vhead,(24,18),color('dfb17c'),False),
    (PLY1,phead,(24,18),color('bb845e'),False),(PLY2,p2head,(24,18),color('f2d2ac'),False),
]:
    expressions(o,hd,ids,skin,arg.misc,keep)
dad_original_warm_skin_response(D)
def pack_stage_data():
    b.ops.file.pack_all()
    if arg.portable:
        # The existing v1 style collector deliberately checks every path referenced
        # by the active .blend, even old packed PNG paths and weak append provenance.
        # Move the content to job-local locked deps; preserve bytes and avoid public trace.
        dep=arg.output.parent/'deps';dep.mkdir(exist_ok=True)
        for im in b.data.images:
            if not im.filepath:continue
            if not im.packed_file:
                raise ValueError('a native texture remains unpacked: '+im.name)
            blob=bytes(im.packed_file.data)
            digest=hashlib.sha256(blob).hexdigest()
            ext=Path(im.filepath).suffix.lower()
            if ext not in ('.png','.jpg','.jpeg','.tiff','.exr'):ext='.png'
            dest=dep/(digest[:26]+ext)
            if dest.exists():assert dest.read_bytes()==blob
            else:dest.write_bytes(blob)
            im.unpack(method='REMOVE')
            im.filepath=str(dest.resolve())
            im.pack()
            assert bytes(im.packed_file.data)==blob
if arg.cast_neutral:
    # Temporary protected actor-only .blend: built before source motion or art.
    # Save a copy without repopulating the active construction's path or viewport.
    neutral=arg.cast_neutral.resolve()
    assert neutral.parent==arg.output.parent and neutral!=arg.output and not neutral.exists()
    b.context.preferences.filepaths.save_version=0
    nm=camera('Neutral actual cast geometry',None,(0,-16,8),(0,0,4),32)
    for g0 in (R,B2,SIS,KAR,SELL,PLY1,PLY2):
        g0.rotation_mode='QUATERNION'
        for q0 in ('Left Arm','Right Arm','Left Leg','Right Leg','Head'):
            b.data.objects[g0.name+' '+q0].rotation_mode='QUATERNION'
    D.rotation_mode='QUATERNION'
    S.camera=nm
    S.frame_start=1;S.frame_end=1;S.frame_set(1)
    pack_stage_data()
    b.ops.wm.save_as_mainfile(filepath=str(neutral),copy=True,compress=True)
    b.data.objects.remove(nm,do_unlink=True)
    S.frame_start=1;S.frame_end=1458
W=native_weak_shape(D)
set_weak=lambda f,v:[(setattr(k0,'value',v),k0.keyframe_insert(data_path='value',frame=f,group='Source strength contour')) for k0 in W]
K,FR,FD,FH=kitchen()
BT=bath();L=living();P,pond=park()
sgn=placard()
models={n:arg.props/(n+'.glb') for n in ('toothbrush','banana','soccer')}
pins={
 'toothbrush':'b3458b9f80c8d762a5c6476ad7a4596cbd9be90ab58a52a30180fcffe27fc7e7',
 'banana':'e218e6db680fbb56907282306b8a578b5e34f15fd5e5fa1e7f90d9ca7285796b',
 'soccer':'c22a18f072d7b864badc88d55cc7a57f35b197cc1d9ce85348fc3239133acb1e',
}
for n,f0 in models.items():assert hashlib.sha256(f0.read_bytes()).hexdigest()==pins[n]
brush=import_model(models['toothbrush'],'Single real blue toothbrush',None,1.46)
# Keep the exact purchased-free mesh, UV, bristles, normal and roughness carrier.
# Give the allowed CC0 handle the explicit cobalt family brush color in the source.
brushmesh=next(o for o in brush.children_recursive if o.type=='MESH')
bmat=brushmesh.active_material.node_tree
bout=next(n for n in bmat.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
bp=bout.inputs['Surface'].links[0].from_node;col=bp.inputs['Base Color']
original=col.links[0].from_socket;coord=bmat.nodes.new('ShaderNodeTexCoord');coord.object=brush
sep=bmat.nodes.new('ShaderNodeSeparateXYZ');trim=bmat.nodes.new('ShaderNodeMapRange')
trim.clamp=True;trim.inputs['From Min'].default_value=.36;trim.inputs['From Max'].default_value=.46
trim.inputs['To Min'].default_value=.95;trim.inputs['To Max'].default_value=0
tint=bmat.nodes.new('ShaderNodeMixRGB');tint.name='Cobalt handle only; licensed original brush head'
tint.inputs[2].default_value=(*color('1255d9'),1)
for o,i in [(coord.outputs['Object'],sep.inputs[0]),(sep.outputs['X'],trim.inputs['Value']),(trim.outputs[0],tint.inputs[0]),(original,tint.inputs[1]),(tint.outputs[0],col)]:bmat.links.new(o,i)
ball=import_model(models['soccer'],'Single real white-black soccer ball',None,1.38)
bn=import_model(models['banana'],'Food-story hero held banana',None,1.37,'edc743')
TR=truck(P,models['banana'])
BBOX=[]
for i in range(5):
    cc=import_model(models['banana'],'Food-story banana shower '+str(i),P,1.1,'eac541')
    BBOX.append(cc)
for o in (R,D,B2,SIS,KAR,SELL,PLY1,PLY2,sgn,brush,ball,bn,TR,*BBOX):
    fade_at(o,1,True)
def row(f,time_pts):
    return f/30
def frame(sec):return int(round(sec*30))+1
def uq(x,y,z):return Q((0,0,1),rad(z))@Q((0,1,0),rad(y))@Q((1,0,0),rad(x))
def relative(g,loc):
    return g.location+V(loc)
ACTORS=(D,R,B2,SIS,KAR,SELL,PLY1,PLY2)
LEGS=('Left Leg','Right Leg')
DPART={x:b.data.objects[x+' | sculpt'] for x in LEGS}
DV={k0:[v.co.copy() for v in o.data.vertices] for k0,o in DPART.items()}
ground_cache={}
def d(f,g,xy,yaw=0,pitch=0,roll=0,left=0,right=0,
      lroll=0,rroll=0,legs=(0,0),head=(0,0,0),ex=135,up=0,ground=0):
    D.location=relative(g,(*xy,0));D.rotation_mode='QUATERNION';D.rotation_quaternion=uq(pitch,roll,yaw)
    for o in D.pose.bones:
        o.rotation_mode='QUATERNION';o.rotation_quaternion=Q();o.location=V0;o.scale=(1,1,1)
    for n,v in zip(LEGS,legs):D.pose.bones[n].rotation_quaternion=uq(v,0,0)
    for n,a,z in [('Left',left,lroll),('Right',right,rroll)]:
        D.pose.bones[n+' Arm'].rotation_quaternion=uq(a,0,z)
        D.pose.bones[n+' Hand'].rotation_quaternion=uq(-.15*a,0,0)
    D.pose.bones['Head'].rotation_quaternion=uq(*head)
    b.context.view_layer.update()
    stat=(round(pitch,4),round(roll,4),legs)
    if stat not in ground_cache:
        ground_cache[stat]=min((o.matrix_world@v).z for n,o in DPART.items() for v in DV[n])
    D.location.z+=ground+up-ground_cache[stat]
    k(D,f,'location','rotation_quaternion')
    for o in D.pose.bones:k(o,f,'rotation_quaternion')
    face(D,f,ex);b.context.view_layer.update()
def CPOSE(ob,f,g,xy,yaw=0,pitch=0,roll=0,la=0,ra=0,ll=0,rl=0,hy=0,hx=0,fl=0,ex=None,up=0):
    ob.location=relative(g,(*xy,0));ob.rotation_mode='QUATERNION';ob.rotation_quaternion=uq(pitch,roll,yaw)
    key=ob.name
    for part,m in [('Left Arm',uq(la,fl,0)),('Right Arm',uq(ra,-fl,0)),
                   ('Left Leg',uq(ll,0,0)),('Right Leg',uq(rl,0,0)),('Head',uq(hx,0,hy))]:
        p0=b.data.objects[key+' '+part];p0.rotation_mode='QUATERNION';p0.rotation_quaternion=m
        k(p0,f,'rotation_quaternion')
    b.context.view_layer.update()
    feet=[b.data.objects[key+' | '+n] for n in LEGS]
    ob.location.z+=-min(mesh_min(q) for q in feet)+up
    k(ob,f,'location','rotation_quaternion')
    if ex is not None:face(ob,f,ex)
    b.context.view_layer.update()
def hand(o,side):
    if o==D:
        pb=o.pose.bones[side+' Hand'];sg=1 if side=='Left' else -1
        return o.matrix_world@pb.matrix@V((.261*sg,.270,-.027))
    a=b.data.objects[o.name+' | '+side+' Arm']
    return a.matrix_world@V((0,-.42,-.82))
def target(obj,f,loc,angles=(0,0,0),scale=None):
    pos(obj,f,loc);setq(obj,f,uq(*angles))
    if scale is not None:obj.scale=(scale,)*3;k(obj,f,'scale')
SHOTS=[]
def shot(sec,n,g,xyz,to,lens,end=None):
    f=frame(sec)
    # FAM01-S01-DADFRUSTUM-001: preserve all object/actor trajectories,
    # correct camera composition by calibrated yaw, lens and a small optical
    # vertical bias. This is not a rig, scale or action workaround.
    bias={'01A':(24.0,0.0,0.0),'01A2':(26.5,0.0,.014),'01B':(27.0,0.0,.016),'01C':(26.15,0.0,.02),
          '01D':(24.0,5.5,.033),'01E':(26.5,0.0,.015)}.get(n.split()[0],(lens,0.0,0.0))
    o=camera(n,g,xyz,to,bias[0]);o.data.shift_y=bias[2]
    qcorr=Q((0,1,0),rad(bias[1]))
    o.rotation_quaternion=o.rotation_quaternion@qcorr
    S.timeline_markers.new(n,frame=f).camera=o
    if end:
        k(o,f,'location','rotation_quaternion')
        f2=frame(end[0]);o.location=end[1];aim(o,end[2]);o.rotation_quaternion=o.rotation_quaternion@qcorr;k(o,f2,'location','rotation_quaternion')
    SHOTS.append((f,n,o,g))
    return o

# S01: the three escalating humiliations that reveal the missing bananas.
shot(0,'01A Fridge pull, low profile',K,(-.76,-14.36,7.41),(-2.87,-.62,4.51),24.,
     (24/30,(-.59,-14.19,7.28),(-2.97,-.60,4.48)))
shot(25/30,'01A2 Last grip and strain',K,(-4.6,-11.5,7.8),(-2.84,-.36,5.48),26.5)
shot(37/30,'01B Gravity payoff',K,(.20,-13.85,6.78),(-2.95,-.70,3.58),27.)
shot(53/30,'01C Tiny effort, cobalt hand and basin',BT,(-3.30,-11.85,7.45),(-.12,.14,4.54),26.15,
     (83/30,(-3.14,-11.72,7.37),(-.11,.14,4.52)))
shot(84/30,'01D Last straw oversized placard',L,(.50,-13.8,7.4),(0,.1,4.6),28)
revealcam=shot(118/30,'01E Fridge open, Jax realizes',K,(-12.80,-1.50,6.52),(-2.65,-1.62,3.59),26.5,
     (132/30,(-12.80,-4.76,6.52),(-2.65,-1.62,3.59)))
# Hold clear sightline on the actual grip, then return to the accepted later
# angle without cutting while the hinged door arcs away from the hand.
for fi in (118,123):
    revealcam.location=(-12.80,-1.50,6.52);aim(revealcam,(-2.65,-1.62,3.59))
    k(revealcam,fi+1,'location','rotation_quaternion')
fade_at(D,1,False)
# Native forward weighted lean and neck anatomically looking down toward the
# low handle, over a distinct weak silhouette. Keep the prop stable, solve palm.
for s0,x,y,lean,arm,emotion in [(0,-3.54,-.80,11,-23,135),(.19,-3.50,-.8,14,-34,135),(.42,-3.43,-.8,17,-38,18),
                             (.76,-3.32,-.8,15,-34,18),(25/30,-3.32,-.8,16,-34,18),(28/30,-3.31,-.8,19,-36,18),
                             (32/30,-3.30,-.8,16,-33,18),(1.20,-3.29,-.8,14,-32,18)]:
    # At the strongest squeeze keep the original auburn hair clear of the
    # closed upper freezer without shifting the same native torso/palm/practical.
    # Local head joint only; keep full original downward gaze at both anchors.
    head_q=2 if s0==28/30 else 14
    d(frame(s0),K,(x-1.22,y-.35),90,lean,left=-10,right=arm,legs=(0,-7),head=(head_q,0,-4),ex=emotion)
S['fridge_contact_target_is_fixed_to_external_pull_face']=True
# The actual gag here is a small knee buckle beside the closed fridge. The
# camera reorients to confirm the raised hands and seated frame, not a slide
# across the room. Physical palm release precedes the body settling.
for s0,x,y,pitch,lp,rp,l0,l1,state in [
    (1.233,-4.68,-1.15,12,-38,-48,-5,-9,102),(1.28,-4.90,-1.15,8,-69,-82,-22,-28,102),
    (1.35,-4.94,-1.15,4,-110,-122,-44,-53,102),(1.43,-4.91,-1.15,-1,-151,-157,-70,-78,102),
    (1.54,-4.87,-1.15,-3,-162,-164,-81,-85,135),(49/30,-4.86,-1.15,-3,-156,-160,-83,-84,135),
    (52/30,-4.86,-1.15,-3,-101,-105,-83,-84,135)]:
    d(frame(s0),K,(x,y),90,pitch,left=lp,right=rp,legs=(l0,l1),head=(10,0,-7),ex=state,ground=.012)
setq(FD,1,uq(0,0,0));setq(FD,frame(117/30),uq(0,0,0))
# Real physical brush is almost too heavy beside the basin. Hold tiny
# cobalt movement, then visibly lean/recoil in the final 8 source frames.
fade_at(brush,frame(53/30),False);fade_at(brush,frame(84/30),True)
for oi,lean,arm,hh in [(53,-4,-18,8),(57,-11,-24,12),(63,-10,-27,14),
                      (74,-10,-27,14),(78,-4,-30,4),(81,-3,-25,-9),(83,-2,-22,-15)]:
    s0=oi/30
    d(frame(s0),BT,(-.95,-.43),90,lean,left=(16 if oi<=57 or oi>=78 else 10),right=arm,lroll=-11,legs=(4,-6),head=(hh,0,-5),ex=135)
    loc=relative(BT,(.33,.56,3.61)) if oi<58 else hand(D,'Right')+V((.38,0,.06))
    target(brush,frame(s0),loc,(0,-7 if oi>74 else -1,-11))
fade_at(sgn,frame(84/30),False);fade_at(sgn,frame(118/30),True)
for oi,y,lean,la,ra,dl,dr,state in [(84,.0,2,-57,-48,0,0,18),(86,.0,4,-62,-47,0,0,18),(93,.0,0,-70,-44,0,-5,18),
    (96,.15,-10,-65,-90,-12,20,102),(102,.2,-54,-129,-92,-14,-26,102),
    (110,1.18,-83,-124,-98,-22,-30,31),(117,1.2,-85,-123,-100,-22,-28,31)]:
    s0=oi/30
    d(frame(s0),L,(0,y),0,lean,left=la,right=ra,lroll=21 if oi<96 else 0,rroll=-14 if oi<96 else 0,
      legs=(dl,dr),head=(1 if oi<96 else 9,0,-2),ex=state,ground=.067)
    # Late fall sign position is owned by s01_release_sign, not a palm target.
    if oi<=97:
        target(sgn,frame(s0),hand(D,'Left'),(3,4 if oi<96 else 22,180))
fade_at(D,frame(118/30),True)
fade_at(R,frame(118/30),False)
genuine_fridge_reach=s01_reveal(R,FD,FH,K,CPOSE)
S['native_genuine_redhead_door_contact_121_122']=json.dumps(genuine_fridge_reach)
# S02: protected entrance, first ball humiliation, shield bite, Karen tests him.
shot(149/30,'02A Family arrival through close brick',P,(-13,-5.4,8),(1,6.2,4.5),33,(6.19,(-11.1,-4.2,7.25),(1.1,5.9,4.48)))
shot(6.22,'02B Sunny Park family geography',P,(.7,-13.4,8.65),(1.1,4.8,4.7),31)
shot(7.34,'02C The first soccer ball surprises Dad',P,(-3.87,-12.5,8.3),(3.1,1.3,4.8),31,(8.80,(-.5,-12.7,7.9),(6.40,-2.65,3.70)))
shot(8.99,'02D Little brother, protective answer',P,(-2.6,-10,5.7),(3.95,-1.7,3.45),36)
shot(9.95,'02E Wider goal reveals who kicks',P,(.6,-13.0,7.7),(-4.5,2.3,3.9),42)
shot(11.19,'02F Shield catches and bites in one axis',P,(3.7,-11.6,4.90),(3.85,-1.65,3.08),46,(13.20,(3.3,-10.79,4.83),(3.84,-1.6,3.08)))
shot(13.26,'02G Karen emerges from edge',P,(-1.0,-14,6.9),(-5.4,2.3,4.0),33,(14.72,(-1.4,-13.2,6.4),(-4.7,1.2,3.3)))
shot(14.76,'02H Karen shoves and Dad falls back',P,(-.9,-16.7,7.55),(-1.13,-.62,4.85),29,(17.20,(-.4,-16.4,7.6),(-.90,-1.73,4.21)))
shot(17.25,'02I Jax deadpan, weak Dad callback behind',P,(-2.5,-13.35,6.53),(1.02,-1.02,5.13),35)
for ob in (D,B2,SIS,sgn):fade_at(ob,frame(149/30),False)
for v,yy,xx,s in [(149/30,6.6,0,1),(5,6.6,0,1),(5.21,6.4,.05,-1),(5.42,5.8,.18,1),(5.64,5.23,.4,-1),(5.85,4.65,.55,1),(6.13,4.1,.71,-1),(6.43,3.7,.84,1),(6.66,3.1,.87,-1),(6.93,2.4,.9,1),(7.13,2.27,.91,-1),(7.30,2.16,.91,0)]:
    f=frame(v)
    d(f,P,(2.68+xx,yy),-16,legs=(s*16,-s*13),left=-11,right=3,head=(3,0,6),ex=135)
    CPOSE(R,f,P,(-.72+xx,yy-.54),-10,ra=-114,la=-11+s*5,fl=18,ll=s*19,rl=-s*17,hy=2,ex=135)
    CPOSE(B2,f,P,(-2.55+xx,yy+.51),4,ra=-11+s*9,la=5-s*7,ll=s*16,rl=-s*14,ex=24)
    CPOSE(SIS,f,P,(1.20+xx,yy-1.59),-4,ra=-19+s*8,la=-12-s*8,ll=s*13,rl=-s*12,ex=52)
    target(sgn,f,hand(D,'Left'),(2,-33,16))
    # Expected floor contact uses actual min sole under each pivot pose, not posed root expectation.
BALL_V=[(7.18,-6.9,3.9,1.2),(7.34,-2.3,2.7,4.7),(7.55,2.45,1.64,6.0),(7.72,4.5,-.8,4.5),(8.11,6.75,-3.2,.70),(8.83,6.81,-3.38,.68),
        (9.95,-5.27,2.58,.68),(10.24,-5.0,2.55,.69),(10.38,-4.8,2.44,1.13),(10.74,-.8,.85,3.2),(11.12,3.17,-1.46,2.70),
        (11.36,3.56,-1.66,2.92),(11.58,3.58,-1.80,6.4),(11.91,3.77,-2.0,5.25),(12.15,3.65,-2.40,3.95),
        (12.39,3.72,-2.5,3.65),(12.64,3.81,-2.67,3.66)]
fade_at(ball,frame(7.18),False)
for j,(v,x,y,z) in enumerate(BALL_V):
    target(ball,frame(v),relative(P,(x,y,z)),(13*j,30*j,19*j),scale=.28 if v==12.64 else 1)
fade_at(ball,frame(12.76),True)
for v,x,y,lp,lr,la,ra,sz,ex in [
    (7.52,3.59,1.98,0,0,-11,4,0,135),(7.57,3.65,1.93,-10,0,-59,-83,.10,102),(7.69,4.35,1.17,-31,-14,-162,-139,.94,102),
    (7.87,5.81,-.75,-67,-28,-143,-147,2.37,31),(8.07,6.47,-2.60,-110,-33,-111,-142,1.55,31),(8.30,7.42,-3.71,-167,-12,-58,-80,1.18,31),
    (8.85,7.52,-4.02,-175,-4,-24,-40,1.03,31),(9.90,7.56,-4.03,-177,-4,-2,-24,1.01,31),(13.24,7.56,-4.03,-177,-4,-2,-24,1.01,31),
]:
    d(frame(v),P,(x,y),-18,lp,lr,left=la,right=ra,legs=(7,-13),head=(12,0,-11),ex=ex,up=sz)
    target(sgn,frame(v),hand(D,'Left'),(3,-3,9))
for v,x,y,la,ra,fl,em in [(7.49,1.1,1.7,-3,-80,19,20),(7.83,.2,1.2,-41,-29,12,102),(8.55,.5,.7,-33,-48,10,102),(9.03,.6,.7,-20,-53,11,135),
    (9.92,-5.1,3.93,-8,-8,5,135),(10.29,-5.1,3.6,-12,-30,14,18),(10.45,-5.18,3.6,-13,-35,11,20),
    (10.8,-5.18,3.7,-13,-8,7,20),(11.16,-5.16,3.8,-12,-6,9,20)]:
    CPOSE(R,frame(v),P,(x,y),175 if v>9.9 else 30,la=la,ra=ra,fl=fl,rl=-31 if v==10.45 else 0,hy=7,ex=em)
for v,xx,yy,la,ra,fl,fg,ex in [(7.75,-1.28,2.1,-6,-25,7,18,20),(8.8,1.65,-.90,-27,-28,19,14,134),(9.03,2.33,-1.37,-56,-41,20,14,134),
    (9.30,3.83,-1.65,-74,-71,27,17,134),(9.51,3.85,-1.65,-53,-61,28,11,134),
    (10.9,3.86,-1.65,-53,-61,26,11,134),(11.35,3.86,-1.65,-53,-61,27,11,24),(11.59,3.86,-1.65,-57,-57,26,-8,24),
    (12.10,3.85,-1.61,-67,-68,11,-2,24),(12.32,3.85,-1.61,-81,-81,9,-7,87),(12.58,3.85,-1.61,-102,-98,4,4,24),(12.89,3.85,-1.61,-85,-91,7,7,24),(13.22,3.85,-1.61,-26,-24,6,8,24)]:
    CPOSE(B2,frame(v),P,(xx,yy),10,la=la,ra=ra,fl=fl,hx=fg,ex=ex)
for v,x,y in [(7.74,1.7,-1.87),(8.75,1.74,-2.1),(9.34,2.15,-2.08),(11.17,2.14,-2.1),(13.22,2.14,-2.1)]:
    CPOSE(SIS,frame(v),P,(x,y),-12,ra=-11,la=-14,hy=8,ex=52)
for ob in (PLY1,PLY2):fade_at(ob,frame(9.95),False)
for v in (9.96,10.44,10.85,13.25,14.43,17.23):
    CPOSE(PLY1,frame(v),P,(-9.35,3.39),-25,ra=-26 if v<11 else -11,hy=15,ex=24)
    CPOSE(PLY2,frame(v),P,(-11.16,2.96),-19,la=-33 if v<11 else -5,hy=17,ex=24)
for ob in (PLY1,PLY2):fade_at(ob,frame(17.24),True)
fade_at(KAR,frame(13.26),False)
for v,x,y,la,ra,fl,yaw,em in [(13.26,-8.84,3.73,3,-8,4,8,67),(13.84,-7.62,2.7,5,-13,4,20,67),
    (14.15,-6.86,1.63,-18,-5,4,42,67),(14.69,-5.43,.83,-15,-18,4,64,18),
    (15.2,-4.01,-.47,-19,-38,6,87,18),(15.65,-3.48,-.89,-42,-58,9,90,18),
    (15.91,-3.28,-.87,-53,-99,8,90,18),(16.10,-3.21,-.89,-71,-104,9,88,18),(16.43,-3.3,-.86,-29,-66,7,86,67),
    (16.95,-3.3,-.86,-13,-26,7,86,67),(17.21,-3.3,-.86,-13,-27,7,86,67)]:
    step=10*(1 if int(v*6)%2 else -1) if v<15.65 else 0
    CPOSE(KAR,frame(v),P,(x,y),yaw,la=la,ra=ra,fl=fl,ll=step,rl=-step,hy=-5,ex=em)
for v,x,yy,yw,pt,la,ra,ld,rd,ex in [(13.27,7.56,-4.03,-18,-177,-2,-24,7,-13,31),
    (14.02,3.51,-1.22,-78,-19,-58,-60,12,-15,135),(14.70,1.49,-1.19,-76,0,-57,-58,-5,3,135),
    (15.21,.60,-1.22,-85,-3,-66,-64,-6,8,135),(15.73,.28,-1.23,-88,-4,-72,-68,-6,8,135),
    (16.00,.23,-1.22,-88,-3,-72,-68,-6,8,102),(16.11,.35,-1.26,-88,-12,-92,-91,-4,13,102),
    (16.33,1.20,-1.69,-89,-38,-112,-104,-41,19,102),(16.61,2.35,-2.48,-102,-70,-130,-103,-63,-44,31),
    (16.96,2.53,-2.87,-103,-74,-116,-108,-62,-41,31),(17.24,2.54,-2.87,-103,-74,-116,-108,-62,-41,31),
    (17.25,3.10,-.64,-20,4,-25,-54,0,0,135),(18.4,3.08,-.66,-19,5,-30,-64,1,-2,135),
    (20.31,3.08,-.67,-20,4,-24,-61,0,0,135)]:
    f=frame(v);d(f,P,(x,yy),yw,pt,left=la,right=ra,legs=(ld,rd),head=(7,0,-10),ex=ex)
    target(sgn,f,hand(D,'Left'),(3,5,26 if v>17.24 else 67))
for v,la,ra,hx,hs in [(13.26,-12,-26,6,-9),(14.66,-22,-19,4,-7),(16.37,-63,-67,-7,11),(17.24,-31,-42,1,8)]:
    CPOSE(R,frame(v),P,(-1.28,-2.72),36,la=la,ra=ra,hx=hx,hy=hs,ex=102)
for v,la,ra,hx,hs,em in [(17.25,-62,-71,7,-21,20),(17.62,-32,-45,5,-11,18),(18.1,-19,-31,0,-8,135),
    (18.94,-42,-34,-3,7,135),(19.33,-38,-42,5,19,20),(19.82,-35,-21,4,13,135),(20.30,-29,-19,0,9,135)]:
    CPOSE(R,frame(v),P,(-1.38,-3.36),15,la=la,ra=ra,hx=hx,hy=hs,ex=em)
fade_at(brush,frame(17.25),False)
for v,ang in [(17.25,20),(18.4,24),(20.31,19)]:
    S.frame_set(frame(v));target(brush,frame(v),hand(D,'Right')+V((-.02,-.3,.03)),(11,0,ang))
fade_at(brush,frame(20.33),True)
CPOSE(R,frame(20.33),P,(-1.38,-3.36),15,la=-29,ra=-19,fl=8,hy=9,ex=135)
CPOSE(R,frame(20.53),P,(-1.77,-2.95),21,la=-16,ra=-12,fl=4,hy=17,ex=20)
CPOSE(R,frame(22.85),P,(-1.77,-2.95),21,la=-16,ra=-12,fl=4,hy=19,ex=20)
# S03: smallest family member calmly borrows the sign; absurd goo-ga reversal.
shot(20.34,'03A Tiny sister raises Dad sign',P,(1.75,-11.1,4.35),(1.10,-1.72,2.89),38,(22.45,(1.68,-9.45,4.41),(1.25,-1.8,2.98)))
shot(22.59,'03B Baby comic pulse / clean eye-line',P,(1.6,-8.3,4.0),(1.26,-2.18,2.28),43)
shot(23.41,'03C Wide arc to pond, no tactical detail',P,(-1.1,-19.2,14.3),(-5.55,-2.3,4.50),28,(24.56,(-8.7,-16.4,12.2),(-13.6,-7.1,1.87)))
for v,xx,yy,le,ri,hx,hy,em in [(20.34,1.16,-2.10,-32,-14,-4,-8,52),(20.69,1.17,-2.1,-53,-26,-10,-9,52),
    (21.05,1.19,-2.1,-77,-27,-4,-10,52),(21.37,1.19,-2.1,-82,-31,-4,-6,52),(22.14,1.19,-2.1,-83,-35,-3,-3,52),
    (22.55,1.19,-2.1,-82,-36,-7,-16,114),(22.84,1.19,-2.1,-83,-33,-10,-13,114),(23.24,1.19,-2.1,-82,-32,1,-6,128),
    (24.53,1.19,-2.1,-81,-25,7,2,52),(29.30,1.9,-1.78,-83,-24,-6,5,52),(32.49,1.91,-1.74,-81,-21,-4,5,52)]:
    f=frame(v);CPOSE(SIS,f,P,(xx,yy),-8,la=le,ra=ri,hx=hx,hy=hy,ex=em,fl=6)
    target(sgn,f,hand(SIS,'Left'),(3,7,1))
for t0,x,y,yaw,pi0,z,ex in [(20.34,-3.29,-.86,92,0,0,67),(22.53,-3.28,-.86,92,0,0,67),
    (22.83,-3.30,-.86,93,0,0,18),(23.13,-3.33,-.86,87,-2,0,18),(23.38,-3.42,-.88,87,-4,.12,102),
    (23.54,-5.05,-1.79,88,-48,1.75,87),(23.83,-8.4,-3.51,92,-74,4.25,87),
    (24.05,-11.74,-5.59,98,-84,3.29,87),(24.24,-13.46,-6.85,99,-111,.81,87),
    (24.40,-14.08,-7.2,104,-119,-1.70,87),(24.54,-14.95,-7.43,110,-95,-2.31,87)]:
    CPOSE(KAR,frame(t0),P,(x,y),yaw,pi0,la=-17 if t0<23.4 else -71,ra=-26 if t0<23.42 else -92,fl=18,ex=ex,up=z)
fade_at(KAR,frame(24.60),True)
ripples=[]
for i,ini in enumerate((22.83,22.98,23.13,23.29)):
    clr=('ede6b4','8ddfdf','e6bc72','acdeda')[i]
    wave=ring('Purely cartoon ring from tiny sister '+str(i),relative(P,(1.0,-2.08,2.47)),.54,.065,clr)
    wave.rotation_euler.z=rad(77)
    fade_at(wave,1,True);fade_at(wave,frame(ini),False);fade_at(wave,frame(ini+.35),True)
    q=wave.location.copy()
    for v,x,s0 in [(ini,0,.35),(ini+.12,-1.50,1.28),(ini+.25,-3.51,2.10),(ini+.34,-4.82,2.8)]:
        pos(wave,frame(v),q+V((x,.36*abs(x),0)));wave.scale=(s0,)*3;k(wave,frame(v),'scale')
    ripples.append(wave)
for j in range(7):
    bubble=ell('Pond airy bubbles, actual separate water event '+str(j),relative(P,(-14,-7,0)),(.19,.19,.19),'a5e0e3',segments=12,rings=5)
    fade_at(bubble,1,True);fade_at(bubble,frame(24.23+.014*j),False);fade_at(bubble,frame(24.6),True)
    for v,l,z in [(24.24,0,.05),(24.32,1,1.40+.16*j),(24.46,1.27,.48+.09*j),(24.55,1.51,.14)]:
        pos(bubble,frame(v+.005*j),relative(P,(-14+cos(j*2)*l,-7+sin(j*2)*l,z)))
    fade_at(bubble,frame(32.74),False);fade_at(bubble,frame(34.75),True)
    for v,t in [(32.75,0),(33.18,1),(33.70,.18),(34.09,1.21),(34.43,1.6),(34.72,.47)]:
        pos(bubble,frame(v+.005*j),relative(P,(-14+cos(j*2)*t,-7+sin(j*2)*t,(.25+.12*j)*t)))
    ripples.append(bubble)

# S04: arrival fanfare is supplied audio only; physical food and two-hand lift.
shot(24.60,'04A Truck arrival tracks center lane',P,(-1.2,-17.1,9.6),(.8,7,4.69),43,(25.91,(1.1,-15.6,7.8),(.9,3.7,4.2)))
shot(25.96,'04B Park grass, Dad crawling for real banana',P,(8.4,-15.5,7.1),(2.81,-.52,3.66),31,(28.35,(8.71,-13.2,6.54),(2.83,-.31,3.48)))
shot(28.61,'04C Shoulder crescent and true strength restore',P,(8.9,-13.0,7.4),(3.1,-.22,4.56),37,(29.34,(8.6,-12.6,7.25),(3.2,-.22,4.65)))
shot(29.35,'04D Physical truck lift, visible underside',P,(11.8,-15.8,6.8),(1.68,.1,6.90),30,(31.14,(11.7,-16.7,6.35),(1.44,.23,7.2)))
shot(31.23,'04E Fruit falls, released from canopy',P,(5.4,-18.8,13.9),(2.9,-.10,6.05),32)
fade_at(TR,frame(24.60),False)
for v,xx,yy,zz in [(24.60,0,13,0),(25.0,0,9.58,0),(25.27,0,6.36,0),(25.58,.11,3.8,0),(25.88,.19,2,0),(26.12,.26,1.69,0),(29.36,.26,1.69,0)]:
    target(TR,frame(v),(xx,yy,zz),(0,0,4 if v>=25.55 else 0))
fade_at(bn,frame(26.69),False)
for v,xx,yy,pt,la,ra,ld,rd,em in [(24.60,3.08,-.67,4,-27,-61,0,0,135),
    (25.35,4.0,-1.16,-18,-52,-49,-24,-7,20),(25.80,4.4,-1.52,-49,-91,-72,-28,29,135),
    (25.97,4.46,-1.60,79,-133,-116,-25,-24,135),(26.20,4.19,-1.46,70,-49,-161,-24,64,135),
    (26.50,3.61,-1.28,68,-132,-83,32,-24,135),(26.79,3.19,-1.16,44,-115,-131,-53,-29,20),
    (27.04,2.92,-1.11,31,-71,-112,-58,-36,20),(27.32,2.94,-1.11,22,-69,-99,-57,-43,20),
    (27.56,3.03,-1.12,17,-61,-137,-64,-40,24),(27.82,3.06,-1.1,12,-59,-146,-68,-42,24),
    (28.10,3.06,-1.10,14,-58,-138,-62,-44,102),(28.38,3.10,-1.07,4,-87,-114,-31,-32,102),
    (28.62,3.22,-1.03,6,-96,-102,9,-11,102),(28.78,3.23,-1.03,-3,-58,-63,6,-10,102),
    (28.91,3.23,-1.03,-9,-119,-128,5,-10,18),(29.13,3.24,-1.03,-8,-138,-143,3,-5,24),(29.32,3.25,-1.01,0,-117,-111,1,-4,24)]:
    f=frame(v);d(f,P,(xx,yy),-73 if v<28.74 else 16,pt,left=la,right=ra,lroll=13,rroll=-14,legs=(ld,rd),head=(1,0,-3),ex=em)
    if v<27.04:xyz=relative(P,(2.23,-.67,3.29))
    else:xyz=hand(D,'Right')+V((.18,-.15,.08))
    if 26.69<=v<=28.10:target(bn,f,xyz,(8,-29 if v>27.04 else 3,12))
fade_at(bn,frame(27.87),True)
set_weak(frame(1/30),1);set_weak(frame(28.73),1);set_weak(frame(29.16),0);set_weak(frame(48.56),0)
for i in range(7):
    o=ell('Restoration bright atmospheric particle '+str(i),relative(P,(3.10,-1.08,2.1)),(.21,.18,.20),'f5d467')
    fade_at(o,1,True);fade_at(o,frame(28.68),False);fade_at(o,frame(29.31),True)
    for v,rad0,zi in [(28.68,.32,.16),(28.84,1.01,1.18),(29.05,2.2,4.71),(29.23,2.9,5.2),(29.30,3.1,5.6)]:
        aa=i*tau/7
        pos(o,frame(v+.004*i),relative(P,(3.15+rad0*cos(aa),-1.08+rad0*sin(aa),zi+.24*i)))
    ripples.append(o)
for v,xx,yy,yaw,pi0,la,ra,dl,dr,ex in [(29.36,3.25,-.98,-82,0,-92,-93,-5,4,24),
        (29.56,2.13,-.38,-83,15,-53,-51,-23,-26,18),(29.73,1.48,.42,2,12,-65,-63,-17,-18,18),
        (29.91,1.42,.66,0,2,-92,-95,-9,-8,18),(30.10,1.42,.66,0,-3,-124,-124,0,0,24),
        (30.36,1.42,.66,0,-1,-153,-151,0,0,24),(30.69,1.42,.66,0,1,-173,-172,0,0,24),
        (31.05,1.42,.66,0,-2,-164,-163,0,0,24),(31.27,1.42,.66,0,0,-167,-165,0,0,24),
        (31.63,1.42,.66,0,0,-166,-163,0,0,24),(32.55,1.42,.66,0,1,-165,-164,0,0,24)]:
    f=frame(v);d(f,P,(xx,yy),yaw,pi0,left=la,right=ra,lroll=5,rroll=-5,legs=(dl,dr),head=(-2,0,-2),ex=ex)
    if v>=29.73:
        middle=(hand(D,'Left')+hand(D,'Right'))*.5-P.location
        loc=(middle.x,middle.y,max(0,middle.z-1.29))
        target(TR,f,loc,(1.1 if v>=31.27 else 0,-2 if v>=31.27 else 0,4))
        TR['semantic_contact_two_hands_active']=True
for i,o in enumerate(BBOX):
    ini=31.20+i*.08
    for t0 in [1,frame(ini+.001)]:fade_at(o,t0,t0==1)
    for dt,x,y,z in [(0,1.1+i*.31,1.7,12.6),(0.20,2.0+i*.69,1.2-i*.68,10.2),(.55,1.8+i*.95,-.4-i*.73,6.6),(.97,1.5+i*1.3,-2.2-i*.85,.62),(1.12,1.4+i*1.35,-2.55-i*.82,.52)]:
        target(o,frame(ini+dt),(x,y,z),(48*dt,73*dt,51*i+134*dt))
# S05: the missed banana rain / bench / missing-sister digression.
shot(32.61,'05A Blue surface, bubbles conceal Karen',P,(-18,-15.1,3.72),(-14,-6.75,1.72),36,(34.56,(-19.3,-13.0,3.15),(-14.0,-6.72,1.09)))
shot(34.62,'05B Karen climbs beyond coping',P,(-21.4,-11.0,5.54),(-13,-7.05,2.9),32)
shot(35.23,'05C Strong father calmly eats on bench',P,(.2,-24.1,7.75),(-1.13,-10.98,4.17),34,(36.98,(.15,-23.55,7.65),(-1.14,-10.98,4.05)))
shot(37.01,'05D Karen searches beside pond',P,(-8.65,-19.23,5.10),(-8.81,-9.40,3.12),38)
shot(38.29,'05E Seat empty but Dad still chewing',P,(4.55,-22.1,6.8),(-1.74,-10.85,3.45),35)
shot(38.96,'05F Vendor counter and tiny sister',P,(-6.4,-11.15,5.26),(.25,.17,2.77),36)
for i,o in enumerate(BBOX):
    if i!=0:
        # these actual carried/resolved bananas remain on ground; only first creek-adjacent bananas bob.
        target(o,frame(32.58+i*.04),(-13.0+1.63*i,-7.8+.57*i,.36),(3,-8,18*i))
        target(o,frame(34.71),(-13.06+1.61*i,-7.83+.57*i,.37),(4,-4,18*i))
for t  in (34.63,):fade_at(KAR,frame(t),False)
for v,x,y,z,pt,pd,e in [(34.63,-13.3,-7.2,-1.28,-24,38,67),(34.89,-12.75,-7.55,-.82,-20,32,67),
    (35.03,-11.93,-7.89,-.37,-14,32,67),(35.22,-10.81,-8.18,.19,-8,39,67),(35.38,-10.54,-8.36,0,2,42,67),
    (37.01,-8.85,-9.38,0,-4,18,67),(37.35,-8.84,-9.36,0,-3,29,67),(37.79,-8.81,-9.36,0,-3,13,67),
    (38.26,-8.81,-9.34,0,0,54,18),(39.94,-8.8,-9.33,0,1,55,18)]:
    CPOSE(KAR,frame(v),P,(x,y),pd,pt,la=-28 if v<35.2 else -19,ra=-43 if v<35.2 else -22,fl=8,hy=-6,ex=e,up=z)
for t in (35.18,):fade_at(bn,frame(t),False)
for v,la,ra,a0,h0,x0 in [(35.16,-36,-45,7,12,.18),(35.36,-25,-78,8,6,.18),(35.59,-26,-109,7,14,.18),
    (35.91,-25,-61,7,3,.17),(36.25,-26,-48,7,3,.18),(36.61,-25,-81,7,9,.20),(36.95,-25,-62,7,4,.18),
    (37.97,-26,-52,7,6,.18),(38.31,-26,-62,7,6,.18),(38.55,-27,-58,7,4,.18),(38.89,-26,-57,7,5,.18)]:
    f=frame(v);d(f,P,(x0,-10.99),-10,a0,left=la,right=ra,lroll=7,rroll=1,legs=(-78,-85),head=(h0,0,9),ex=24,ground=.19)
    target(bn,f,hand(D,'Right')+V((.12,-.36,.12)),(3,-34,30))
fade_at(bn,frame(38.91),True)
for v,x,y,up,st,ra in [(35.15,-3.20,-11.45,1.24,(37,46),-12),(35.65,-3.20,-11.45,1.24,(37,46),-13),
    (36.63,-3.20,-11.46,1.24,(36,45),-14),(37.96,-3.20,-11.45,1.24,(37,46),-24),
    (38.30,-3.22,-11.46,1.24,(35,43),-21),(38.45,-3.65,-11.99,1.60,(22,-11),-33),(38.63,-4.02,-12.13,0,(12,-19),-34),
    (38.92,-4.72,-12.6,0,(3,-9),-28)]:
    CPOSE(SIS,frame(v),P,(x,y),-8,la=-13,ra=ra,hx=3,up=up,ll=st[0],rl=st[1],ex=52)
fade_at(sgn,frame(35.1),True)
fade_at(SELL,frame(38.94),False)
B6=import_model(models['banana'],'Same visible purchase banana',None,1.03,'efc845')
fade_at(B6,1,True);fade_at(B6,frame(38.95),False);fade_at(B6,frame(40.01),True)
d(frame(39.92),P,(.18,-10.99),-10,7,left=-26,right=-57,legs=(-78,-85),head=(7,0,9),ex=24,ground=.19)
for v,l0,l1,e in [(38.94,-22,-42,24),(39.13,-22,-69,24),(39.39,-19,-79,24),(39.54,-17,-50,24),(39.84,-22,-42,24),(40.04,-22,-39,24)]:
    f=frame(v)
    CPOSE(SELL,f,P,(.66,.55),-85,la=l0,ra=l1,hy=-6,hx=7,ex=e)
    CPOSE(SIS,f,P,(-1.38,.30),87,la=-18,ra=-56 if v>39.11 else -28,hy=1,hx=-19,ex=128 if v>39.44 else 52)
    ob=SELL if v<39.47 else SIS
    target(B6,f,hand(ob,'Right')+V((.20,-.09,.10)),(0,-10 if v<39.47 else -55,7))
fade_at(SIS,frame(40.04),True)
fade_at(SELL,frame(40.04),True)

# S06: repeat confrontation, cause then reaction, looming quiet ending.
shot(40.04,'06A Karen swings back to bench',P,(-4.6,-21.0,7.8),(-4.8,-10.37,3.9),31,(40.95,(-4.4,-20.8,7.2),(-4.43,-10.5,3.9)))
shot(40.97,'06B Eye-level reverse and failed taunt',P,(-2.43,-22.2,6.40),(-2.13,-10.9,4.37),33)
shot(42.60,'06C Contact and inability to budge him',P,(-2.1,-19.8,6.46),(-1.94,-11.04,4.20),33)
shot(43.58,'06D Contained shocked wrist reaction',P,(-3.57,-19.0,6.55),(-3.91,-11.31,3.3),45)
shot(44.29,'06E Low reverse gives father scale',P,(-2.63,-19.1,3.1),(-.44,-10.69,5.05),32,(45.30,(-2.07,-19.0,3.4),(-.52,-10.7,5.58)))
shot(45.33,'06F Actual shadow covers Karen',P,(-2.65,-23.3,9.45),(-2.30,-11.00,4.63),32)
shot(46.84,'06G Redhead gives final deadpan',P,(-.33,-25.2,6.85),(-.32,-11.88,5.05),38,(48.57,(-.31,-24.83,6.75),(-.27,-11.88,5.08)))
for v,x,y,yaw,l0,l1,f0,ex in [
    (40.04,-7.32,-9.51,61,-18,-49,4,134),(40.36,-6.47,-10.22,61,-27,-40,8,18),(40.70,-5.73,-10.80,73,-28,-53,8,18),
    (40.99,-5.06,-11.05,83,-31,-66,8,18),(41.24,-4.92,-11.20,84,-33,-62,8,18),(41.70,-4.79,-11.31,89,-36,-78,8,18),
    (42.14,-4.66,-11.34,88,-36,-67,7,18),(42.60,-4.40,-11.35,89,-22,-42,8,18),(42.91,-4.16,-11.36,92,-24,-91,8,18),
    (43.23,-3.97,-11.34,92,-22,-105,8,18),(43.41,-4.16,-11.34,89,-33,-88,9,102),(43.63,-4.40,-11.39,89,-21,-78,17,87),
    (44.04,-4.48,-11.42,87,-36,-72,15,87),(44.37,-4.48,-11.42,88,-36,-73,13,102),
    (44.70,-4.48,-11.43,86,-34,-72,11,102),(45.17,-4.47,-11.43,84,-35,-67,9,102),
    (46.62,-4.47,-11.42,86,-37,-73,9,102),(47.02,-4.45,-11.43,87,-34,-69,11,102),(48.56,-4.48,-11.45,88,-35,-71,11,102),
]:
    CPOSE(KAR,frame(v),P,(x,y),yaw,la=l0,ra=l1,fl=f0,hy=-6,hx=11 if v<43.58 else -15,ex=(102 if ex==134 else ex),ll=7 if v<40.7 else 0,rl=-9 if v<40.7 else 0)
punch=E('Story hand-contact cue')
for t0 in (43.24,):
    S.frame_set(frame(t0));pos(punch,frame(t0),hand(KAR,'Right'))
for v,x,y,yw,pt,l0,l1,ld,rd,hx,em in [
    (40.04,.18,-10.99,-10,7,-26,-59,-78,-85,7,24),(41.03,.16,-10.99,-16,7,-27,-70,-78,-85,7,24),
    (41.49,.16,-10.99,-22,7,-25,-77,-78,-85,8,24),(42.57,.18,-10.99,-20,7,-24,-73,-78,-85,8,24),
    (43.16,.18,-10.99,-22,7,-24,-73,-78,-85,8,24),(43.32,.18,-10.99,-22,7,-24,-73,-78,-85,8,24),
    (43.58,.18,-10.99,-22,7,-24,-73,-78,-85,8,24),(44.23,.18,-10.99,-22,7,-24,-72,-78,-85,8,24),
    (44.48,.19,-11.32,-22,10,-36,-64,-52,-58,2,24),(44.68,.19,-11.61,-23,9,-29,-59,-28,-32,-1,24),
    (45.03,.18,-11.82,-24,5,-23,-36,-5,-10,12,24),(45.32,.18,-11.86,-24,0,-10,-22,-1,-3,18,24),
    (45.72,.18,-11.86,-27,0,-7,-10,0,0,21,24),(46.68,.18,-11.86,-26,0,-9,-18,0,0,20,24),
    (46.98,.18,-11.86,-19,1,-50,-59,0,0,14,24),(47.6,.18,-11.86,-16,1,-47,-58,0,0,17,5),
    (48.57,.18,-11.86,-17,1,-47,-58,0,0,17,5)]:
    d(frame(v),P,(x,y),yw,pt,left=l0,right=l1,lroll=8 if v<46.68 else 25,rroll=-12 if v<46.68 else -25,
      legs=(ld,rd),head=(hx,2,-6),ex=em,ground=.14 if v<44.24 else 0)
for v,x,y,l0,l1,h0,ex in [(32.57,-2.8,-2.42,-45,-59,12,102),(34.62,-2.8,-2.42,-28,-31,7,20),
    (35.24,3.7,-10.2,-19,-26,4,24),(36.62,3.7,-10.2,-19,-23,3,24),(40.01,3.65,-10.41,-19,-23,3,24),
    (42.60,2.94,-10.3,-21,-43,9,20),(43.32,2.98,-10.37,-36,-57,9,102),(44.28,2.95,-10.34,-14,-39,4,20),
    (45.32,2.94,-10.68,-21,-37,3,24),(46.80,2.92,-10.72,-19,-42,6,24),(46.84,.53,-13.02,-35,-43,1,24),
    (47.19,.50,-13.04,-30,-64,7,24),(47.61,.53,-13.04,-29,-38,5,24),(48.11,.53,-13.06,-27,-49,4,24),(48.57,.53,-13.06,-30,-34,4,24)]:
    CPOSE(R,frame(v),P,(x,y),-8,la=l0,ra=l1,fl=8,hy=h0,ex=ex)
# Tightly controlled nonspecific ending accent, without borrowing the inserted source footage.
glow=ring('Final tiny focus pop',relative(P,(.50,-13.04,4.0)),.84,.037,'fff1bd')
fade_at(glow,1,True);fade_at(glow,frame(48.29),False);fade_at(glow,frame(48.52),True)
for v,z,q in [(48.30,4.22,.25),(48.40,4.28,1.31),(48.51,4.29,1.71)]:
    pos(glow,frame(v),relative(P,(.49,-13.45,z)));glow.scale=(q,)*3;k(glow,frame(v),'scale')
for v in (32.62,34.26):target(TR,frame(v),(1.42,.66,6.8),(0,0,4))
target(TR,frame(35.22),(1.42,.66,0),(0,0,4))
target(TR,frame(37.22),(3.54,1.41,0),(0,0,4))
target(TR,frame(48.58),(3.54,1.41,0),(0,0,4))
for ob in S.objects:
    if ob.get('park_sun'):
        for t0,energy in [(1,0),(frame(148/30),0),(frame(149/30),2.4)]:
            ob.data.energy=energy;k(ob.data,t0,'energy')
# Constrain Dad's actual whole-mesh support through the home falls.
# Do not ground by ankles alone when back, arm or torso is physically lowest.
# Sample diagnostics against the same 3D supporting floor/rug; never use scale,
# rig distortion or simple AABB uplift in place of evaluated geometry.
floor_corrections=[]
if arg.act in ('full','s01-home'):
    parts=[ob for ob in D.children_recursive if ob.type=='MESH']
    per_frame=[]
    for fi in range(1,frame(3.94)):
        S.frame_set(fi)
        de=b.context.evaluated_depsgraph_get()
        needed=0.0
        for ob in parts:
            ev=ob.evaluated_get(de);mesh=ev.to_mesh()
            try:
                n0=len(mesh.vertices);v=np.empty(n0*3,dtype=np.float32)
                mesh.vertices.foreach_get('co',v);v=v.reshape(n0,3)
                m0=np.asarray(ev.matrix_world,dtype=np.float64)
                z=v[:,0]*m0[2,0]+v[:,1]*m0[2,1]+v[:,2]*m0[2,2]+m0[2,3]
                floor=.027 if frame(53/30)<=fi<frame(84/30) else .006
                if fi>=frame(84/30):
                    x=v[:,0]*m0[0,0]+v[:,1]*m0[0,1]+v[:,2]*m0[0,2]+m0[0,3]-L.location.x
                    y=v[:,0]*m0[1,0]+v[:,1]*m0[1,1]+v[:,2]*m0[1,2]+m0[1,3]-L.location.y
                    onrug=(np.abs(x)<4.50)&(y>-.75)&(y<5.75)
                    floor=np.where(onrug,.071,.006)
                needed=max(needed,float(np.max(floor-z)))
            finally:ev.to_mesh_clear()
        old=D.location.copy()
        if needed>.0001:floor_corrections.append([fi,round(needed,7)])
        per_frame.append((fi,old,needed))
    # Register complete raw sampled motion first so keys cannot influence subsequent
    # evaluation during the measurement pass. Restore exact original x/y.
    for fi,old,q in per_frame:
        D.location=old+V((0,0,q))
        k(D,fi,'location')
S['native_home_actual_floor_clearance_delta']=json.dumps(floor_corrections)
if arg.act in ('full','s01-home'):
    # Place the existing licensed brush on the actual stone lip, not through it.
    # Only the rest/approach frames are corrected; actual grasp travel is unchanged.
    binfo=[]
    for fi in range(frame(53/30),frame(58/30)):
        S.frame_set(fi)
        brush.location=relative(BT,(.33,.56,3.605))
        b.context.view_layer.update();dep=b.context.evaluated_depsgraph_get()
        need=0
        for ob in (z for z in brush.children_recursive if z.type=='MESH'):
            ev=ob.evaluated_get(dep);me=ev.to_mesh()
            try:
                pts=np.empty(len(me.vertices)*3,dtype=np.float32);me.vertices.foreach_get('co',pts)
                pos3=pts.reshape(-1,3)
                m0=np.asarray(ev.matrix_world,dtype=np.float64)
                q=pos3@m0[:3,:3].T+m0[:3,3]
                in_lip=(q[:,0]>=BT.location.x+.94)&(q[:,0]<=BT.location.x+1.56)&(q[:,1]>=BT.location.y-.60)&(q[:,1]<=BT.location.y+2.60)
                if np.any(in_lip):need=max(need,3.573-float(q[in_lip,2].min()))
            finally:ev.to_mesh_clear()
        binfo.append((fi,brush.location.copy(),need))
    for fi,old,q in binfo:
        pos(brush,fi,old+V((0,0,q)))
    S['native_basin_toothbrush_rest_clearance_delta']=json.dumps([[f,round(q,6)] for f,old,q in binfo if q>0])
# Constrain important semantic props to the actual evaluated hand throughout
# source-observed holds, not just disconnected sampled keyframes.
fridge_hit=[];fridge_unreachable=[]
readable_approach=[]
S.frame_set(1);b.context.view_layer.update()
baseline_approach=hand(D,'Right')-(FH.matrix_world@V((-.232,-.091,-.225)))
for fi in range(1,8):
    S.frame_set(fi);b.context.view_layer.update()
    ext=FH.matrix_world@V((-.232,-.091,-.225))
    q=(fi-1)/7
    near=ext+baseline_approach*(.42*(1-(3*q*q-2*q*q*q)))
    success=exact_palm_target(D,'Right',near,(-.261,.270,-.027))
    if success:
        for n0 in ('Right Arm','Right Hand'):k(D.pose.bones[n0],fi,'rotation_quaternion')
        readable_approach.append([fi,round((hand(D,'Right')-ext).length,7)])
    else:raise ValueError(('Source opening palm reachable at 0–6',fi))
S['source_opening_readable_credible_palm_approach']=json.dumps(readable_approach)
for i in range(frame(.23),frame(1.20)+1):
    S.frame_set(i);b.context.view_layer.update()
    # Exterior of the real lower grip, not its occluding interior center.
    target_handle=FH.matrix_world@V((-.232,-.091,-.225))
    if exact_palm_target(D,'Right',target_handle,(-.261,.270,-.027)):
        for n0 in ('Right Arm','Right Hand'):
            k(D.pose.bones[n0],i,'rotation_quaternion')
        fridge_hit.append(i)
    else:fridge_unreachable.append(i)
# After the actual hold releases, recoil is a cuff/forearm arc away from the
# freezer plane, not an arm teleport or an exemption for solid penetration.
# Keep native shoulder-to-palm radial length and solve only rotations.
post_release=[]
for i in range(frame(1.233),frame(1.44)+1):
    S.frame_set(i);b.context.view_layer.update()
    shoulder=(D.matrix_world@D.pose.bones['Right Arm'].matrix).translation
    current=hand(D,'Right')
    direct=current-shoulder
    x0=min(current.x,-1.75)-shoulder.x
    # Deliberate tiny outside arc while preserving the intentional upward sweep.
    y0=direct.y-.17
    yz=math.hypot(y0,direct.z)
    target0=shoulder+V((x0,y0,direct.z))*1
    if yz>1e-5 and abs(x0)<direct.length-.001:
        qscale=math.sqrt(direct.length**2-x0*x0)/yz
        target0=shoulder+V((x0,y0*qscale,direct.z*qscale))
    solved=exact_palm_target(D,'Right',target0,(-.261,.270,-.027))
    if solved:
        for n0 in ('Right Arm','Right Hand'):k(D.pose.bones[n0],i,'rotation_quaternion')
    post_release.append([i,solved,round(float(hand(D,'Right').x),6)])
S['actual_right_palm_free_release_arc']=json.dumps(post_release)
# The opening chart is physically lifted above the worried face; we raise
# only the native left wrist through the actor's reachable annulus and taper
# back into the existing backward-fall pose before the source fall witness.
sign_weak_load=[]; raw_sign_palm=[]
for fi in range(frame(84/30),frame(3.28)+1):
    S.frame_set(fi);b.context.view_layer.update()
    arm=D.pose.bones['Left Arm'];wrist=D.pose.bones['Left Hand']
    raw_sign_palm.append((fi,hand(D,'Left'),arm.rotation_quaternion.copy(),wrist.rotation_quaternion.copy()))
for fi,pose,armq,wristq in raw_sign_palm:
    S.frame_set(fi)
    ti=(fi-1)/30
    w=1-min(1,max(0,(ti-3.095)/.185));w=w*w*(3-2*w)
    arm=D.pose.bones['Left Arm'];wrist=D.pose.bones['Left Hand']
    arm.rotation_quaternion=armq;wrist.rotation_quaternion=wristq
    b.context.view_layer.update()
    wanted=V((L.location.x-1.39,L.location.y-3.25,6.55))
    move=pose.lerp(wanted,w)
    # Keep the leading board corner inside the view during the 4-frame wobble.
    cen=(ti-3.106)/.19
    if 0<cen<1: move.x+=.51*math.sin(math.pi*cen)**2
    shoulder=(D.matrix_world@arm.matrix).translation;wr=(D.matrix_world@wrist.matrix).translation
    p=(wr-shoulder).length;q=(hand(D,'Left')-wr).length
    direction=move-shoulder
    allowed=min(p+q-.04,max(abs(p-q)+.04,direction.length))
    if w>0.00001:
        move=shoulder+direction.normalized()*allowed
        yes=exact_palm_target(D,'Left',move,(.261,.270,-.027))
    else:yes=True
    if yes:
        k(arm,fi,'rotation_quaternion');k(wrist,fi,'rotation_quaternion')
    sign_weak_load.append([fi,yes,list(hand(D,'Left'))])
assert all(x[1] for x in sign_weak_load),sign_weak_load
S['actual_weak_sign_high_owned_palm']=json.dumps(sign_weak_load)
for holder,t0,t1 in [(D,84/30,97/30),(D,149/30,7.50),(D,7.54,9.90),(D,14.02,20.32),(SIS,20.34,24.53),(SIS,29.30,32.49)]:
    for fi in range(frame(t0),frame(t1)+1):
        S.frame_set(fi)
        pos(sgn,fi,hand(holder,'Left'))
S['native_board_free_after_left_palm_last_97']=json.dumps(s01_release_sign(sgn,D,hand))
# Map the actual authored brush-handle cross-section into the physical palm.
# One smooth constrained motion starts from the real rim, strains, then sets
# the brush down. Targets are fixed authored reach on the actual ceramic lip.
bath_brush_contacts=[]
if arg.act in ('full','s01-home'):
    authored=[(o/30,t) for o,t in [(53,(-.46,.61,4.11)),(55,(-.31,.65,3.96)),
              (57,(-.15,.66,3.80)),(58,(-.10,.66,3.74)),(60,(-.01,.62,3.96)),
              (63,(.04,.57,4.17)),(74,(.04,.57,4.19)),(78,(.01,.60,3.98)),(83,(-.10,.65,3.68))]]
    def authored_bath_pose(i):
        ts=(i-1)/30
        for (a,x),(b,y) in zip(authored,authored[1:]):
            if ts<=b:
                o=min(1,max(0,(ts-a)/(b-a)));o=o*o*(3-2*o)
                return V(x).lerp(V(y),o)
        return V(authored[-1][-1])
    for fi in range(frame(53/30),frame(83/30)+1):
        S.frame_set(fi);b.context.view_layer.update()
        aim0=relative(BT,authored_bath_pose(fi))
        solved=exact_palm_target(D,'Right',aim0,(-.261,.270,-.027))
        if solved:
            for n0 in ('Right Arm','Right Hand'):k(D.pose.bones[n0],fi,'rotation_quaternion')
        h=hand(D,'Right');rot=brush.rotation_quaternion.copy()
        grip=V((-.243,.030,-.017))*(1.46/.87)
        if fi>=frame(58/30):pos(brush,fi,h-rot@grip)
        bath_brush_contacts.append([fi,solved,list(h)])
    assert all(r0[1] for r0 in bath_brush_contacts),bath_brush_contacts
S['actual_bath_brush_contact_path']=json.dumps(bath_brush_contacts)
for fi in range(frame(17.25),frame(20.31)+1):
    S.frame_set(fi);h=hand(D,'Right');pos(brush,fi,h+V((-.02,-.30,.03)))
S['fridge_palm_exact_verified_frames']=fridge_hit
S['fridge_palm_unreachable_frames_pending']=fridge_unreachable
setlines(S.objects)
if arg.act=='s01-home':
    actual_step_contact=door_feet(R)
    routed=[R,b.data.objects['Redhead Left Leg'],b.data.objects['Redhead Right Leg']]
    setlines(routed)
    nudge_integer_transfers(R,actual_step_contact)
    setlines(routed)
    keep_doorstance_between_frames(R,actual_step_contact)
    setlines(routed)
# MISC must cut, not pass through unapproved intermediate faces while interpolation runs.
for ob in ACTORS:
    for fc in ob.animation_data.action.fcurves:
        if fc.data_path=='["canonical_misc"]':
            for q in fc.keyframe_points:q.interpolation='CONSTANT'
S.frame_start=1;S.frame_end=1458
if arg.act=='full':
    S.camera=SHOTS[0][2]; S.frame_set(1)
else:
    acts=json.loads((HERE/'source-story.json').read_text())['acts']
    a0=next(x for x in acts if x['id']==arg.act)
    first,last=(q+1 for q in a0['output_ordinals'])
    # Everything kept is authored natively; other disjoint room worlds are farther
    # than every kept camera's clip range, so not useful to this act's physical compute.
    groups=(P,) if arg.act=='s01-home' else (K,BT,L)
    retired=set()
    def outside(cam,vertices):
        uv=[world_to_camera_view(S,cam,q) for q in vertices]
        if all(q.z<=cam.data.clip_start for q in uv) or all(q.z>=cam.data.clip_end for q in uv):return True
        return all(q.z>0 for q in uv) and (
            all(q.x<-.035 for q in uv) or all(q.x>1.035 for q in uv) or
            all(q.y<-.035 for q in uv) or all(q.y>1.035 for q in uv))
    frame_cameras=[(f0,c) for f0,_,c,g in SHOTS if first<=f0<=last]
    frame_checks=[]
    for j0,(f0,c) in enumerate(frame_cameras):
        end=frame_cameras[j0+1][0]-1 if j0+1<len(frame_cameras) else last
        frame_checks.extend((k0,c) for k0 in sorted({f0,(f0+end)//2,end}))
    pruning=[]
    for g0 in groups:
        cand=[ob for ob in g0.children_recursive if ob.type=='MESH']
        first_conflict=None
        for k0,c in frame_checks:
            S.frame_set(k0)
            for ob in cand:
                if ob.hide_render:continue
                if not outside(c,[ob.matrix_world@V(v) for v in ob.bound_box]):
                    first_conflict=(k0,ob.name)
                    break
            if first_conflict:break
        pruning.append({'attempted':g0.name,'native_frame_checks':len(frame_checks),'conservative_bound_conflict':first_conflict})
        if not first_conflict:retired.update((g0,*g0.children_recursive))
    room_active=(arg.act=='s01-home')
    if room_active:retired.update(o for o in S.objects if o.get('park_sun'))
    licensed_kept={
        's01-home':{brush,sgn},'s02-park':{brush,sgn,ball},'s03-baby':{sgn},'s04-bananas':{sgn,TR,bn,*BBOX},
        's05-pond-bench':{TR,bn,B6,*BBOX},'s06-payoff':{TR},
    }[arg.act]
    for ob in (sgn,brush,ball,bn,TR,B6,*BBOX):
        if ob not in licensed_kept:retired.update((ob,*ob.children_recursive))
    removed_camera_names={c.name for f0,name,c,g in SHOTS if f0<first or f0>last}
    retired.update(o for o in S.objects if o.name in removed_camera_names)
    for m in list(S.timeline_markers):
        if not first<=m.frame<=last:S.timeline_markers.remove(m)
    S.camera=next(cam for f0,name,cam,g in SHOTS if f0==first)
    assert S.camera not in retired
    flat=[(f0,n,c,g) for f0,n,c,g in SHOTS if first<=f0<=last]
    # Lists used for the post-save index no longer retain removed datablocks.
    SHOTS=flat
    for ob in tuple(retired):
        if ob.name in b.data.objects:b.data.objects.remove(ob,do_unlink=True)
    S.frame_start=first;S.frame_end=last;S.frame_set(first)
    S['exact_existing_source_output_ordinal_range']=a0['output_ordinals']
    S['no_out_of_scope_geometry_reason']=json.dumps(pruning)
# Owner-approved bright cartoon adaptation. Only anchored S01 art shading;
# use the existing separately built canonical unmodified cast witness.
if arg.act=='s01-home':
    from cartoon_light import apply_owner_bright_cartoon
    apply_owner_bright_cartoon(S)
arg.output.parent.mkdir(parents=True,exist_ok=True)
b.context.preferences.filepaths.save_version=0
pack_stage_data()
b.ops.wm.save_as_mainfile(filepath=str(arg.output.resolve()),compress=True)
index={"asset":"EP01 Strength", "stage":arg.stage,"status":"AUTHORING_NOT_QA_APPROVED","metadata_only":True,
       "blender":b.app.version_string,"production_scene_scope":arg.act,"native_frame_range":[S.frame_start,S.frame_end],"output_frame_count":1458, "native_resolution":[1080,1920],"native_fps":"30/1",
       "source_timing_public_safe":{"fps":"60/1","picture_seconds":"243/5","native_source_frames":2916,
                                     "mapping":"ordinal out n → source presentation ordinal 2n"},
       "shot_cameras":[{"native_frame":f,"camera":name,"set":g.name} for f,name,o,g in SHOTS],
       "literal_actor_roles":[o['family_actor_id'] for o in ACTORS],
       "actual_start_misc_selector_by_actor":{o['family_actor_id']:int(o["canonical_misc"]) for o in ACTORS},
       "morph_is_locked_to_authored_weakened_arm_shape_only":True,
       "technical_gates_unclaimed":["actual evaluated physical review", "current GitHub provider lease", "independent stage QA"],
       "cast_source_references":{"lead":"TCH-REDHEAD canonical replacement","father":"Owner-approved Slipper-E canonical Tank rig and restored original auburn Pal; temporary weak arm shape is the explicit story beat, no bone modifications."},
       "never_upload_raw_native_or_original":True}
arg.output.with_suffix('.index.json').write_text(json.dumps(index,indent=2)+'\n')
print('Native authoring only:', len(SHOTS),'different camera beats;',len(list(S.objects)),'objects;',arg.output)
