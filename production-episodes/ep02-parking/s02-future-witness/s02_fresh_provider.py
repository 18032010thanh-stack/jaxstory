"""Fresh S02 camera/cab native and QA facts; no render, approval, or stage lock."""
import gzip, hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path
ws=Path.cwd().resolve(); ep=ws/'production-episodes/ep02-parking'; self=ep/'s02-future-witness'; prior=ep/'s02-numeric'; corrected=ep/'s02-camera-cab-inert'; runt=ws/'production-v1-system'
jobroot=Path(sys.argv[1]).resolve(); tmp=jobroot/'sources'; job=jobroot/'target'; neutral=jobroot/'neutral'; out=jobroot/'public-safe'
assert os.environ['GITHUB_ACTIONS']=='true'
repo='18032010thanh-stack/jaxstory'
assert os.environ['GITHUB_REPOSITORY']==repo and os.environ['GITHUB_JOB']=='ep02-s02-witness' and os.environ['RUNNER_OS']=='Linux' and not jobroot.exists()
assert 'GITHUB_SHA' in os.environ
jobroot.mkdir(mode=0o700)
repo_url=f'https://github.com/{repo}.git'
PY='/usr/bin/python3'
base='0b7e6b1fdd30b7a66c00049746be961ac68207e8'
s02='dfa67e48e8037e50598bbeddc1cf930ce8eaa811'
corrected_pin='b3f022e1b1f6f3c381353bd4bd6ab9f5432c93bd'
witness_ordinals=[147,163,196,239,265,271,294]
extra=['s02-targeted-physical.json','s02-cues-and-seam.json','s02-actual-occupancy.json','s02-02a-family.json','s02-02d-truck.json','s02-actual-cab-rays.json','s02-actual-blue-before-truck.json']

cast='3cae1d3ccaf444e69d6f0fa5a22933d5932502b9'
timing={};run_id=int(os.environ['GITHUB_RUN_ID']);attempt=int(os.environ['GITHUB_RUN_ATTEMPT'])
def sha(p):
 with Path(p).open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def run(*a,cwd=ws,capture=False):
 return subprocess.run([str(x)for x in a],cwd=cwd,check=True,stdout=subprocess.PIPE if capture else None,text=True).stdout
def read(p):return json.loads(Path(p).read_text())
def write(p,d):Path(p).write_text(json.dumps(d,indent=2,sort_keys=True)+'\n')
def expect(p,d):
 assert sha(p)==d,(str(p),sha(p),d)
def stage(label,act):
 start=time.monotonic();v=act();timing[label]=round(time.monotonic()-start,3);return v
def fetch(path,pin,sparse):
 run('git','-c','init.defaultBranch=stage','init',path)
 run('git','-C',path,'sparse-checkout','set',*sparse)
 run('git','-C',path,'fetch','--depth=1','--filter=blob:none',repo_url,pin)
 run('git','-C',path,'checkout','--detach','FETCH_HEAD')
 assert run('git','-C',path,'rev-parse','HEAD',capture=True).strip()==pin
# Activity branch cannot quietly change validated production runtime.
for n in ('build_parking.py','source-clock.json','inputs.json','prepare_parking.py','prepare_exact_neutral.py','prepare_dad_approved.py',
          'stage_inventory.py','stage_collect_spec.py','locking_inputs.py','s01_face_preflight.py','safe_neutral_summary.py','ASSET_PROVENANCE.md','parking.vi.srt','story.json','style_collect_a1_verified.py'):
 raw=subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=ws,text=True).strip()
 assert raw==str(ws)
 assert (ep/n).is_file()
