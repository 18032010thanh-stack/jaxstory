import argparse,json,os,sys,shutil,subprocess
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--cast-stage',required=True,type=Path);p.add_argument('--stage',required=True,type=Path);p.add_argument('--sick-mom',required=True,type=Path);p.add_argument('--blender',default='blender');a=p.parse_args()
 c=a.cast_stage.resolve();r=a.stage.resolve();here=Path(__file__).resolve().parent;assert not r.exists() or not any(r.iterdir());os.umask(0o077);r.mkdir(parents=True,exist_ok=True);(r/'donors').mkdir()
 if os.environ.get('GITHUB_ACTIONS')=='true':assert all(q.is_relative_to(Path(os.environ['RUNNER_TEMP']).resolve()) for q in [r,c,a.sick_mom.resolve()])
 idx=json.loads((c/'cast-index.local.json').read_text());assert idx['source_pin']=='b4cb036572b96b840bb7bb04b553ddd0688717d7'
 for who in ('Mom','Grandpa','Brother','Redhead','Dad','BabySister'):shutil.copyfile(a.sick_mom if who=='Mom' else c/idx['actors'][who]['path'],r/'donors'/(who+'.blend'))
 shutil.copyfile(c/idx['actors']['Mom']['path'],r/'donors/Mom-daywear.blend');shutil.copyfile(c/'cast-index.local.json',r/'cast-index.local.json')
 for tag,cmd in [('space',[]),('prep',[r/'S01-spatial-base.blend']),('contacts',[r/'native.blend'])]:
  with (r/(tag+'.local.log')).open('wb') as f:result=subprocess.run([a.blender,'-b','--disable-autoexec','-t','2',*map(str,cmd),'--python-exit-code','6','--python',str(here/({'space':'spatial.py','prep':'stage.py','contacts':'contact_repair.py'}[tag]))],cwd=r,stdout=f,stderr=subprocess.STDOUT)
  if result.returncode:raise RuntimeError('Native S01 '+tag+' failed; inspect local diagnostic, do not publish source material.')
 print('S01 prepared privately for physical and source correspondence review; no render.')
if __name__=='__main__':main()
