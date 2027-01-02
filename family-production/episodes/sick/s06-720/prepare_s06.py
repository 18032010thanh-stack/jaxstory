"""One whole SICK S06 production preparation (no preview/trial dispatch, no pixel rendering). Exact global code, stock proof and 720×1280. The caller seals artifacts, obtains three-role lock and runs the full scene."""
import sys,shutil,hashlib,argparse,json,subprocess,os
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
def main():
 p=argparse.ArgumentParser();p.add_argument('--cast-stage',type=Path,required=True);p.add_argument('--repo',type=Path,required=True);p.add_argument('--tools',type=Path,required=True);p.add_argument('--stage',type=Path,required=True);p.add_argument('--global-lock',type=Path,help='Existing sealed canonical contract directory; omit only for FIRST genuine scene');p.add_argument('--blender',default='blender');a=p.parse_args();W=a.stage.resolve();C=a.cast_stage.resolve();R=a.repo.resolve();V=a.tools.resolve();B=Path(__file__).resolve().parent;T=B/'policy';J=W/'job';G=J/'episode_global';D=G/'donors';logs=W/'private-logs';W.mkdir(parents=True,exist_ok=False);logs.mkdir();os.umask(0o077)
 if os.environ.get('GITHUB_ACTIONS')=='true':
  t=Path(os.environ['RUNNER_TEMP']).resolve();assert W.is_relative_to(t) and C.is_relative_to(t)
 if subprocess.check_output(['git','-C',str(R),'rev-parse','HEAD'],text=True).strip()!='b4cb036572b96b840bb7bb04b553ddd0688717d7':raise ValueError('canonical pin mismatch')
 h=lambda q:hashlib.sha256(q.read_bytes()).hexdigest();rd=lambda x:json.loads(x.read_text());wr=lambda q,d:q.write_text(json.dumps(d,sort_keys=True,indent=1));idx=rd(C/'cast-index.local.json');assert idx['source_pin']=='b4cb036572b96b840bb7bb04b553ddd0688717d7' and h(V/'v1.py')=='ae05a347258de55684742e950a62dec594409f8aa6d64f6ccffe1e962d0ea077'
 def call(tag,cmd):
  with (logs/(tag+'.log')).open('wb') as f:rc=subprocess.run(list(map(str,cmd)),stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT).returncode
  if rc:raise RuntimeError('whole_scene_preparation:'+tag+'; halt, private diagnostic only')
 def step(tag,native,ps,*args):
  call(tag,[a.blender,'-b','--disable-autoexec','-t','2',*([native] if native else []),'--python-exit-code','5','-P',ps,'--',*args])
 call('source_neighbors',[sys.executable,B/'neighbors/prepare.py','--cast-stage',C,'--repo',R,'--stage',W/'neighbors','--blender',a.blender]);nb=W/'neighbors/neighbors/Family-Sick-Neighbors.blend';call('source_full_scene',[sys.executable,B/'s06/prepare.py','--cast-stage',C,'--neighbors',nb,'--stage',J,'--blender',a.blender])
 # Root science/archive uses only selected deps. Move originals' unneeded construction-time artifacts away from final immutable file container.
 for q in list(J.glob('*.local.log'))+list(J.glob('*spatial-base.blend')):q.rename(logs/q.name)
 here=J/'native.blend'
 for name in ['s06_enclose_house_and_frame','s06_reveal_and_ring','source_end_lens','source_sign_and_window','source_reveal_clock','source_neighbor_order','source_foreground_separation']:
  out=W/name;step(name,here,B/'s06'/(name+'.py'),out);here=out/'native.blend'
 D.mkdir(parents=True);actors=rd(B/'global/actors.json');rows={}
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
 wr(D/'index.json',rows);call('canonical_sickroom_garments',[sys.executable,B/'sickMom/pajamas.py','--out',D]);step('episode_global_ten_actors',None,B/'global/episode_actor_bank.py',D,G)
 loc=spec_from_file_location('source_policy',B/'global/contract.py');policy=module_from_spec(loc);loc.loader.exec_module(policy)
 sp=policy.spec('neutral');sp['dependencies']=['inventory.json'];wr(G/'spec.json',sp);shutil.copyfile(T/'source-clock.json',G/'source-clock.json');step('neutral_10_roles_inventory',G/'native.blend',B/'global/native_inventory.py',G,G,'neutral');step('neutral_private_dependency_closure',G/'native.blend',B/'global/pack_temp.py')
 call('neutral_stock_one_actual_pose',[sys.executable,V/'v1.py','style-collect',G,G/'donor-current.json','--threads','2'])
 if a.global_lock:
  frozen=a.global_lock.resolve(strict=True);assert rd(G/'donor-current.json')['actor_identities']==rd(frozen/'donor.json')['actor_identities'],'global original donor identities changed'
 else:
  frozen=W/'episode-global-lock';policy.freeze(T,G/'donor-current.json',frozen)
 for dep in frozen.iterdir():
  if dep.is_file() and dep.suffix in {'.json','.txt','.srt'}:shutil.copyfile(dep,J/dep.name)
 assert 'contract.json' in {q.name for q in J.iterdir()};c=rd(J/'contract.json');assert c['donor_snapshot_sha256']==h(J/'donor.json') and c['story_sha256']==h(J/'story.json')
 step('bind_global_into_actual_S06',here,B/'global/bind_actual_roles.py',G,J,J/'members.json','S06');step('inventory_entire_real_scene',J/'native.blend',B/'global/native_inventory.py',G,J,'S06');call('scene_asset_and_camera_proof',[sys.executable,B/'s06/evidence_policy.py',J])
 sp=policy.spec('S06');sp['attempt']='whole-02';known={q.name for q in J.iterdir() if q.is_file() and q.suffix in {'.txt','.json','.srt'} and q.name not in {'spec.json','source-clock.json','cast-index.local.json'}};known|={'physical.json','native.json','root-native-proof.json','qa-native-proof.json','source-pose-ranges.json','whole-166-physical.json','actual-sign-window.json','actual-cross-actors.json','source-face-cues.json'};sp['dependencies']=sorted(known);wr(J/'spec.json',sp);step('capture_immutable_private_inputs',J/'native.blend',B/'global/pack_temp.py')
 step('compare_actual_source_poses',J/'native.blend',B/'s06/s06_true_bell_neighbors.py',J/'source-pose-ranges.json');step('whole_166_true_physical_measurements',J/'native.blend',B/'s06/source_physics.py',J/'whole-166-physical.json')
 step('full_actual_sign_and_window',J/'native.blend',B/'s06/true_active_sign.py',J/'actual-sign-window.json')
 sr=rd(J/'actual-sign-window.json');rr=sr['rows'];assert len(rr)==166 and sr['native_sha256']==h(J/'native.blend') and all(q['bell']>0 and q['brass']==0 for q in rr[:160]) and all(q['sign']>0 and q['wrong']==0 for q in rr if 1117<=q['k']<=1200) and all(q['left_arm_window']==0 for q in rr if 1075<=q['k']<=1200)
 step('source_visible_actor_separation',J/'native.blend',B/'s06/cross_actors.py',J/'members.json',J/'actual-cross-actors.json');cr=rd(J/'actual-cross-actors.json');assert cr['native_sha256']==h(J/'native.blend') and cr['ranges']==[1041,1206] and cr['between_actors']=={}
 step('connected_actual_source_faces',J/'native.blend',B/'s06/verify_source_faces.py',J/'source-face-cues.json');fr=rd(J/'source-face-cues.json');assert fr['native_sha256']==h(J/'native.blend') and fr['checked_poses']==166 and fr['source_foreground'][0]['k']==1147 and fr['source_foreground'][-1]['k']==1200
 call('exact_full_scene_collector',[sys.executable,V/'v1.py','style-collect',J,J/'native.json','--threads','4'])
 snap=rd(J/'native.json');don=rd(J/'donor.json');assert snap['native_sha256']==h(J/'native.blend') and snap['resolution']==[720,1280] and snap['frame_range']==[1041,1206] and len(snap['frames'])==166
 for w,z in snap['actor_identities'].items():
  expected=don['actor_identities'][w];changes={k for k,v in z.items() if v!=expected[k]};assert changes==({'wardrobe_appearance','wardrobe_design'}if w=='Mom' else set()),'canonical identity mismatch '+w
 phys=rd(J/'whole-166-physical.json');assert len(phys['rows'])==166 and all(z['bell_grip']>0 and z['gold_palm']==0 for z in phys['rows'][:160])
 print('SICK-S06 real complete native scene 166 poses, 720x1280, sealed independent review/whole V1.2 render required; no media produced during PREP.')
if __name__=='__main__':main()
