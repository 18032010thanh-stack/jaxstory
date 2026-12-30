"""Exact current final source bounded court camera+one stock Mom arm. Reuse
only independently hashed same actual other object geometry/material/world;
validate actual changed palm distal body/other arms, real source camera/native
and source push/whip subframes. No geometry/rig changes or proxy support."""
import bpy as b,json,sys,math
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
W=Path(__file__).resolve().parent;sys.path.insert(0,str(W));from guard import world_polygon,mesh_identity,inside;from s05_cached_guard import RigidNativeGuard
D=Path(sys.argv[sys.argv.index('--')+1]);D.mkdir(parents=True,exist_ok=True);S=b.context.scene;P=b.data.objects;S.frame_set(1);b.context.view_layer.update();changed=[1574,1575,1576,*range(1742,1790)]
roles={r:P[r]for r in ['Lead','Mom']+[f'Applicant {i}'for i in range(1,7)]};ids={r:u['story_role_id']for r,u in roles.items()};parts=['Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg'];reg=json.load(open(W.parent/'cast/registry.json'))['identities'];rigs={r:mesh_identity(o,[(P[r+' '+n],P[r+' | '+n])for n in parts])for r,o in roles.items()};assert all(rigs[r]==reg[ids[r]]['rig_sha256']for r in roles);assert not [o.name for o in S.objects if o.library];assert not [i.name for i in b.data.images if i.users and i.source=='FILE'and not i.packed_file]
solids=[o for o in S.objects if o.type=='MESH'and o.name.startswith(('West wall','Overhead door infill','Window top infill','Window under infill','Window right infill','Warm ceiling','White door lintel','Recessed white door','Outer white door jamb','Inner white door jamb','Red stained oak','SC07 own window wall','SC07 cream side wall','SC07 far cream witness wall','SC07 witness window white','SC03 Back cream wall','SC05 built adjoining cream wall','Built solid table top','Blue cloth / hanging front','Blue cloth / left side','Blue cloth / right side','Own red padded swivel chair back','Sofa hardwood base','Sofa tall frame','SC07 bookcase upright','SC07 bookcase shelf','SC07 bookcase rear wood','SC07 black lamp base','SC07 slim black lamp pole','SC07 warm lamp shade','SC09 own exterior tree trunk','SC09 own exterior window foliage','S03 real orange pot','S03 own right window wall','S03 own white window vertical rail','S03 real white window horizontal rail','SC03 physically conforming center thigh cushion','SC07 own source window exterior foliage','Picket','Fence rail','Built out-facing adjacent house wall','S06 own joined cream wall infill','S06 own physical window invitation paper'))];cam=S.camera;M=P['Mom | Left Arm'];torso=P['Mom | Torso'];R=P['Mom | Right Arm'];geom=RigidNativeGuard();env=[];cross=[];own=[];distal=[];camera=[];sub=[];pts=[v.co.copy()for v in M.data.vertices];lo=[min(v[k]for v in pts)for k in range(3)];hi=[max(v[k]for v in pts)for k in range(3)]
def body_rows():return [(ids[r],o)for r,u in roles.items()for o in u.children_recursive if o.type=='MESH'and not o.hide_render and not o.name.startswith(('PD_Gavel_','S04 real held Polaroid','PD_PHONE_','S05 cyan','S05 restrained'))]
def camera_test(de,b,f,n,ls):
 pt=cam.matrix_world.translation
 for o in solids+[o for i,o in b]:
  q=geom.state(o,de);bb=q[3]
  if bb and all(a+.003<pt[i]<z-.003 for i,(a,z)in enumerate(bb))and geom.closed(q)and inside(geom.tree(q),pt):ls.append(dict(f=f,subframe=n,object=o.name))
for f in changed:
 S.frame_set(f-1486);b.context.view_layer.update();de=b.context.evaluated_depsgraph_get();body=body_rows();camera_test(de,body,f,0,camera)
 if f>=1752:
  arm=[('Mom stock left palm',M)];env+=geom.scene(de,arm,solids,f);cross+=geom.scene(de,arm,[o for i,o in body if i!=ids['Mom']],f);head=[o for i,o in body if i==ids['Mom']and (' | Head'in o.name or 'Identical approved head'in o.name or 'hair'in o.name.lower())];own+=geom.scene(de,arm,head+[R],f)
  v,p=world_polygon(torso,de);T=BVHTree.FromPolygons(v,p)
  for t in (.58,.74,.90,.98):
   zt=hi[2]+(lo[2]-hi[2])*t
   for x in (lo[0]+.025,(lo[0]+hi[0])/2,hi[0]-.025):
    for y in (lo[1]+.025,(lo[1]+hi[1])/2,hi[1]-.025):
     if inside(T,M.matrix_world@V((x,y,zt))):distal.append(dict(f=f,section=t))
# Respect hard source F1574 reverse: no false interpolation across cut.
for f in (1574,1575,1576,*range(1770,1777)):
 for k in range(1,12):
  S.frame_set(f-1486,subframe=k/12);b.context.view_layer.update();camera_test(b.context.evaluated_depsgraph_get(),body_rows(),f,k/12,sub)
report=dict(native_count=303,actual_changed_native=changed,environment=env,cross_role=cross,own_arms_heads=own,actual_distal_palm_torso_inside=distal,camera_inside=camera,source_actual_push_and_whip_subframe_camera=sub,rigs=rigs);(D/'court_final_scope_native.json').write_text(json.dumps(report,indent=2)+'\n');print('S06 actual F verified revised scope',len(changed),[(k,len(report[k]))for k in ('environment','cross_role','own_arms_heads','actual_distal_palm_torso_inside','camera_inside','source_actual_push_and_whip_subframe_camera')],distal[:5],camera[:5],sub[:5],flush=True);assert not any([env,cross,own,distal,camera,sub])
