from pathlib import Path
import os,sys,shutil,subprocess,json,argparse
from garments import main as garments
def main():
 k=argparse.ArgumentParser();k.add_argument('--cast-stage',required=True,type=Path);k.add_argument('--repo',required=True,type=Path);k.add_argument('--stage',required=True,type=Path);k.add_argument('--blender',default='blender');a=k.parse_args();c=a.cast_stage.resolve();w=a.stage.resolve();r=a.repo.resolve();assert not w.exists() and json.loads((c/'cast-index.local.json').read_text())['source_pin']=='b4cb036572b96b840bb7bb04b553ddd0688717d7';os.umask(0o077);w.mkdir(parents=True);t=w/'neighbors';(t/'misc').mkdir(parents=True)
 if os.environ.get('GITHUB_ACTIONS')=='true':assert all(q.is_relative_to(Path(os.environ['RUNNER_TEMP']).resolve()) for q in [c,w])
 for i in [18,102,133,98]:
  old=c/'redhead/donor/Misc'/f'texture.{i:04d}.png';shutil.copyfile(old,t/'misc'/f'{i:04d}.png')
 garments(w/'clothes');env=dict(os.environ,FAMILY_BUILD_DIR=str(w),FAMILY_PINNED_REPO=str(r),FAMILY_C6_EDITABLE=str(c/'redhead/donor/Teacher_C6_EDITABLE.blend'));h=Path(__file__).resolve().parent
 for tag,pre,tail in [('build',[],[]),('reopen',[t/'Family-Sick-Neighbors.blend'],['--','--verify'])]:
  with (w/(tag+'.private-log')).open('wb') as out:cp=subprocess.run(list(map(str,[a.blender,'--disable-autoexec','-t','2','-b',*pre,'--python-exit-code','5','-P',h/'neighbors.py',*tail])),env=env,cwd=w,stdout=out,stderr=subprocess.STDOUT)
  assert cp.returncode==0,tag
 print('Four native neighbor candidate collections cleanly reopened; no render or image approval.')
if __name__=='__main__':main()
