"""Assemble complete genuine native 1080×1920 / 30 fps, exact 1180 picture frames and original 48k sound master.
No source audio, no image upscale. Perceptual audio approval is not inferred from signal verification."""
from pathlib import Path
import subprocess,json,hashlib,sys
import numpy as np
from scipy.io import wavfile
D=Path(__file__).resolve().parent.parent;W=D/'final1080_v1';sys.path.insert(0,str(D));from frame_audit import index
AUDIO=D/'audio_original/Teacher_original_picture_sync_master.wav';audio_sha='25bde2a0be5ac7a63d86906a62ff93bc602e1649dd1050895f3181a18a806060'
def sha(p):
 with p.open('rb') as fd:return hashlib.file_digest(fd,'sha256').hexdigest()
def md5(p):
 text=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-threads','2','-i',str(p),'-map','0:v:0','-f','framemd5','-']).decode()
 return [q.split(',')[-1].strip() for q in text.splitlines() if q and not q.startswith('#')]
def run(c):subprocess.run(c,check=True)
def probe(p):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
assert sha(AUDIO)==audio_sha
rate,pcm=wavfile.read(AUDIO);assert rate==48000 and pcm.shape==(1888000,2)
scenes=sorted((W/'scene_videos').glob('Teacher_S*_true1080_30_mute.mp4'));assert len(scenes)==11
allmd5=[];sp=[];rec=[];srcframes=[]
for i,p in enumerate(scenes,1):
 ix=index(p);assert len(ix.pts)>0 and ix.width==1080 and ix.height==1920 and ix.fps=='30/1';rows=json.loads((W/'composite_receipts'/f'S{i:02d}_composite.json').read_text());assert len(rows)==len(ix.pts);srcframes.extend(q['source_native_ordinal'] for q in rows)
 h=md5(p);assert len(h)==len(ix.pts);allmd5+=h;sp.append((p,len(h)));rec.append({'scene':i,'true_native_frames':len(h),'actual_scene_MP4_sha256':sha(p),'composition_uncompressed_RGB_receipt_sha256':sha(W/'composite_receipts'/f'S{i:02d}_composite.json')})
assert srcframes==list(range(0,2359,2)) and len(allmd5)==1180
lst=W/'final_scenes.ffconcat';lst.write_text('ffconcat version 1.0\n'+''.join(f"file '{p}'\nduration {n/30:.9f}\n" for p,n in sp))
video=W/'Teacher_V1_true1080x1920_1180native_30fps_mute.mp4'
run(['ffmpeg','-v','error','-nostdin','-y','-f','concat','-safe','0','-i',str(lst),'-map','0:v:0','-c:v','copy','-an','-video_track_timescale','60000','-movie_timescale','48000','-movflags','+faststart',str(video)])
ix=index(video);assert len(ix.pts)==1180 and ix.fps=='30/1' and max(abs(a-i/30) for i,a in enumerate(ix.pts))<=.0000011
assert md5(video)==allmd5
final=W/'Teacher_V1_true1080x1920_30fps_original_audio_review.mp4'
run(['ffmpeg','-v','error','-nostdin','-y','-i',str(video),'-i',str(AUDIO),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-video_track_timescale','60000','-movie_timescale','48000','-movflags','+faststart',str(final)])
info=probe(final);vs=next(s for s in info['streams'] if s['codec_type']=='video');au=next(s for s in info['streams'] if s['codec_type']=='audio')
assert vs['width']==1080 and vs['height']==1920 and vs['avg_frame_rate']=='30/1' and int(vs['nb_frames'])==1180 and abs(float(vs['duration'])-1180/30)<1e-6
assert au['sample_rate']=='48000' and au['channels']==2 and au['time_base']=='1/48000' and int(au['duration_ts'])==1888000
assert md5(final)==allmd5
run(['ffmpeg','-v','error','-xerror','-nostdin','-threads','2','-i',str(final),'-f','null','-'])
raw=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i',str(final),'-map','0:a:0','-f','s16le','-acodec','pcm_s16le','-'])
dec=np.frombuffer(raw,dtype='<i2').reshape((-1,2));assert 1888000<=len(dec)<=1889024
n=len(pcm);p=pcm.astype(np.float32);q=dec[:n].astype(np.float32)
cor=float(np.sum(p*q,dtype=np.float64)/(np.sqrt(np.sum(p*p,dtype=np.float64)*np.sum(q*q,dtype=np.float64))))
# Exact timing verification around small sample offsets with normalized cross-correlation; AAC has intrinsic compensated codec delay.
testp=p[2048:-2048];corrs=[]
for off in range(-32,33):
 testq=q[2048+off:n-2048+off];c=float(np.sum(testp*testq,dtype=np.float64)/np.sqrt(np.sum(testp**2,dtype=np.float64)*np.sum(testq**2,dtype=np.float64)));corrs.append((c,off))
best=max(corrs);assert cor>.995 and best[1]==0,(cor,best)
audioinfo=json.loads((D/'audio_original/audio_master_signal_QA.json').read_text())
stats={'stage':'technical native V1 picture and signal-verified actual original-audio review; perceptual listening unavailable','native_resolution':[1080,1920],'timebase':'30 fps exact f/30 from approved native source even ordinals','frames':1180,'length_s':1180/30,'all_decoded_actual_YUV_frames_equal_locked_full_highres_scene_mp4s':True,'scene_versions':rec,'video_mute_sha256':sha(video),'final_av_review_sha256':sha(final),'original_audio_master_sha256':sha(AUDIO),'audio':{'sample_rate':48000,'channels':2,'duration_samples':1888000,'AAC_decoded_samples':len(dec),'codec_tail_padding_samples':len(dec)-1888000,'PCM_master_vs_AAC_full_scale_corr':cor,'corrected_timing_best_sample_offset':best[1],'source_clock_master_QA':audioinfo,'perceptual_listening_verified':False},'full_file_decode_pass':True,'owner_review':'pending','V2':'not produced'}
(W/'Teacher_native1080_AV_signal_QA.json').write_text(json.dumps(stats,indent=2));print('Actual native V1 1080 video+original audio file verified technically',sha(final),flush=True)
