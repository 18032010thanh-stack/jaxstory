"""New, self-built DIBS layout + source-specific camera blocking only. Never invokes render.
May be reopened as a workfile; not a style-locked native, not a public payload."""
from pathlib import Path
import bpy, json, math
from mathutils import Vector
import os
P=Path(os.environ['JAX_DIBS_STAGE']); CODE=Path(__file__).resolve().parent
PLAN=json.loads((CODE/'camera-keys.json').read_text()); bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name="DIBS_prelock_private"; s.frame_start=1;s.frame_end=1083;s.render.fps=30;s.render.fps_base=1;s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100
s['production_status']='PRIVATE CAMERA AND SET BLOCKING ONLY; donor actors not attached; not eligible for render'
s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
def mat(n,rgb):
 m=bpy.data.materials.new(n);m.diffuse_color=(*rgb,1);return m
M={k:mat(k,c) for k,c in {'plaster':(.63,.75,.59),'wood':(.29,.135,.062),'rug':(.82,.72,.53),'sofa':(.45,.045,.04),'counter':(.38,.24,.14),'panel':(.18,.43,.53),'frame':(.94,.89,.78),'tile':(.76,.77,.72),'paving':(.38,.39,.4),'lawn':(.26,.48,.23),'home':(.27,.52,.70),'runner':(.06,.33,.53),'dark':(.09,.13,.15),'metal':(.5,.51,.52)}.items()}
def box(n,p,sz,role):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=n;o.dimensions=sz;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(M[role]); o['function']='original layout blocking, not final art';return o
def empty(n,p):
 o=bpy.data.objects.new(n,None);s.collection.objects.link(o);o.location=p;o.empty_display_size=.12;return o
# Same living room at night; no alias geography. Original topology: window spans + door void, no complete imported maps.
def room(prefix,X,style):
 box(prefix+'.Floor',[X,0,-.11],(8.5,7.6,.22),style);box(prefix+'.EastWall',[X+4.2,0,1.55],(.12,7.6,3.1),'plaster')
 for nm,(cx,w) in {'pierA':(-3.9,.65),'pierB':(-1.36,.4),'pierC':(2.82,2.75)}.items():box(prefix+'.North.'+nm,(X+cx,3.73,1.54),(w,.15,3.08),'plaster')
 box(prefix+'.BelowWindow',(X+.12,3.73,.53),(2.58,.15,1.06),'plaster');box(prefix+'.WindowLintel',(X+.12,3.73,2.85),(2.58,.15,.45),'plaster');box(prefix+'.DoorLintel',(X-2.56,3.73,2.81),(2.04,.15,.56),'plaster')
 for nm,cx in [('L',-1.13),('R',1.39),('M',.13)]:box(prefix+'.window'+nm,(X+cx,3.63,1.84),(.065,.12,1.55),'frame')
 box(prefix+'.Windowsill',(X+.13,3.58,1.06),(2.7,.30,.09),'frame')
