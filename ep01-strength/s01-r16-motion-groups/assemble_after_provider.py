"""Package ONLY independently stock-aggregated, complete actual GitHub R16 groups. No render."""
from pathlib import Path
import argparse,json,hashlib,sys,tempfile,subprocess,shutil
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'production-v1-system'))
import v1
plan=json.loads((Path(__file__).resolve().parent/'group-plan.json').read_text())
def must(x,m):
 if not x:raise ValueError(m)
def h(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_bytes())
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('out',type=Path);a.add_argument('aggregate_directories',type=Path,nargs=4);n=a.parse_args()
 out=n.out.resolve();roots=sorted(set(p.resolve()for p in n.aggregate_directories))
 must(len(roots)==4 and not out.exists() and not any(out.is_relative_to(r)or r.is_relative_to(out)for r in roots),'new packaging destination, four distinct stock aggregate directories required')
 by_scene={};frames={};old=plan['canonical_actual_r16_provider']
 for r in roots:
  j=v1.load_job(r);s=j['spec'];g=s['scene'];must(g in plan['groups'] and g not in by_scene and s['episode']==plan['episode'],'unexpected or duplicate actual group')
  scope=plan['groups'][g]['range'];must(s['output_ordinals']==scope and s['blender_first_frame']==scope[0]+1 and s['resolution']==plan['resolution'] and s.get('preview_only') is True and s.get('no_final_artifact') is True,'wrong complete source group')
  eq=read(r/'group-equivalence-proof.json');must(eq['group']==g and eq['scope']==scope and eq['common_contract_sha256']==h(r/'contract.json')==plan['common_contract_sha256'] and eq['canonical_donor_sha256']==h(r/'donor.json')==old['canonical_donor_sha256'] and h(r/'source-clock.json')==plan['source_clock_sha256'],'group common full episode contract/clock/cast changed')
  got,missing=v1.scan(r,j,deep=True);origins=v1.runner_provenance(r,j,got)
  must(not missing and set(got)==set(origins)==set(range(scope[0],scope[1]+1)) and not set(got)&set(frames),'actual stock group incomplete or overlap')
  ids={(a['run']['run_id'],a['run']['run_attempt'],a['run']['job_id']) for a in origins.values()};must(len(ids)==1 and all(not a.get('carry_chain') for a in origins.values()),'group not from a single fresh actual aggregate provider; no carry')
  by_scene[g]={'scope':scope,'job_sha256':h(r/'job.json'),'run_identity':list(next(iter(ids))),'frames':{str(i):{'file_sha256':v[1]['file_sha256'],'decoded_rgb_sha256':v[1]['decoded_rgb_sha256']}for i,v in got.items()}}
  frames.update(got)
 must(set(by_scene)==set(plan['groups']) and len({tuple(a['run_identity'])for a in by_scene.values()})==4 and set(frames)==set(range(149)),'four separately verified actual groups required for whole149')
 out.parent.mkdir(parents=True,exist_ok=True);temp=Path(tempfile.mkdtemp(prefix='.ep01-r16-motion-QA-',dir=out.parent))
 try:
  p=temp/'EP01_R16_S01_actual_whole149_mute_QA_NOT_FINAL.mp4'
  with (temp/'encode.log').open('wb')as log:v1.encode_picture([frames[i][0]for i in range(149)],p,log)
  must(v1.probe_video(p)=={'size':[1080,1920],'frames':149,'fps':'30/1'},'wrong exact 149 frame video clock')
  subprocess.run(['ffmpeg','-v','error','-nostdin','-i',str(p),'-f','null','-'],check=True,timeout=100)
  (temp/'source-and-provider-motion-QA.json').write_text(json.dumps({'episode':plan['episode'],'scope':[0,148],'source_sha256':plan['source_sha256'],'source_ordinal_rule':'2 * output ordinal','resolution':[1080,1920],'fps':'30/1','group_aggregates':by_scene,'video_sha256':h(p),'review_seams':{str(i):[max(0,i-5),min(148,i+4)]for i in (25,37,53,84,118)},'review_motion':{'known_foot_transfer':[127,130],'settle':[143,144],'nonfocal_highlight':[63,63]},'status':'actual source-ordered four-group whole149 mute QA candidate only; source motion, comedy and seams independent review pending; NOT FINAL, NO STAGE LOCK'},indent=2)+'\n')
  must(not out.exists(),'output unexpectedly exists');temp.rename(out)
 finally:
  if temp.exists():shutil.rmtree(temp)
if __name__=='__main__':main()
