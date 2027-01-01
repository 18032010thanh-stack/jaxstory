"""DIBS S01 native recipe. No render call. Output and logs stay in empty ephemeral stage."""
import argparse,hashlib,json,os,shutil,subprocess as sp,sys,urllib.request
from pathlib import Path
P=Path(__file__).resolve().parent
def ck(x,why):
 if not x:raise ValueError(why)
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def j(p):return json.loads(p.read_text())
def write(p,d):p.write_text(json.dumps(d,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--repo',required=True,type=Path);ap.add_argument('--stage',required=True,type=Path);ap.add_argument('--blender',default='blender');ap.add_argument('--remote',type=Path,help='Optional predownloaded exact CC0 GLB, still hash checked');a=ap.parse_args()
 repo=a.repo.resolve(strict=True);w=a.stage.resolve();code=P/'dibs';c=code/'policy';os.umask(0o077)
 ck(not w.is_relative_to(repo) and not repo.is_relative_to(w) and not w.is_relative_to(P),'separate dedicated stage required');ck(not w.exists() or (w.is_dir() and not any(w.iterdir())),'fresh stage required')
 if os.environ.get('GITHUB_ACTIONS')=='true':
  t=Path(os.environ['RUNNER_TEMP']).resolve(strict=True);ck(w!=t and w.is_relative_to(t),'use RUNNER_TEMP')
 w.mkdir(parents=True,exist_ok=True,mode=0o700);(w/'logs').mkdir();s=w/'scene';s.mkdir()
 env=dict(os.environ,JAX_CANONICAL_REPO=str(repo),JAX_DIBS_STAGE=str(s),JAX_REDHEAD_STAGE=str(w/'redhead'),JAX_SLIPPER_STAGE=str(w/'slipper'),PYTHONDONTWRITEBYTECODE='1')
 def run(label,cmd):
  with (w/'logs'/(label+'.log')).open('wb') as fp:code=sp.run(list(map(str,cmd)),cwd=w,env=env,stdout=fp,stderr=sp.STDOUT).returncode
  ck(not code,'private authoring step failed: '+label)
 for label,bld,m in [('redhead',P/'common/redhead/prepare_redhead.py','redhead'),('slipper',P/'common/build_slipper_actors.py','slipper')]:run(label,[sys.executable,bld,'--repo',repo,'--stage',w/m,'--blender',a.blender])
 for f in c.iterdir():shutil.copyfile(f,s/f.name)
 asset=j(s/'asset-proof.json');remote=s/'remote.glb'
 if a.remote:shutil.copyfile(a.remote,remote)
 else:
  # Only an explicitly permitted CC0 asset. Never fetch reference media or audio.
  req=urllib.request.Request('https://mint.gg/free-3d-models/download/tv-remote-control.glb',headers={'User-Agent':'JAX-CC0-asset-reader/1'})
  with urllib.request.urlopen(req,timeout=45) as res:raw=res.read(884369)
  remote.write_bytes(raw)
 ck(remote.stat().st_size==asset['original_bytes'] and h(remote)==asset['file_sha256'],'CC0 model changed')
 def blender(label,native,script,extra=[]):
  cmd=[a.blender,'--disable-autoexec','-b','-t','1']+([native] if native else ['--factory-startup'])+['--python-exit-code','3','--python',code/script,'--',*extra];run(label,cmd)
 run('wardrobe',[sys.executable,code/'wardrobe.py']);blender('set',None,'build_blocking.py');blender('baseline',s/'geography.blend','build_scene.py',['--donor']);blender('target',s/'geography.blend','build_scene.py')
 misc_files=list((w/'slipper'/'misc').rglob('texture.0134.png'));ck(len(misc_files)==1,'need canonical genuine Miscs')
 for label,state in [('repair-donor',s/'donor'),('repair-target',s)]:
  blender(label,state/'native.blend','source_framing_repair.py',[misc_files[0].parent,state])
  blender(label+'-fixture-clearance',state/'native.blend','fit_room_clearance.py',[state])
  blender(label+'-complete-hall',state/'native.blend','complete_hall.py',[state])
  blender(label+'-shallow-grip',state/'native.blend','refit_contested_grip.py',[code/'chosen-endcap-geometry.json',misc_files[0].parent,state])
 blender('contact',s/'native.blend','check_physics.py')
 # Non-render canonical collector; each native read in a clean Blender process.
 v=repo/'production-v1-system/v1.py'
 run('collect-baseline',[sys.executable,v,'style-collect',s/'donor',s/'donor-native.json','--threads','1']);run('collect-target',[sys.executable,v,'style-collect',s,s/'native.json','--threads','1'])
 from_state(s,w)
 run('verify-fresh',[sys.executable,P/'verify_fresh.py','--stage',w,'--blender',a.blender])
 print('Native collection complete. No picture rendered and no physical reviewer decision has been inferred.')
def from_state(s,w):
 sv=j(s/'native.json');base=j(s/'donor-native.json');num=j(w/'redhead/PUBLIC-NUMERIC-RECEIPT.json');mom=j(w/'slipper/Mom-clean-reopen.json');bro=j(w/'slipper/Brother-clean-reopen.json')
 ck(sv['frame_range']==[0,113] and not any(d['camera_inside_closed_solid'] or d['near_clip_geometry'] for d in sv['cinematic'].values()),'native physical disagreement')
 canonical={'project_commit':num['canonical_family_commit'],'rig':num['rig_geometry_sha256'],'Redhead':num,'Mother':{k:mom[k] for k in ['actor','verified_rig_sha256','verified_exact_six_body_geometry_signatures','actor_output_sha256','object_count']},'YoungerBrother':{k:bro[k] for k in ['actor','verified_rig_sha256','verified_exact_six_body_geometry_signatures','actor_output_sha256','object_count']}}
 write(s/'canonical-donor-evidence.json',canonical);spc=j(s/'spec.json');spc['donor_snapshot']='donor-native.json';ct=j(s/'contract.json')
 rf=lambda name:dict(path=name,sha256=h(s/name))
 ct['project']['canonical_donor_evidence']=rf('canonical-donor-evidence.json');ct['donor_snapshot_sha256']=h(s/'donor-native.json')
 outfit=j(s/'redhead-outfit-witness.json');fresh=j(w/'redhead/proof/actor-clean-reopen.json');outfit.update(file_bytes=num['actor_native_bytes'],sha256=num['actor_native_sha256'],verified_actual_reopened_rig=fresh['rig_geometry_hash'])
 write(s/'redhead-outfit-witness.json',outfit);ct['targets']['Redhead']['outfit_witness']=rf('redhead-outfit-witness.json')
 write(s/'contract.json',ct);deps=set(spc['dependencies']);deps.update(f.name for f in s.iterdir() if f.is_file() and f.suffix in {'.txt','.json'} and f.name!='spec.json');deps.update({'physical.json','selected-vi.srt','selected-dry-voice.json','fresh-true-contact.json','fresh-snapshot-audit.json','composition-full-mesh.json','fresh-fixture-sweep.json','upper-grid-diagnostic.json','full-aperture.json','typed-preflight.json','actual-grip-span.json'})
 primary=['spec.json',spc['source_clock'],spc['native_blend']];deps.difference_update(primary);spc['dependencies']=sorted(deps)
 immutable=primary+spc['dependencies'];ck(len(immutable)==len(set(immutable)),'duplicate immutable scene input')
 for k in ('source_clock','native_blend','style_contract','inventory','native_evidence','donor_snapshot','story_lock','asset_ledger','cinematic_plan'):
  entry=spc[k];ck((s/entry).is_file() and entry in immutable,'unbound current scene input: '+k)
 write(s/'spec.json',spc)
 def sem(st):return {k:v for k,v in st.items() if k not in {'native_sha256'}}
 def dig(v):return hashlib.sha256(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
 # These digests compare state captured by the canonical collector. Raw binaries can differ across builds.
 z=dict(frame_range=sv['frame_range'],actor_count=len(sv['actor_identities']),cameras=len(sv['cameras']),frames=len(sv['frames']),source_sha256=j(s/'source-clock.json')['source_sha256'],actual_native_sha256=h(s/'native.blend'),full_snapshot_sha256=h(s/'native.json'),donor_snapshot_sha256=h(s/'donor-native.json'),semantic_snapshot_sha256=dig(sem(sv)),semantic_donor_sha256=dig(sem(base)),sections={k:dig(v) for k,v in sem(sv).items()},role_signatures={k:{a:b for a,b in v.items() if isinstance(b,str) and len(b)==64} for k,v in sv['actor_identities'].items()})
 write(w/'preflight-numeric.json',z)
if __name__=='__main__':main()