room('Living',0,'wood');room('Kitchen',14,'tile');room('Bathroom',28,'tile')
box('Living.Rug',(0,.2,.018),(4.8,3.9,.036),'rug')
# Couch side kept upstage/left so doorway and sign/hand silhouette share reverse.
box('Living.SofaBase',(-2.10,1.52,.28),(2.42,.86,.50),'sofa');box('Living.SofaSeat',(-2.10,1.45,.58),(2.12,.70,.15),'sofa')
box('Living.SofaBack',(-2.10,1.95,.69),(2.42,.16,.77),'sofa')
for x in [-3.22,-.98]: box('Living.SofaArm', (x,1.51,.61),(.19,.91,.51),'sofa')
box('Living.TVBench',(3.2,.82,.39),(.64,1.83,.78),'wood');box('Living.Television',(3.2,.82,1.40),(.14,1.56,.91),'dark')
box('Kitchen.Counter',(14.1,1.02,.48),(3.72,.95,.96),'panel');box('Kitchen.Countertop',(14.1,1.02,.99),(3.8,1.03,.085),'counter')
box('Bath.Mat',(27.28,1.0,.016),(1.04,1.58,.032),'runner');box('Bath.JambLeft',(26.4,1.2,1.06),(.17,.17,2.12),'frame')
# Exterior not substituted for an interior: original façade, driveway, grass, background masses. Roof witness is a contact locator only, not a car model.
box('Drive.Lawn',(46,1,-.14),(18,11,.24),'lawn');box('Drive.PavedStrip',(42,1,-.03),(4.1,9,.12),'paving');box('Drive.Facade',(43.7,4.35,1.6),(8.2,.30,3.2),'home');box('Drive.Eave',(43.7,4.05,3.17),(8.53,.67,.21),'wood');box('Drive.Foundation',(43.7,4.12,.15),(8.35,.32,.31),'frame')
for x in [-2,1.6]:box('Drive.Window',(43.7+x,4.14,1.68),(1.4,.12,1.17),'dark')
for j,(x,y,z) in enumerate([(-2.1,1.43,.662),(.1,-.1,.037),(14.0,1.03,1.034),(41.9,1,1.50),(1.0,-.1,0)]): empty('STAGING_SUPPORT_'+str(j),(x,y,z))
for who in ['Redhead','YoungerBrother','MuscularDad','Mother','BabySister']:empty('CAST_BIND_NOT_DONOR.'+who,(0,0,0))
for pn in ['DadBoard','JaxBoard','Banana','CookiePlate','Remote','Car','Slipper','Trophy']:empty('PROP_BIND_'+pn,(0,0,0))
# (camera XYZ, POI XYZ, focal length mm, gentle rail displacement). One camera per true hard cut.
C=[
((-1,-5.9,1.6),(0,.75,1.12),33,.12),((.7,-3.65,1.54),(.15,1.05,1.53),49,.08),((-1.02,-4.2,1.33),(0,.72,1.35),40,.08),
((.2,-3.20,1.45),(.23,1.28,1.49),45,.07),((.32,-4.00,1.18),(-1.92,1.1,1.08),39,.10),((1.15,-3.44,1.35),(-1.8,.84,1.43),46,.11),
((.5,-4.55,1.0),(-1.82,.97,1.37),36,.15),((13.60,-1.88,1.25),(14.20,1.16,1.12),47,.09),((14.4,-2.3,1.42),(14.02,1.59,1.46),47,.08),
((28.4,-2.98,1.41),(27.10,1.29,1.35),39,.06),((-.8,-3.48,1.34),(-2.14,1.47,1.12),44,.08),((.18,-4.43,1.52),(-1.57,2.4,1.35),36,.14),
((-.18,-3.31,1.35),(-1.08,1.96,1.25),42,.09),((-.73,-3.2,1.32),(-2.05,1.43,1.31),46,.06),((-.42,-2.86,1.5),(-1.05,1.33,1.47),55,.06),
((.3,-3.8,1.58),(-1.72,2.36,1.45),42,.12),((-.36,-3.34,1.3),(-2.09,1.48,1.28),45,.08),((-.72,-3.53,1.3),(-2.28,1.46,1.32),42,.04),
((.30,-2.96,.67),(.12,.39,.43),49,.10),((.15,-2.40,.63),(.12,.42,.53),54,.10),((.67,-3.17,.89),(.10,.48,.86),42,.10),
((.65,-3.90,1.00),(-1.10,1.06,1.01),35,.08),((.83,-3.47,1.06),(-.87,.82,.92),37,.10),((-.07,.37,.91),(3.04,.73,1.15),44,.05),
((42.53,-2.94,1.72),(41.83,1.05,1.53),48,.07),((43.7,-4.27,1.29),(41.43,1.1,1.10),36,.09),((43.3,-4.19,1.41),(41.1,.8,1.35),40,.23),
((12.1,-3.12,1.45),(13.98,.48,1.49),37,.21),((.64,-4.38,1.29),(-.72,.8,1.38),37,.09),((-.56,-3.14,1.41),(-2.45,2.98,1.37),43,.12),
((-.16,-2.64,1.50),(-2.38,2.16,1.55),52,.08),((.7,-2.70,1.84),(-.99,.91,1.81),45,.07),((.18,-4.29,1.45),(-1.64,1.8,1.56),36,.08),
((.28,-2.48,1.73),(-1.02,.84,1.82),48,.06),((.39,-4.77,1.17),(-.95,1.02,1.46),37,.08),((-.24,-3.79,1.53),(.28,.14,1.47),45,.12),
((-.12,-4.24,1.46),(.18,.2,1.45),40,.09),((55,-3.3,1.41),(55,.1,1.48),38,0)]
assert len(C)==len(PLAN['camera_shots'])
for i,((p,t,l,rail),row) in enumerate(zip(C,PLAN['camera_shots'])):
 d=bpy.data.cameras.new(row['shot']);d.lens=l;d.sensor_fit='HORIZONTAL';d.sensor_width=36.;d.clip_start=.055;d.clip_end=70
 o=bpy.data.objects.new(f"C{i+1:02}_{row['shot']}",d);s.collection.objects.link(o)
 def pose(v,t,frame):
  o.location=v;o.rotation_euler=(Vector(t)-Vector(v)).to_track_quat('-Z','Y').to_euler();o.keyframe_insert('location',frame=frame);o.keyframe_insert('rotation_euler',frame=frame)
 a,b=row['output_range'];v0=Vector(p);t=Vector(t);v1=v0+(t-v0).normalized()*rail
 pose(v0,t,a+1);pose(v1,t,b+1);m=s.timeline_markers.new(f"{row['scene']}::{row['shot']}",frame=a+1);m.camera=o
 for fc in o.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
 if i==0:s.camera=o
s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(P/'geography.blend'),compress=True)
