"""Fail closed on accepted actual R27 source equivalence for nonproduction phone motion only.
No render, no stage approval, no cross-run raw frame carry or fake provider.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'phone-preview'))
from source_equivalence_projection import semantic_projection
import argparse,hashlib,json,subprocess,sys,os
def digest(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def H(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def content(d):return {k:v for k,v in d.items()if k!='native_sha256'}
SOURCE='26bebd0499d2760067a26cdc307b5ca82acd3618005fcf679bd1ed36ecd2754e'
ACCEPTED='9f835f612af97e20016184ec6f8fbc068f7bacb1'
ACCEPTED_NATIVE='ebff786778bb4c02660298cd0643b0e81a26dd7af7d96819a91b2fbe3e28e961'
ACCEPTED_SNAPSHOT='507ad75d68df9875a8b014a7933c5cc7e3c6547e3d959e3cfd7b1d3a0c1a4aa7'
ACCEPTED_JOB='621ca2b488bffe7222cd9bbd0d330204e8b888dd061f79e92ccdc0d80abfc169'
PIN='19e16a30c34973455f991e87dd6a2b1e7f597bd4c8187d4b03058720d5142a78'
def check_source_code(ep):
 ref=ep/'provider/phone-preview/accepted-r27-basis.json';assert digest(ref)==PIN
 r=read(ref);assert r['accepted_source_commit']==ACCEPTED and r['source_sha256']==SOURCE
 assert len(r['source_code_accepted_git_blob_sha1'])==29
 for n,h in r['source_code_accepted_git_blob_sha1'].items():
  f=ep/n;assert f.is_file() and not f.is_symlink()
  got=subprocess.check_output(['git','hash-object',str(f)],text=True).strip();assert got==h,('R27 accepted source code drift',n,h,got)
 print('Accepted exact R27 recipe git blobs verified',len(r['source_code_accepted_git_blob_sha1']),flush=True)
def inspect(job,out):
 J=Path(job);r=read(J/'accepted-r27-basis.json');assert digest(J/'accepted-r27-basis.json')==PIN
 assert r['accepted_actual_native_sha256']==ACCEPTED_NATIVE and r['accepted_actual_snapshot_sha256']==ACCEPTED_SNAPSHOT and r['accepted_raw_job_sha256']==ACCEPTED_JOB
 N=read(J/'native.json');s=read(J/'spec.json');c=read(J/'source-clock.json');assert c['source_sha256']==SOURCE and s['preview_only']is False and s['production_trial_kind']=='ep03_s01_r29_full1080_mute_candidate' and s['resolution']==[1080,1920] and s['output_ordinals']==[0,163]
 assert N['native_sha256']==digest(J/'native.blend') and N['frame_range']==[0,163] and N['resolution']==[1080,1920] and N['engine']=='CYCLES'
 p=read(J/'phone-native-resolution-proof.json');assert p['source_full1080_native_sha256']==N['native_sha256'] and p['only_resolution_changed']and p['before']['resolution']==[1080,1920]and p['after']['resolution']==[432,768]
 assert all(p['before'][k]==p['after'][k]for k in p['before']if k!='resolution') and p['before']['engine']=='CYCLES' and p['before']['samples']==16
 S=read(J/'shade-light-loaded.json');O=read(J/'actual-visual-rays.json');V=read(J/'official-pair-visibility.json');A=read(J/'active-all-story-physics.json');C=read(J/'custody-semantic.json');L=read(J/'live-face.json');G=read(J/'true-ground-support.json');W=read(J/'wrap-semantic.json');X=read(J/'complete-source-causal-supplement.json')
 assert X['native_sha256']==N['native_sha256'] and not X['issues'] and [q['ordinal']for q in X['actual_omitted_beat_visibility_observations']]==[*range(17,37),*range(102,134)]
 assert sorted([q['ordinal']for q in O['observations']]+[q['ordinal']for q in X['actual_omitted_beat_visibility_observations']])==list(range(164))
 page=read(J/'calendar-motion-loaded.json');frozen=read(J/'calendar-frozen-delta.json')
 assert page['native_sha256']==N['native_sha256'] and not page['issues']and page['actual_render_visible_leaf_ordinals']==list(range(17,37)) and page['actual_pulse_peaks']==[19,20,23,26,27,32,33]
 assert page['actual_release_ordinals']==[17,21,24,28,29,30,34,35,36] and len(page['actual_20_source_page_contact_release_rows'])==20
 assert frozen['after_native_sha256']==N['native_sha256']and not frozen['issues']and frozen['only_native_right_arm_inside_calendar_scope_changed']and frozen['accepted_original_witness_ordinals_exact']==[0,49,90,148]
 assert set(N['prop_anchors'])-{'Calendar day-count physical top hinge'} and 'Calendar day-count physical top hinge'in N['prop_anchors']
 actual=semantic_projection(N,S,O,A,V,C,L,G,W,H,content)
 exp=r['semantic_hashes'];assert set(exp)==set(actual)
 diffs=[k for k in exp if exp[k]!=actual[k]]
 result={'status':'PASS accepted R27 source outside explicit R28 calendar delta, actual new source movement and full1080 native candidate equivalence; independent A5/Root still required, no stage/pixels' if not diffs else 'HOLD full1080 candidate source basis differs; no render','accepted_native_sha256':ACCEPTED_NATIVE,'accepted_snapshot_sha256':ACCEPTED_SNAPSHOT,'accepted_render_job_sha256':ACCEPTED_JOB,'current_actual_full1080_native_sha256':N['native_sha256'],'current_actual_snapshot_sha256':digest(J/'native.json'),'actual_source_clock_sha256':digest(J/'source-clock.json'),'source_basis_file_sha256':digest(J/'accepted-r27-basis.json'),'actual_semantic_hashes':actual,'actual_explicit_calendar_loaded_sha256':digest(J/'calendar-motion-loaded.json'),'actual_same_runner_preserved_original_objects_sha256':digest(J/'calendar-frozen-delta.json'),'same_source_required_r28_calendar_delta':True,'all_exact_semantic_invariants':not diffs,'different_semantic_fields':diffs,'actual_164_source_visible_causal_observations':164,'actual_source_visibility_112_plus52':True,'same_source_camera_aspect_resolution_only':True,'no_cross_run_pixels_or_stage_lock':True}
 Path(out).write_text(json.dumps(result,indent=2)+'\n');assert not diffs,diffs
 print('Exact accepted R27 outside authorized R28 calendar delta on current full1080 candidate:',len(actual),'all equal; source all164 visible, no independent approval',flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('source-code','actual'));p.add_argument('root',type=Path);p.add_argument('out',type=Path,nargs='?');a=p.parse_args()
 if a.mode=='source-code':assert a.out is None;check_source_code(a.root)
 else:assert a.out is not None;inspect(a.root,a.out)
