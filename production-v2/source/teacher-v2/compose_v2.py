"""Original phrase cards and sequence assembly from actual Blender output only."""
from pathlib import Path
import sys,subprocess,json,argparse,hashlib,io
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from v2_timeline import MAP,EXTRA,COUNT,SCENES,clock
D=Path(__file__).resolve().parent
P=argparse.ArgumentParser(description=__doc__)
P.add_argument('--scene',type=int);P.add_argument('--revision',default='');P.add_argument('--no-audio',action='store_true');P.add_argument('--crf',type=int,default=18);a=P.parse_args()
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def cue(l,h,text,pos=.80,tint='neutral'):
 return (clock(l),clock(h),text,pos,tint)
def xcue(f,l,h,text,pos=.80,tint='neutral'):
 return (MAP[f]+l,MAP[f]+h,text,pos,tint)
CUES=[
 cue(0,58,'HE ROASTED OUR ENTIRE CLASS.',.17,'amber'),cue(61,109,'“Too sensitive.”',.18),
 cue(109,175,'Funny how that works.',.15,'amber'),cue(180,238,'The joke was about to flip.',.78),
 cue(240,289,'“Morning, Westview!”',.77),cue(293,338,'“That’s all for today.”',.78),
 cue(344,364,'DESK MIC: OFF',.81,'blue'),cue(365,398,'WEARABLE MIC: LIVE',.79,'red'),
 xcue(398,1,11,'WEARABLE MIC: LIVE',.79,'red'),xcue(398,11,51,'Desk OFF. Wearable LIVE.',.378,'red'),
 cue(402,484,'Davis thinks he’s alone.',.80),cue(489,550,'The whole school can hear him.',.75,'red'),
 xcue(574,4,31,'“Is that Mr. Davis?”',.78),xcue(574,31,55,'“Yep.”',.78,'amber'),
 cue(578,630,'Incoming: POOKIE',.16,'amber'),cue(633,670,'“Hey, Pookie.”',.81),
 cue(674,742,'The whole school hears THAT, too.',.80,'amber'),cue(746,780,'“POOKIE?!”',.78,'amber'),
 cue(782,846,'“I don’t actually grade the tests.”',.22),
 cue(852,949,'“I throw them down the stairs.”',.20),
 cue(959,1010,'“Whichever lands first…”',.18),cue(1039,1102,'“…gets an A.”',.20,'amber'),
 xcue(1102,8,38,'That was his entire system.',.19),
 cue(1104,1177,'“Then why did I study all night?”',.80),cue(1182,1242,'Wait. He was serious.',.79,'amber'),
 cue(1245,1305,'“Even the principal’s bald head…”',.17),
 cue(1307,1353,'In the principal’s office:',.79),cue(1355,1441,'He knows exactly who that means.',.78),
 cue(1455,1516,'The teacher said that OUT LOUD.',.76,'amber'),xcue(1516,9,47,'He heard every word.',.76),
 cue(1520,1558,'Davis finally looks down.',.77),cue(1560,1616,'WEARABLE MIC: STILL LIVE',.76,'red'),
 xcue(1620,7,52,'Everybody heard everything.',.78,'red'),
 cue(1622,1680,'Time for an excuse.',.79),cue(1683,1726,'“Was that part of class?”',.78),
 cue(1728,1771,'“It was… a listening test.”',.78),cue(1772,1813,'“Oh, really?”',.79),
 cue(1820,1902,'“What was Pookie’s question?”',.78,'amber'),
 cue(1904,1949,'He has no answer.',.77),cue(1952,1999,'“Fine. It’s a quiz.”',.76),
 cue(2002,2057,'The whole school joins in.',.78),cue(2059,2100,'“POOKIE!”',.78,'amber'),
 cue(2103,2152,'“Everyone gets an A.”',.18,'amber'),
 cue(2155,2209,'Another voice takes the PA.',.78,'blue'),cue(2210,2283,'“Mr. Davis. My office.”',.80,'red'),
 cue(2287,2320,'He has absolutely no comeback.',.20),xcue(2344,26,55,'For once, he says nothing.',.22,'amber'),
]
# Do not overlap related subtitle intervals across insert/native boundaries.
def wrap(draw,txt,font,width=848):
 words=txt.split();ls=[];ln=''
 for w in words:
  q=(ln+' '+w).strip()
  if draw.textlength(q,font=font)>width and ln:ls.append(ln);ln=w
  else:ln=q
 return ls+[ln]
