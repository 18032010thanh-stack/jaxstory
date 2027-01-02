"""Register every actual native part/scene object; protect true original donor regions and real rest joints. S06 stage assets have no downloaded furniture, no scene map."""
import bpy as b,sys,json
from pathlib import Path
A=sys.argv[sys.argv.index('--')+1:];G,J=map(lambda s:Path(s).resolve(),A[:2]);sid=A[2];neutral=sid=='neutral';S=b.context.scene;P=json.loads((G/'parts.json').read_text());owns=set();holder={w:{r['key']:r['name']for r in a}for w,a in P.items()} if neutral else json.loads((J/'global-acting-registry.json').read_text())['bindings'];inv={'actors':{},'art':{},'cameras':[S.camera.name],'prop_anchors':{},'support_probes':[]}
for w,rows in P.items():
 regions=set();parts=[]
 for r in rows:
  ob=S.objects[holder[w][r['key']]];owns.add(ob.name);part={'part_id':'root' if r['root'] else r['key'],'object':ob.name}
  if r['joint']:part.update(native_joint=True,rest_id='R6-authentic-donor-'+r['key'])
  if ob.type=='MESH':part['material_roles']={str(i):f for i,f in enumerate(r['regions'])};regions.update(r['regions'])
  parts.append(part)
 inv['actors'][w]={'parts':sorted(parts,key=lambda x:x['part_id']),'absent_regions':{k:'Original material combines this region with adjoining native part; no standalone '+k+' slot.' for k in ['hair','face','skin']if k not in regions}}
 if not neutral and w in json.loads((J/'global-acting-registry.json').read_text())['active']:
  for side in ['Right','Left']:
   ob=S.objects.get(w+' | '+side+' Leg') if w!='Dad' else S.objects.get(side+' Leg | sculpt')
   if ob:inv['support_probes'].append({'id':w+side+'sole','object':ob.name,'local_point':[0,0,min(v.co.z for v in ob.data.vertices)],'distance':7})
if not neutral:
 if sid!='S01':raise ValueError('Explicit S01 native only')
 inv['prop_anchors']={'reaction':'SICK original callback germ','shoe':'Same pink slipper grip','thermometer':'Thermometer acting grip','pillow':'Dad cotton pillow grip','feathers':'Pillow released down','linen':'folded sickbed linen custody'}
 for n in inv['prop_anchors'].values():assert S.objects[n].type=='EMPTY',n
for ob in S.objects:
 n=ob.name;low=n.lower()
 if n in owns|set(inv['cameras'])|set(inv['prop_anchors'].values()):continue
 if neutral:raise ValueError('Unexpected non-actor in neutral: '+n)
 if ob.type=='LIGHT':cat,aid='light','light'
 elif any(k in low for k in ('thermometer','mercury')):cat,aid='prop','thermometer'
 elif any(k in low for k in ('germ','spike','pupil')):cat,aid='prop','reaction'
 elif any(k in low for k in ('slipper','felt sole','pink upper','cream sole')):cat,aid='prop','shoe'
 elif any(k in low for k in ('cotton pillow','pillow corner','pillow hem','duvet pillow')):cat,aid='prop','pillow'
 elif any(k in low for k in ('folded linen','folded fabric')):cat,aid='prop','linen'
 elif any(k in low for k in ('feather','fallen down')):cat,aid='prop','feathers'
 elif any(k in low for k in ('ice collar','ice bag','twist stopper','flushed nose')):cat,aid='prop','icepack'
 else:cat,aid='set','room'
 inv['art'][n]={'category':cat,'asset_id':aid,'collision_check':ob.type=='MESH'}
(J/'inventory.json').write_text(json.dumps(inv,sort_keys=True,indent=1))
