"""Rebuild candidate later native source from pinned approved donors and original authored sets.
No render, no provider trigger, no stage/cast/camera/art approval. The R24 authoring baseline
was locally evaluated; R25 optical/R26 context rebases are explicit candidates, not approved scenes.
All coherent S02–S06 scopes require separate reopened official GitHub and human-independent QA.
"""
from pathlib import Path
import argparse,hashlib,subprocess,sys,shutil,json
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--work',required=True,type=Path);p.add_argument('--blender',required=True,type=Path)
p.add_argument('--redhead',required=True,type=Path);p.add_argument('--dad',required=True,type=Path)
p.add_argument('--slipper-cast-e',required=True,type=Path);p.add_argument('--misc',required=True,type=Path)
p.add_argument('--opening-candidate',choices=['r24-authoring','r25-optical','r26-context'],required=True)
p.add_argument('--threads',type=int,default=2)
a=p.parse_args();here=Path(__file__).resolve().parent;package=here.parent;work=a.work.resolve()
assert not work.exists();assert a.redhead.is_file() and a.dad.is_file() and a.slipper_cast_e.is_file() and a.misc.is_dir()
assert a.redhead.with_suffix('.inventory.json').is_file();assert 1<=a.threads<=4
work.mkdir(parents=True);priv=work/'private-style-input';priv.mkdir();verify=work/'reopened';verify.mkdir()
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def run_native(script,*paths,blend=None):
 script=script.resolve();cmd=[str(a.blender.resolve()),'-b']+([str(blend.resolve())]if blend else['--factory-startup'])
 cmd+=['--disable-autoexec','-t',str(a.threads),'--python-exit-code','1','-P',str(script),'--',*[str(Path(q).resolve())for q in paths]]
 subprocess.run(cmd,check=True)
inputs={k:sha(v)for k,v in [('redhead',a.redhead),('dad',a.dad),('slipper_cast_e',a.slipper_cast_e)]}
source=work/'props';subprocess.run([sys.executable,str(package/'prepare_props.py'),str(source)],check=True)
support=priv/'mom-brother.blend';run_native(package/'extract_family_support.py',a.misc,support,blend=a.slipper_cast_e)
sets=priv/'selfbuilt-original-sets.blend';run_native(package/'build_slippers.py',sets,source/'earth.png')
current=priv/'native-stage.blend';run_native(here/'stage_native_later_audited.py',a.redhead,support,a.dad,a.misc,source,current,blend=sets)
steps=[(package/'stage_repair.py',[source]),(package/'stage_contacts.py',[]),(package/'seam_repair.py',[]),(package/'last_contact_optics.py',[]),(package/'wrapping_props_r13.py',[]),(package/'opening_physical_r21.py',[]),(package/'opening_final_r22.py',[]),(package/'opening_clear_single_r23.py',[])]
if a.opening_candidate in ('r25-optical','r26-context'):steps.append((package/'opening_optical_r25.py',[]))
if a.opening_candidate=='r26-context':steps.append((package/'opening_context_r26.py',[]))
steps.extend((package/n,[])for n in ('later_scene_finish.py','later_scene_contacts_r16.py','later_scene_clearance_r17.py','later_scene_settle_r18.py'))
steps.extend((here/n,[])for n in ('tail_original_flash.py','holiday_camera_clearance.py','source_pile_seating.py','causal_prop_visibility_and_bite.py','floor_slipper_support.py','seated_shoe_readability.py','pile_camera_readability.py'))
script_hashes={str(x.relative_to(package)):sha(x)for x,_ in steps};script_hashes[str((here/'stage_native_later_audited.py').relative_to(package))]=sha(here/'stage_native_later_audited.py')
# Save and reopen only actual candidate stage. Intermediates remain local runner-private, no raw publish.
# Portable extraction prior to later prop edits maintains original source relative paths.
for i,(script,extra)in enumerate(steps):
 if script.name=='holiday_camera_clearance.py':
  portable=work/'portable';run_native(package/'portable_native.py',portable,blend=current);current=portable/'native.blend'
 if script.name in ('holiday_camera_clearance.py','source_pile_seating.py','causal_prop_visibility_and_bite.py','floor_slipper_support.py','seated_shoe_readability.py','pile_camera_readability.py'):dst=portable/f'{i:02d}-{script.stem}.blend'
 else:dst=priv/f'{i:02d}-{script.stem}.blend'
 run_native(script,*extra,dst,blend=current);current=dst
expected=sha(current)
for script,name,extras in [(here/'verify_causal_props_reopened.py','causal',[]),(here/'verify_floor_support_reopened.py','floor',[]),(here/'verify_seated_support_reopened.py','seated-support',[]),(here/'verify_pile_camera_reopened.py','pile-optical',[]),(here/'preflight_later_audited.py','optical',[]),(here/'later_scene_semantic_audited.py','semantic',[]),(package/'active_collision_later.py','active',[]),(package/'provider/face_live_preflight_r24.py','live',[a.misc]),(here/'collect_inventory_later_audited.py','inventory',[])]:run_native(script,*extras,verify/(name+'.json'),blend=current);assert sha(current)==expected
for name,key in [('causal','issues'),('floor','issues'),('seated-support','issues'),('pile-optical','issues'),('optical','issues'),('semantic','issues'),('active','candidate_intersections')]:assert not json.loads((verify/(name+'.json')).read_text())[key],f'{name}: actual source diagnostic HOLD; see generated evidence'
(work/'candidate-evidence.json').write_text(json.dumps({'status':'later native authoring candidate only; no render or stage approval','opening_source_candidate':a.opening_candidate,'inputs_sha256':inputs,'source_code_sha256':script_hashes,'actual_native_sha256':expected,'reopened_evidence_sha256':{f.name:sha(f)for f in verify.glob('*.json')}},indent=2)+'\n')
print('Exact candidate',current,expected,'No render; separate coherent scene scopes and genuine provider QA required.')
