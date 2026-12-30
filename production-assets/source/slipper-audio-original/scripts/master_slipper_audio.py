"""Linked-stereo, no-time-shift gain/peak mastering and objective QA."""
from pathlib import Path
import argparse,hashlib,json,math,subprocess,re
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d
from scipy.signal import correlate
P=argparse.ArgumentParser(description=__doc__);P.add_argument('--output',type=Path,required=True);a=P.parse_args();D=a.output.resolve()
N=2208000;SR=48000
M=json.loads((D/'audio_original_manifest.json').read_text())
assert M.get('mode')=='FINAL_ACTUAL_CUE_LOCKED' and len(M['actual_scene_gate_locks'])==8, 'Do not master draft or unapproved late cues'
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(n):
 sr,x=wavfile.read(D/n);assert sr==SR and x.shape==(N,2) and x.dtype==np.int16
 return x.astype(np.float64)/32767
def measure(p):
 args=['ffmpeg','-hide_banner','-nostdin','-threads','1','-i',str(p),'-af','loudnorm=I=-17:TP=-1.5:LRA=9:print_format=json','-f','null','-']
 text=subprocess.run(args,check=True,capture_output=True,text=True).stderr
 j=json.loads(re.findall(r'\{\s*"input_i".*?\}',text,flags=re.S)[-1])
 return {'integrated_LUFS':float(j['input_i']),'true_peak_dBTP':float(j['input_tp']),'LRA_LU':float(j['input_lra']),'threshold_LUFS':float(j['input_thresh'])}
raw=read('Slipper_original_picture_sync_mix.wav');music=read('Slipper_original_phonk_score_stem.wav');fx=read('Slipper_original_action_Foley_stem.wav')
assert np.max(np.abs(raw-music-fx))<=2./32767
prior=measure(D/'Slipper_original_picture_sync_mix.wav');desired=-16.8
g=10**((desired-prior['integrated_LUFS'])/20)
# Look-ahead only shapes linked gain, never shifts the actual audio. Ceiling
# is conservative to keep intersample peaks below -1.5 dBTP after encoding.
ceiling=10**(-2.0/20);pre=raw*g;pk=np.max(np.abs(pre),axis=1)
future=maximum_filter1d(pk,size=961,mode='nearest')
need=np.minimum(1.,ceiling/np.maximum(future,1e-12))
env=np.empty_like(need);last=1.;release=math.exp(-1/(.065*SR))
for i,k in enumerate(need):
 last=k if k<last else k+(last-k)*release;env[i]=last
master=pre*env[:,None]
assert np.isfinite(master).all() and np.max(np.abs(master))<=ceiling+1e-8
wavfile.write(D/'Slipper_original_picture_sync_master.wav',SR,np.rint(master*32767).astype('<i2'))
mp=D/'Slipper_original_picture_sync_master.wav';after=measure(mp)
assert -19.0<=after['integrated_LUFS']<=-15.0 and after['true_peak_dBTP']<=-1.4,after
# Verify all four WAV streams fully decode and exact native sample lengths.
report_files={}
for n in ('Slipper_original_phonk_score_stem.wav','Slipper_original_action_Foley_stem.wav','Slipper_original_picture_sync_mix.wav','Slipper_original_picture_sync_master.wav'):
 p=D/n; x=read(n)
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,sample_rate,channels,duration_ts,time_base,duration','-of','json',str(p)]))['streams'][0]
 subprocess.run(['ffmpeg','-v','error','-xerror','-nostdin','-threads','1','-i',str(p),'-f','null','-'],check=True)
 assert int(probe['duration_ts'])==N and probe['sample_rate']=='48000' and int(probe['channels'])==2
 report_files[n]={'sha256':H(p),'bytes':p.stat().st_size,'probe':probe,'sample_peak_dBFS':20*math.log10(max(1e-9,np.max(np.abs(x)))),'clip_sample_count':int(np.sum(np.abs(x)>=1)),'rms_dbfs':20*math.log10(np.sqrt(np.mean(x*x))),'full_decode':True}
 assert report_files[n]['clip_sample_count']==0
# Direct actual stem ratios by cue window and exact native event clock.
rows=[]
for c in M['event_cues']:
 f=c['native_frame'];k=c['onset_sample'];assert k==800*f
 assert c['first_visible_even_native_frame']==f+f%2
 n=min(c['duration_samples'],6000);q=music[k:k+n];r=fx[k:k+n]
 mr=float(np.sqrt(np.mean(q*q)));fr=float(np.sqrt(np.mean(r*r)))
 assert fr>0 and 0<=c['first_generated_audible_local_sample']<=SR*.012
 rows.append(dict(id=c['id'],native_frame=f,onset_sample=k,first_nonzero_wave_onset_sample=k+c['first_generated_audible_local_sample'],first_even_visual=f+f%2,exact_native_clock_error_samples=0,local_window_samples=n,music_rms_dbfs=round(20*math.log10(max(mr,1e-10)),2),foley_rms_dbfs=round(20*math.log10(max(fr,1e-10)),2),foley_over_score_db=round(20*math.log10(max(fr,1e-10)/max(mr,1e-10)),2)))
# No phase delay from linked per-sample mastering; unique waveform alignment.
# Compare broadband full stereo using direct zero-lag normalized correlation.
u=raw.ravel();v=master.ravel();corr=float(np.dot(u,v)/math.sqrt(np.dot(u,u)*np.dot(v,v)))
# Mono fold-down objective audibility and no cancellation.
mono=(master[:,0]+master[:,1])/2;mono_rms=math.sqrt(float(np.mean(mono**2)));stereo_rms=math.sqrt(float(np.mean(master*master)))
report={'native_source_fps':60,'native_frame_zero':0,'final_video_frames':1380,'final_video_fps':30,'exact_PCM_samples_per_channel':N,'duration_seconds':N/SR,'generation_method':'Original oscillator/noise procedural score and Foley, deterministic; no imported audio/media','loudness_target_LUFS':desired,'pre_master_LUFS':prior,'master_actual_LUFS':after,'master_linked_gain':{'gain_db':20*math.log10(g),'ceiling_dbfs':-2.0,'maximum_gain_reduction_db':-20*math.log10(float(env.min())),'samples_gain_reduced':int(np.sum(env<.999)),'audio_time_shift_samples':0,'zero_lag_waveform_correlation':corr},'mono_fold_down_rms_change_db':20*math.log10(mono_rms/stereo_rms),'all_four_full_decoded_PCM':True,'all_cues_source_clock_exact':True,'cue_count':len(rows),'cue_level_and_onset_QA':rows,'files':report_files,'perceptual_listening':'NOT VERIFIED: the current tools cannot perceive/play back audio to this model. Measured signal, stereo/mono, onset levels, objective loudness and full decode only.','original_music_source':'Original procedural E-minor-centered 152 BPM phonk-inspired composition; no artist/model/sample/source song; original generated score and original simulated Foley.','external_audio_credits':[]}
(D/'audio_master_signal_QA.json').write_text(json.dumps(report,indent=2)+'\n')
M['files']=report_files;M['master_actual_loudness']=after;M['master_signal_QA_sha256']=H(D/'audio_master_signal_QA.json');M['master_recipe']={'script':'master_teacher_audio.py','gain_and_limiter':report['master_linked_gain']};(D/'audio_original_manifest.json').write_text(json.dumps(M,indent=2)+'\n')
print('MASTER',after,'samples',N,'exact cue count',len(rows),'mono fold dB',report['mono_fold_down_rms_change_db'],'peak reduction',report['master_linked_gain']['maximum_gain_reduction_db'],'SHA',H(mp),flush=True)
