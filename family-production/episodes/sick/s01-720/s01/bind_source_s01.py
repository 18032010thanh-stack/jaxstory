"""On an existing authored shot: preserve every current acting mesh/pose. Bind genuine shared cinematic materials and append only original source-absent roles hidden."""
import bpy as b,json,sys
from pathlib import Path
A=sys.argv[sys.argv.index('--')+1:];G,J,M=map(lambda x:Path(x).resolve(),A[:3]);sid=A[3];s=b.context.scene;rows=json.loads((G/'parts.json').read_text());on=json.loads(M.read_text());on=on.get('actors',on);missing=sorted(set(rows)-set(on));assert set(on)<=set(rows)
with b.data.libraries.load(str(G/'acting-bank.blend'),link=False) as (have,q):
 q.collections=['SICK-CAST/'+w for w in missing];q.materials=[n for n in have.materials if n.startswith('SICKmat/')]
mats={m.name:m for m in q.materials};added={}
for i,(w,col) in enumerate(zip(missing,q.collections)):
 s.collection.children.link(col);obs=list(col.all_objects);added[w]={o.get('sick_part'):o for o in obs};assert all(o.get('sick_role')==w for o in obs)
 for o in obs:o.hide_render=True;o.hide_viewport=True
 ob=added[w][next(r['key']for r in rows[w]if r['root'])];ob.location=(1200+30*i,1200,12)
def animate(ob,key,pts):
 for f,v in pts:ob[key]=float(v);ob.keyframe_insert(data_path='["'+key+'"]',frame=f)
 for fc in ob.animation_data.action.fcurves:
  if fc.data_path=='["'+key+'"]':
   for kp in fc.keyframe_points:kp.interpolation='CONSTANT'
bindings={};extras={}
for w,parts in rows.items():
 if w in on:
  live=[s.objects[n]for n in on[w]];used=set();dic={}
  for row in parts:
   n=row['source'];generic=n.split('.')[0]in ('Link','Face');candidate=[ob for ob in live if ob.name not in used and ((ob.name.split('.')[0]==n.split('.')[0]) if generic else ob.name==n)]
   if not candidate:raise RuntimeError('Source actor part absent: '+w+'/'+n)
   ob=sorted(candidate,key=lambda ob:ob.name)[0];used.add(ob.name);dic[row['key']]=ob
  extras[w]=[ob.name for ob in live if ob.name not in used];assert set(extras[w])<={'SICK twist stopper','SICK real fabric ice bag','SICK ice collar','SICK flushed nose'}
 else:dic=added[w]
 bindings[w]={}
 for row in parts:
  ob=dic[row['key']];bindings[w][row['key']]=ob.name
  if row['joint']:assert ob.rotation_mode=='XYZ',(w,ob.name,ob.rotation_mode)
  if ob.type!='MESH':continue
  assert len(ob.material_slots)==len(row['mats'])
  for i,n in enumerate(row['mats']):
   if n:ob.material_slots[i].link='OBJECT';ob.material_slots[i].material=mats[n]
  if w=='Mom' and row['source'] in [w+' | '+n for n in ['Torso','Right Arm','Left Arm','Right Leg','Left Leg']]:animate(ob,'sick_pajamas',[(1,0),(33,1)] if sid=='S01' else [(1,int(sid in ['S02','S03','S04']))])
  if row['source']==w+' | Head':
   for e in {'Mom':[1,98,102],'Redhead':[1,102,115],'Brother':[115],'Grandpa':[102]}.get(w,[]):
    pts=[(1,0)]
    if sid=='S05' and e==102:pts=[(1,0),(84,1)]
    elif sid=='S05' and w=='Redhead' and e==1:pts=[(1,0),(71,1),(84,0)]
    elif sid=='S01' and w=='Mom' and e==98:pts=[(1,0),(33,1)]
    elif sid=='S06' and w=='Redhead' and e==1:pts=[(1,0),(107,1),(133,0)]
    elif sid=='S06' and w=='Mom' and e==98:pts=[(1,0),(107,1),(161,0)]
    elif sid=='S02' and e==115:pts=[(1,0),(197,1)]
    elif sid=='S04' and w=='Mom' and e==1:pts=[(1,1),(93,0),(115,1)]
    animate(ob,'sick_face_'+str(e),pts)
s.render.resolution_x=720;s.render.resolution_y=1280;s.render.resolution_percentage=100;s.frame_set(1);b.context.preferences.filepaths.save_version=0;(J/'global-acting-registry.json').write_text(json.dumps({'bindings':bindings,'active':sorted(on),'inactive':missing,'attached_props':extras},sort_keys=True,indent=1));b.ops.wm.save_as_mainfile(filepath=str(J/'native.blend'),compress=True)
