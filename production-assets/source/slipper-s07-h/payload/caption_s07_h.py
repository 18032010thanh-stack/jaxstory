"""Reproduce the approved S07-H production picture captions, not reference video."""
from pathlib import Path
import argparse,hashlib,json,subprocess
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
NATIVE=(1936,2550)
FONT_SHA='a4c5bc453ca281d90ea079e596da7ae0dfeb5777497c29ec254e76d97ff6f890'

def caption(raw_dir, dest_dir, movie=None):
    fontpath=HERE/'assets/special/fonts/DejaVuSans-Bold.ttf'
    assert hashlib.sha256(fontpath.read_bytes()).hexdigest()==FONT_SHA
    cues=json.loads((HERE/'audit/S07_EXACT_NATIVE_CAPTIONS.json').read_text())
    words={f:w for a,z,w in cues for f in range(a,z+1)}
    assert list(words)==list(range(NATIVE[0],NATIVE[1]+1))
    dest_dir.mkdir(parents=True,exist_ok=True)
    font=ImageFont.truetype(str(fontpath),int(768*.041))
    fs=[]
    for f,w in words.items():
        n=f'f{f:05d}.png';src=raw_dir/n
        if not src.is_file():
            continue
        im=Image.open(src).convert('RGB');assert im.size==(432,768)
        if w:ImageDraw.Draw(im).text((432/2,768*.154),w,font=font,stroke_width=max(1,round(768*.002)),stroke_fill='#060606',fill='white',anchor='mm')
        im.save(dest_dir/n,compress_level=2)
        fs.append(f)
    assert fs, 'No native authored S07 frames were found.'
    if movie is not None:
        assert fs==list(range(NATIVE[0],NATIVE[1]+1))
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y','-threads','2','-framerate','60','-start_number',str(NATIVE[0]),'-i',str(dest_dir/'f%05d.png'),'-frames:v',str(len(fs)),'-an','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-crf','17','-movflags','+faststart',str(movie)],check=True)
    return fs

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('raw_dir',type=Path);p.add_argument('captioned_dir',type=Path);p.add_argument('--movie',type=Path)
    a=p.parse_args();print('Captioned native frames:',len(caption(a.raw_dir,a.captioned_dir,a.movie)))
