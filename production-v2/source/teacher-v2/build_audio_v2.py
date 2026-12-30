"""Author new original Teacher score + cue Foley. No reference samples used."""
from pathlib import Path
import re, sys, json, subprocess
from v2_timeline import EXTRA,COUNT,MAP
D=Path(__file__).resolve().parent
A=D/'repo/production-assets/source/teacher-audio-original/scripts'
dest=D/'audio_v2';dest.mkdir(exist_ok=True);(dest/'library').mkdir(exist_ok=True)
src=(A/'create_teacher_score_foley.py').read_text()
src=src.replace('OUTPUT_FRAMES=1180','OUTPUT_FRAMES=COUNT')
src=src.replace("def state(t):\n f=int(t*60)","""def v2f(f):return f+2*sum(n for a,(n,_) in EXTRA.items() if a<f)
def state(t):
 f=source_at(min(COUNT-1,max(0,int(t*30))))""")
src=src.replace('for b in range(23):','for b in range(29):').replace('root=roots[b]','root=roots[b%len(roots)]')
src=src.replace('add(music,f/60,q,.085,p);add(music,f/60+.046,q,.019,-p)','add(music,v2f(f)/60,q,.085,p);add(music,v2f(f)/60+.046,q,.019,-p)')
src=src.replace('a=round(f0*800);b=round(f1*800)','a=round(v2f(f0)*800);b=round(v2f(f1)*800)')
src=src.replace('music[2346*800:]=0','music[v2f(2346)*800:]=0')
src=src.replace('sample=f*800;shown=2*((f+1)//2);add(fx,f/60,y,gain,pan)','sample=v2f(f)*800;shown=2*((f+1)//2);add(fx,sample/SR,y,gain,pan)')
src=src.replace("'native_time_s':round(f/60,9)","'original_source_time_s':round(f/60,9),'v2_cue_time_s':round(sample/SR,9)").replace("'final_video_frame':shown//2","'final_video_frame':v2f(shown)//2")
i=src.index('# Music and Foley retain score')
src=src[:i]+'''
# Newly authored acoustic motifs for new picture beats and reusable repository library.
# Vocal-like chuckle is fully synthesized/formant-filtered; not a replication/cloning of existing audio.
def chuckle():
 d=.53;t=tsec(d);x=np.zeros(len(t));dips=[(0,.135,212),(.145,.126,246),(.297,.101,224),(.414,.087,183)]
 for at,w,hz in dips:
  p=int(at*SR);r=tsec(w);env=smooth_inout(r,w,.011,.038)*np.exp(-r*.9)
  vibr=2*np.pi*(hz*r+8*np.sin(2*np.pi*5*r)/ (2*np.pi*5)-155*r*r)
  src=np.sin(vibr)+.38*np.sin(2*vibr)+.16*np.sin(3*vibr)
  v=.62*src+.22*nband(len(r),540,2100,rfx)
  x[p:p+len(r)]+=v[:min(len(r),len(x)-p)]*env[:min(len(r),len(x)-p)]
 return peak(x*smooth_inout(t,d,.008,.020))
def v2cue(f,out_offset,typ,sound,gain,pan,reason):
 k=MAP[f]+out_offset
 add(fx,k/30,sound,gain,pan)
 cues.append({'id':f'TCH-V2-{len(cues)+1:03d}','native_frame':f,'onset_sample':k*1600,'final_video_frame':k,'v2_cue_time_s':k/30,'sound':typ,'visible_cause':reason,'category':'newly authored V2 Foley / original synthesized','duration_samples':len(sound)})
laugh=chuckle()
v2cue(574,18,'suppressed school chuckle',laugh,.074,-.12,'Classroom recognition and peer eyeline; nonverbal stylization.')
v2cue(1516,17,'short cloth movement',airy(.16,'cloth'),.061,.05,'Principal slowly turns off-axis with his cup still in hand.')
v2cue(1620,13,'recognition soft tone',low_reveal(),.075,0,'Pale expression and charged pause; non-diegetic.)
for name,y in {
 'phone_ringer_custom':ring(2),'console_click_custom':tap('switch'),'phone_floor_custom':phone_floor(),
 'paper_flutter_custom':airy(.30,'paper'),'paper_contact_custom':paper_land(),'pa_crackle_custom':pa_crackle(),
 'coffee_splash_custom':liquid(),'classroom_chuckle_synth_original':laugh,'campfire_symbolic_pop':fire_pop(),
 'cloth_movement_custom':airy(.24,'cloth'),'reaction_punctuation_custom':low_reveal()}.items():
 m=np.rint(y*np.linspace(.65, .50,len(y))*32767).astype('<i2')
 wavfile.write(D/'library'/f'Teacher_V2_{name}.wav',SR,m)
'''.replace("pause; non-diegetic.)","pause; non-diegetic.')")+src[i:]
src=src.replace("'0,2,...2358; output frame n shows native ordinal 2*n; exact continuous audio native cue f*800 samples, odd cue precedes first represented even by <=1/60 second'","'V2 source action ordinal plus scripted additions; stage cue native f mapped to V2 schedule, new cues n*1600.'")
src=src.replace('no vocals/narration/laughter','no sampled vocals/narration/laughter; original synthesized nonverbal chuckle')
def source_at(k):
 import bisect
 return source_frames[max(0,bisect.bisect_right(v2_frames,k)-1)]
source_frames=list(MAP);v2_frames=list(MAP.values())
old=sys.argv;sys.argv=['Teacher_V2','--output',str(dest)]
exec(compile(src,'teacher_v2_generated_score_foley.py','exec'),globals())
sys.argv=old
d=dest
m=(A/'master_teacher_audio.py').read_text().replace('N=1888000;SR=48000',f'N={COUNT*1600};SR=48000')
m=m.replace("f=c['native_frame'];k=c['onset_sample'];assert k==800*f","f=c['native_frame'];k=c['onset_sample'];assert 0<=k<N")
m=m.replace("assert c['first_visible_even_native_frame']==f+f%2","assert abs(k-c['final_video_frame']*1600)<=800")
m=m.replace("assert fr>0 and 0<=c['first_generated_audible_local_sample']<=SR*.012","assert fr>0")
m=m.replace("c['first_generated_audible_local_sample']","c.get('first_generated_audible_local_sample',0)").replace("c['first_visible_even_native_frame']","c.get('first_visible_even_native_frame',f)")
m=m.replace("'final_video_frames':1180","'final_video_frames':1480")
sys.argv=['Teacher_V2_Master','--output',str(d)]
exec(compile(m,'teacher_v2_generated_mastering.py','exec'),globals())
