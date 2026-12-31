"""Generate strictly a silent whole scene phone-size QA proxy after durable RAW readback."""
from pathlib import Path
import json,sys,subprocess,os,hashlib
from opening_durable_motion_blocks import BOUNDS,FULL,BLOCK_LAST,env,v1,read,sha,must
def main():
 env()
 job,proof,receipts,out=map(lambda x:Path(x).resolve(),sys.argv[1:])
 must(not out.exists() and not out.is_relative_to(job),'fresh separate approved preview output required')
 j=v1.load_job(job,verify_tools=True)
 s=j['spec']
 must(s.get('preview_only') is True and s.get('production_trial_kind')=='ep04_opening_phone_mute_motion_only' and s['output_ordinals']==list(FULL) and s['resolution']==[432,768],'strict authorized whole phone preview only')
 binding=read(job/'runner-binding.json');seal=read(job/'runner-receipt.json'); receipts_hash=sha(receipts/'same-job-actual-four-blocks.json')
 memo=read(receipts/'same-job-actual-four-blocks.json')
 blocks=memo['durable_blocks']; must(len(blocks)==BLOCK_LAST and set(blocks)==set(str(n) for n in range(1,BLOCK_LAST+1)),'missing raw sealed uploads')
 must(all(blocks[str(n)]['binding']==binding['run'] and blocks[str(n)]['verified']==w[1]+1 and bool(blocks[str(n)]['sealed_full_motion'])==(n==BLOCK_LAST)
          for n,w in enumerate(BOUNDS,start=1)),'missing exact externally readback verified block artifact IDs')
 raw,miss=v1.scan(job,j,deep=True); ordered=sorted(raw)
 must(not miss and ordered==list(range(FULL[0],FULL[1]+1)) and seal==v1.runners.seal(binding,{n:r[1] for n,r in raw.items()}),'full RAW image state does not match already durable renderer entirely')
 out.mkdir(mode=0o700);movie=out/'EP04_TOYS_OPENING_PHONE_MOTION_MUTE_NOT_FINAL.mp4'
 log=proof/'phone-preview-encode.log'
 with log.open('xb')as f:v1.encode_picture([raw[n][0] for n in ordered],movie,f)
 result=v1.probe_video(movie)
 must(result=={'size':[432,768],'frames':220,'fps':'30/1'},'encoded actual locked picture wrong')
 nd=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(movie)],text=True))
 must(len(nd['streams'])==1 and nd['streams'][0]['codec_type']=='video','no unrelated audio, subs or metadata stream permitted')
 # Decode all encoded frames before reporting playable. This changes no raw file.
 subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(movie),'-map','0:v:0','-f','null','-'],check=True)
 b={**result,'mode':'real_github_whole_opening_silent_phone_resolution_preview_ONLY_not_stage_or_final',
     'output_ordinals':list(FULL),'source_ordinals':{'first':0,'last':438,'next_opening_source_first_30fps':440,'source_clock_fps':'60/1'},
     'movie_sha256':sha(movie),'movie_bytes':movie.stat().st_size,'actual_github_run_binding':binding['run'],
     'locked_job_sha256':sha(job/'job.json'),'renderer_receipt_sha256':sha(job/'runner-receipt.json'),
     'raw_durable_checkpoint_readback_receipt_sha256':receipts_hash,'raw_archive_artifact_ids':{k:x['id'] for k,x in blocks.items()},
     'audio':'none intentionally','permissions':'no production release or stage promotion','codec_decode_to_last':True}
 (out/'opening-phone-preview-receipt.json').write_text(json.dumps(b,indent=2)+'\n')
 print(json.dumps(b,indent=2))
if __name__=='__main__':main()
