import bpy as b,numpy as np,json,sys,math,hashlib
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
S=b.context.scene;O=b.data.objects;R=O['Redhead'];D=O['Fridge lower heavy steel door']
L=['Left','Right']
def geo(o,d):
 w=o.evaluated_get(d);m=w.to_mesh()
 try:return [w.matrix_world@q.co for q in m.vertices],[p.vertices[:] for p in m.polygons]
 finally:w.to_mesh_clear()
def T(g):return BVHTree.FromPolygons(*g)
prev={};h={}
st={x['ordinal']:x for x in json.loads(S['native_source_step_physical_stance_vertex'])}
for k in range(118*4,148*4+1):
 i,q=divmod(k,4);S.frame_set(i+1,subframe=q/4);d=b.context.evaluated_depsgraph_get()
 x={}
 gg={n:geo(O['Redhead | '+n+' Leg'],d) for n in L}
 for side in L:
  a=O['Redhead '+side+' Leg'];rot=a.rotation_quaternion.copy()
  gg0=gg[side][0];low=min(t.z for t in gg0)
  vv=[[j,t] for j,t in enumerate(gg0) if t.z<=low+.004]
  med=np.median([t[:2] for j,t in vv],axis=0)
  x[side]={'z':low,'angle_delta_degrees':None,'actual_low_index':[j for j,t in vv],'toe_centroid':med.tolist()}
  if not q and side in prev:
   c=rot.rotation_difference(prev[side]);angle=min(c.angle,abs(2*math.pi-c.angle))
   x[side]['angle_delta_degrees']=math.degrees(angle)
  if not q:prev[side]=rot
 if not q and i in st:
  n=st[i]['planted'];a=O['Redhead '+n+' Leg'];e=V(st[i]['expected_true_anchor']);loc=V(st[i]['native_vertex_local'])
  x['world_anchored']=n;x['actual_native_marker_residual']=(a.matrix_world@loc-e).length
 x['right_sleeve_through_solid_door']=len(T(geo(O['Redhead | Right Arm'],d)).overlap(T(geo(D,d)))) if i<132 else 0
 # Authored proximal rig sockets may touch; query exact native leg/leg surface
 # intersections to flag new shoe crossings for review.
 x['actual_leg_pair_intersections']=len(T(gg['Left']).overlap(T(gg['Right'])))
 h[str(i+q/4)]=x
Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps({'native_sha':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'rows':h},indent=2)+'\n')
for i in range(121,140):
 x=h[str(float(i))]
 print(i,*[(n,round(x[n]['z'],4),round(x[n]['angle_delta_degrees'],2),x[n]['actual_low_index']) for n in L],x.get('world_anchored'),x.get('actual_native_marker_residual'),x['actual_leg_pair_intersections'])
print('door overlaps',[(k,v['right_sleeve_through_solid_door']) for k,v in h.items() if v['right_sleeve_through_solid_door']])
print('lower overlap',[(k,v['actual_leg_pair_intersections']) for k,v in h.items() if v['actual_leg_pair_intersections'] and 123<=float(k)<137])
