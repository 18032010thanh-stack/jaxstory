from kokoro_onnx import Kokoro
import numpy as np, soundfile as sf, subprocess as sp,csv
from pathlib import Path
from scipy.signal import resample_poly
root=Path('out'); root.mkdir(exist_ok=True);(root/'pilot').mkdir(exist_ok=True)
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
cast=dict(J='am_fenrir',K='am_puck',R='am_onyx',B='af_bella',T='bf_emma',P='bm_george',G='bf_lily',U='am_michael',M='af_heart',N='bm_fable',V='am_eric',D='am_santa')
assert not set(cast.values())-set(k.get_voices()),k.get_voices()
names=dict(zip(cast,'Jax Brother Bruno Baby News Grandpa Grandma Uncle Mom Nobody Puppet Dave'.split()))
sr=24000
parts=Path('pilot/dialogue.txt').read_text().split('# ')[1:]
timeline=list(csv.reader(open('pilot/scenes.csv',encoding='utf-8-sig')))[1:]
chosen={(1,1):'banana',(1,2):'no',(1,3):'ripe',(1,4):'check',(1,5):'eyes',(4,8):'robots',(4,11):'morning',(4,12):'dave',(5,6):'flex',(5,7):'car',(14,6):'strings',(14,7):'opened',(14,9):'chest',(14,10):'wait'}
def stamp(x):
 m=round(x*1000);return '%02d:%02d:%02d,%03d'%(m//3600000,m//60000%60,m//1000%60,m%1000)
subs=[];start=0;mix=[];lines=[]
for s,part in enumerate(parts,1):
 takes=[]
 for j,line in enumerate(part.strip().splitlines()[1:],1):
  who,txt=line.split(' ',1)
  speed=(.94 if s in (13,14,16) else 1.04) if who=='J' else 1.0
  x,_=k.create(txt,voice=cast[who],speed=speed,lang='en-us')
  z=np.where(abs(x)>.009)[0];x=x[max(0,z[0]-1200):z[-1]+2350]
  x=resample_poly(x,100,108 if who=='J' else 116 if who in 'BK' else 92 if who in 'RV' else 100)
  x=x*.87/max(.15,abs(x).max())
  if (s,j) in chosen:sf.write(root/'pilot'/(chosen[s,j]+'.wav'),x,sr)
  takes.append((who,txt,x))
 target=float(timeline[s-1][4]);dur=sum(len(x)/sr for _,_,x in takes)
 speed=min(1.12,max(1,dur/(target-.28*len(takes))))
 if speed>1.01:
  def fit(x):
   raw=sp.run(['ffmpeg','-loglevel','error','-f','f32le','-ar','24000','-i','-','-af',f'atempo={speed}','-f','f32le','-'],input=x.astype('f').tobytes(),stdout=sp.PIPE,check=True).stdout
   return np.frombuffer(raw,dtype='f')
  takes=[(w,t,fit(x)) for w,t,x in takes]
 dur=sum(len(x)/sr for _,_,x in takes)
 weights=[3 if ('waited' in t or t=='Please.' or t.endswith('Dad.') or t=='Morning.' or t=='Oh.') else 1 for _,t,_ in takes]
 gap=max(.23,(target-dur-.12)/sum(weights))
 print(s,len(takes),dur,gap,speed,flush=True)
 mix.append(np.zeros(2880));start+=.12
 for (w,t,x),m in zip(takes,weights):
  end=start+len(x)/sr;subs.append(f'{len(subs)+1}\n{stamp(start)} --> {stamp(end)}\n{t}\n\n')
  lines.append([s,stamp(start),stamp(end),names[w],t]);mix.extend([x,np.zeros(round(gap*m*sr))]);start=end+round(gap*m*sr)/sr
Path('out/English.srt').write_text(''.join(subs))
with open('out/Timing.csv','w',encoding='utf-8-sig') as fp:
 w=csv.writer(fp);w.writerow(['Scene','In','Out','Speaker','Line']);w.writerows(lines)
sf.write('read.wav',np.concatenate(mix),sr)
sp.run(['ffmpeg','-loglevel','error','-i','read.wav','-af','dynaudnorm=f=220:g=9','-b:a','96k','out/English.mp3'],check=True)
