"""Exact current D silent actual output from local freshly generated current
authored captioned pictures only. No reference/source media."""
import argparse,hashlib,subprocess as sp
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--current-captioned',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
assert not a.output.exists();a.output.parent.mkdir(exist_ok=True,parents=True)
assert len(list(a.current_captioned.glob('f*.png')))==208
F=['ffmpeg','-hide_banner','-v','error','-y','-threads','2'];sp.run(F+['-framerate','60','-start_number','2551','-i',str(a.current_captioned.resolve()/'f%05d.png'),'-frames:v','208','-an','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-crf','17','-movflags','+faststart',str(a.output.resolve())],check=True)
sha=hashlib.sha256(a.output.read_bytes()).hexdigest();assert sha=='f0a4b4c13a31f6d8669c798fdd4fc44a928cc0d2e17d062be50d1dd94be2dba8',sha
sp.run(['ffmpeg','-v','error','-xerror','-nostdin','-threads','1','-i',str(a.output),'-f','null','-'],check=True)
print('Exact current provisional D silent actual MP4',sha)
