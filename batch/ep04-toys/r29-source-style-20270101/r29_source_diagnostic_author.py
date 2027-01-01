"""One exact source-style diagnostic: acknowledged R26 whole D/F issues remain.
Correct C genuine board raise and both-foot placement; fix E real Dad support while
preserving exact two prop relative matrices; apply physical source style to same
source-time camera and strict actors. Not full motion repaired or authorized.
No render, no raw source/rig public.
"""
import sys,json,time,hashlib,math
from pathlib import Path
import bpy as b
from mathutils import Vector as V,Quaternion as Q
from bpy_extras.object_utils import world_to_camera_view as PJ
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
import r29_pledge_true_cause as C
import r29_c_both_feet as G
import r29_e_both_feet_preserve_custody as E
import r29_source_like_materials as A
def frozen_authored_camera():
    raw=(here/'r29-C-pinned-camera-plan.json').read_bytes(); plan=json.loads(raw)
    assert plan['source_sha256']=='bec65d22c3fa37d9287e748764ccd1527f938602351d0ecd555df628fea14e4b' and [x['f'] for x in plan['rows']]==list(range(45,92))
    assert all(row['lens']==58.0 for row in plan['rows'])
    prev=None
    for row in plan['rows']:
        f=row['f'];C.frame(f);eye=V(row['actual_camera_world']);q=Q(row['actual_camera_q'])
        if prev:
            assert (eye-prev[0]).length<.18 and math.degrees(2*math.acos(min(1.,abs(q.dot(prev[1]))/(q.magnitude*prev[1].magnitude))))<2.75
        C.k(C.C,'location',f,eye);C.k(C.C,'rotation_quaternion',f,q);prev=(eye,q)
    C.C.data.lens=58.0
    if C.C.data.animation_data:
        for fc in C.C.data.animation_data.action.fcurves:
            if fc.data_path=='lens':
                for k in fc.keyframe_points:
                    if 45<=k.co.x<=91:k.co.y=58.0
                fc.update()
    C.lin(C.C,{'location','rotation_quaternion'},45,91)
    rows=[]
    for r in plan['rows']:
        f=r['f'];C.frame(f);cam=C.S.camera
        assert cam==C.C and abs(cam.data.lens-58.0)<1e-5
        vals={}
        for x in (C.board,C.H,C.BH,C.RH,C.T):
            q=[PJ(C.S,cam,p)for p in C.bb(x)]
            vals[x.name]=[min(v.x for v in q),max(v.x for v in q),min(v.y for v in q),max(v.y for v in q),min(v.z for v in q)]
        assert all(min(x[0],1-x[1],x[2],1-x[3],x[4])>=0 for name,x in vals.items()if name!=C.T.name)
        z=vals[C.board.name];t=vals[C.T.name]
        assert z[1]-z[0]>.423 and min(t[1],1)-max(t[0],0)>.125 and min(t[3],1)-max(t[2],0)>.095
        rows.append({'f':f,'actual_camera_world':list(cam.matrix_world.translation),'actual_camera_quaternion':list(cam.matrix_world.to_quaternion()),'actual_lens':cam.data.lens,'actual_projected_bounds':vals,'actual_board_width':z[1]-z[0]})
    return rows,hashlib.sha256(raw).hexdigest()

def apply(legacy):
 st=time.monotonic()
 c=C.source_motion();feet=G.correct()
 for row,foot in zip(c,feet):
  assert row['f']==foot['f'];C.frame(row['f'])
  row['both_actual_floor_sole_gaps']=foot['actual_ground_sole_gaps'];row['actual_palm_triangle_hits']=foot['palm_contact'];row['board_world_z']=C.P.matrix_world.translation.z
 assert len(c)==47 and all(.005<=min(r['both_actual_floor_sole_gaps'].values())and max(r['both_actual_floor_sole_gaps'].values())<=.019 and min(r['actual_palm_triangle_hits'].values())>0 for r in c)
 assert c[22]['board_world_z']-c[0]['board_world_z']>.8
 camera,camera_plan_sha=frozen_authored_camera()
 e=E.fit();assert len(e)==46 and all(.005<=min(r['true_new_native_sole_gaps'].values())and max(r['true_new_native_sole_gaps'].values())<=.019 and min(r['same_relative_prop_grips'].values())>0 for r in e)
 motion={'mode':'actual fresh C dedicated source board/hands/feet/camera and E source footing only; D/F still HOLD',
  'C_body':c,'C_actual_camera':camera,'C_pinned_authoring_plan_sha256':camera_plan_sha,'E_grounded_standing_and_exact_grip':e,'unresolved_whole_motion_issues':['FAM04-S01-CHILD-CAUSE-READABILITY-015','FAM04-S01-INTERCEPT-GROUND-SUPPORT-016','FAM04-S01-PRONE-GRIN-CONTINUITY-017']}
 art=A.apply(True)
 assert art['protected_native_roles_pose_prop_camera_digest_before']==art['protected_native_roles_pose_prop_camera_digest_after']
 return motion,art,round(time.monotonic()-st,3)
if __name__=='__main__':
 dest,motionpath,artpath,legacy=map(Path,sys.argv[sys.argv.index('--')+1:])
 motion,art,duration=apply(legacy);motion['authoring_seconds']=duration
 motionpath.write_text(json.dumps(motion,indent=2,allow_nan=False)+'\n');artpath.write_text(json.dumps(art,indent=2,allow_nan=False)+'\n')
 C.frame(45);b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True,relative_remap=True)
 print('Source-specific C/E corrected actual body/camera and 3D physical material art authored. D/F motion open; no rendering or stage approval.')
