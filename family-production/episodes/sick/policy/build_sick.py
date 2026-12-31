"""Entrypoint: reconstruct S05 in ephemeral storage, then collect official non-render preflight. Does not run init or render."""
from pathlib import Path
import os,subprocess,sys,argparse
def main():
 p=argparse.ArgumentParser();p.add_argument('--cast-stage',type=Path,required=True);p.add_argument('--repo',type=Path,required=True);p.add_argument('--scene-code',type=Path,required=True);p.add_argument('--stage',type=Path,required=True);p.add_argument('--blender',default='blender');a=p.parse_args();d=a.stage.resolve();c=a.scene_code.resolve();r=a.repo.resolve();h=Path(__file__).resolve().parent
 if os.getenv('GITHUB_ACTIONS')=='true':assert d.is_relative_to(Path(os.environ['RUNNER_TEMP']).resolve()) and a.cast_stage.resolve().is_relative_to(Path(os.environ['RUNNER_TEMP']).resolve())
 subprocess.run([sys.executable,c/'prepare_s05.py','--cast-stage',a.cast_stage,'--stage',d,'--blender',a.blender],check=True)
 j=d/'job'; logs=d/'protected_logs';logs.mkdir()
 def run(k,cmd):
  with (logs/(k+'.log')).open('wb') as out:rc=subprocess.run(list(map(str,cmd)),stdout=out,stderr=subprocess.STDOUT).returncode
  if rc:raise RuntimeError('Failed private native preparation during '+k+'. No rendering permission.')
 for k in ('check_camera_evidence','check_scene_contacts','check_inner_grid'):run(k,[a.blender,'-b','--disable-autoexec','-t','1',j/'native.blend','--python-exit-code','4','-P',c/(k+'.py')])
 run('prepare_s05_policy',[sys.executable,h/'prepare_policy.py','--scene-stage',d,'--scene-code',c,'--repo',r,'--blender',a.blender])
 run('official_original_collector',[sys.executable,r/'production-v1-system/v1.py','style-collect',j,j/'native.json','--threads','2'])
 run('actual_pointer_hash_audit',[sys.executable,h/'check_gate_inputs.py','--job',j,'--repo',r])
 print('Fully prepared SICK/S05 V1.1 private runner basis; zero media has been rendered.')
if __name__=='__main__':main()
