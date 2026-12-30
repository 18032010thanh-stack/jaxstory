"""Only source son hair silhouette and soft worn-jacket patches. Stock head,
rig, joints, actor scale, true Misc, poses/camera, actual source prop intact.
E4 original hair geometry retained as source donor; cosmetic vertices only."""
import bpy as b,sys,json,math
from pathlib import Path
from mathutils import Vector as V
W=Path(__file__).resolve().parent;sys.path[:0]=[str(W),str(W/'cast_lock')];from wardrobe_E import texture_object,strand,PALETTES
from guard import mesh_identity
P=b.data.objects
def apply():
 S=b.context.scene;lead=P.get('Lead')
 if lead is None:return {}
 N=['Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg'];before=mesh_identity(lead,[(P['Lead '+n],P['Lead | '+n]) for n in N]);D=W/'scenes/wardrobe/revision_E4_son_refine'
 for n in N[1:]:
  zone='torso' if n=='Torso' else 'arm' if 'Arm' in n else 'legs';texture_object(P['Lead | '+n],D/f'SON_{zone}_X.png')
 moved=[]
 for o in lead.children_recursive:
  if o.type!='MESH' or not any(x in o.name for x in ('Lead hair / rounded curtains cap','Lead hair / curved curtain strand','Lead hair / outer flyaway')):continue
  o.data=o.data.copy();name=o.name
  # Broad at source crown, tapered/shorter along front cheek. Original rig
  # and head attached, only removable cosmetic geometry deformed to fit.
  for v in o.data.vertices:
   x,y,z=v.co
   high=max(0,min(1,(z-.36)/.52));v.co.x=x*(1+.12*high)
   if 'rounded curtains cap' in name:
    # Front-side lower cap flaps are pulled back/up to expose source cheeks;
    # back hair/nape geometry remains at source accepted silhouette.
    side=max(0,min(1,(abs(x)-.28)/.40));front=max(0,min(1,(-y-.13)/.45));low=max(0,min(1,(.34-z)/.65))
    v.co.z+=.195*side*front*low;v.co.y+=.036*side*front*low
   elif 'curved curtain strand' in name:
    try:i=int(name.rsplit(':',1)[1])
    except:i=0
    w=max(0,min(1,(.36-z)/.72));outer=max(0,min(1,(i-2)/5))
    v.co.z+=(.115+.24*outer)*w;v.co.x+=(1 if x>0 else -1)*.04*outer*w;v.co.y+=.045*outer*w
   elif 'outer flyaway' in name:
    w=max(0,min(1,(.35-z)/.6));v.co.z+=.13*w
  o.data.update();moved.append(o.name)
 R=mesh_identity(lead,[(P['Lead '+n],P['Lead | '+n]) for n in N]);assert R==before
 b.context.view_layer.update()
 return dict(role='PD_SON_JUDGE',original_rig_sha256=before,new_rig_sha256=R,original_body_head_joints_unchanged=True,changed_only_crown_side_curves_and_material=moved,material='source-linked authored sparse soft black worn patches, exact E4 zipper')
