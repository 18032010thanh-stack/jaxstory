#!/usr/bin/env python3
"""Assemble one complete checked V2 episode/scene from its own Blender output."""
import argparse,hashlib,json,os,subprocess as sp,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from timeline_v2 import *
p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,required=True);p.add_argument('--audio',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--scene',nargs=2,type=int);p.add_argument('--width',type=int,default=1080);p.add_argument('--mute',action='store_true');a=p.parse_args()
raw,out=a.raw.resolve(),a.out.resolve();out.parent.mkdir(parents=True,exist_ok=True)
W=a.width;H=round(W*16/9)
FR=(0,FRAMES-1) if a.scene is None else tuple(a.scene)
rows=[]
for c in sorted(raw.glob('??')):
 if not c.is_dir():continue
 rows.extend((c,json.loads(l)) for l in (c/'actual_frame_rows.jsonl').read_text().splitlines())
rows=[(c,z) for c,z in rows if FR[0]<=z['output_frame']<=FR[1]]
assert [int(z['output_frame']) for c,z in rows]==list(range(FR[0],FR[1]+1)),(len(rows),FR)
assert all(q['dimensions']==[W,H] for c,q in rows)
def image(c,z):
 if c.name!='08':
  p,=z['files'];return Image.open(c/p).convert('RGB')
 else:
  files=[Image.open(c/p).convert('RGB') for p in z['files']];assert len(files)==3
  def lin(a):return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
  def srgb(x):return np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,0)**(1/2.4)-.055)
  b,front,mask=[np.asarray(v,np.float32)/255 for v in files]
  a=np.mean(mask,axis=2,keepdims=True)*.68
  return Image.fromarray(np.round(np.clip(srgb(lin(b)*(1-a)+lin(front)*a),0,1)*255).astype('uint8'))
# New short English thought/dialog labels, authored after the same source beats.
# Every label has onset/end source ordinals (not arbitrary word-per-frame).
CAP=[
 (7,42,'Mom left something…'),(67,98,'Just one peek.'),(100,152,'OH. BIG MISTAKE.'),(153,209,'Whoever holds it…'),(213,271,'…becomes Mom.'),
 (274,343,'Nobody can take it.'),(346,424,'She put on her shades.'),(425,462,'Spa day!'),
 (473,551,'“Did you brush your teeth?”'),(552,608,'Nope.'),(710,774,'It came back!'),
 (810,880,'At school…'),(879,949,'“Nice slipper, nerd.”'),(949,986,'“Your shirt.”'),(986,1031,'“Untucked.”'),(1031,1083,'“Your laces.”'),(1084,1116,'“Your mom.”'),(1134,1152,'No more laughing.'),
 (1160,1253,'One. Two. Three desks.'),(1283,1384,'“Put that down.”'),(1384,1480,'“Not in that tone.”'),(1545,1602,'It chased him TWICE.'),
 (1603,1683,'Two bank robbers.'),(1684,1756,'“Who raised you?”'),(1898,1935,'A medal. For the slipper.'),
 (1936,2012,'Then Dad came home.'),(2017,2071,'Nobody scares Dad.'),(2073,2110,'He tried to take it.'),(2137,2182,'“My clean floor!”'),(2191,2245,'“Those SHOES.”'),
 (2312,2364,'…through the wall.'),(2365,2418,'Shoes off.'),(2419,2452,'Dishes done.'),(2453,2495,'Laundry folded.'),(2496,2550,'Asleep by eight.'),
 (2551,2603,'Mom came home.'),(2609,2647,'She held out her hand.'),(2698,2727,'It knew who to come back to.'),
]
ADD={'wary':'She won’t notice…','phone':'MOM is calling.','caller':'…','mud':'Oh.','relief':'Home at last.'}
fontp=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf');font=ImageFont.truetype(str(fontp),round(H*.032))
def cap(im,z):
 q=z.get('extension')
 f=z['native_state']
 t=ADD[q] if q else next((t for x,y,t in CAP if x<=f<=y),'')
 if not t:return
 d=ImageDraw.Draw(im,'RGBA');r=d.textbbox((W//2,round(H*.132)),t,font=font,anchor='mm',stroke_width=1)
 pad=round(W*.037);d.rounded_rectangle((r[0]-pad,r[1]-pad*.45,r[2]+pad,r[3]+pad*.45),round(pad*.52),fill=(10,22,32,191))
 d.text((W//2,round(H*.132)),t,font=font,anchor='mm',fill=(249,249,242,255),stroke_width=round(W*.0009),stroke_fill=(8,8,8,255))
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
n=FR[1]-FR[0]+1;silent=out.with_name(out.stem+'_silent.mp4')
F=['ffmpeg','-hide_banner','-v','error','-y','-nostdin','-threads','2','-filter_threads','2']
encode=sp.Popen(F+['-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate','30','-i','-','-frames:v',str(n),'-an','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709','-c:v','libx264','-preset','fast','-crf','17','-threads','2','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-profile:v','high','-level:v','4.1','-video_track_timescale','15360','-movflags','+faststart',str(silent)],stdin=sp.PIPE)
checks=[]
for c,z in rows:
 im=image(c,z);assert im.size==(W,H)
 rawsha=hashlib.sha256(im.tobytes()).hexdigest()
 cap(im,z);b=im.tobytes();encode.stdin.write(b)
 checks.append({'frame':z['output_frame'],'source_clock_state':z['native_state'],'authored_original_actual_RGB_SHA256':rawsha,'V2_labeled_RGB_SHA256':hashlib.sha256(b).hexdigest(),'unique_extension':z['extension']})
encode.stdin.close();assert encode.wait()==0
if not a.mute:
 assert a.audio is not None
 sp.run(F+['-i',str(silent),'-ss',str(FR[0]/30),'-i',str(a.audio),'-map','0:v:0','-map','1:a:0','-t',str(n/30),'-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-movie_timescale','48000','-movflags','+faststart',str(out)],check=True)
else:os.replace(silent,out)
def yuv(f):
 s=sp.check_output(F+['-xerror','-i',str(f),'-map','0:v:0','-f','framemd5','-']).decode()
 return [l.rsplit(',',1)[-1].strip() for l in s.splitlines() if not l.startswith('#')]
Y=yuv(out);assert len(Y)==n and (a.mute or Y==yuv(silent))
probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(out)]))
v=next(s for s in probe['streams'] if s['codec_type']=='video')
assert v['width']==W and v['height']==H and v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==n
if not a.mute:
 aud=next(s for s in probe['streams'] if s['codec_type']=='audio');assert aud['sample_rate']=='48000' and aud['channels']==2
 sp.run(F+['-xerror','-i',str(out),'-map','0:a:0','-f','null','-'],check=True)
(out.with_suffix('.receipt.json')).write_text(json.dumps({'status':'V2_TECHNICAL_CANDIDATE_NOT_INDEPENDENTLY_APPROVED','output_sha256':h(out),'actual_direct_blender_output_frames':n,'picture_plane_checksum_equal_silent':True,'range':FR,'size':[W,H],'fps':30,'audio_input_sha256':None if a.mute else h(a.audio),'actual_source_picture_rows':checks,'played_perceptual_audio':False,'encoded_picture_frame_MD5':Y,'S07_specialty_props_provisional':True},indent=2)+'\n')
print('V2_WHOLE_ACTUAL_MUX_READY',out,n,W,H,h(out),flush=True)
