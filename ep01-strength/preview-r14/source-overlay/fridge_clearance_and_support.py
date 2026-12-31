"""Actual shape and contact sanity from native target, no renders/approvals."""
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import bpy as b,sys,math,hashlib,json
S=b.context.scene;O=S.objects
D=O['DAD | R6'];FR=O['Actual two-door refrigerator'];H=O['Pal Hair | 63690008'];T=O['R6 | Head'];P=O['Fridge lower functional pull']
out=Path(sys.argv[sys.argv.index('--')+1:][-1]);rows=[]
def actual(ob,de):
  e=ob.evaluated_get(de);m=e.to_mesh()
  try:
   return [e.matrix_world@v.co for v in m.vertices],[list(p.vertices) for p in m.polygons]
  finally:e.to_mesh_clear()
def wt(ob,de):
 w,t=actual(ob,de);return BVHTree.FromPolygons(w,t,all_triangles=False)
def low(roots,de):
 vals=[]
 for ob in roots:
  w,t=actual(ob,de);vals.append([ob.name,min(q.z for q in w)])
 return min(vals,key=lambda x:x[1])
rs=[x for x in FR.children_recursive if x.type=='MESH' and 'Fridge' in x.name
    and 'pull' not in x.name.lower() and 'grip attachment' not in x.name.lower()]
arm_objs=[O['Right Arm | sculpt'],O['Right Hand | sculpt']]
for i in range(53):
 S.frame_set(i+1);de=b.context.evaluated_depsgraph_get();cam=S.camera
 grounding=low([x for x in D.children_recursive if x.type=='MESH'],de)
 w=wt(H,de);f=wt(T,de);a,h=map(lambda o:wt(o,de),arm_objs)
 forbidden=[];limb_forbidden=[]
 for ob in rs:
  tree=wt(ob,de)
  hv=len(tree.overlap(w));fv=len(tree.overlap(f))
  av=len(tree.overlap(a));hw=len(tree.overlap(h))
  if hv or fv:forbidden.append([ob.name,hv,fv])
  if av or hw:limb_forbidden.append([ob.name,av,hw])
 grip=D.matrix_world@D.pose.bones['Right Hand'].matrix@V((-.261,.27,-.027))
 target=P.matrix_world@V((-.232,-.091,-.225))
 rows.append({'o':i,'actual_lowest_body':grounding,'grip_gap':float((grip-target).length),
  'head_hair_vs_fridge_solids_forbidden':forbidden,'right_arm_hand_vs_nonhandle_fridge_solids_forbidden':limb_forbidden,
  'head_xyz':list(T.matrix_world.translation),'actor_root_xyz':list(D.matrix_world.translation),
  'actual_floor_of_each_leg_and_torso':{n:low([O[n]],de)[1] for n in ['Left Leg | sculpt','Right Leg | sculpt','Torso | sculpt']} if i in (36,37,47) else None,
  'actual_both_palms_height_above_head':[(D.matrix_world @ D.pose.bones[side+' Hand'].matrix @ V((.261 if side=='Left' else -.261,.270,-.027))).z-T.matrix_world.translation.z for side in ('Left','Right')] if i==47 else None})
# Exact quarter cadence around the chest/neck strain. A clean 30fps pose
# alone can conceal a real authored contact between neighboring keyframes.
head_subframe=[]
for sample in range(24*4,33*4+1):
 i,r=divmod(sample,4)
 S.frame_set(i+1,subframe=r/4);de=b.context.evaluated_depsgraph_get()
 h,v=wt(H,de),wt(T,de)
 bad=[]
 for ob in rs:
  tree=wt(ob,de);a0=len(tree.overlap(h));a1=len(tree.overlap(v))
  if a0 or a1:bad.append([ob.name,a0,a1])
 head_subframe.append({'ordinal':sample/4,'hair_or_face_against_solid_fridge':bad})
prov={'method':'real evaluated native mesh clearance and controlled limb target, not approval',
 'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'rows':rows,
 'opening_hair_clearance_quarter_subframes':head_subframe}
out.write_text(json.dumps(prov,indent=2)+'\n')
print('Fridge solid cross frames',[(x['o'],x['head_hair_vs_fridge_solids_forbidden']) for x in rows if x['head_hair_vs_fridge_solids_forbidden']])
print('Intended 30 grip max residual',max(x['grip_gap'] for x in rows[7:37]),'grip frames',[x['o'] for x in rows if x['grip_gap']<.025])
print('Whole-body real floor minimum',min(x['actual_lowest_body'][1] for x in rows),'fall ordinal47',rows[47],'release 37-40',[x['grip_gap'] for x in rows[37:41]])

print('Actual right wrist/arm vs non-handle fridge forbidden frames',[(x['o'],x['right_arm_hand_vs_nonhandle_fridge_solids_forbidden']) for x in rows if x['right_arm_hand_vs_nonhandle_fridge_solids_forbidden']])
print('Actual opening head hair extra quarter samples',len(head_subframe),'forbidden',[(x['ordinal'],x['hair_or_face_against_solid_fridge']) for x in head_subframe if x['hair_or_face_against_solid_fridge']])
if any(x['head_hair_vs_fridge_solids_forbidden'] or x['right_arm_hand_vs_nonhandle_fridge_solids_forbidden'] for x in rows) or any(x['hair_or_face_against_solid_fridge'] for x in head_subframe):raise SystemExit(8)