assert not (ep/'s02-numeric'/'patched-local-r14-s02-preview.py').exists()
for n,h in {'build_parking.py':'47d2484ba8d6a3612fb0300afb41ad4622233155920916ea7908c9da75f2a7ef',
  'inputs.json':'b71a8853ec03d79dbb22f4b6ec442bc6f14249ffddcbe4e4428e184f8f61cc2c',
  'source-clock.json':'6fa70c6b977491fa5920d690f41c8997ffd3eb7c2b640ca9d46df9d5f4459398',
  'prepare_parking.py':'a53d315a593cf7fc6716183a642566657836660247ad30d98689f3b8f1710a8b',
  'prepare_dad_approved.py':'3ee5db5ce9e94195ac1de3cb1e055d9158a35ad46fa4b30479ff77ce58c888c9',
  's01_face_preflight.py':'7171934779a40ee325ff14fffbd1abeda223a19791c249dffd4996f735017e22',
  'safe_neutral_summary.py':'14d01f6f64c8ad2fb3b2416059c9d4e73d046546335c3d9edaf5b95589dd7fa5'}.items():expect(ep/n,h)
assert run('git','log','-1','--format=%H',capture=True).strip()==os.environ['GITHUB_SHA']
# Checked ancestry without demanding the inactive workflow new commit is exact old active run.
gsha=os.environ['GITHUB_SHA']
rawprovider=json.loads(run('gh','api',f'repos/{repo}/actions/runs/{run_id}/attempts/{attempt}/jobs',capture=True))
jobs=[j for j in rawprovider['jobs']if j['name']==os.environ['GITHUB_JOB'] and j['runner_name']==os.environ['RUNNER_NAME']]
assert len(jobs)==1 and jobs[0]['head_sha']==gsha and jobs[0]['status']=='in_progress' and jobs[0]['run_id']==run_id
provider={k:jobs[0][k]for k in ('id','name','run_id','head_sha','status','runner_name','started_at','html_url')}
def inputs():
 tmp.mkdir(mode=0o700)
 fetch(tmp/'cast',cast,['batch/common_cast'])
 fetch(tmp/'s02',s02,['production-episodes/ep02-parking/s02-prep'])
 fetch(tmp/'base',base,['production-episodes/ep02-parking','production-v1-system','production-assets/tools/frame-receipt','batch'])
 fetch(tmp/'corrected',corrected_pin,['production-episodes/ep02-parking/s02-numeric','production-episodes/ep02-parking/s02-camera-cab-inert'])
 for sub, local in [('s02-numeric',prior),('s02-camera-cab-inert',corrected)]:
  expected=tmp/'corrected/production-episodes/ep02-parking'/sub
  for f in (o for o in expected.iterdir() if o.is_file() and not o.is_symlink()): expect(local/f.name,sha(f))
 for area in ('production-episodes/ep02-parking','production-v1-system','production-assets/tools/frame-receipt'):
  expected=tmp/'base'/area
  for f in (q for q in expected.rglob('*')if q.is_file() and not q.is_symlink()):expect(ws/area/f.relative_to(expected),sha(f))
 expect(ws/'batch/language-policy-approval.json',sha(tmp/'base/batch/language-policy-approval.json'))
