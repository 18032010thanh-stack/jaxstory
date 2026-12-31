"""Canonical 15-Hz assembly. H.264 segment profiles may differ when a bounded patch is lossless. Decode every completed scene separately with its own SPS/PPS, then encode one ordered raster stream exactly once. The private reference/native is never read."""
import os,re,sys,json,hashlib,subprocess as sp,tempfile,statistics,shlex,shutil
from pathlib import Path as P
from fractions import Fraction as F
base=P(__file__).resolve().parent;stage,delivery=P(sys.argv[1]),P(sys.argv[2]);v=int(sys.argv[3]);assert v in (1,2);delivery.mkdir(parents=True,exist_ok=True);cfg=json.loads((base/'approved-studio-yuv.json').read_text())[str(v)];rec=json.loads((stage/'assembly_receipt.json').read_text());assert [x['scene'] for x in rec]==list('ABCDEFGH')
ed=json.loads((stage/'canonical-edit.json').read_text());assert [a['scene'] for a in ed]==list('ABCDEFGH');raw=stage/'one-verified-studio-stream.yuv';stride=270*480*3//2;all=hashlib.sha256();groups={};h=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
with raw.open('wb') as dest:
 for shot in ed:
  s=shot['scene'];z=cfg['scenes'][s];n=z['samples'];g=hashlib.sha256();count=0;cache={}
  for seg in shot['records']:
   path=P(seg['path']);assert h(path)==seg['sha256'];ns=seg['source_total'];a,b=seg['take'];assert 0<=a<b<=ns
   if str(path) not in cache:
    orig=sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','2','-i',str(path),'-map','0:v','-an','-threads','2','-pix_fmt','yuv420p','-c:v','rawvideo','-fps_mode','passthrough','-f','rawvideo','-']);assert len(orig)==ns*stride,(s,path,ns,len(orig));cache[str(path)]=orig
   block=memoryview(cache[str(path)])[a*stride:b*stride];all.update(block);g.update(block);dest.write(block);count+=b-a
  assert count==n and g.hexdigest()==z['sha256_raw_yuv420p'],(s,'directly decoded originals disagree with the independent approved EDL',count,g.hexdigest())
  groups[s]={'sha256_raw_yuv420p':g.hexdigest(),'samples':n}
assert raw.stat().st_size==731*stride and all.hexdigest()==cfg['sha256_raw_yuv420p'];out=delivery/f'TALL_V{v}_WHOLE_SILENT_REVIEW.mp4'
input0=['-f','rawvideo','-pix_fmt','yuv420p','-video_size','270x480','-framerate','15','-i',str(raw)]
sp.run(['ffmpeg','-y','-nostdin','-v','error',*input0,'-map','0:v','-an','-r','15','-c:v','libx264','-threads','3','-profile:v','high','-pix_fmt','yuv420p','-preset','fast','-crf','15','-video_track_timescale','15360','-movflags','+faststart',str(out)],check=True)
log=stage/'whole-verify-731.ssim';sp.run(['ffmpeg','-nostdin','-v','error',*input0,'-threads','2','-i',str(out),'-filter_complex_threads','2','-filter_complex',f'[0:v]settb=1/15,setpts=N[a];[1:v]settb=1/15,setpts=N[b];[a][b]ssim=shortest=1:stats_file={log}','-an','-f','null','-'],check=True);matches=[float(re.search(r'All:([.0-9]+)',a)[1]) for a in log.read_text().splitlines()];assert len(matches)==731 and min(matches)>.982 and statistics.mean(matches)>.994,(len(matches),min(matches),statistics.mean(matches))
pr=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_frames','-show_entries','stream=width,height,time_base,avg_frame_rate:frame=best_effort_timestamp','-of','json',str(out)]));p=pr['streams'][0];assert(p['width'],p['height'],p['avg_frame_rate'])==(270,480,'15/1');assert [int(i['best_effort_timestamp'])*F(p['time_base']) for i in pr['frames']]==[F(i,15) for i in range(731)]
proof=dict(variant=v,decoded_YUV_canonical_hash_before_single_mobile_encode=all.hexdigest(),all_731_native_source_samples_verified=True,per_scene_sha256=groups,verified_731_output_PTS=True,after_mobile_encode_min_SSIM=min(matches),after_mobile_encode_mean_SSIM=statistics.mean(matches),all_731_output_SSIM=matches,profile_sps_reuse=False,new_Blender_frames=0,scope='GitHub studio 15-Hz physical review; not final true-native 60Hz');(delivery/'canonical_yuv_proof.json').write_text(json.dumps(proof,separators=(',',':')));(delivery/'sha256.txt').write_text(h(out)+'  '+out.name+'\n');(delivery/'clock.json').write_text(json.dumps(dict(**p,decoded_frames=731,seconds=731/15,exact_timestamps=True)));shutil.copyfile(stage/'assembly_receipt.json',delivery/'assembly_receipt.json');print('ALL 731 PICTURES VERIFIED AGAINST INDEPENDENT APPROVED YUV',v,all.hexdigest(),min(matches),statistics.mean(matches),h(out))
