"""Describe actual loaded objects for the official style collector. No approval/render."""
import bpy as b, sys, json, hashlib
from pathlib import Path
from mathutils import Vector as V
scene=b.context.scene; now=b.data.objects
actors={'Redhead':'Redhead','DadTank':'DAD | R6','BabySister':'BabySister','WindowMom':'WindowMom',
        'RespondingFirefighterA':'RespondingFirefighterA','RespondingFirefighterB':'RespondingFirefighterB',
        **{f'Commuter{i}':f'Commuter{i}' for i in range(3)}}
A={}; names=set(); probes=[]
for name,tab in actors.items():
 root=now[tab]
 out=[]
 for o in [root,*sorted(root.children_recursive,key=lambda v:v.name)]:
  names.add(o.name)
  emit={'object':o.name,'part_id':'root' if o==root else o.name}
  if o.type=='EMPTY' and (o==root or (' ' in o.name and any(o.name.endswith(x) for x in ('Torso','Head','Arm','Leg')))):
   rest={'type':o.type,'parent':o['native_parent_name_at_intake'],'matrix_basis':json.loads(o['native_rest_matrix_basis_json']),'rotation_mode_at_intake':o['native_rotation_mode_at_intake']}
   emit.update(native_joint=True,rest_id=hashlib.sha256(json.dumps(rest,sort_keys=True).encode()).hexdigest())
  if o.type=='MESH':
   n=o.name.lower(); default='wardrobe'
   if 'hair' in n:default='hair'
   elif n.endswith('| head'):default='face'
   elif 'plate' in n or (name=='DadTank' and any(x in n for x in ('arm |','hand |'))):default='skin'
   elif 'bump cap' in n:default='accessory'
   emit['material_roles']={str(i):default for i,q in enumerate(o.material_slots)}
   if 'leg' in n and all(x not in n for x in ('empty','ankle')):
    vv=[V(q) for q in o.bound_box];point=min(vv,key=lambda v:v.z)
    probes.append({'id':name+' '+o.name+' shell vertex','object':o.name,'local_point':list(point),'distance':3.0})
  out.append(emit)
 exists={x for q in out for x in q.get('material_roles',{}).values()}
 A[name]={'parts':out,'absent_regions':{x:'No discrete material slot for this region; head carries native skin underneath authorized face; not a claim of absent anatomy.' for x in ('skin','hair','face') if x not in exists}}
P={p:obj for p,obj in {
 'toy_red_firetruck':'P01 unique carry-size fire engine','toy_train':'P02 red and honey wooden engine',
 'teddy':'P03 withheld licensed teddy bear','full_firetruck':'P08 actual street fire pumper',
 'flight_payoff':'P09 full passenger-scale aircraft','first_pledge':'First claim sign','testing_excuse':'First gate sign',
 'train_pledge':'Second claim sign','sharing_grade':'Older brother sharing report','engineer_cap':'Unique removable engineer cap','testing_callback':'Repeated punchline sign'}.items() if obj in now}
names.update(P.values());cams=sorted(o.name for o in scene.objects if o.type=='CAMERA');names.update(cams)
def walk(o):
 while o:
  yield o
  o=o.parent
art={}
for o in scene.objects:
 if o.name in names:continue
 if o.type=='LIGHT':art[o.name]={'category':'light','collision_check':False};continue
 asset=next((x for x in walk(o) if 'asset_license' in x),None)
 if asset:
  art[o.name]={'category':'prop','collision_check':o.type=='MESH','asset_id':'licensed-'+asset['asset_sha256'][:12]}
 elif any(x.name in P.values() or x.name.startswith('Original walk-home steering wheel') for x in walk(o)):
  art[o.name]={'category':'prop','collision_check':o.type=='MESH','asset_id':'selfbuilt-props'}
 elif any(x.name.startswith('SET') for x in walk(o)):
  # Rigid sets, focal furniture and all actual walkable or contacted props remain BVH candidates.
  decorative=any(q in o.name for q in ('selvedge','paint','muntin','Pleated curtain','thin stripe','leaf masses','round leaf','grass rounded','siding reveal','decorative only','Friday collecting pile'))
  art[o.name]={'category':'set','collision_check':o.type=='MESH' and not decorative, 'asset_id':'selfbuilt-architecture'}
  if decorative and o.type=='MESH':
   art[o.name].update(camera_solid=True,noncontact_reason='Decorative-only pieces authored away from intended walk/contact paths; still evaluate camera solid and ray visibility.')
 else:
  raise SystemExit('Unclassified object: '+o.name)
p=Path(sys.argv[sys.argv.index('--')+1]);p.write_text(json.dumps({'actors':A,'art':art,'cameras':cams,'prop_anchors':P,'support_probes':probes},indent=2)+'\n')
print('Inventory actors/scene art/cameras/prop anchors',len(A),len(art),len(cams),len(P))
