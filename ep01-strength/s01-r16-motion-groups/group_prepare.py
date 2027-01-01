"""Exact R16 four coherent source-cut groups. Authoring/numeric only."""
import sys,json,hashlib,os,re,zipfile,gzip,subprocess,time,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
PLAN=HERE/'group-plan.json';repo='18032010thanh-stack/jaxstory'
def must(x,m):
 if not x:raise ValueError(m)
def read(p):return json.loads(Path(p).read_bytes())
def H(b):return hashlib.sha256(b).hexdigest()
def h(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def env():
 e=os.environ
 p=read(PLAN);g=e.get("R16_GROUP","")
 must(e.get("GITHUB_ACTIONS")=="true" and e.get("RUNNER_ENVIRONMENT")=="github-hosted" and e.get("GITHUB_JOB")=="ep01-strength-r16-group" and e.get("GITHUB_REPOSITORY")==repo and g in p["groups"],"actual standard group only")
 must(e.get("GITHUB_RUN_ID","").isdigit() and re.fullmatch(r"[a-f0-9]{40}",e.get("GITHUB_SHA","")),"actual group provider identity absent")
 return e,p,g,p["groups"][g]
def exact_write(p,raw):
 must(not p.exists(),"immutable output path already exists: "+p.name)
 p.write_bytes(raw)
def wr(p,d):exact_write(p,(json.dumps(d,indent=2,ensure_ascii=False)+"\n").encode())
def prior(zp,p,download=False):
 prev=p["canonical_actual_r16_provider"]
 if download:
  must(not zp.exists(), "unexpected old reference archive path")
  ok=False
  for i in range(7):
   try:
    meta=json.loads(subprocess.check_output(["gh","api",f'repos/{repo}/actions/artifacts/{prev["numeric_artifact"]}'],timeout=22))
    must(meta['id']==prev['numeric_artifact'] and not meta['expired'] and meta['workflow_run']['id']==prev['run'] and meta['digest']=='sha256:'+prev['archive_sha256'] and meta['size_in_bytes']==prev['archive_bytes'],"prior actual numeric artifact contract differs")
    with zp.open("wb")as f:subprocess.run(["gh","api",f'repos/{repo}/actions/artifacts/{prev["numeric_artifact"]}/zip'],stdout=f,check=True,timeout=90)
    must(h(zp)==prev['archive_sha256'] and zp.stat().st_size==prev['archive_bytes'],"prior archive exact bytes differ")
    ok=True;break
   except (subprocess.SubprocessError,ValueError,OSError,KeyError):time.sleep(8)
  must(ok,"missing verified actual R16 numeric reference, no rebuild/render")
 must(zp.stat().st_size==prev['archive_bytes'] and h(zp)==prev['archive_sha256'],"prior numeric wrapper differs")
 with zipfile.ZipFile(zp)as z:
  files=z.namelist()
  must(len(files)==len(set(files))==21 and all("/" not in q and q.endswith((".json",".gz"))for q in files),"unexpected R16 safe reference entries")
  d={k:z.read(k)for k in files}
 raw=gzip.decompress(d["native-numeric.json.gz"])
 must(H(raw)==prev["raw_native_sha256"] and H(d["contract.json"])==prev["old_contract_sha256"] and H(d["donor.json"])==prev["canonical_donor_sha256"],"prior nested identity/contract hashes differ")
 return d,json.loads(raw)
def prep(job,zp):
 _,p,g,v=env()
 old,oldnative=prior(zp,p,True)
 donor=read(job/'fresh-donor.json');canon=json.loads(old['donor.json'])
 must(donor["actor_identities"]==canon["actor_identities"]==oldnative["actor_identities"] and len(canon["actor_identities"])==8,"fresh separately evaluated neutral differs from frozen canonical actual donor")
 exact_write(job/'donor.json',old['donor.json'])
 exact_write(job/'group-plan.json',PLAN.read_bytes())
 s=read(job/'spec.json')
 must(s['scene']=='s01-home' and s['output_ordinals']==[0,148] and s["native_blend"]=="Strength_V11_WORKING.blend" and s["resolution"]==[1080,1920],"prior stage basis not whole exact R16")
 must(h(job/'source-clock.json')==p['source_clock_sha256'] and h(job/'source-story.json')==p['story_sha256'],"full immutable episode source clock/story changed")
 must(read(job/'owner-palette-proof.json')['applied']['profile']==p["common_style_profile"],"R16 source grade not actually loaded")
 first,last=v['range']
 s.update(scene=g,attempt=f"r16-coherent-stock-motion-{g}",output_ordinals=[first,last],blender_first_frame=first+1,production_trial_kind="ep01_s01_r16_stock_group_motion_trial_only",preview_only=True,no_final_artifact=True)
 # Old complete-witness diagnostic profile is not a scope guard for this new group.
 deps=s['dependencies'];must('preview-actual-admission.json' in deps,"source full preflight inventory didn't prepare correctly")
 deps.remove('preview-actual-admission.json')
 extras=['fresh-donor.json','group-plan.json','group-equivalence-proof.json']
 must(not set(extras)&set(deps),"duplicate group exact dependency")
 s['dependencies']+=extras
 (job/'spec.json').write_text(json.dumps(s,indent=2,ensure_ascii=False)+'\n')
 # retain original source camera intentions, but uniquely bound this coherent group.
 q=job/'cinematic-author-draft.json';d=read(q)
 must(d['scene']=='s01-home' and [r['range'][0]for r in d['segments']]==[0,25,37,53,84,118],"not true source hard cuts")
 seg=[r for r in d['segments']if first<=r['range'][0]<=r['range'][1]<=last]
 must(seg and [r['range'][0]for r in seg]==v["hard_cut_markers"] and seg[0]['range'][0]==first and seg[-1]['range'][1]==last,"group would slice a camera beat improperly")
 seg[0]['transition']='start'
 d.update(scene=g,segments=seg);q.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
 print("Fresh canonical union and coherent source-only scope prepared",g,[first,last])
SPECIAL={
  'actual-face-and-prop-bounds.json':'native_sha256',
  'source-cues-native-review.json':'native_sha256',
  'fridge-focused-native-physical.json':'native_sha256',
  'live-misc-surface-proof.json':'actual_native_sha256',
  'native-story-prop-proof.json':'native_sha256',
  'weak_section_closure.json':'basis_sha256',
  'ceiling-source-cues.json':'native_sha256',
  'causal-frame-native.json':'sha256',
  'causal-subframe-native.json':'exact_native_sha',
  'grounded-gait-probe.json':'native_sha',
  'owner-palette-proof.json':'actual_native_sha256',
  'preview-raster-contract.json':None}
def finalize(job,zp):
 _,p,g,v=env();old,on=prior(zp,p);n=read(job/'native.json')
 canon=read(job/'donor.json');fresh=read(job/'fresh-donor.json');scope=v['range'];first,last=scope
 must(n['native_sha256']==h(job/'Strength_V11_WORKING.blend') and n['frame_range']==scope and n['blender_first_frame']==first+1 and n['engine']=='CYCLES' and n['resolution']==[1080,1920],"wrong fresh actual group native")
 must(n['actor_identities']==canon['actor_identities']==fresh['actor_identities']==on['actor_identities'],"fresh protected identities/canonical prior diverge")
 must(set(n['frames'])==set(n['diagnostics'])==set(n['cinematic'])=={str(i)for i in range(first,last+1)},"incomplete actual group")
 for k in ('inventory_sha256','roles','prop_anchors','cameras','camera_render_mapping'):
  must(n[k]==on[k],"unexpected non-motion group difference: "+k)
 for i in range(first,last+1):
  k=str(i)
  for label in ('frames','diagnostics','cinematic'):
   must(n[label][k]==on[label][k],f"actual {label} source ordinal {i} differs from accepted R16; do not render")
 q=read(job/'actual-candidate-visibility.json');oldq=json.loads(old['actual-candidate-visibility.json'])
 must(q['native_sha256']==n['native_sha256'] and q['input_numeric_sha256']==h(job/'native.json') and q['frame_range']==scope and all(q['rows'][str(i)]==oldq['rows'][str(i)]for i in range(first,last+1)),"fresh actual BVH visibility differs")
 # Reopen and directly recompute full source-quarter/door/board/etc proofs locally on
 # every fresh complete native. Only top-level native file identity naturally changes.
 current_special={}
 for name,key in SPECIAL.items():
  s=read(job/name);o=json.loads(old[name])
  if key is None:
   for k in ('source_1080_native_sha256','preview_native_sha256'):
    must(s.pop(k)==n['native_sha256'] and o.pop(k)==on['native_sha256'],name+' wrong file identity '+k)
  else:must(s.pop(key)==n['native_sha256'] and o.pop(key)==on['native_sha256'],name+' wrong native binding')
  must(s==o,name+' direct source physical/grade evidence differs; stop')
  current_special[name]=h(job/name)
 # Use strict stock generated metadata, compare before the one scoped anchor rename.
 contract=job/'contract.json';c=read(contract)
 must(c==json.loads(old['contract.json']) and h(job/'donor.json')==p['canonical_actual_r16_provider']['canonical_donor_sha256'],"fresh stock semantic episode contract differs from actual common source")
 a=c['role_anchors']
 must(len(a)==1 and a[0]['scene']=='s01-home' and a[0]['output_ordinal']==125 and a[0]['role']=='older_son',"unexpected source-role anchor registry")
 a[0]['scene']='s01-g04-fridge-reveal'
 raw=(json.dumps(c,indent=2,ensure_ascii=False)+'\n').encode()
 must(H(raw)==p['common_contract_sha256'],"common full1458 episode contract bytes would differ")
 contract.write_bytes(raw)
 report={'schema':1,'mode':'actual_loaded_native_exact_r16_source_color_motion_group_trial_only','group':g,'scope':scope,'absolute_source_frames':[2*first,2*last],
  'fresh_native_sha256':n['native_sha256'],'fresh_snapshot_sha256':h(job/'native.json'),'fresh_neutral_snapshot_sha256':h(job/'fresh-donor.json'),
  'prior_raw_native_sha256':p['canonical_actual_r16_provider']['raw_native_sha256'],'common_contract_sha256':h(contract),'canonical_donor_sha256':h(job/'donor.json'),
  'physical_art_pose_camera_exact_group_frames':last-first+1,'visibility_rows_exact':last-first+1,'full_current_source_specialized_reports_exact_except_native_file_id':current_special,
  'true_locked_group_blocks':v['blocks'],'no_artistic_motion_or_final_approval':True}
 wr(job/'group-equivalence-proof.json',report)
 print("Fresh actual native+BHV+same source physical special evidence exact",g,scope,"common contract",h(contract))
def main():
 op,*args=sys.argv[1:]
 job=Path(args[0]).resolve();priorZIP=Path(args[1]).resolve()
 if op=='prepare':prep(job,priorZIP)
 elif op=='finalize':finalize(job,priorZIP)
 else:raise SystemExit(2)
if __name__=='__main__':main()
