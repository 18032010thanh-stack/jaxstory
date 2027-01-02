"""Author real S01 using the already authenticated, exact same episode cast bank + global contract. No duplicate donor build/collector. GitHub is the sole location for authoritative whole-scene style capture and any rendered images."""
import argparse,sys,subprocess,json,hashlib,shutil,os
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
rd=lambda p:json.loads(p.read_text());h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();wr=lambda p,v:p.write_text(json.dumps(v,sort_keys=True,indent=1,ensure_ascii=False)+'\n')
PIN='b4cb036572b96b840bb7bb04b553ddd0688717d7';CON='b2c2bcb75cc4c92b7b750b3bb1b95ac4a74752e1d0670b655ba0a9c5c6064511';N='85bf153b73d9d1d884259429c552dcc559eddeef10b60c71b001f3b601d16435'
def main():
 p=argparse.ArgumentParser()
 for x in ('episode-prep','shared-code','stage','tools'):p.add_argument('--'+x,type=Path,required=True)
 p.add_argument('--blender',default='blender');p.add_argument('--native-data-only',action='store_true',help='No visual or stock approval. The official capture is carried out on GitHub.');a=p.parse_args()
 args=[a.episode_prep,a.shared_code,a.stage,a.tools];P,H,W,T=map(lambda x:x.resolve(),args);B=Path(__file__).resolve().parent;old=P/'scene';F=P/'episode-global-lock';assert h(old/'native.blend')==N and h(old/'contract.json')==h(F/'contract.json')==CON and h(F/'donor.json')==h(old/'donor.json')==rd(F/'contract.json')['donor_snapshot_sha256'] and h(T/'v1.py')=='ae05a347258de55684742e950a62dec594409f8aa6d64f6ccffe1e962d0ea077';os.umask(0o077);W.mkdir(parents=True,exist_ok=False);C=W/'shared-cast';C.mkdir();logs=W/'private-logs';logs.mkdir()
 if not a.native_data_only:assert os.environ.get('GITHUB_ACTIONS')=='true' and all(x.is_relative_to(Path(os.environ['RUNNER_TEMP']).resolve()) for x in [P,W]),'official stock/production must run in authorized ephemeral GitHub runner'
 G0=old/'episode_global';D0=G0/'donors';idx=rd(old/'cast-index.local.json');d=rd(D0/'index.json');assert idx['source_pin']==PIN and len(d)==10
 for w in ('Redhead','Dad','Mom','Brother','BabySister','Grandpa'):
  v=d[w];src=D0/v['path'];assert h(src)==v['sha256']==idx['actors'][w]['sha256'];dst=C/idx['actors'][w]['path'];assert dst.resolve().is_relative_to(C);dst.parent.mkdir(parents=True,exist_ok=True)
  if not dst.exists():shutil.copyfile(src,dst)
 wr(C/'cast-index.local.json',idx)
 def call(n,args):
  with (logs/(n+'.log')).open('wb')as f:z=subprocess.run(list(map(str,args)),stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
  if z.returncode:raise RuntimeError(n+' failed, private log only')
 def step(n,nat,ps,*args):call(n,[a.blender,'-b','--disable-autoexec','-t','2',nat,'--python-exit-code','8','-P',ps,'--',*args])
 call('episode-source-184',[sys.executable,B/'author_full_s01.py','--cast-stage',C,'--work',W/'authored','--blender',a.blender]);J=W/'authored/raw';G=J/'episode_global';shutil.copytree(G0,G)
 for f in list(J.glob('*.local.log'))+list(J.glob('*spatial-base.blend')):f.rename(logs/f.name)
 for f in F.iterdir():
  if f.is_file() and f.suffix in {'.json','.srt','.txt'}:shutil.copyfile(f,J/f.name)
 shutil.copyfile(W/'authored/scene/members.json',J/'members.json')
 step('bind-episode-ten',W/'authored/scene/native.blend',B/'s01/bind_source_s01.py',G,J,J/'members.json','S01')
 step('real-fluid-duvet-and-inward-shoulders',J/'native.blend',B/'s01/repair_sickbed.py',J)
 step('source-room-and-thermometer-at-cut',J/'native.blend',B/'s01/source_room_thermometer_03.py',J/'native.blend')
 step('real-floor-support-two-standing-brothers',J/'native.blend',B/'s01/source_grounding_03.py',J/'native.blend')
 step('inventory',J/'native.blend',B/'s01/native_inventory.py',G,J,'S01');call('clock-camera-assets',[sys.executable,B/'s01/source_scene_evidence.py',J]);assert rd(J/'cinematic.json')['source_sha256']==rd(J/'source-clock.json')['source_sha256']
 m=spec_from_file_location('episode_contract',H/'global/contract.py');mc=module_from_spec(m);m.loader.exec_module(mc);sp=mc.spec('S01');sp.update(attempt='whole-03',output_ordinals=[0,183])
 known={f.name for f in J.iterdir()if f.is_file() and f.suffix in {'.json','.txt','.srt'}and f.name not in {'source-clock.json','spec.json','cast-index.local.json'}};known|={'native.json','physical.json','qa-native-proof.json','root-native-proof.json','source-184.json','all184-actor-fixture.json','sickbed-152.json','source-surface-two.json','source-room-full-152.json','source-wall-thermo.json'};sp['dependencies']=sorted(known);wr(J/'spec.json',sp);step('native-input-closure',J/'native.blend',H/'global/pack_temp.py');step('184-real-acting',J/'native.blend',B/'s01/measure_held_scene.py',J/'source-184.json');step('184-true-family-fixtures',J/'native.blend',B/'s01/s01_every_actor_prop.py',J/'members.json');z=rd(J/'source-184.json');y=rd(J/'all184-actor-fixture.json');assert z['native_sha256']==y['native']==h(J/'native.blend')and len(z['frames'])==len(y['rows'])==184 and all(min(r['palms'])>0 and r['pillow_torso']==0 for r in z['frames']if 103<=r['k']<=140)and all(not v['between_actors']for v in y['rows'])
 step('all152-bedcover-and-wrist-clearance',J/'native.blend',B/'s01/source_full_lap.py',J/'sickbed-152.json')
 step('2-exact-source-camera-surface-measurements',J/'native.blend',B/'s01/actual_s01_source_surface.py',J/'source-surface-two.json')
 step('all152-enclosed-room-and-true-floor',J/'native.blend',B/'s01/source_room_full_03.py',J/'source-room-full-152.json')
 step('all-current-wall-and-thermometer-clearance',J/'native.blend',B/'s01/source_wall_and_thermo_check.py',J/'source-wall-thermo.json')
 edge=rd(J/'sickbed-152.json');view=rd(J/'source-surface-two.json');assert edge['native']==view['native_sha256']==h(J/'native.blend')and len(edge['rows'])==152 and all(not any(x['leg_visual_samples_without_bedding_cover'].values())and not any(x['arm_quilt'])and not any(x['actual_legs_touching_top'])for x in edge['rows'])
 assert all('Mom | Left Leg'not in x and 'Mom | Right Leg'not in x for x in view['staged_frames'].values())
 rw=rd(J/'source-room-full-152.json');wc=rd(J/'source-wall-thermo.json');assert rw['native']==wc['native']==h(J/'native.blend') and len(rw['rows'])==152 and not any(t['uncovered_camera_rays'] for t in rw['rows']) and all(v['gaps'] and .003<v['gaps'][0]<.015 and v['gaps'][1]<.035 and not v['uncovered_sole_samples'] for t in rw['rows'] for v in t['physical_sole'].values())
 assert len(wc['rows'])==123 and not any('wall' in n or 'thermometer' in n for t in wc['rows'] for n in t['contacts']) and all(len(v)==(7 if 32<=int(k)<103 else 0)for k,v in wc['source_thermometer_visible'].items())
 if not a.native_data_only:
  call('provider-style-collect',[sys.executable,T/'v1.py','style-collect',J,J/'native.json','--threads','4']);snap=rd(J/'native.json');assert snap['frame_range']==[0,183] and snap['resolution']==[720,1280]and snap['native_sha256']==h(J/'native.blend') and len(snap['frames'])==184
  for who,row in snap['actor_identities'].items():
   delta={k for k,v in row.items()if v!=rd(J/'donor.json')['actor_identities'][who][k]};assert delta==({'wardrobe_appearance','wardrobe_design'}if who=='Mom'else set())
 wr(W/'receipt.json',{'scope':'production authoring only, no rendered image or independent visual approval','actual_prior_provider_native_sha256':N,'global_contract_sha256':CON,'scene':'S01','range':[0,183],'resolution':[720,1280],'native_sha256':h(J/'native.blend'),'actual_184_source_sha256':h(J/'source-184.json'),'actual_184_fixture_sha256':h(J/'all184-actor-fixture.json'),'existing_donor_bank_sha256':h(G/'acting-bank.blend'),'scene_collector_run':not a.native_data_only,'repeated_neutral_collector':False})
if __name__=='__main__':main()
