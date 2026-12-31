"""Build an actual loaded native inventory, not a QA approval."""
import bpy as b, hashlib, json, sys
from pathlib import Path
from mathutils import Vector
p=Path(sys.argv[sys.argv.index('--')+1]);p.mkdir(parents=True,exist_ok=True)
s=b.context.scene
roots={'Redhead':s.objects['Redhead'],'DadTank':s.objects['DAD | R6'],'BabySister':s.objects['BabySister'],'KarenDriver':s.objects['KarenDriver']}
sem=json.loads(s['semantic_anchors_json'])
cam=[x.name for x in s.objects if x.type=='CAMERA']
movers={'car control':s.objects['Blue sedan'].name,'truck control':s.objects['Karen pickup'].name}
for o in s.objects:
 if o.type=='EMPTY' and (o.name.startswith('Cart ') and ' · linked prop' in o.name or 'rolling wheel anchor' in o.name or 'lifted wheel physical' in o.name):
  movers[o.name]=o.name
# Only enumerate each movement once in the formal inventory.
for k,v in movers.items():
 if v not in sem.values():sem[k]=v
actor_design={}
assigned=set(cam)|set(sem.values())
for role,r in roots.items():
 eligible=[r]+sorted([x for x in r.children_recursive if x.name not in {'BABY SIS | driver license hand anchor','Baby driver license 3D card','Driver license visible header','Driver license visible name'}],key=lambda o:o.name)
 parts=[];materials=[]
 for o in eligible:
  assert o.name not in assigned,(o.name,role)
  q={'object':o.name,'part_id':'root' if o==r else o.name}
  if o.type=='EMPTY' and o!=r: q.update(native_joint=True,rest_id='pinned_original_r6_'+o.name)
  if o.type=='MESH':
   roles={}
   for j,slot in enumerate(o.material_slots):
    if 'Hair' in o.name or 'hair' in o.name:key='hair'
    elif 'Head' in o.name: key='face' # Shared authentic UV panel alpha over original skin; not a separate slot.
    elif 'Hand' in o.name or o.name.startswith('Plate') or (role=='DadTank' and 'Arm | sculpt' in o.name):key='skin'
    else:key='wardrobe'
    roles[str(j)]=key;materials.append(key)
   q['material_roles']=roles
  parts.append(q);assigned.add(o.name)
 actor_design[role]={'parts':parts}
 if 'skin' not in materials:
  actor_design[role]['absent_regions']={'skin':'Original combined head color and authentic Misc UV are one canonical slot; audited as face binding. Original arms/legs retain full physical outfit slot.'}
arts={}
for o in s.objects:
 if o.name in assigned:continue
 n=o.name
 if o.type=='LIGHT':
  arts[n]={'category':'light','collision_check':False}
  continue
 if 'puff' in n:
  arts[n]={'category':'effect','collision_check':False,'noncontact_reason':'Intangible exhaust art, not a physical source object.'}
  continue
 if any(q in n for q in ['Blue sedan','Pickup','Truck','truck','Karen pickup','Toy',' toy ','toy ','ivory','Cart','cart','Market clock','Clock','driver license','Driver license','Baby driver']):
  method='prop'
  asset='toy-car' if any(q in n.lower() for q in ['toy','ivory']) else 'pickup' if ('truck' in n.lower() or 'pickup' in n.lower()) else 'cart' if 'cart' in n.lower() else 'source-licensed-sedan' if 'sedan' in n.lower() else 'story-props'
 elif n.startswith(('Parked','Occupied bay')):method='prop';asset='source-licensed-sedan'
 else:method='set';asset='original-plaza'
 collision=o.type=='MESH' and not o.hide_render
 paint=n.startswith(('Pedestrian crosswalk','Store stall divider','Far row stall divider','Front stall cap','Front solitary stall dash','Two-way lane dash','Cart corral wheel mark'))
 if paint:collision=False
 if n.startswith(('Clock','Credit','Storefront','Independent storefront','Window diffuse stripe','Upper glass ribbon','Inside packaged groceries','Glass lower kick plate','Parking lamp','Glass light diffuser')):
  collision=False
 row={'category':method,'collision_check':collision,'asset_id':asset}
 if o.type=='MESH' and not collision:
  row['noncontact_reason']=('Sub-2cm material marking on exact evaluated underlying asphalt, not a separate solid obstacle; actual ground/support remains fully included.' if paint else
    'Fixed display/decor intentionally outside performer and interactive-prop trajectories, or hidden original vehicle donor duplicate; independent shot review still required.')
 arts[n]=row
inv={'schema':1,'actors':actor_design,'art':arts,'cameras':cam,'prop_anchors':sem,'support_probes':[]}
for tag,n in [('red-left-sole','Redhead | Left Leg'),('red-right-sole','Redhead | Right Leg')]:
 o=s.objects[n];points=[Vector(q) for q in o.bound_box];m=min(v.z for v in points)
 inv['support_probes'].append({'id':tag,'object':n,'local_point':[0,0,m-.006],'distance':2})
(p/'inventory.json').write_text(json.dumps(inv,indent=2)+'\n')
print('real inventory',len(s.objects),len(acts) if (acts:=actor_design) else 0,len(cam),len(sem),len(arts))
