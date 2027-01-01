from pathlib import Path
from mathutils import Vector as V
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
import bpy as b,json,hashlib,math,numpy as np
P=(Path(__import__('os').environ['FAMILY_EPISODE_WORK']).resolve()/'S01');s=b.context.scene
def mesh(n,d):
 e=s.objects[n].evaluated_get(d);m=e.to_mesh();ps=np.zeros(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',ps);a=np.array(e.matrix_world);vv=ps.reshape(-1,3)@a[:3,:3].T+a[:3,3];e.to_mesh_clear();return vv
def pp(n,d):
 o=s.objects[n].evaluated_get(d);z=[o.matrix_world@V(q) for q in o.bound_box];return V([sum(w[i] for w in z)/len(z)for i in range(3)])
r=[]
for i in range(1,192):
 s.frame_set(i);d=b.context.evaluated_depsgraph_get();feet=[float(mesh(n,d)[:,2].min()) for n in ['Left Leg | sculpt','Right Leg | sculpt','Redhead | Left Leg','Redhead | Right Leg']]
 body=None
 if i>=148:
  a=mesh('Left Arm | sculpt',d);v=mesh('Right Hand | sculpt',d);tree=KDTree(len(a))
  for j,q in enumerate(a):tree.insert(V(q),j)
  tree.balance();body=round(min(tree.find(V(q))[2] for q in v),5)
 r.append({'f':i,'sole_z':feet,'palm_opp_upperarm_min_vertex_distance':body,'active_camera':s.camera.name})
(P/'body-contact-all.json').write_text(json.dumps({'basis':'True evaluated vertices on actual native (including skinning); sole height and nearest mesh-vertex distance. Interpenetration, readability and perceived weight require separate diagnostics/actual image.','source_sha':hashlib.sha256((P/'native.blend').read_bytes()).hexdigest(),'rows':r},separators=(',',':')));print('body-contact range',[(min(row['sole_z'][j] for row in r),max(row['sole_z'][j] for row in r)) for j in range(4)],'161..191',min(row['palm_opp_upperarm_min_vertex_distance'] for row in r[161:]),max(row['palm_opp_upperarm_min_vertex_distance']for row in r[161:]))
