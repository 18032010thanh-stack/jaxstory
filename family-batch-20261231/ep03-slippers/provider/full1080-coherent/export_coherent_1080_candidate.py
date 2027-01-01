"""Generate strictly a silent whole scene phone-size QA proxy after durable RAW readback."""
from pathlib import Path
import json,sys,subprocess,os,hashlib
from coherent_durable_motion_blocks import BOUNDS,FULL,BLOCK_LAST,env,v1,read,sha,must,SCENE,SCOPE,START,END
def main():
 env()
 job,proof,receipts,out=map(lambda x:Path(x).resolve(),sys.argv[1:])
 must(not out.exists() and not out.is_relative_to(job),'fresh separate approved preview output required')
 j=v1.load_job(job,verify_tools=True)
 s=j['spec']
 must(s.get('preview_only') is False and s.get('full_candidate_only') is True and s.get('production_trial_kind')=='ep03_s01_r29_full1080_coherent_candidate' and s['output_ordinals']==list(FULL) and s['resolution']==[1080,1920],'strict authorized whole native full1080 candidate only')
 binding=read(job/'runner-binding.json');seal=read(job/'runner-receipt.json'); receipts_hash=sha(receipts/'same-scope-actual-durable-blocks.json')
 memo=read(receipts/'same-scope-actual-durable-blocks.json')
 blocks=memo['durable_blocks']; must(len(blocks)==BLOCK_LAST and set(blocks)==set(str(n) for n in range(1,BLOCK_LAST+1)),'missing raw sealed uploads')
 must(all(blocks[str(n)]['binding']==binding['run'] and blocks[str(n)]['verified']==w[1]-START+1 and bool(blocks[str(n)]['sealed_full_motion'])==(n==BLOCK_LAST)
          for n,w in enumerate(BOUNDS,start=1)),'missing exact externally readback verified block artifact IDs')
 raw,miss=v1.scan(job,j,deep=True); ordered=sorted(raw)
 must(not miss and ordered==list(range(FULL[0],FULL[1]+1)) and seal==v1.runners.seal(binding,{n:r[1] for n,r in raw.items()}),'full RAW image state does not match already durable renderer entirely')
 out.mkdir(mode=0o700);movie=out/f'EP03_SLIPPERS_{SCENE.upper()}_FULL1080_MUTE_V11_CANDIDATE_NOT_FINAL.mp4'
 log=proof/'full1080-candidate-encode.log'
 with log.open('xb')as f:v1.encode_picture([raw[n][0] for n in ordered],movie,f)
 result=v1.probe_video(movie)
 must(result=={'size':[1080,1920],'frames':END-START+1,'fps':'30/1'},'encoded actual locked picture wrong')
 nd=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(movie)],text=True))
 must(len(nd['streams'])==1 and nd['streams'][0]['codec_type']=='video','no unrelated audio, subs or metadata stream permitted')
 # Decode all encoded frames before reporting playable. This changes no raw file.
 subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(movie),'-map','0:v:0','-f','null','-'],check=True)
 b={**result,'mode':'real_github_native_full1080_coherent_scene_silent_candidate_not_stage_or_final',
     'output_ordinals':list(FULL),'scene':SCENE,'source_ordinals':{'first':2*START,'last':2*END,'source_clock_fps':'60/1'},
     'movie_sha256':sha(movie),'movie_bytes':movie.stat().st_size,'actual_github_run_binding':binding['run'],
     'locked_job_sha256':sha(job/'job.json'),'renderer_receipt_sha256':sha(job/'runner-receipt.json'),
     'raw_durable_checkpoint_readback_receipt_sha256':receipts_hash,'raw_archive_artifact_ids':{k:x['id'] for k,x in blocks.items()},
     'audio':'none intentionally','permissions':'no production release or stage promotion','codec_decode_to_last':True}
 (out/'opening-full1080-candidate-receipt.json').write_text(json.dumps(b,indent=2)+'\n')
 print(json.dumps(b,indent=2))
if __name__=='__main__':main()
