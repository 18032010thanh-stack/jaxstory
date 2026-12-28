"""Combine independent, paired CPU runs. Include all per-frame samples."""
from pathlib import Path
import subprocess, json, statistics as st, imageio_ffmpeg, tiktoken
from PIL import Image, ImageDraw, ImageFont
ff=imageio_ffmpeg.get_ffmpeg_exe()
def run(*args):
 subprocess.run([ff,'-loglevel','error','-y',*args],check=True)
folder=Path('results')
dest=Path('publish')
dest.mkdir(exist_ok=True)
report={}
for tag in ('Next','V1'):
 parts=[json.loads((folder/f'{tag}-{i}.json').read_text()) for i in range(10)]
 times=sum([d['times'] for d in parts[1:6]],[])
 study=sum([parts[i]['times'] for i in [0,6,7,8,9]],[])
 assert len(times)==300 and len(study)==225
 report[tag]={'seconds_300':round(sum(times),3),'median_frame':round(st.median(times),4),'seconds_study':round(sum(study),3),'setup_each': [round(d['setup'],3) for d in parts], 'frames':times,'study_frames':study}
 listing=folder/(tag+'.txt')
 listing.write_text(''.join(f"file '{tag}-{i}.mp4'\n" for i in (1,2,3,4,5)))
 run('-f','concat','-safe','0','-i',str(listing),'-c','copy','-movflags','+faststart',str(dest/(tag+'.mp4')))
 listing.write_text(''.join(f"file '{tag}-{i}.mp4'\n" for i in (0,6,7,8,9)))
 run('-f','concat','-safe','0','-i',str(listing),'-c','copy',str(folder/(tag+'-motion.mp4')))
def compare(name,a,b):
 bar=Image.new('RGB',(1080,64),'#122033')
 pen=ImageDraw.Draw(bar)
 for x,label in ((270,'V1   /   JAX Classic'),(810,'NEXT   /   Blocky + HD')):
  pen.text((x,32),label,anchor='mm',font=ImageFont.truetype('A/fonts/DejaVuSans.ttf',26),fill='white')
 bar.save(folder/'label.png')
 run('-i',str(a),'-i',str(b),'-i',str(folder/'label.png'),'-filter_complex',"[0:v][1:v]hstack,pad=1080:1024:0:64:color=0x122033[main];[main][2:v]overlay=0:0:repeatlast=1",'-an','-c:v','libx264','-crf','16','-preset','fast','-movflags','+faststart',str(dest/name))
compare('02-Motion.mp4',folder/'V1-motion.mp4',folder/'Next-motion.mp4')
compare('03-Compare.mp4',dest/'V1.mp4',dest/'Next.mp4')
for n in ('JAX-30.jpg','Faces-V1.jpg'):
 (dest/n).write_bytes((folder/n).read_bytes())
# Compact diptychs sampled at the same timestamps.
def frame(i):
 run('-ss',str(i/30),'-i',str(dest/'03-Compare.mp4'),'-frames:v','1','-vf','scale=540:512',str(folder/'panel.png'))
 return Image.open(folder/'panel.png').convert('RGB')
im=Image.new('RGB',(1620,2048))
for n,i in enumerate([15,43,78,90,101,113,135,164,192,210,246,286]):
 im.paste(frame(i),(n%3*540,n//3*512))
im.save(dest/'Comparison.jpg',quality=93)
enc=tiktoken.get_encoding('o200k_base')
def size(path):return len(enc.encode((Path('lab')/path).read_text()))
report['source_tokens_o200k_base']={k:size(k) for k in ['bridge.py','legacy.py','beat.py','motion.py','town.py','bench.py','movie.py']}
report['common_choreography_and_camera']=size('motion.py')+size('beat.py')
from bench import key_times
from motion import actors
def values(indices):
 return len(enc.encode(json.dumps([[f]+[[round(x,3) for x in a] for a in actors(f)] for f in indices],separators=(',',':'))))
report['serialized_pose_experiment']={'key_times':len(key_times()),'sparse_pose_tokens':values(key_times()),'baked_pose_tokens':values(range(300)),'note':'Hypothetical data export. Neither backend requires writing dense samples.'}
report['note']='CPU wall time of frame function, including readback or PNG transfer; excludes setup and encoding. Identical direction code. Source tokens only, not chat usage.'
for n,length in [('Next',300),('V1',300),('02-Motion',225),('03-Compare',300)]:
 count,secs=imageio_ffmpeg.count_frames_and_secs(str(dest/(n+'.mp4')))
 assert count==length and abs(secs-length/30)<.04,(count,secs)
run('-i',str(dest/'03-Compare.mp4'),'-filter_complex','fps=6,scale=432:-2:flags=lanczos,split[a][b];[a]palettegen=max_colors=192[pal];[b][pal]paletteuse=dither=bayer:bayer_scale=4','-loop','0',str(dest/'Preview.gif'))
(dest/'benchmark.json').write_text(json.dumps(report,indent=2))
print({k:{a:b for a,b in v.items() if not isinstance(b,list)} if isinstance(v,dict) else v for k,v in report.items()})
