"""One whole SICK S01 production preparation (no preview/trial dispatch, no pixel rendering). Exact global code, stock proof and 720×1280. The caller seals artifacts, obtains three-role lock and runs the full scene."""
import sys,shutil,hashlib,argparse,json,subprocess,os
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
def main():
 p=argparse.ArgumentParser();p.add_argument('--cast-stage',type=Path,required=True);p.add_argument('--repo',type=Path,required=True);p.add_argument('--tools',type=Path,required=True);p.add_argument('--stage',type=Path,required=True);p.add_argument('--global-lock',type=Path,required=True,help='Exact approved episode-global-lock from first real SICK scene. No fresh donor/contract substitution');p.add_argument('--shared-code',type=Path,required=True,help='Exact sibling S06/whole02 public source directory, same 10-role bank and policy.');p.add_argument('--blender',default='blender');a=p.parse_args();W=a.stage.resolve();C=a.cast_stage.resolve();R=a.repo.resolve();V=a.tools.resolve();B=Path(__file__).resolve().parent;H=a.shared_code.resolve();assert (H/'global/episode_actor_bank.py').is_file();T=H/'policy';J=W/'authored/raw';G=J/'episode_global';D=G/'donors';logs=W/'private-logs';W.mkdir(parents=True,exist_ok=False);logs.mkdir();os.umask(0o077)
 if os.environ.get('GITHUB_ACTIONS')=='true':
  t=Path(os.environ['RUNNER_TEMP']).resolve();assert W.is_relative_to(t) and C.is_relative_to(t)
 if subprocess.check_output(['git','-C',str(R),'rev-parse','HEAD'],text=True).strip()!='b4cb036572b96b840bb7bb04b553ddd0688717d7':raise ValueError('canonical pin mismatch')
 h=lambda q:hashlib.sha256(q.read_bytes()).hexdigest();rd=lambda x:json.loads(x.read_text());wr=lambda q,d:q.write_text(json.dumps(d,sort_keys=True,indent=1));idx=rd(C/'cast-index.local.json');assert idx['source_pin']=='b4cb036572b96b840bb7bb04b553ddd0688717d7' and h(V/'v1.py')=='ae05a347258de55684742e950a62dec594409f8aa6d64f6ccffe1e962d0ea077'
 def call(tag,cmd):
  with (logs/(tag+'.log')).open('wb') as f:rc=subprocess.run(list(map(str,cmd)),stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT).returncode
  if rc:raise RuntimeError('whole_scene_preparation:'+tag+'; halt, private diagnostic only')
 def step(tag,native,ps,*args):
  call(tag,[a.blender,'-b','--disable-autoexec','-t','2',*([native] if native else []),'--python-exit-code','5','-P',ps,'--',*args])
 call('whole_S01_source_authoring',[sys.executable,B/'author_full_s01.py','--cast-stage',C,'--work',W/'authored','--blender',a.blender]);here=W/'authored/scene/native.blend'
 for q in list(J.glob('*.local.log'))+list(J.glob('*spatial-base.blend')):q.rename(logs/q.name)
 call('source_neighbors_for_global_cast',[sys.executable,H/'neighbors/prepare.py','--cast-stage',C,'--repo',R,'--stage',W/'neighbors','--blender',a.blender]);nb=W/'neighbors/neighbors/Family-Sick-Neighbors.blend'
 D.mkdir(parents=True);actors=rd(H/'global/actors.json');rows={}
 for k,v in actors.items():
  who=v[0];can=idx['actors'].get(who)
  if can:
   src=(C/can['path']).resolve(strict=True);assert src.is_relative_to(C) and h(src)==can['sha256'];co=can['collection']
  else:
   assert k.startswith('neighbor');src=nb;co=who
  name=h(src)[:24]+'.blend';dst=D/name
  if not dst.exists():shutil.copyfile(src,dst)
  rows[who]={'path':name,'sha256':h(dst),'collection':co}
 for i in [1,98,102,115]:
  pp=C/'redhead/donor/Misc'/f'texture.{i:04d}.png'
  if i==98 and not pp.is_file():
   found=[p for p in (C/'slipper/misc').rglob('texture.0098.png') if p.parent.name=='Misc'];assert len(found)==1,'canonical Mom reaction missing';pp=found[0]
  assert pp.is_file();shutil.copyfile(pp,D/f'Misc-{i}.png')
 wr(D/'index.json',rows);call('canonical_sickroom_garments',[sys.executable,H/'sickMom/pajamas.py','--out',D]);step('episode_global_ten_actors',None,H/'global/episode_actor_bank.py',D,G)
 loc=spec_from_file_location('source_policy',H/'global/contract.py');policy=module_from_spec(loc);loc.loader.exec_module(policy)
 sp=policy.spec('neutral');sp['dependencies']=['inventory.json'];wr(G/'spec.json',sp);shutil.copyfile(T/'source-clock.json',G/'source-clock.json');step('neutral_10_roles_inventory',G/'native.blend',H/'global/native_inventory.py',G,G,'neutral');step('neutral_private_dependency_closure',G/'native.blend',H/'global/pack_temp.py')
 call('neutral_stock_one_actual_pose',[sys.executable,V/'v1.py','style-collect',G,G/'donor-current.json','--threads','2'])
 frozen=a.global_lock.resolve(strict=True);assert rd(G/'donor-current.json')['actor_identities']==rd(frozen/'donor.json')['actor_identities'],'global original donor identities changed'
 for dep in frozen.iterdir():
  if dep.is_file() and dep.suffix in {'.json','.txt','.srt'}:shutil.copyfile(dep,J/dep.name)
 assert 'contract.json' in {q.name for q in J.iterdir()};c=rd(J/'contract.json');assert c['donor_snapshot_sha256']==h(J/'donor.json') and c['story_sha256']==h(J/'story.json')
 step('bind_global_into_actual_S01',here,B/'s01/bind_source_s01.py',G,J,J/'members.json','S01');step('inventory_entire_real_scene',J/'native.blend',B/'s01/native_inventory.py',G,J,'S01');call('source_camera_asset_evidence',[sys.executable,B/'s01/source_scene_evidence.py',J])
 sp=policy.spec('S01');sp.update(attempt='whole-01',output_ordinals=[0,183]);known={q.name for q in J.iterdir() if q.is_file() and q.suffix in {'.txt','.json','.srt'} and q.name not in {'spec.json','source-clock.json','cast-index.local.json'}};known.update({'physical.json','native.json','root-native-proof.json','qa-native-proof.json','source-184.json','all184-actor-fixture.json'});sp['dependencies']=sorted(known);wr(J/'spec.json',sp)
 step('capture_immutable_private_inputs',J/'native.blend',H/'global/pack_temp.py');step('source_held_pillow_and_motion',J/'native.blend',B/'s01/measure_held_scene.py',J/'source-184.json');step('all184_scenewide_actor_contacts',J/'native.blend',B/'s01/s01_every_actor_prop.py',J/'members.json')
 meas=rd(J/'source-184.json');ob=meas['frames'];assert meas['native_sha256']==h(J/'native.blend') and len(ob)==184 and all(min(r['palms'])>0 and r['pillow_torso']==0 for r in ob if 103<=r['k']<=140);fix=rd(J/'all184-actor-fixture.json');assert fix['native']==meas['native_sha256'] and len(fix['rows'])==184 and not any(v['between_actors'] for v in fix['rows'])
 call('actual_official_whole_scene_collector',[sys.executable,V/'v1.py','style-collect',J,J/'native.json','--threads','4']);snap=rd(J/'native.json');assert snap['native_sha256']==h(J/'native.blend') and snap['resolution']==[720,1280] and snap['frame_range']==[0,183] and len(snap['frames'])==184 and h(J/'contract.json')==h(frozen/'contract.json')
 for w,z in snap['actor_identities'].items():
  expected=rd(J/'donor.json')['actor_identities'][w];changes={k for k,v in z.items() if v!=expected[k]};assert changes==({'wardrobe_appearance','wardrobe_design'} if w=='Mom' else set()),'canonical identity mismatch '+w
 print('SICK-S01 source-only 184 poses; no picture render at prepare, requires three actual assessments.')
if __name__=='__main__':main()