stage('pin_fetch_and_exact_runtime_verification',inputs)
bundle=tmp/'s02/production-episodes/ep02-parking/s02-prep'
expect(bundle/'s02-clearance-check.py','9a74423a33df232d910c14e15099d3f33cb341881c0bf447bc669b4e842aa965')
derived=tmp/'exact-r14-s02-builder.py'
run(PY,prior/'rebase_pinned_patch.py',ep/'build_parking.py',bundle/'s02-physical-clearance.patch',derived)
expect(derived,'64df60843ff8120ee8e7c5cacc8ab7e5965ceb45392e52467eaf82ad5a75c65a')
# Apply only reviewed, genuine native R6 truck/body/seat/animation source delta.
# Match exact applicable content, then verify the entire result identity.
cabin=corrected/'s02-source-compatible-cab-seat.patch'
expect(cabin,'75ebf2baadcad058c10cc07fb577611b019bcee05bc91c926ab1a1ce0a6f8ba2')
patchroot=tmp/'cab-exact-probe';p=patchroot/'production-episodes/ep02-parking/build_parking.py'
p.parent.mkdir(parents=True);shutil.copyfile(derived,p)
run('git','apply','--check',cabin,cwd=patchroot)
run('git','apply',cabin,cwd=patchroot)
expect(p,'df03516fcefa0cd232c4f37ed57c3b66fb3601f5a3996e84f8c7faac73acec45')
# Disposable runner checkout only, no GitHub write and no S01 change.
shutil.copyfile(p,ep/'build_parking.py')
common=tmp/'cast/batch/common_cast'
stage('rehydrate_authentic_cast_and_build_clean_native',lambda:run(PY,ep/'prepare_parking.py',job,'--common-cast',common,'--scope','full','--variant','v11','--threads','3'))
for n in ('source-clock.json','build_parking.py','parking.vi.srt','story.json','ASSET_PROVENANCE.md'):shutil.copyfile(ep/n,job/n)
shutil.copyfile(ws/'batch/language-policy-approval.json',job/'language-policy-approval.json')
asset=read(ep/'inputs.json')
assert asset and all('sha' in x or 'verified' in x for x in asset)
native=job/'Parking_v11.blend'
b=['blender','-b',native,'--disable-autoexec','-t','3','--python-exit-code','1','--python']
def corrected_cameras():
 for path in (prior/'adjust_02b_tracking_and_blinker.py',corrected/'adjust_02a_population_only.py',corrected/'adjust_02d_causal_vehicle_reveal_only.py'):
  run(*b,path)
stage('actual_source_02B_02A_02D_and_actual_cut',corrected_cameras)
nh=sha(native)
def preflight():
 run(*b,ep/'stage_inventory.py','--',job)
 run(*b,ep/'locking_inputs.py','--',job,job/'locked-paths.json')
 locked=read(job/'locked-paths.json')
 assert len(locked)>0 and all((job/n).is_file() and (job/n).resolve().is_relative_to(job) for n in locked)
 run(PY,ep/'stage_collect_spec.py',job,'--native',native.name,'--part',2)
 s=read(job/'spec.json');assert s['scene']=='s02' and s['output_ordinals']==[147,294] and s['blender_first_frame']==148
 s['attempt']='s02-fresh-camera-cab-real-provider-v11-bounded-witness'
 s['production_trial_kind']='s02_v11_camera_contact_witnesses_only'
 s['dependencies']=[n for n in s['dependencies']if n not in {'s01-targeted-physical.json','s01-face-preflight.json','r14-occupancy-full-sweep.json'}]+extra
 assert len(s['dependencies'])==len(set(s['dependencies']))
 write(job/'spec.json',s)
 run(*b,corrected/'s02_all148_current_cab_and_active_collision.py','--',job/'s02-targeted-physical.json')
 run(*b,corrected/'s02_current_five_camera_optics.py','--',job/'s02-cues-and-seam.json',ep/'s01_face_preflight.py')
 run(*b,corrected/'02A_full38_physical_visibility.py','--',job/'s02-02a-family.json')
 run(*b,corrected/'02D_magnitude_and_karen_visibility_probe.py','--',job/'s02-02d-truck.json')
 run(*b,corrected/'cab_actual_collision_ray_disposition.py','--',job/'s02-actual-cab-rays.json')
 run(*b,self/'s02_actual_blue_and_wait.py','--',job/'s02-actual-blue-before-truck.json')
 stage('known_crosswalk_and_future_active_footprints',lambda:run(*b,ep/'r14_occupancy_preflight.py','--',job/'s02-actual-occupancy.json'))
stage('full148_targeted_contact_optical_and_verified_paths',preflight)
active=runt/'style_collect.py';stock=tmp/'stock.py'
expect(active,'93d240097da05f27f310f1b948bb25a47719b2d36bb1a8697d0186449a3f0dd1')
cached=ep/'style_collect_a1_verified.py';expect(cached,'d266afa893705931f38fb8b206e8b9c06ab86f7ce54d9b1f82f24c0337d5ce4a')
shutil.copyfile(active,stock);shutil.copyfile(cached,active)
mode='cached'
def collect():
 global mode
 try:run(PY,runt/'v1.py','style-collect',job,job/'native.json','--threads','3')
 except subprocess.CalledProcessError:
  shutil.copyfile(stock,active);mode='explicit_stock_fallback'
  run(PY,runt/'v1.py','style-collect',job,job/'native.json','--threads','3')