def drawcard(img,i):
 hits=[z for z in CUES if z[0]<=i<z[1]]
 if not hits:return img
 lo,hi,label,py,kind=hits[-1];canvas=img.copy().convert('RGBA');ow,oh=canvas.size
 sc=ow/1080;f=ImageFont.truetype(FONT,round(56*sc));dr=ImageDraw.Draw(canvas)
 ls=wrap(dr,label,f,850*sc)
 dy=round(66*sc);highest=round(py*oh-len(ls)*dy/2)
 color={'amber':(255,218,123,255),'red':(255,143,135,255),'blue':(170,224,255,255)}.get(kind,(255,255,250,255))
 ext=Image.new('RGBA',canvas.size);e=ImageDraw.Draw(ext);pad=int(22*sc);lw=int(max(e.textlength(s,font=f) for s in ls))
 yy=highest;left=ow//2-lw//2-pad
 e.rounded_rectangle((left,yy-pad//2,ow-left,yy+len(ls)*dy+pad//2),radius=round(22*sc),fill=(17,22,28,223))
 for j,line in enumerate(ls):e.text((ow/2, yy+j*dy+dy*.50),line,font=f,fill=color,anchor='mm')
 return Image.alpha_composite(canvas,ext).convert('RGB')
lo,hi=0,COUNT
if a.scene:
 f,z=SCENES[a.scene-1];lo=MAP[f+f%2];g=z-z%2;hi=MAP[g]+EXTRA.get(g,(0,''))[0]+1
src=D/'frames';sink=D/'review';sink.mkdir(exist_ok=True)
actual={}
for p in (D/'receipts').glob('*_full.jsonl'):
 for l in p.read_text().splitlines():
  r=json.loads(l); actual[r['output']]=r
assert all(k in actual for k in range(lo,hi)),[k for k in range(lo,hi) if k not in actual][:25]
silent=sink/(f'Teacher_V2_scene{a.scene:02d}{a.revision}_picture.mp4' if a.scene else 'Teacher_V2_actual_1080p30_picture.mp4')
cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-video_size','1080x1920','-framerate','30','-i','-','-c:v','libx264','-threads','2','-preset','veryfast','-crf',str(a.crf),'-pix_fmt','yuv420p','-movflags','+faststart','-video_track_timescale','60000',str(silent)]
proof=[]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for i in range(lo,hi):
 p=src/f'v2_{i:04d}.png';q=actual[i];assert q['sha256']==hashlib.sha256(p.read_bytes()).hexdigest() and q['wh']==[1080,1920]
 z=drawcard(Image.open(p).convert('RGB'),i).tobytes()
 proof.append({'v2_frame':i,'source_ordinal':q['source_f'],'raw_png_sha256':q['sha256'],'composited_rgb_sha256':hashlib.sha256(z).hexdigest()})
 proc.stdin.write(z)
proc.stdin.close();assert proc.wait()==0
def sh(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=silent
if not a.no_audio:
 out=sink/(f'Teacher_V2_scene{a.scene:02d}{a.revision}_AV.mp4' if a.scene else 'Teacher_V2_native1080x1920_30fps_AV_review.mp4')
 wav=D/'audio_v2/Teacher_original_picture_sync_master.wav'
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(silent),'-ss',f'{lo/30:.8f}','-i',str(wav),'-map','0:v:0','-map','1:a:0','-t',f'{(hi-lo)/30:.8f}','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-movflags','+faststart','-movie_timescale','48000','-video_track_timescale','60000',str(out)],check=True)
subprocess.run(['ffmpeg','-v','error','-xerror','-nostdin','-threads','2','-i',str(out),'-f','null','-'],check=True)
media=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(out)]))['streams']
assert int(media[0]['nb_frames'])==hi-lo and media[0]['width']==1080 and media[0]['height']==1920 and media[0]['r_frame_rate']=='30/1'
rec={'frame_start':lo,'frame_end_exclusive':hi,'frames':hi-lo,'fps':30,'duration':(hi-lo)/30,'sha256':sh(out),'bytes':out.stat().st_size,'actual_only_render_and_native_caption_composite':True,'stream_info':media,'full_decode':True,'proof':proof}
out.with_suffix('.json').write_text(json.dumps(rec,indent=2))
print(out,rec['frames'],rec['sha256'],flush=True)
