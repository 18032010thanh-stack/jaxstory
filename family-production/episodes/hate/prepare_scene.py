"""Rebuild HATE S01 from clean upstream actor donor files at runtime, without rendering.
The caller obtains Dad and Redhead via the independently reviewed pinned restore recipes.
The temporary stage contains protected upstream-derived assets; NEVER upload or commit the stage.
Only the external canonical renderer can issue a stage pass or create an image.
"""
from pathlib import Path
import os,sys,argparse,shutil,subprocess as sp,json,hashlib
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb')as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def out(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 for nm in ['repo','stage','dad-native','redhead-native']:ap.add_argument('--'+nm,type=Path,required=True)
 ap.add_argument('--blender',default='blender');a=ap.parse_args();os.umask(0o077)
 w=a.stage.resolve();r=a.repo.resolve(strict=True);p=Path(__file__).resolve().parent;src=p/'continuity';auth=p/'authoring'
 if w==r or w.is_relative_to(r) or r.is_relative_to(w) or w.is_relative_to(p) or p.is_relative_to(w):raise ValueError('stage may not overlap repository/recipe')
 if w.exists() and (not w.is_dir() or any(w.iterdir())):raise ValueError('new empty stage required')
 if os.environ.get('GITHUB_ACTIONS')=='true':
  tmp=Path(os.environ['RUNNER_TEMP']).resolve(strict=True)
  if w==tmp or not w.is_relative_to(tmp):raise ValueError('runtime files only permitted inside RUNNER_TEMP')
 expected=json.load(open(src/'contract.template.json'))['project']['commit']
 actual=sp.check_output(['git','-C',str(r),'rev-parse','HEAD'],text=True).strip()
 if actual!=expected:raise ValueError('wrong native system version')
 w.mkdir(exist_ok=True,parents=True,mode=0o700);s=w/'S01';(s/'deps').mkdir(parents=True);(w/'props').mkdir()
 spath=s/'spec.json';shutil.copy2(src/'spec.template.json',spath)
 for f in ['source-clock.json','source-roles-evidence.json','source-camera-evidence.json','assets.json','asset-rights-evidence.json','story.json','cinematic.json','dialogue-script-vi.txt','owner-language-approval.json']:shutil.copy2(src/f,s/f)
 shutil.copy2(src/'dad-hate-vi.srt',s/'dad-hate-vi.srt')
 for fn in ['keyboard.glb','screen.glb']:
  shutil.copy2(p/'props'/fn,w/'props'/fn);shutil.copy2(w/'props'/fn,s/'deps'/fn)
 for role,nat in [('Dad',a.dad_native),('Redhead',a.redhead_native)]:shutil.copy2(nat.resolve(strict=True),s/'deps'/('Family-'+role+'-Actor-Only.blend'))
 shutil.copy2(auth/'glyph-outlines.json',s/'glyph-outlines.json')
 env={**os.environ,'FAMILY_EPISODE_WORK':str(w),'FAMILY_JAX_REPOSITORY':str(r),'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'}
 def b(script,blend=None):
  cmd=[a.blender,'--disable-autoexec','-b']+([str(blend)] if blend else [])+['-t','1','--python-exit-code','1','--python',str(auth/script)]
  sp.run(cmd,check=True,env=env,cwd=w)
 b('load_native_actor_set.py')
 b('build_room_and_prepare_motion.py',s/'actorbank.blend')
 for f in ['assign_anchors.py','localize_inputs.py','solve_palm_contact.py','plan_card_draw_times.py','clear_card_occlusion.py','seat_fit.py','desk_clearance.py','face_safe_framing.py','preserve_comment_depth.py','actual_glyph_checks.py','actual_feet_palm_checks.py','face_visibility.py']:b(f,s/'native.blend')
 v=json.load(open(s/'inventory.json'));owned={k['object']:k['material_roles'] for k in v['actors']['Redhead']['parts']if 'material_roles'in k}
 for nm in ['Left Arm','Left Leg','Right Arm','Right Leg','Torso']:assert set(owned['Redhead | '+nm].values())=={'wardrobe'},nm
 g=json.load(open(s/'glyph-retest.json'));assert all(x[3]>0 and x[7]==x[8] for x in g['rows']),'ink occluded'
 f=json.load(open(s/'body-contact-all.json'));assert len(f['rows'])==191 and max(max(abs(a) for a in x['sole_z']) for x in f['rows'])<.002,'sole check'
 report={'native_sha256':sha(s/'native.blend'),'inventory_sha256':sha(s/'inventory.json'),'actor_clothing_region_count':sum(set(x.values())=={'wardrobe'} for x in owned.values()),'clock_sha256':sha(s/'source-clock.json'),'glyph_ray_count':sum(x[8]for x in g['rows']),'face_clothing_regions_inventoried':owned,'review':'Non-render preparation only. No V1.1/V1.2 signoff, no source scene picture or soundtrack here. Do not publish temporary native or restored assets.'}
 out(w/'base-construction.json',report)
 shutil.copy2(auth/'camera-poses.json',w/'camera-poses.json');shutil.copy2(src/'vi-timebound-cue-map.json',s/'vi-timebound-cue-map.json');shutil.copy2(src/'source-evidence-summary.json',s/'source-evidence-summary.json')
 for script in ['rebuild.py','window.py','desk_return.py','correct_hero.py','avatar_margin.py','keyboard_wrist_clearance.py']:b(script,s/'native.blend')
 b('verify_scene_inventory.py',s/'native.blend')
 b('reopen_packed_materials.py',s/'native.blend')
 for script,name in [('geometry_probe.py','optical-measurements.json'),('ink_and_face.py','type-and-faces.json'),('eye_avatar.py','retinal-source-check.json'),('check_current_physical.py','current-physics.json')]:
  b(script,s/'native.blend');shutil.copyfile(w/name,s/name)
 phy=json.loads((s/'current-physics.json').read_bytes());assert phy['native_sha256']==sha(s/'native.blend') and phy['frames']==191 and phy['all_four_on_actual_floor'] and not phy['actual_arms_to_desk_intersections'] and not phy['thigh_chip'] and not any(phy['torso_back'])
 report={'native_sha256':sha(s/'native.blend'),'inventory_sha256':sha(s/'inventory.json'),'clock_sha256':sha(s/'source-clock.json'),'technical_only':'Fresh measured native geometry, no render or audio/visual, no automatic signoff.'};out(w/'prepare-receipt.json',report)
if __name__=='__main__':main()