stage('official_current_all148_collector',collect)
collector={'choice':mode,'exact_sha256':sha(active),'scope_ordinals':[147,294],'actual_elapsed_seconds':timing['official_current_all148_collector']}
write(job/'collector-runtime.json',collector)
def neutral_work():
 run(PY,ep/'prepare_exact_neutral.py',neutral,'--common-cast',common,'--threads','3')
 stock_repo=jobroot/'stock-toolchain'
 shutil.copytree(runt,stock_repo/'production-v1-system')
 shutil.copyfile(stock,stock_repo/'production-v1-system/style_collect.py')
 shutil.copytree(ws/'production-assets/tools/frame-receipt',stock_repo/'production-assets/tools/frame-receipt')
 run(PY,stock_repo/'production-v1-system/v1.py','style-collect',neutral,neutral/'donor.json','--threads','3')
 neutral_safe=self/'numeric-safe-neutral-adapted.py'
 source=(ep/'safe_neutral_summary.py').read_text()
 before="assert d['frame_range']==[0,0] and n['frame_range']==[0,146]"
 assert source.count(before)==1
 neutral_safe.write_text(source.replace(before,"assert d['frame_range']==[0,0] and n['frame_range']==[147,294]"))
 run(PY,neutral_safe,job,neutral,out)
stage('actual_new_independent_same_provider_neutral',neutral_work)
snap=read(job/'native.json');cues=read(job/'s02-cues-and-seam.json');phys=read(job/'s02-targeted-physical.json');occup=read(job/'s02-actual-occupancy.json')
assert snap['method']=='actual-loaded-blender-style-v1' and snap['frame_range']==[147,294]
assert snap['native_sha256']==cues['native_sha256']==phys['native_sha256']==occup['native_sha256']==nh==sha(native)
assert len(snap['frames'])==len(cues['frames'])==len(phys['frames'])==148
assert [f['source_ordinal']for f in cues['frames']]==list(range(294,589,2))
assert len(cues['seam_candidate_only_f143_to_f152'])==10
warm=read(job/'s02-02a-family.json');en=read(job/'s02-02d-truck.json');cab=read(job/'s02-actual-cab-rays.json')
assert warm['native_sha256']==en['native_sha256']==cab['native_sha256']==nh
assert len(warm['frames'])==38 and not warm['unmet_total_silhouette_numeric']
assert all(row['original_blue_bay_center_inside'] and row['real_cart_instance_centers_in_frame'] and row['count_parked_cars_in_frame'] for row in warm['frames'])
assert len(en['frames'])==148 and len(cab['frames'])==36
blue=read(job/'s02-actual-blue-before-truck.json')
assert blue['native_sha256']==nh and blue['next_output_ordinal']==270
assert [n['output_ordinal'] for n in blue['frames']]==list(range(259,270))
assert all(n['direct_blue_mesh_hits']>=2 for n in blue['frames'])
clock=[n for n in cues['frames']if n['camera'].startswith('02C ')]
assert len(clock)==32 and max(n['clock_actual_minute_y']for n in clock)-min(n['clock_actual_minute_y']for n in clock)>.40
middle=next(n for n in clock if n['output_ordinal']==239)
assert all(.08<v<.93 for p in middle['clock_face_uv'][:2]for v in p)

assert [n['blender_frame'] for n in en['frames'] if n['cam'].startswith('02D2 ')]==list(range(271,296))
for row in (n for n in en['frames'] if n['cam'].startswith('02D2 ')):
 span=row['truck_projected_bbox_visible_margin']; assert row['truck_aabb_intersects_frame'] and .58<span[1]-span[0]<.85
 assert sum(x['actual_witness_near_expected']for x in row['truck_front_live_rays'])>=3
