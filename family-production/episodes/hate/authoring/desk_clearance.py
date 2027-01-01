"""S01 casualties are verbal. Dad holds his hands OFF the keyboard during the opening."""
from pathlib import Path
import bpy as b,json,os,numpy as np
from mathutils import Vector as V
p=Path(os.environ['FAMILY_EPISODE_WORK']).resolve()/'S01';s=b.context.scene;iv=json.load(open(p/'inventory.json'));dy=-1.72
for nm,row in iv['art'].items():
 o=s.objects[nm]
 if row['asset_id']=='workdesk' or nm.startswith('Profile line '):o.location.y+=dy
for n in ['Tracked monitor','Tracked anonymous-profile','Tracked keyboard']:s.objects[n].location.y+=dy
cam=s.objects['A02 unknown sender insert']
for fc in cam.animation_data.action.fcurves:
 if fc.data_path=='location' and fc.array_index==1:
  for k in fc.keyframe_points:k.co[1]+=dy;k.handle_left[1]+=dy;k.handle_right[1]+=dy
def worldmesh(o):
 m=o.to_mesh();v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);mat=np.array(o.matrix_world);a=v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3];o.to_mesh_clear();return a
res=[];s.frame_set(1)
ev=s.objects['Right Leg | sculpt'].evaluated_get(b.context.evaluated_depsgraph_get());a=worldmesh(ev);zmin=int(a[:,2].argmin());wn=V(a[zmin]);wn.z-=.00022
o=s.objects['Right Leg | sculpt'];nx=o.matrix_world.inverted()@wn
for pr in iv['support_probes']:
 if pr['id']=='dad-r':pr['local_point']=list(nx)
(p/'inventory.json').write_text(json.dumps(iv,indent=1))
table=['Desk actual desktop','Kenney monitor','Kenney keyboard']+[n for n in iv['art'] if n.startswith('Desk support') or n.startswith('Side desk stretcher')]
for f in range(1,192):
 s.frame_set(f);dg=b.context.evaluated_depsgraph_get();tbl=max((s.objects[n].evaluated_get(dg).matrix_world@V(t)).y for n in table for t in s.objects[n].evaluated_get(dg).bound_box)
 hands=min(float(worldmesh(s.objects[n].evaluated_get(dg))[:,1].min())for n in ['Left Arm | sculpt','Right Arm | sculpt','Left Hand | sculpt','Right Hand | sculpt'])
 o=s.objects['Right Leg | sculpt'].evaluated_get(dg);start=o.matrix_world@nx;hit=s.ray_cast(dg,start,V((0,0,-1)),distance=1)
 assert hands>tbl+.1 and hit[0] and hit[4].name=='Oak floor under family',(f,hands,tbl,hit[4]);res.append([f,hands-tbl,(start-hit[1]).length,hit[4].name])
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(p/'native.blend'),compress=True,relative_remap=False)
(p/'desk-clearance.json').write_text(json.dumps({'method':'All actual native arm/hand vertices against furthest point of every desk component. Positive Y separation proves the hand cannot cut through these items. Dad sole support origin in the measured submillimeter air gap at the real lowest sole vertex.', 'table_shift':dy,'all_frames':res},separators=(',',':')))
