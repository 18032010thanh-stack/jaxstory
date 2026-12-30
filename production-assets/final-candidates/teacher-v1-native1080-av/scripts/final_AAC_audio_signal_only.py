"""Independent technical signal checks of the actual complete final-size AV movie, not a perceptual listening claim."""
from pathlib import Path
import subprocess,json,re,hashlib
import numpy as np
W=Path(__file__).resolve().parent;P=W/'Teacher_V1_true1080x1920_30fps_original_audio_review.mp4'
p=subprocess.run(['ffmpeg','-hide_banner','-nostats','-nostdin','-i',str(P),'-map','0:a:0','-af','ebur128=peak=true','-f','null','-'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,check=True)
log=p.stderr;summary=log[log.rfind('Summary:'):];print(summary,flush=True)
m=re.search(r'I:\s*([-+\d.]+)\s*LUFS',summary);tp=re.search(r'Peak:\s*([-+\d.]+)\s*dBFS',summary);assert m and tp
raw=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i',str(P),'-map','0:a:0','-f','s16le','-acodec','pcm_s16le','-']);xyz=np.frombuffer(raw,dtype='<i2').reshape(-1,2);x=xyz[:1888000].astype(np.int32)
clipped=int(((x<=-32768)|(x>=32767)).sum());truepeak=float(tp.group(1));integrated=float(m.group(1));assert clipped==0 and truepeak<-1 and -19<integrated<-14
info={'actual_AV_file_sha256':hashlib.sha256(P.read_bytes()).hexdigest(),'actual_AAC_decoded_samples_per_channel':len(xyz),'exact_programme_samples_per_channel':len(x),'sample_clip_count':clipped,'actual_AAC_decoded_peak_dBFS':float(20*np.log10(np.max(np.abs(x))/32768)),'actual_AAC_EBU_integrated_LUFS':integrated,'actual_AAC_interpolated_true_peak_dBTP':truepeak,'actual_audio_measured_not_perceptually_listened':True}
(W/'actual_final_AAC_signal_levels_QA.json').write_text(json.dumps(info,indent=2));print(info,flush=True)
