#!/usr/bin/env python3
"""Retarget only the already-authored V1 original generative score + Foley.
No MP4/reference/external audio is an allowed input. Study reports separate.
Starts from verified V1 procedural code and so preserves the producer workflow.
Produces an explicitly unapproved V2 candidate mix and waveform/time receipts."""
import argparse, hashlib, json, os, subprocess, sys
from pathlib import Path
from timeline_v2 import *
p=argparse.ArgumentParser();p.add_argument('--audio-source',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
src=a.audio_source.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
j=json.loads((src/'MANIFEST.json').read_text())
assert sha(src/'MANIFEST.json')=='dfbe23e17b58d891dc0de0561a0b8cfeaac08852093b5625bd2d329b9ac3a25b'
sp=src/'scripts/create_slipper_score_foley.py'; cp=src/'slipper_cue_map_FINAL.json'
for f in (sp,cp):
 q=next(q for q in j['files'] if src/q['path']==f);assert f.stat().st_size==q['bytes'] and sha(f)==q['sha256']
J=json.loads(cp.read_text()); cues=[]
for c in J['events']:
 q=c.copy();n=c['native_frame'];f=remap_native(n)
 for key in ('first_final_frame','first_represented_even_native'):
  if key in q:q['source_V1_'+key]=q.pop(key)
 q.update(native_frame=f,onset_sample=f*800,source_V1_native_ordinal=n,first_represented_even_native=f+f%2,V2_output_frame=(f+f%2)//2,approval_state='V2_RETARGET_PENDING_WHOLE_AUDIO_QA')
 cues.append(q)
new=[
 (1,54,12,'cloth_swish',.086,-.12,'Wary child loosens free shoulder; no actual contact'),
 (4,1100,13,'phone_ui_chirp_short',.133,.24,'Same visible caller alert on actual held phone'),
 (7,2182,25,'comic_reveal',.090,-.11,'Muscular Dad notices muddy shoe marks; nondiegetic'),
 (8,2728,37,'reward_chime',.085,.16,'Warm second glint of physically held original medal; nondiegetic'),
]
for scene,anchor,offset,sound,gain,pan,description in new:
 f=remap_native(anchor)+2*offset
 cues.append(dict(scene=scene,native_frame=f,onset_sample=f*800,first_represented_even_native=f,V2_output_frame=f//2,sound=sound,linear_peak_gain=gain,pan=pan,action=description,approval_state='V2_NEW_PENDING_WHOLE_AUDIO_QA'))
cues.sort(key=lambda q:q['onset_sample'])
J=dict(v2_candidate=True,source_music='V1 original procedural',final_video_count=FRAMES,final_video_fps=30,source_native_count=NATIVE_COUNT,source_native_fps=60,pcm_samples_per_channel=FRAMES*1600,events=cues,actual_scene_gate_locks=[],owner_picture_asset_status='Provisional V2. Same 3 fallback specialty props; independent gates pending.',from_original_score_SHA256=sha(sp),V1_source_cue_map_SHA256=sha(cp))
cue=out/'Slipper_V2_cues.json';cue.write_text(json.dumps(J,indent=2)+'\n')
s=sp.read_text(); intro=f'''"""V2 original audio staged for independent review; no source recording."""
from pathlib import Path
import argparse,json,math,hashlib
import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
SR=48000;N={FRAMES*1600};BPM=152;BEAT=60/BPM;NATIVE={NATIVE_COUNT}
P=argparse.ArgumentParser();P.add_argument('--cue-map',type=Path,required=True);P.add_argument('--output',type=Path,required=True);a=P.parse_args()
D=a.output.resolve();D.mkdir(parents=True,exist_ok=True);J=json.loads(a.cue_map.read_text())
assert J['v2_candidate'] and J['source_native_count']==NATIVE and J['final_video_count']=={FRAMES} and J['pcm_samples_per_channel']==N
E=J['events'];final=False
timeline_extensions={CUTS!r}
def retime(f):return f+sum(2*v for k,(v,_) in timeline_extensions.items() if k<f)
'''
s=intro+s[s.index('rng=np.random.default_rng'):];s=s.replace('def section(t):','sections=[(retime(lo),retime(hi),label,g) for lo,hi,label,g in sections]\ndef section(t):').replace('for b in range(30):','for b in range(math.ceil((N/SR)/(4*BEAT))):').replace('root=roots[b]','root=roots[b%len(roots)]')
s=s.replace('add(music,f/60,mallet(m,d,1)','add(music,retime(f)/60,mallet(m,d,1)').replace('add(music,2717/60','add(music,retime(2717)/60').replace('duck=np.ones','dips=[(retime(a),retime(b),d) for a,b,d in dips]\nduck=np.ones')
s=s.replace("prefix='Slipper_original' if final else 'SLIPPER_DRAFT'","prefix='Slipper_V2_original'")
s=s.replace("'FINAL_ACTUAL_CUE_LOCKED' if final else 'DRAFT_S01–06_ACCEPTED_FOLEY_ONLY_LATE_SCENES_NOT_APPROVED'","'V2_CANDIDATE_RETARGET_PENDING_PHYSICAL_AND_AUDIO_QA'").replace("'source_native_count':2759","'source_native_count':NATIVE").replace("'source_native_range':[0,2758]","'source_native_range':[0,NATIVE-1]").replace("'0,2,...2758; output n shows source 2*n, original continuous onset=f*800 samples; at most one native frame before represented even'","'V2 expanded cue clock: each continuous onset index=f*800 PCM samples'").replace("'final_video_frames':1380",f"'final_video_frames':{FRAMES}").replace("('audio_original_manifest.json' if final else 'draft_audio_manifest.json')","'V2_audio_original_manifest.json'")
build=out/'reproduce_slipper_v2_audio.py';build.write_text(s)
subprocess.run([sys.executable,str(build),'--cue-map',str(cue),'--output',str(out)],check=True)
raw=out/'Slipper_V2_original_picture_sync_mix.wav';master=out/'Slipper_V2_original_picture_sync_master.wav'
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-i',str(raw),'-af','loudnorm=I=-17:TP=-1.6:LRA=9:linear=true','-ar','48000','-ac','2','-c:a','pcm_s16le','-t',str(FRAMES/30),str(master)],check=True)
q=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(master)]))['streams'][0]
assert int(q['duration_ts'])==FRAMES*1600 and q['sample_rate']=='48000' and q['channels']==2,q
print('V2 real original candidate audio',master,sha(master))
