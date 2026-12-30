"""Complete compact review proxy derived only from the verified real final-size actual candidate. Never substitute for native final."""
from pathlib import Path
import subprocess,json,hashlib
W=Path(__file__).resolve().parent;A=W/'Teacher_V1_true1080x1920_30fps_original_audio_review.mp4';P=W/'Teacher_V1_full_AV_compact_720p_review.mp4'
subprocess.run(['ffmpeg','-v','error','-nostdin','-y','-threads','2','-i',str(A),'-map','0:v:0','-map','0:a:0','-vf','scale=720:1280:flags=lanczos','-c:v','libx264','-threads','2','-preset','medium','-crf','22','-pix_fmt','yuv420p','-r','30','-c:a','copy','-video_track_timescale','60000','-movie_timescale','48000','-movflags','+faststart',str(P)],check=True)
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(P)]));v=next(s for s in info['streams'] if s['codec_type']=='video');a=next(s for s in info['streams'] if s['codec_type']=='audio')
assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(720,1280,'30/1',1180) and abs(float(v['duration'])-39.333333)<.000001
assert a['sample_rate']=='48000' and int(a['duration_ts'])==1888000 and a['channels']==2
subprocess.run(['ffmpeg','-v','error','-xerror','-nostdin','-threads','2','-i',str(P),'-f','null','-'],check=True)
# Ensure audio exactly same AAC stream payloads, not independently remixed.
def apackets(q):
 return subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i',str(q),'-map','0:a:0','-c:a','copy','-f','adts','-'])
assert hashlib.sha256(apackets(A)).hexdigest()==hashlib.sha256(apackets(P)).hexdigest()
assert P.stat().st_size<=20*1024**2,(P.stat().st_size,'review proxy exceeds limit')
info={'file':P.name,'bytes':P.stat().st_size,'sha256':hashlib.sha256(P.read_bytes()).hexdigest(),'derived_from_direct_true_native_1080_actual_candidate':hashlib.sha256(A.read_bytes()).hexdigest(),'dimensions':[720,1280],'native_source_frame_count_preserved':1180,'fps':30,'length_s':1180/30,'same_AAC_packets_and_exact_audio_clock':True,'fully_decodable':True,'is_compact_proxy_only':True}
(W/'compact_AV_proxy_proof.json').write_text(json.dumps(info,indent=2));print(info,flush=True)
