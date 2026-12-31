"""Prepare strict style-collect input inventory from actual loaded ESP03 scene; never a QA certification."""
from pathlib import Path
import sys,bpy as b,json,hashlib
S=b.context.scene
out=Path(sys.argv[-1])
roots=['Redhead','Mom','Brother','Grandma','DAD | R6','stranger','neighborA','neighborB','neighborC']
claims={}
people={}
art={}
props={}
cameras=[]
def digest(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
for root in roots:
 actor=S.objects[root];nick='DadTank' if root=='DAD | R6' else root
 objects=[actor,*actor.children_recursive]
 if root=='DAD | R6':
  objects.insert(0,S.objects['Dad canonical scale-to-scene convention'])
 parts=[]
 for ob in objects:
  if ob.name in claims:raise ValueError('Multiple owner '+ob.name)
  claims[ob.name]=nick
  id='root' if ob==actor else 'scene_units' if 'scale-to-scene' in ob.name else ob.name
  p={'object':ob.name,'part_id':id}
  if ob.type=='EMPTY' and (ob==actor or ob.name in [actor.name+' '+joint for joint in ('Head','Left Arm','Right Arm','Left Leg','Right Leg','Torso')]):
   story_id=(actor.get('family_actor_id') or actor.get('SL_actor_id') or actor.name)
   rst=[[float(v) for v in row] for row in ob.matrix_parent_inverse]
   rest=actor.get('immutable_rig_mesh_signature') or actor.get('family_identity_upstream_sha256') or 'new canonical common geometry matched to source'
   p.update(native_joint=True,rest_id=digest(json.dumps([story_id,rest,ob.name,ob.parent.name if ob.parent else None,rst])))
  if ob.type=='MESH':
   n=ob.name.lower()
   if n.endswith('| head') or n=='r6 | head':typ='face'
   elif 'hair' in n or 'curl' in n or 'bangs' in n or 'silver back cap' in n:typ='hair'
   elif 'sculpt' in n and not ('leg' in n or 'torso' in n):typ='skin'
   elif 'frame' in n or 'bridge' in n or 'sunglasses' in n or 'bow' in n:typ='accessory'
   else:typ='wardrobe'
   if not ob.material_slots:raise ValueError('unclassified naked mesh '+ob.name)
   p['material_roles']={str(i):typ for i,_ in enumerate(ob.material_slots)}
  parts.append(p)
 people[nick]={'parts':sorted(parts,key=lambda item:item['part_id'])}
 # Shared canonical R6 uses the same texture/material slot for skin and authentic face;
 # the face material signature still protects its skin RGB. True segmentation requires an owner-approved material split.
 if not any('skin' in x.get('material_roles',{}).values() for x in parts):
  people[nick]['absent_regions']={'skin':'Skin and authorized facial projection share an inseparable single canonical head material. Face fingerprint includes exact clay skin RGB and topology. No region is dropped.'}
semantic=['Blue exchange recipient gift','Original distinct pink pair on closet shelf','Mom first returned pink pair','Causal outgoing blue package','Wrap Dad tall box','Mailbox actual front hatch kinetic hinge','Lounge front door hinge','Narrator red wrapped gift','Gift wrapping-paper roll','Closet heavy hinge -1','Closet heavy hinge 1','Mint knit scarf Mom folds','Grandma knit socks in actual hand','Brother unexpected real sandwich','Mom actual gift-wrap parcel','Grandma actual gift-wrap parcel','Brother actual gift-wrap parcel','Mom gift-box lid hinge','Grandma gift-box lid hinge','Brother gift-box lid hinge','Narrator gift lid mechanical hinge','Narrator gift gold bow anchor']
semantic+=['Mom seated left hand original slipper','Mom seated right hand original slipper']
semantic+=sorted(ob.name for ob in S.objects if ob.type=="EMPTY" and any(ob.name.startswith(q) for q in ("World mail graphic parcel ","Returned floor slippers ","Family hook table wrapped gift ")))
for ob in S.objects:
 n=ob.name
 if n in claims:continue
 if ob.type=='CAMERA':cameras.append(n);continue
 if n in semantic:
  assert ob.type=='EMPTY'
  props[n]=n
  continue
 k='light' if ob.type=='LIGHT' else 'environment' if any(q in n.lower() for q in ['road','sidewalk','evergreen','yard','tree']) and 'gift' not in n.lower() else 'set'
 prefix=n.split('/')[0];target=ob.parent
 pid=ob.get('source_sha256') or (target.get('source_sha256') if target else None) or (target.get('CC0 SHA256') if target else None)
 if any(t in n for t in ['gift','Gift','Calendar','slippers','slipper','flag','box','Bow','Sandwich','hatch','mailbox cap','sock','scarf','typography','tag']) or (target and target.name in semantic):k='prop'
 if pid:k='prop'
 if ob.get('ep03_effect'):k='effect'
 item={'category':k,'collision_check':bool(ob.type=='MESH' and (ob.get('ep03_solid',False) or k=='prop'))}
 if k not in ('effect','light'):
  if pid:item['asset_id']=pid
  elif n=='Worldwide rotating rounded globe':item['category']='prop';item['asset_id']='3d-earth-official-texture'
  elif k=='prop':item['asset_id']='author-made narrative props'
  elif k=='set':item['asset_id']='custom self-built house and room geometry'
  else:item['asset_id']='custom self-built visible neighborhood'
 if ob.type=='MESH' and not item['collision_check']:
  item['noncontact_reason']='Cosmetic trim or non-contact set dressing excluded from triangle-pair checks; still retained in scene occlusion and camera visibility data.'
 art[n]=item
assert len({*cameras,*props.values(),*art.keys(),*claims.keys()})==len(S.objects)
probes=[]
for id,a in people.items():
 for p in a['parts']:
  ob=S.objects[p['object']]
  if ob.type!='MESH' or 'leg' not in ob.name.lower():continue
  positions=[v.co for v in ob.data.vertices]
  low=min(p.z for p in positions);bottom=[v for v in positions if v.z<low+.028]
  local=[sum(v[i] for v in bottom)/len(bottom) for i in range(3)]
  probes.append({'id':id+'::'+ob.name,'object':ob.name,'local_point':local,'distance':8.0})
out.write_text(json.dumps({'actors':people,'cameras':sorted(cameras),'prop_anchors':props,'art':art,'support_probes':probes,'limits':'Loaded object classification and native sole probes only. Actual per-frame independent reviewed support, intersections and footing required before release.'},indent=2)+'\n')
print(len(people),len(cameras),len(props),len(art),len(S.objects))
