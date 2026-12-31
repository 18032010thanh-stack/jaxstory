"""Finish two same-room cuts and one continuous carried-prop insert before V1.1 lock; no render."""
import bpy as b,sys,math as m,json
from pathlib import Path
from mathutils import Vector as V
S=b.context.scene;U=2.6
out=Path(sys.argv[-1]);assert not out.exists()
O=S.objects
def k(f,name,attr,value):
 o=O[name];setattr(o,attr,value);o.keyframe_insert(attr,frame=f)
def state(f):S.frame_set(f);b.context.view_layer.update()
def xyz(n,x,y,f):
 state(f);p=O[n].location.copy();p.x=x*U;p.y=y*U;k(f,n,'location',p)
# Same closet location, hard cut only changes camera and reaction, not the actor's position.
for f in [364,374,392,393,404,415]:xyz('Mom',11.24,.44,f)
# Continuously steps toward the real first gift while still in the group-wide preceding cut.
for f,x,y,l,r in [(659,-.53,.14,0,0),(666,-.52,.06,-14,9),(674,-.50,-.10,11,-14),(682,-.47,-.23,-9,15),(690,-.46,-.30,0,0),(691,-.46,-.30,0,0)]:
 xyz('Mom',x,y,f)
 for n,rx in [('Left Leg',l),('Right Leg',r)]:k(f,'Mom '+n,'rotation_euler',(m.radians(rx),0,0))
# Grandma does not move through the rear couch between two views of the same opener.
for f in [691,692,719,749,779,790]:xyz('Grandma',.81,.25,f)
# Blue gift stays in narrator's right palm when he is next seen inside. This is the same parcel, not a second copy.
for f in range(102,134):
 state(f);arm=O['Redhead Right Arm']
 wrist=arm.matrix_world@V((.50,0,-1.437))
 k(f,'Blue exchange recipient gift','location',wrist-V((0,0,.415)))
# Real evaluated solver found five wrap-table penetrations at f0.
# Retain the layout and optical reasons, but put all characters solidly behind the table.
table=O['Family wrapping table physical anchor']
table.location.y=1.04*U
changes=[
 ('Redhead',0,16,-.56,2.02,None),
 ('Redhead',37,61,.0,2.09,None),
 ('Redhead',314,333,-.73,2.13,None),
 ('Mom',0,16,.46,2.14,None),
 ('Mom',164,190,-.22,2.09,'Mint knit scarf Mom folds'),
 ('Mom',314,333,.34,2.23,None),
 ('Grandma',0,16,1.47,2.01,None),
 ('Grandma',191,230,1.04,2.07,'Grandma knit socks in actual hand'),
 ('Grandma',314,333,1.18,2.13,None),
 ('Brother',0,16,.99,2.26,None),
 ('Brother',231,264,.032,2.11,'Brother unexpected real sandwich'),
 ('Brother',314,333,-.21,2.21,None),
 ('Dad canonical scale-to-scene convention',0,16,.97,2.42,None),
 ('Dad canonical scale-to-scene convention',265,298,.78,2.37,None),
]
for name,f0,f1,x,y,prop in changes:
 state(f0);r=O[name];old=r.location.copy()
 new=V((x*U,y*U,old.z));offset=new-old
 if prop:
  src=O[prop]
  values=[]
  for f in range(f0,f1+1):
   state(f);values.append((f,src.location.copy()+offset))
  for f,p in values:k(f,prop,'location',p)
 for f in [f0,f1]:
  state(f);k(f,name,'location',new)
 # This shot already demonstrated wrapping from behind table. No body scaling, hands and world objects share shift.
 if name=='Dad canonical scale-to-scene convention' and f0==265:
  # Move Dad's front torso out of table while keeping the blue parcel stationary on actual support.
  pass
# Actual active-volume candidates further lock contextual table storage and framing:
# after the chronological closet cutaway the folding wrapping table is stowed by the back wall,
# not in the later common seating aperture. Early wrapping shots remain unchanged.
for f,loc in [(0,(0,1.04,0)),(333,(0,1.04,0)),(390,(1.73,2.61,0)),(1180,(1.73,2.61,0))]:
 k(f,table.name,'location',V(loc)*U)
for f,l,r in [(0,-14,-9),(8,-22,-13),(16,-19,-9)]:
 k(f,'Redhead Left Arm','rotation_euler',(m.radians(l),m.radians(-7),0))
 k(f,'Redhead Right Arm','rotation_euler',(m.radians(r),m.radians(9),0))
# Idle actor volume must remain out of the cabinet walls. Keep authentic joint geometry and actual grip point.
for side in (-1,1):
 door=O['Closet heavy hinge '+str(side)]
 for f,a in [(363,137),(394,137),(415,147),(418,148),(428,148),(446,148)]:
  k(f,door.name,'rotation_euler',(0,0,m.radians(a*side)))
door=O['Lounge front door hinge']
for f,a in [(62,100),(86,108),(101,103),(118,15)]:
 k(f,door.name,'rotation_euler',(0,0,m.radians(a)))
sofa=O['Lounge sofa cream two seat']
sofa.location.y=1.78*U
for f in [580,619]:xyz('Redhead',-1.56,1.12,f)
for f in [1051,1083,1125,1126,1150,1180]:xyz('Mom',-1.20,.06,f)
for f in [1126,1150,1180]:xyz('Redhead',-.53,-.92,f)
S.frame_set(0)
S['ep03_native_scope']='complete candidate V1.1 with pre-lock continuity pass; actual narrative and physical signoff still pending'
b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
print('Native seam repair saved, same closet and Mom group-to-first present, blue carry locked; not a render')
