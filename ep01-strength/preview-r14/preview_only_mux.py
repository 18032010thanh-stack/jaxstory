"""Verify committed whole-shot GitHub frames, then optionally encode a muted QA candidate."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
from PIL import Image
from preview_actual_admission import SCOPE as GOOD_SCOPE,PURPOSE,SOURCE
from fractions import Fraction
VALID=set(range(GOOD_SCOPE[0],GOOD_SCOPE[1]+1))
CHUNK=re.compile(r'(\d{8})-(\d{8})-[0-9a-f]{12}')
PNG=re.compile(r'render_(\d{8})\.png')
def need(x,w):
 if not x:raise ValueError(w)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'missing/unsafe '+p.name)
 return hashlib.sha256(p.read_bytes()).hexdigest()
def data(p):
 sha(p);return json.loads(p.read_text())
def verified(job,proof):
 approved=data(proof/'root-approval.json');binding=data(job/'runner-binding.json');rec=data(job/'runner-receipt.json')
 plan=data(proof/'plan.json');rproof=data(proof/'runner-proof.json');provider=data(proof/'job-provider-readback.json')
 need(approved['decision']=='PASS_NATIVE_FOR_V11_PHONE_MUTED_MOTION_ONLY' and approved['authorized_output_range']==GOOD_SCOPE and approved['preview_only'] is True and approved['authorized_purpose']==PURPOSE and approved['resolution']==[432,768],'need approved fresh full scene, not current still proof')
 need(plan['core']==[GOOD_SCOPE] and set(plan['shards'])=={'shard-01'} and plan['shards']['shard-01']=={'anchor':0,'core':[GOOD_SCOPE]},'invalid whole scene plan')
 need(binding['core']==[GOOD_SCOPE] and binding['shard']=='shard-01' and binding['fixture_test_only'] is False and binding['anchor']==0 and rec['binding']==binding and rec['status']=='runner_output_pending_external_provider_verification','no whole scene actual aggregate receipt')
 need(binding['job_sha256']==plan['job_sha256']==sha(job/'job.json'),'wrong locked job')
 need(binding['plan_sha256']==rproof['plan_sha256']==sha(proof/'plan.json') and binding['proof_sha256']==sha(proof/'runner-proof.json'),'mismatched exact plan/shard')
 need(binding['job_evidence_sha256']==rproof['job_evidence']['sha256']==sha(proof/'job-provider-readback.json'),'wrong live job proof')
 for k in ('repository','workflow_commit','run_id','run_attempt','job_id'):
  need(rproof[k]==binding['run'][k]==approved[k],'wrong actual fresh GitHub authorization field '+k)
 need(provider['id']==approved['job_id'] and provider['run_id']==approved['run_id'] and provider['head_sha']==approved['workflow_commit'],'other GitHub provider job')
 need(set(map(int,rec['frames']))==VALID,'missing or duplicated whole motion frames in sealed worker')
 files={};results={}
 for d in (job/'chunks').iterdir():
  match=CHUNK.fullmatch(d.name)
  need(match and d.is_dir() and not d.is_symlink(),'unexpected chunks directory')
  a,b=map(int,match.groups());r=data(d/'receipt.json')
  have=set(range(a,b+1))
  need(r['first']==a and r['last']==b and set(map(int,r['frames']))==have and have<=VALID and not have&files.keys(),'bad current chunk coverage')
  chunk=set()
  for p in d.glob('render_*.png'):
   q=PNG.fullmatch(p.name)
   need(q and int(q.group(1)) in have,'foreign scope raster')
   n=int(q.group(1));frame=r['frames'][str(n)];seal=rec['frames'][str(n)]
   need(n not in chunk and frame['file']==p.name and p.stat().st_size==frame['bytes'],'new raster bytes or duplicate')
   raw=sha(p)
   need(raw==frame['file_sha256']==seal['file_sha256'],'raster changed from official receipt')
   with Image.open(p) as im:
    need(im.format=='PNG' and im.size==(432,768) and im.mode=='RGB','invalid 432×768 preview RGB')
    im.load();rgb=hashlib.sha256(im.tobytes()).hexdigest()
   need(rgb==frame['decoded_rgb_sha256']==seal['rgb_sha256'],'decoded RGB mismatch')
   files[n]=p;results[n]={'file_sha256':raw,'decoded_rgb_sha256':rgb,'bytes':frame['bytes']}
   chunk.add(n)
  need(chunk==have,'chunk partial')
 need(set(files)==VALID,'whole coherent scope contains a missing image')
 return files,results,approved

def mux(job,p,out):
 files,rows,approval=verified(job,p)
 exact=Fraction(149,30)
 spec=data(job/'spec.json')
 need(spec['production_trial_kind']==PURPOSE and spec['no_final_artifact'] is True and spec['preview_only'] is True,
      'Candidate mux must not be usable as a production export')
 blocks=data(p/'safe-confirmed-blocks'/'same-job-actual-three-protected-phone-blocks.json')
 need(blocks['this_is_not_video_or_stage_approval'] is True and
      blocks['require_actual_completed_GitHub_job_before_aggregate'] is True and
      set(blocks['durable_blocks'])=={'0','1','2','3'} and
      [blocks['durable_blocks'][str(i)]['verified'] for i in (0,1,2,3)]==[0,50,100,149],
      'Durable exact verified prerehearsal and raw blocks required before optional phone preview')
 receipt=data(p/'sealed-receipt-provider-readback'/'actual-sealed-receipts-readback.json')
 need(receipt['artifact_id']>0 and receipt['bytes_verified'] is True and receipt['distinct_durable_before_optional_encode'] is True
      and receipt['binding']==data(job/'runner-binding.json')['run'],
      'Exact current safely published sealed raw receipt must independently verify before optional mux')
 need(not out.exists(),'do not overwrite trial artifact directory')
 out.mkdir()
 sequence=out/'.exact-raw-source-symlinks';sequence.mkdir()
 try:
  for n,y in files.items():(sequence/f'frame_{n:08d}.png').symlink_to(y.resolve())
  path=out/'EP01_S01_R14_PHONE_MUTED_MOTION_QA_ONLY.mp4'
  subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-n','-framerate','30','-start_number','0','-i',str(sequence/'frame_%08d.png'),
                  '-frames:v','149','-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','-video_track_timescale','30000',str(path)],check=True)
  c=subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(path)],text=True)
  probe=json.loads(c);tracks=probe['streams']
  need(len(tracks)==1 and tracks[0]['codec_type']=='video' and tracks[0]['width']==432 and tracks[0]['height']==768 and tracks[0]['avg_frame_rate']=='30/1' and int(tracks[0]['nb_read_frames'])==149 and int(tracks[0]['duration_ts'])*Fraction(tracks[0]['time_base'])==exact,'wrong exact149-frame phone mute QA MP4')
  subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),'-f','null','-'],check=True)
  result={'schema':1,'status':'PHONE_MUTED_MOTION_QA_ONLY_NOT_LOCKED_NOT_FINAL','source_sha256':SOURCE,'scope':GOOD_SCOPE,'size':[432,768],'fps':'30/1','duration_seconds_exact':str(exact),'no_stage_or_final_approval':True,
    'audio_tracks':0,'actual_basis_sha256':sha(job/'job.json'),'provider':{k:approval[k] for k in ('repository','workflow_commit','run_id','run_attempt','job_id')},
    'sealed_frames':rows,'mp4_name':path.name,'mp4_sha256':sha(path),'independent_whole_muted_dynamics_review_required':True}
  (out/'whole-motion-candidate.json').write_text(json.dumps(result,indent=2)+'\n')
 finally:
  for x in sequence.iterdir():x.unlink()
  sequence.rmdir()

if __name__=='__main__':
 need(os.getenv('GITHUB_ACTIONS')=='true' and os.getenv('RUNNER_ENVIRONMENT')=='github-hosted' and os.getenv('GITHUB_REPOSITORY')=='18032010thanh-stack/jaxstory' and os.getenv('GITHUB_JOB')=='ep01-strength-r14-phone','GitHub-only QA trial')
 job,proof,out=map(Path,sys.argv[1:]);mux(job,proof,out)
