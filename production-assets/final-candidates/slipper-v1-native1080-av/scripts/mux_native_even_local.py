#!/usr/bin/env python3
"""Assemble locally rendered true HD original source-even pictures and only
the previously published authorized original soundtrack/foley master.
No original reference video/audio or protected face data needed.
"""
from pathlib import Path
import argparse,hashlib,json,subprocess as sp,sys
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--raw-root',type=Path,required=True,help='Directory containing 01…16 raw actual HD component directories from Blender adapter');p.add_argument('--wav',type=Path,required=True,help='Locally restored exact original score/Foley PCM master from authorized published audio package');p.add_argument('--out',type=Path,required=True);p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'));args=p.parse_args()
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest();plan=json.loads((HERE/'SOURCE_EVEN_PLAN.json').read_text());W,H=1080,1920;F=['ffmpeg','-hide_banner','-v','error','-y','-threads','2','-filter_threads','2']
assert sha(args.wav)=='4581eb795d37449bb96dce0d0ed4877bf38039f8f6c6646ad2b92ef2709cca81','Use exact original score/Foley master; no source video sound.'
args.out.mkdir(exist_ok=False,parents=True);silent=args.out/'Slipper_local_HD_native_even_silent.mp4';av=args.out/'Slipper_local_HD_native_even_original_AV.mp4';font=ImageFont.truetype(str(args.font),int(H*.041))
enc=sp.Popen(F+['-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate','30','-i','-','-frames:v','1380','-an','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709','-c:v','libx264','-preset','medium','-crf','17','-threads','2','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-profile:v','high','-level:v','4.1','-video_track_timescale','15360','-movflags','+faststart',str(silent)],stdin=sp.PIPE)
n=0;receipt=[]
for s in plan['parts']:
 raw=args.raw_root/s['tag'];j=json.loads((raw/'source_native_even_HD_local_receipt.json').read_text());assert j['source_component']==s['tag'] and j['actual_target_resolution']==[W,H] and [x['native'] for x in j['all_original_native_pose_rows']]==list(range(s['first_native'],s['last_native']+1));assert [x['source_native'] for x in j['actual_output_even_ordinals']]==s['selected_native']
 for q in j['actual_output_even_ordinals']:
  f=q['source_native'];assert f==2*n
  for z in q['physical_raw_HD_files']:assert sha(raw/z['relative'])==z['sha256']
  if s['tag']=='08':
   # Three actual depth-occluded physical Blender plates and exact linear
   # alpha composite; output native1080 only, no use of reference image.
   sp.run([sys.executable,str(HERE/'scripts/composite_native_spa_HD.py'),str(raw),str(f)],check=True)
  fn=raw/f'f{f:05}.png';img=Image.open(fn).convert('RGB');assert img.size==(W,H);base=hashlib.md5(img.tobytes()).hexdigest();word=plan['caption_by_native'][str(f)]
  if word:ImageDraw.Draw(img).text((W/2,H*.154),word,font=font,stroke_width=max(1,round(H*.002)),stroke_fill='#060606',fill='white',anchor='mm')
  d=img.tobytes();enc.stdin.write(d);receipt.append(dict(output_frame=n,source_even_native=f,raw_HD_RGB_MD5=base,authored_caption_HD_RGB_MD5=hashlib.md5(d).hexdigest()));n+=1
enc.stdin.close();assert enc.wait()==0 and n==1380
sp.run(F+['-i',str(silent),'-i',str(args.wav),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-movie_timescale','48000','-movflags','+faststart',str(av)],check=True)
md=lambda f:[t.split(',')[-1].strip() for t in sp.check_output(F+['-i',str(f),'-map','0:v:0','-f','framemd5','-']).decode().splitlines() if t.strip() and not t.startswith('#')]
decoded=md(silent);assert len(decoded)==1380 and decoded==md(av)
q=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(av)]));v=next(s for s in q['streams'] if s['codec_type']=='video');a=next(s for s in q['streams'] if s['codec_type']=='audio');assert (v['width'],v['height'],v['avg_frame_rate'],v['nb_frames'])==(W,H,'30/1','1380') and abs(float(v['duration'])-46)<1e-6 and a['sample_rate']=='48000' and a['channels']==2 and int(a['duration_ts'])==2208000
(args.out/'local_regenerated_AV_receipt.json').write_text(json.dumps(dict(scope='Locally reconstructed true original source-even HD AV. This newly produced local video requires its own full actual visual/decode/owner gate. Does not imply exact archived historical V1 byte equality or human listening.',local_AV_sha256=sha(av),target_resolution=[W,H],target_fps=30,actual_frames=1380,original_audio_master_sha256=sha(args.wav),exact_decoded_silent_equals_AV=True,all_actual_HD_raw_caption_RGB_receipts=receipt,all_final_decoded_YUV_MD5=decoded,provisional=True),indent=2)+'\n')
print('Local regenerated true native HD AV candidate',av)
