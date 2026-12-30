"""Blender physical opening check, actual evaluated actor geometry/structure."""
from pathlib import Path
import argparse,json,os,sys
import bpy as b
from mathutils.bvhtree import BVHTree
p=argparse.ArgumentParser();p.add_argument('--run',type=Path);p.add_argument('--out',type=Path);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
R=a.run.resolve();B=R/'merged';src=B/'opening_scene1_supportfix.py';os.environ.update(json.loads((R/'env_local.json').read_text()));os.environ['SL01_OUT']=str(a.out.resolve().parent/'guard_diagnostic')
sys.argv=['blender','--','motion']
g={'__file__':str(src),'__name__':'V2_physics_only'}
exec(compile(src.read_text().split("\nif __name__=='__main__':",1)[0],str(src),'exec'),g)
g['d']['holdpars'](json.loads((B/'audit/palmfit_J_selected.json').read_text())['params'])
def verts(o):
 d=o.evaluated_get(b.context.evaluated_depsgraph_get()); m=d.to_mesh()
 vs=[d.matrix_world@v.co for v in m.vertices];fs=[tuple(p.vertices) for p in m.polygons];d.to_mesh_clear()
 return vs,fs
def tree(v,f):return BVHTree.FromPolygons(v,f,all_triangles=False,epsilon=1e-6)
stairs=[o for o in g['S'].objects if o.type=='MESH' and any(s in o.name.lower() for s in ('amber tread','step riser','upright rail','stair side','white rail','baluster','newel'))]
assert len(stairs)>=6
b.context.view_layer.update();struct={o.name:tree(*verts(o)) for o in stairs}
roles={r:{p:b.data.objects[r+' | '+p] for p in ('Left Leg','Right Leg','Torso','Left Arm','Right Arm','Head')} for r in ('Son','Mom')}
def overlap(v,f,targets=struct):
 tr=tree(v,f); rows=[]
 for n,q in targets.items():
  oo=tr.overlap(q)
  if oo:rows.append([n,len(oo)])
 return rows
rows=[]
for f in range(98):
 g['pose_floor'](f);g['camera_mode'](f);b.context.view_layer.update();obs={}
 for r,ps in roles.items():
  support=[];hits=[]
  for n,o in ps.items():
   v,poly=verts(o)
   if n.endswith('Leg'):support.append(min(x.z for x in v))
   hits.extend([n,*x] for x in overlap(v,poly))
  obs[r]={'min_foot_world_z':min(support),'both_foot_world_z':support,'stairs_intersections':hits}
 M=g['info'](f);rows.append({'f':f,'actor':obs,'prop_parent':M['carrier'],'palm_pin':M['palm_pin_error'],'support_ref_z':g['floorz']})
kn={'rows':rows,'stairs_tested':list(struct),'scene':'S01 V2 locked base, all 98 original states; only new staged non-contact head/free arm at source F54 separately compared','leg_overlap_rows':[[r['f'],k,x] for r in rows for k,a0 in r['actor'].items() for x in a0['stairs_intersections'] if x[0].endswith('Leg')]}
a.out.write_text(json.dumps(kn,indent=2)+'\n')
print('V2 actual stair leg triangle intersections',len(kn['leg_overlap_rows']),kn['leg_overlap_rows'][:10])
for r in roles:
 print(r,'maximum actual sole-floor contact error',max(abs(row['actor'][r]['min_foot_world_z']-row['support_ref_z']) for row in rows))
