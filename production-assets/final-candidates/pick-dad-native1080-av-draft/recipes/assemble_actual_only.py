#!/usr/bin/env python3
"""Portable actual-only final canvas compositing/encoding. No source video
or source audio required; native sources and original authored master only."""
from pathlib import Path
import argparse,subprocess,hashlib,json
from PIL import Image
APP=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument('--native-canvas-folder',type=Path,required=True)
p.add_argument('--audio-master',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
a=p.parse_args();D=a.native_canvas_folder.resolve();M=a.audio_master.resolve();O=a.out.resolve();O.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert sha(M)=='2c366861cea312a4d142b7f65e7d3ba2160517d42d7c6eaebc1d08463e55016a'
R=json.load(open(APP.parent/'proof/whole_composed_native_receipt.json'))
assert len(list(D.glob('final_*.png')))==1134
for i in range(1134):
 q=R['frames'][str(i)];f=D/f'final_{i:04d}.png'
 # Exact decoded RGB is the image-equivalence invariant despite lossless PNG compression.
 with Image.open(f)as im:
  assert im.size==(1080,1920) and hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()==q['decoded_rgb_sha256'],f.name
font=APP.parent/'credits/fonts/Poppins_700Bold.ttf';assert sha(font)=='7219547ee25334cbac0fe4b3acf0bf631e48ebb622c71af038edaaa652c60875'
C=O/'captions';C.mkdir(exist_ok=True)
filters=[]
for i,r in enumerate(json.load(open(APP/'output_caption_timing.json'))['cues']):
 x,z=r['output_f_range'];f=C/f'{i:03d}.txt';f.write_text(r['txt'])
 filters.append(f"drawtext=fontfile={font}:textfile={f}:fontsize=76:fontcolor=white:bordercolor=black:borderw=6:x=(w-tw)/2:y=244:enable='between(n,{x},{z})'")
base=['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-filter_threads','2','-filter_complex_threads','2']
enc=['-c:v','libx264','-threads','2','-crf','17','-preset','fast','-pix_fmt','yuv420p','-video_track_timescale','60000','-r','30','-fps_mode','cfr','-movflags','+faststart']
run=lambda cmd:subprocess.run(base+cmd,check=True)
silent=O/'Pick_Dad_native1080_30_silent.mp4';av=O/'Pick_Dad_native1080_30_original_audio_draft.mp4'
run(['-framerate','30','-start_number','0','-i',str(D/'final_%04d.png'),'-vf',','.join(filters),'-frames:v','1134','-an']+enc+[str(silent)])
run(['-i',str(silent),'-i',str(M),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-video_track_timescale','60000','-movflags','+faststart',str(av)])
run(['-xerror','-i',str(av),'-f','null',''])
print(json.dumps(dict(silent_sha256=sha(silent),AV_sha256=sha(av),note='Exact decoded source canvas receipts verified; codec bytes depend on pinned runtime; independent visual/audio review remains separate.'),indent=2))
