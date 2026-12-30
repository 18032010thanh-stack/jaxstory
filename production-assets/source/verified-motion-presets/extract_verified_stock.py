"""Read-only extract of already independently approved S04 H2 exact native
stock poses. Not an autopose replacement. Per-target real support required."""
import bpy as b,json,hashlib,sys,argparse
from pathlib import Path
from mathutils import Vector as V
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--gait-proof',required=True,type=Path)
parser.add_argument('--full-native-proof',required=True,type=Path)
parser.add_argument('--immutable-registry',required=True,type=Path)
parser.add_argument('--out',required=True,type=Path)
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
source=Path(b.data.filepath)
if not source.is_file():raise SystemExit('Open the exact owner-authorized verified S04 H2 courtroom packed .blend before extracting.')
j=json.load(args.gait_proof.open());full={r['f']:r for r in json.load(args.full_native_proof.open())['rows']};rigreg=json.load(args.immutable_registry.open())['identities'];P=b.data.objects;S=b.context.scene

out={'scope':'owner-approved stock cast, independently complete scene picture and actual physical QA passed; actual loaded pose examples only, never paste source world transforms into another scene','source_revision':'Pick Dad S04 H2 E4_SON','canonical_source_commit':'80a4d152e7f34c38513b5b0d8279552b41dc468f','native_fps':60,'source_packed_sha256':hashlib.file_digest(source.open('rb'),'sha256').hexdigest(),'presets':[]}
for name,r,a,z in [('AP03 planted pivot','Applicant 3',764,771),('AP03 pure sagittal short advance','Applicant 3',772,787),('AP04 pure sagittal short advance','Applicant 4',1164,1179)]:
 ff=[x for x in j['actual_loaded_pose_and_support']if x['role']==r and a<=x['f']<=z];start=V(ff[0]['root']);rows=[]
 for x in ff:
  S.frame_set(x['f']-763);b.context.view_layer.update();rows.append({'native_delta':x['f']-a,'stock_root_rotation_radians':list(P[r].rotation_euler),'illustrative_root_delta':list(V(x['root'])-start),'local_stock_joint_quaternions_wxyz':x['actual_leg_quats'],'support':x['support'],'active_rotation_modes':x['leg_modes'],'verified_actual_rail_xy_drift':x['actual_rail_xy_drift'],'verified_sole_gaps':{k:v['gap']for k,v in x['actual_ground'].items()}})
 out['presets'].append({'name':name,'actor_id':P[r]['story_role_id'],'verified_rig_sha256':j['root_rig_hashes'][r],'source_native':[a,z],'frames':rows,'use_note':'Reuse local stock shoulder/hip pivot mapping or motion phase as seed only. Recompute actual support points, travelled distance, body orientation and actual target terrain. Preserve identity and rig scale. Never transplant illustrative root delta as if grounded.'})
for name,r,a,z in [('SON actual gavel strike / rebound','Lead',1120,1125),('AP03 genuine held card raise','Applicant 3',863,880),('AP03 panic / held-card tuck / source drop','Applicant 3',1130,1154),('SON supported seated stock pose','Lead',980,980)]:
 rows=[];start=None
 for f in range(a,z+1):
  S.frame_set(f-763);b.context.view_layer.update();root=P[r];start=root.location.copy() if start is None else start
  parts={n:{'quat_wxyz':list(P[r+' '+n].rotation_quaternion),'active_mode':P[r+' '+n].rotation_mode,'immutable_pivot':list(P[r+' '+n].location),'scale':list(P[r+' '+n].scale)}for n in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')}
  x={'native_delta':f-a,'stock_local_joints':parts,'illustrative_root_delta':list(root.location-start),'stock_root_rotation_radians':list(root.rotation_euler)}
  if r=='Lead' and f>=1120:x['verified_actual_gavel_strike_height_gap']=full[f]['gavel']
  if r=='Applicant 3' and f>=863:x['physical_prop_parent']='original stock Left Arm';x['held_card_mount_local']=list(P['S04 physical Polaroid original palm grip'].location);x['held_card_local_rotation_wxyz']=list(P['S04 physical Polaroid original palm grip'].rotation_quaternion)
  rows.append(x)
 id=P[r]['story_role_id'];out['presets'].append({'name':name,'actor_id':id,'verified_rig_sha256':rigreg[id]['rig_sha256'],'source_native':[a,z],'frames':rows,'use_note':'Verified exact source stock pose under same actual furniture/prop. Revalidate actual target chair, held-object geometry/support, source cue timing and real architecture. Illustrative source root deltas are not reusable physical commands.'})
p=args.out;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,indent=2)+'\n');print('Verified source motion preset extract',len(out['presets']),flush=True)
