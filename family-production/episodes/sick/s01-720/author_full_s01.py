"""Whole S01 native editable scene; build all 184 poses from pinned real cast. This command never renders images or substitutes source footage."""
import argparse,pathlib,sys,subprocess,json,hashlib,os,shutil
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--cast-stage',type=Path,required=True);p.add_argument('--work',type=Path,required=True);p.add_argument('--blender',default='blender');a=p.parse_args();W=a.work.resolve();C=a.cast_stage.resolve();B=Path(__file__).resolve().parent;S=B/'s01';W.mkdir(parents=True,exist_ok=False);log=W/'logs';log.mkdir();os.umask(0o077);mom=W/'mom';mom.mkdir();idx=json.loads((C/'cast-index.local.json').read_text());assert idx['source_pin']=='b4cb036572b96b840bb7bb04b553ddd0688717d7'
 if os.environ.get('GITHUB_ACTIONS')=='true':assert W.is_relative_to(Path(os.environ['RUNNER_TEMP']).resolve())
 def call(tag,cmd):
  with (log/(tag+'.log')).open('wb')as f:rv=subprocess.run([str(x)for x in cmd],stdout=f,stderr=subprocess.STDOUT).returncode
  if rv:raise RuntimeError('native S01 author stage '+tag+' failed; keep diagnostic private')
 def step(tag,nat,ps,*args):call(tag,[a.blender,'-b','--disable-autoexec','-t','2',nat,'--python-exit-code','6','-P',ps,'--',*args])
 ra=idx['actors']['Mom'];src=(C/ra['path']).resolve();assert src.is_relative_to(C) and hashlib.sha256(src.read_bytes()).hexdigest()==ra['sha256']
 call('authentic-garment',[sys.executable,B/'sickMom/pajamas.py','--out',mom]);step('source-sick-mom',src,B/'sickMom/sickroom_mom.py',mom)
 raw=W/'raw';call('whole-source-base',[sys.executable,S/'prepare.py','--cast-stage',C,'--stage',raw,'--sick-mom',mom/'Family-Mom-Sick-PJs.blend','--blender',a.blender]);here=raw/'native.blend'
 for name in ['s01_source_framing','s01_live_quaternion_fix','s01_pillow_hold_r08','s01_source_fabric_and_pillow','s01_front_pillow_r10b']:
  dest=W/name;step(name,here,S/(name+'.py'),dest,*([raw]if name=='s01_pillow_hold_r08' else []));here=dest/'native.blend'
 dest=W/'720';dest.mkdir();step('native-owner-720',here,S/'prepare_720.py',dest/'native.blend');j=W/'scene';j.mkdir();step('real-family-spacing',dest/'native.blend',S/'place_real_family_r12.py',j);shutil.copyfile(raw/'members.json',j/'members.json');step('actual-all-184-intersections',j/'native.blend',S/'s01_every_actor_prop.py',j/'members.json');q=json.loads((j/'all184-actor-fixture.json').read_text());assert q['ranges']==184 and all(not x['between_actors'] for x in q['rows']),'actual S01 family crossing: hold';print('authored all184 poses; no source screen or pixel render')
if __name__=='__main__':main()
