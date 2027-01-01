"""Copy only validated numeric/provider preflight, never the scratch content."""
import collections,gzip,hashlib,json,os,sys,shutil
import a2_r18_provider_gate as provider_gate
from pathlib import Path
p,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True)
assert os.getenv('GITHUB_ACTIONS')=='true' and os.getenv('GITHUB_REPOSITORY')=='18032010thanh-stack/jaxstory'
n=(p/'native.json').read_bytes();d=json.loads(n)
assert d['method']=='actual-loaded-blender-style-v1' and d['frame_range']==[0,146]
assert d['native_sha256']==hashlib.sha256((p/'Parking_R18_E115_Face_Clear_Witness.blend').read_bytes()).hexdigest()
supplement={}
for f in ('s01-targeted-physical.json','s01-face-preflight.json'):
 path=p/f; x=json.loads(path.read_text());assert x['native_sha256']==d['native_sha256'];shutil.copyfile(path,out/f)
 supplement[f]=hashlib.sha256(path.read_bytes()).hexdigest()
assert len(json.loads((out/'s01-targeted-physical.json').read_text())['frames'])==147
assert json.loads((out/'s01-face-preflight.json').read_text())['no_render_or_visual_approval'] is True
lotpath=p/'r14-occupancy-full-sweep.json';lot=json.loads(lotpath.read_text())
assert lot['native_sha256']==hashlib.sha256((p/'Parking_full_v11.blend').read_bytes()).hexdigest()
assert not lot['crosswalk_static_geometry_pairs'] and not lot['vehicle_right_bay_future_clearance_candidates']
shutil.copyfile(lotpath,out/lotpath.name);supplement[lotpath.name]=hashlib.sha256(lotpath.read_bytes()).hexdigest()
spec=json.loads((p/'spec.json').read_text())
assert spec['production_trial_kind']=='ep02_parking_r18_s01_E115_face_witness_only' and spec['preview_only'] is True and spec['resolution']==[432,768]
eq=p/'r18-witness-current-exact.json';e=json.loads(eq.read_text())
assert e['actual_new_native_sha256']==d['native_sha256'] and e['actual_new_snapshot_sha256']==hashlib.sha256(n).hexdigest()
for f in [eq,p/'r15-authoring-source-admission.json',p/'r15-authored-motion.json',p/'r15-actual-world-ground.json',p/'r17-style-native-plan.json',p/'r17_source_bright_cartoon_recipe.json',p/'r18-actual-phone-opto-numerics.json',p/'r18_E115_recipe.json',p/'r18-targeted-driver-face-native.json']:
 shutil.copyfile(f,out/f.name);supplement[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()

prov=provider_gate.provider(provider_gate.env());evidence=provider_gate.gate_expected(provider_gate.env(),p,prov,d)
hits=collections.defaultdict(list)
for f,row in d['diagnostics'].items():
 for a,b,q in row['intersection_candidates']:hits[(a,b)].append([int(f),q])
summary={'stage':'V1.1','episode':'ep02-parking','scene':'s01','evidence_scope':d['frame_range'],
 'provider_env':{k:os.environ[k] for k in ('GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_SHA','GITHUB_JOB','RUNNER_NAME')},
 'job_id':prov['job']['id'],'approval_binding':evidence,'supplemental_actual_native_sha256':supplement,
 'native_sha256':d['native_sha256'],'native_evidence_sha256':hashlib.sha256(n).hexdigest(),
 'protected_actor_identities':d['actor_identities'],'evaluated_frames':len(d['frames']),
 'camera_solid_or_near_flags':[int(i) for i,x in d['cinematic'].items() if x['camera_inside_closed_solid'] or x['near_clip_geometry']],
 'intersection_candidates':[{'actor':a,'art':b,'ordinals_count':len(r),'first':r[0],'last':r[-1]} for (a,b),r in sorted(hits.items())],
 'scope_objects_and_cameras':(json.loads((p/'Parking_v11.scope.json').read_text())['after'] if (p/'Parking_v11.scope.json').exists() else None),
 'approval_status':'PENDING_A5_AND_ROOT','render_state':'NOT_STARTED'}
with gzip.open(out/'native-numeric.json.gz','wb') as z:z.write(n)
(out/'provider-native-proof.json').write_text(json.dumps(summary,indent=2)+'\n')