assert all(not row['collision_candidate_visibility'] for row in cab['frames'])
allowed={
 ('Left Leg | sculpt','Store walk'):4,('Right Leg | sculpt','Store walk'):4,
 ('KarenDriver | Left Leg','Open cab authored real seat cushion'):20,('KarenDriver | Right Leg','Open cab authored real seat cushion'):20}
assert all(tuple(e['names'])in allowed and e['count_max']<=allowed[tuple(e['names'])]for e in phys['pairs'])
assert not occup['crosswalk_static_geometry_pairs'] and not occup['vehicle_right_bay_future_clearance_candidates']
assert sum(occup['projected_unavailable_left_aisle_hatches_at_f106'].values())==14
shot2=[x for x in cues['frames'] if x['camera'].startswith('02B ')]
lit=[x for x in shot2 if x['real_blinker_enabled']]
assert len(shot2)==42 and len(lit)==16
num_led_visible=sum(x['actual_blinker_center_first_hit']=='Amber active emission' and .035<x['actual_blinker_uv'][0][0]<x['actual_blinker_uv'][0][1]<.965 for x in lit)
num_baby_face_visible=sum(x['actual_baby_face_ray']=='BabySister | Head' and .045<x['baby_head_uv'][0][0]<x['baby_head_uv'][0][1]<.955 and .045<x['baby_head_uv'][1][0]<x['baby_head_uv'][1][1]<.955 for x in shot2)
assert num_led_visible==16 and num_baby_face_visible==42, (num_led_visible,num_baby_face_visible)
listed=extra
for n in listed:shutil.copyfile(job/n,out/n)
with gzip.open(out/'native-numeric.json.gz','wb',compresslevel=6) as h:h.write((job/'native.json').read_bytes())
summary={'stage':'V1.1_CANDIDATE_NUMERIC_BEFORE_BOUNDED_WITNESSES','episode':'ep02-parking','scene':'s02','status':'PENDING_CURRENT_SAME_JOB_ROOT_QA_NO_PIXEL_OR_STAGE_APPROVAL',
 'requested_witness_scope_only':witness_ordinals,'pinned_current_camera_cab_commit':corrected_pin,
 'provider':provider,'attempt':attempt,'current_exact_native_sha256':nh,'current_exact_snapshot_sha256':sha(job/'native.json'),
 'output_ordinal_range':[147,294],'frames':len(snap['frames']),'pixel_files':0,'runner_cost':{'lane_count':1,'render_minutes':0,'elapsed_stages_seconds':timing},
 'episode_runtime_base_commit':base,'independent_clearance_preparation_commit':s02,'cast_commit':cast,'clock_sha256':sha(job/'source-clock.json'),'actual_source_sha256':read(job/'source-clock.json')['source_sha256'],
 'asset_input_manifest_sha256':sha(ep/'inputs.json'),'asset_records_verified':len(asset),'current_builder_sha256':sha(job/'build_parking.py'),
 'collector':collector,'current_optical_02B':{'bulb_visible_whole':num_led_visible,'direct_baby_face':num_baby_face_visible,'camera_recipe_sha256':sha(prior/'adjust_02b_tracking_and_blinker.py')},'current_actor_neutral_status':read(out/'donor-provenance.json')['status'],'exact_numeric_outputs':{n:sha(out/n)for n in listed+['donor.json','donor-provenance.json','native-numeric.json.gz']},
 'actual_motion_invalidation':'If actual S01 approved root motion/rig/pose/female child vehicle state or seam changes, this numeric proposal does not carry. Rebuild and independently compare evaluated continuity before any S02 approval or render.'}
write(out/'provider-native-s02-proof.json',summary)
allow=set(listed+['donor.json','donor-provenance.json','native-numeric.json.gz','provider-native-s02-proof.json'])
assert {q.name for q in out.iterdir()}==allow and all(p.is_file() and not p.is_symlink()for p in out.iterdir())
print('Fresh exact actual no-pixel S02 native/donor/optics; pending independent same-job approval; times',timing,flush=True)
