import bpy as b,json,pathlib,sys
P=pathlib.Path.cwd();J=pathlib.Path(b.data.filepath).parent;S=b.context.scene
mem=json.loads((P/'s05-members.json').read_text());is_donor=J.name.startswith('S05-donor')
inv={'actors':{},'art':{},'cameras':[S.camera.name],'prop_anchors':{} if is_donor else mem['prop_anchors'],'support_probes':[]}
actor_names=set()
for w,names in mem['actors'].items():
 a={'parts':[],'absent_regions':{}};found=set()
 for name in names:
  o=S.objects[name];actor_names.add(name)
  pid='root' if name==w else name
  data={'part_id':pid,'object':name};material={}
  if o.name in [w+' '+x for x in ['Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg']]:
   data['native_joint']=True;data['rest_id']='R6-authentic-donor-'+o.name
  if o.type=='MESH':
   for idx,sl in enumerate(o.material_slots):
    if name==w+' | Head': region='face'
    elif 'hair' in name.lower() or 'fringe' in name.lower() or 'moustache' in name.lower() or 'mustache' in name.lower():region='hair'
    elif 'skin' in (sl.material.name.lower() if sl.material else ''):region='skin'
    elif name.startswith(w+' | '):region='wardrobe'
    else:region='accessory'
    found.add(region);material[str(idx)]=region
   data['material_roles']=material
  a['parts'].append(data)
 for field in ['skin','hair','face']:
  if field not in found:a['absent_regions'][field]='Combined skin matte is in the packed actual face texture and skin region is in the layered wardrobe shader; no independent sole skin slot on this canonical native actor.' if field=='skin' else 'No independent material on native donor; appearance remains in actual combined material.'
 a['parts'].sort(key=lambda x:x['part_id']);inv['actors'][w]=a
 for side in ('Left','Right'):
  o=S.objects.get(w+' | '+side+' Leg')
  if o and not is_donor:
   bt=min(v.co.z for v in o.data.vertices);inv['support_probes'].append({'id':w+side+'sole','object':o.name,'local_point':[0,0,bt],'distance':7})
for o in S.objects:
 if o.name in actor_names|set(inv['cameras'])|set(inv['prop_anchors'].values()):continue
 isprop=o.name.startswith(('germ ','cream felt','pink felt','family breakfast bowl','soup surface'))
 light=o.type=='LIGHT'
 cat='light' if light else 'prop' if isprop else 'set'
 env=o.name.startswith(('room subfloor','floorboard','green gallery','gallery skirting','passage floor','stair feature','stair riser','stair tread cap'))
 decor=o.name.startswith(('picture','art horizon','art hill','gallery frame','gallery mat','gallery image'))
 furn=o.name.startswith(('Seat cushion','chair frame','leg ','honey dining','table apron'))
 support=o.name.startswith(('Seat cushion','stair riser','stair tread cap','passage floor','room subfloor','floorboard','honey dining','green gallery','stair feature','chair frame','table apron')) 
 if isprop: aid='germ' if o.name.startswith('germ') else 'slipper' if 'felt' in o.name else 'bowl'
 elif light:aid='light'
 else:aid='room'
 collision=o.type=='MESH'
 inv['art'][o.name]=dict(category=cat,asset_id=aid,collision_check=collision)
if set(o.name for o in S.objects)!=(actor_names|set(inv['cameras'])|set(inv['prop_anchors'].values())|set(inv['art'])):raise ValueError('coverage')
(J/'inventory.json').write_text(json.dumps(inv,indent=1))
spec=dict(schema=1,workflow='stylized_stages',stage='V1.1',episode='SICK',scene='S05',attempt='try-14',backend='github-actions-ubuntu24-blender432-cycles-cpu',source_clock='source-clock.json',native_blend='native.blend',style_contract='contract.json',inventory='inventory.json',native_evidence='native.json',donor_snapshot='donor.json',story_lock='story.json',asset_ledger='assets.json',physical_review='physical.json',dependencies=['inventory.json','native.json','donor.json','story.json','contract.json','assets.json','physical.json','cinematic.json','source-camera-evidence.json','canonical-donors.json','whole-source-roles.json','redhead-outfit.json','dialogue-script-vi.txt','physical-evidence.json','authoring.py','geometry-evidence.json'],output_ordinals=([0,0] if is_donor else [907,1040]),blender_first_frame=1,resolution=[1080,1920],engine='CYCLES',execution_policy='github_actions_only',cinematic_plan='cinematic.json')
(J/'spec.json').write_text(json.dumps(spec,indent=2))
print('inventory objects',len(actor_names),len(inv['art']),'known camera',len(inv['cameras']))
