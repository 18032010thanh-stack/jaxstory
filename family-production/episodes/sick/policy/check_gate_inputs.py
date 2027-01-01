"""Refuse preflight if a declared source, registry pointer, verified digest, or scope differs. Never writes a review or calls render."""
from pathlib import Path
import argparse,hashlib,json,os,sys
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 a=argparse.ArgumentParser();a.add_argument('--job',required=True,type=Path);a.add_argument('--repo',required=True,type=Path);a.add_argument('--ready-for-init',action='store_true');x=a.parse_args();j=x.job.resolve();r=x.repo.resolve();s=json.loads((j/'spec.json').read_text());deps=set(s['dependencies']);assert s['dialogue_script'] if 'dialogue_script' in s else True
 names=['spec.json',s['source_clock'],s['native_blend'],*s['dependencies']];assert len(set(names))==len(names) and all(n not in {'job.json','.run.lock'} and not n.startswith(('chunks/','staging/','review/')) for n in names),'invalid or duplicate immutable input path'
 def get(n):
  p=j/n;assert not p.is_symlink() and p.resolve().is_relative_to(j) and p.is_file(),n
  return p
 c=json.loads(get(s['style_contract']).read_text());clock=json.loads(get(s['source_clock']).read_text());snap=json.loads(get(s['native_evidence']).read_text());don=json.loads(get(s['donor_snapshot']).read_text())
 for k in ('style_contract','inventory','native_evidence','donor_snapshot','story_lock','asset_ledger','physical_review','cinematic_plan'):assert s[k] in deps,k
 lacking=sorted(n for n in deps if not (j/n).is_file());allowed=set() if x.ready_for_init else {s['physical_review']};assert set(lacking)<=allowed,('missing',lacking)
 assert c['donor_snapshot_sha256']==sha(get(s['donor_snapshot'])) and c['source_clock_sha256']==sha(get(s['source_clock'])) and c['story_sha256']==sha(get(s['story_lock'])) and snap['native_sha256']==sha(get(s['native_blend'])) and snap['inventory_sha256']==sha(get(s['inventory'])) and len(snap['frames'])==134 and snap['frame_range']==[907,1040] and don['actor_identities']==snap['actor_identities']
 assert all(not f['near_clip_geometry'] and not f['camera_inside_closed_solid'] for f in snap['cinematic'].values())
 for po in (*[c['verified_dry_voice_candidates'][n] for n in ('matched_cues','subtitle','cue_sheet')],c['dialogue_script'],c['language_policy']['owner_approval'],c['project']['canonical_donor_evidence'],c['targets']['Redhead']['outfit_witness'],*[a['role_evidence'] for a in c['source_roles'].values()]):
  assert po['path'] in deps and po['sha256']==sha(get(po['path']))
 rx=json.loads(get('physical-gallery-all-actors-verify.json').read_text());assert rx['native_sha256']==sha(get(s['native_blend'])) and len(rx['rows'])==32 and min(t[3] for t in rx['rows'])>.05
 for fn in ['physical-gallery-recess.json','physical-gallery-all-actors-verify.json','geometry-evidence.json','quick-physical.json','interior-enclosure.json','surface-contacts.json','gait-adjustments.json']:assert fn in deps and get(fn).is_file(),fn
 assert json.loads(get('interior-enclosure.json').read_text())=={'all_casts':40066,'uncovered':[],'grid':[13,23]}
 # Original numeric guards. The owner-Vietnamese contract needs the separately pinned owner-authorized VI patch; it is not the historical default policy.
 if x.ready_for_init:
  assert sha(r/'production-v1-system/family_policy.py')=='fa0f0681c4e577772b2605ffe5c7cc5c23808223ecbc78e2516f9b54b9919dd3';sys.path.insert(0,str(r/'production-v1-system'));import style_guard as guard
  guard.validate(j,s,clock);print('ACTUAL_V1_1_STYLE_VALIDATE_ACCEPTED_CURRENT_DEPENDENCIES')
 else:print('NATIVE_PREFLIGHT_SOURCES_VERIFIED; waiting for actual independent physical.json and Root; NOT render authority.')
if __name__=='__main__':main()
