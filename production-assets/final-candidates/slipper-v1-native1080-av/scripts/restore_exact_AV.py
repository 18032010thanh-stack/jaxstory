#!/usr/bin/env python3
from pathlib import Path
import argparse,hashlib,json,subprocess as sp,os
HERE=Path(__file__).resolve().parents[1];p=argparse.ArgumentParser(description='Restore exact actual-only full native and compact provisional V1 AV from ordered binary transport parts. No reference media or original texture data.');p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False,parents=True)
m=json.loads((HERE/'TRANSPORT.json').read_text());sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
F=['ffmpeg','-hide_banner','-v','error','-threads','2']
out=[]
for row in m['files']:
 name=Path(row['logical_filename']);assert not name.is_absolute() and len(name.parts)==1 and name.suffix=='.mp4';dest=a.out/name;tmp=Path(str(dest)+'.partial');h=hashlib.sha256();n=0
 with tmp.open('wb') as f:
  for i,part in enumerate(row['parts'],1):
   p=Path(part['path']);assert not p.is_absolute() and '..' not in p.parts and part['index']==i and part['bytes']<=m['maximum_transport_part_bytes'];p=HERE/p;assert not p.is_symlink();b=p.read_bytes();assert len(b)==part['bytes'] and hashlib.sha256(b).hexdigest()==part['sha256'];assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==part['git_blob_sha1'];h.update(b);n+=len(b);f.write(b)
 assert n==row['bytes'] and h.hexdigest()==row['sha256'] and sha(tmp)==row['sha256'];os.replace(tmp,dest)
 info=json.loads(sp.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(dest)]));v=next(s for s in info['streams'] if s['codec_type']=='video');au=next(s for s in info['streams'] if s['codec_type']=='audio');assert int(v['nb_read_frames'])==1380 and v['avg_frame_rate']=='30/1' and abs(float(v['duration'])-46)<1e-6;assert au['codec_name']=='aac' and au['sample_rate']=='48000' and au['channels']==2 and int(au['duration_ts'])==2208000
 # Read every video frame and original audio stream; this restoration proof
 # checks exact bytes, count, format and decode, not human listening.
 sp.run(F+['-xerror','-i',str(dest),'-map','0:v:0','-map','0:a:0','-f','null',os.devnull],check=True)
 out.append(dict(logical_filename=str(name),bytes=n,sha256=h.hexdigest(),part_count=len(row['parts']),decoded_video_frames=1380,frame_rate='30/1',duration_seconds=46.,resolution=[v['width'],v['height']],audio_decoded=True,owner_approved=False))
(a.out/'exact_restored_transport_receipt.json').write_text(json.dumps(out,indent=2)+'\n');print('Exact restored full actual AV and compact review AV; not final owner/listening approval.')
