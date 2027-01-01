#!/usr/bin/env python3
"""Build the editable SICK/S05 visual projection from public-safe original source CODE. NEVER render.
Requires temp-only cast suite with Redhead, Mom, Grandpa, prepared from the authorized pinned source.
Keep stage JOB natives and all rasters private; root publishes only authorized rendered products/receipts.
"""
from pathlib import Path
import argparse,hashlib,json,os,shutil,subprocess
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cast-stage',type=Path,required=True);p.add_argument('--stage',type=Path,required=True);p.add_argument('--blender',default='blender');a=p.parse_args()
 base=a.cast_stage.resolve(strict=True);w=a.stage.resolve();kit=Path(__file__).parent.resolve(); assert not w.is_relative_to(base) and not base.is_relative_to(w)
 assert not w.exists() or (w.is_dir() and not any(w.iterdir()))
 if os.getenv('GITHUB_ACTIONS')=='true':
  rt=Path(os.environ['RUNNER_TEMP']).resolve();assert w.is_relative_to(rt) and base.is_relative_to(rt) and w!=rt
 os.umask(0o077);w.mkdir(parents=True,exist_ok=True,mode=0o700);job=w/'job';dep=job/'donors';dep.mkdir(parents=True)
 def run(tag,fp,meth,extra=()):
  cmd=[a.blender,'-t','2','--disable-autoexec','-b']+([str(fp)] if fp else [])+['--python-exit-code','5','--python',str(kit/meth)]+list(map(str,extra))
  with (w/(tag+'.private-log')).open('wb') as out:result=subprocess.run(cmd,cwd=w,stdout=out,stderr=subprocess.STDOUT)
  if result.returncode:raise SystemExit('native build failed: '+tag+' (private logs only)')
 idx=json.loads((base/'cast-index.local.json').read_text()); assert idx['source_pin']=='b4cb036572b96b840bb7bb04b553ddd0688717d7'
 for who,dest in [('Redhead','Family-Redhead-Actor-Only.blend'),('Mom','Family-Mom-Actor-Only.blend'),('Grandpa','Family-Spelling-Support.blend')]:
  rec=idx['actors'][who];old=(base/rec['path']).resolve(strict=True);assert old.is_relative_to(base) and hashlib.sha256(old.read_bytes()).hexdigest()==rec['sha256'];shutil.copyfile(old,dep/dest)
 run('original_geometry',None,'spaces.py');run('staging',w/'SICK-stair-dining.blend','stage.py')
 # One clean load, then versioned repair to actual structural surfaces and frozen seat geometry.
 run('repair',job/'native.blend','fix_r03.py');run('kitchen_repair',job/'native.blend','fix_dining.py');run('swat_contact',job/'native.blend','fix_swat.py');run('corrected_room_closure',job/'native.blend','close_architecture.py');run('source_projection_r13',job/'native.blend','s05_production_projection.py',['--',job]);run('source_swat_r13',job/'native.blend','hold_and_deflect_germ.py',['--',job]);run('recess_full_gallery_r14',job/'native.blend','recess_gallery.py',['--',job]);run('correct_actual_r14_film_finish',job/'native.blend','s05_finish_retake_15.py',['--',job]);run('recompute_source_timed_swat',job/'native.blend','hold_and_deflect_germ.py',['--',job]);run('correct_visible_front_legs',job/'native.blend','s05_finish_understructure.py',['--',job]);run('clear_full_follow_through',job/'native.blend','s05_finish_wrist_clearance.py',['--',job]);run('inventory',job/'native.blend','inventory.py');run('secure_temp_dependencies',job/'native.blend','pack_inputs.py');run('surface_verification',job/'native.blend','check_surface_contacts.py')
 run('check_static_gallery_r14',job/'native.blend','verify_gallery_clearance.py');run('actual_source_geo_r13',job/'native.blend','full_s05_geom_r13.py',['--',job/'inventory.json',job/'source-geometry-r13.json'])
 run('separate_genuine_surfaces',job/'native.blend','s05_separate_surface_projection.py',['--',job/'declared-surfaces.json'])
 verify=json.loads((job/'surface-contacts.json').read_text()); assert len(verify)==134
 for frame in verify:
  for w0,feet in frame['contacts'].items():
   if 71<=frame['f']<=102:assert -.0021<min(f['gap'] for f in feet if f)<0
   else:assert .00397<=min(f['gap'] for f in feet if f)<=.00403,(frame['f'],w0)
 print('Prepared SICK S05 scene: 134 frames, no render or raw artifact publication. Independent gate still required.')
if __name__=='__main__':main()
