from cuts_v2 import CAM,samples,spans,base
from pathlib import Path
import sys,json,subprocess,hashlib
from PIL import Image,ImageDraw
import numpy as np
from imageio_ffmpeg import get_ffmpeg_exe
ff=get_ffmpeg_exe()
root=Path('trial')
root.mkdir(exist_ok=True)
def render(i,width,proof):
    from retake import frame
    import engine as e,props_cc
    from cast_profile import CAST,verify
    verify(CAST)
    e.setup(width);props_cc.materials()
    lo,hi=spans(i)[0][0],spans(i)[-1][1]
    show=samples(i)
    file=root/f'c{i:02}.mp4'
    if not proof:
        proc=subprocess.Popen([ff,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{width}x{width*16//9}','-r','30','-i','pipe:0','-an','-c:v','libx264','-crf','15','-threads','3','-g','30','-bf','0','-preset','veryfast','-pix_fmt','yuv420p','-video_track_timescale','90000',str(file)],stdin=subprocess.PIPE)
    page=Image.new('RGB',(3*144,len(show)//3*278),'#102a31')
    prev=None;changes=[]
    for f in show if proof else range(lo,hi):
        im=frame(i,f)
        assert im.shape==(width*16//9,width,3) and im[::10,::10].std()>8,f
        if f in show:
            j=show.index(f);x=j%3*144;y=j//3*278
            page.paste(Image.fromarray(im).resize((144,256)),(x,y))
            ImageDraw.Draw(page).text((x+6,y+257),f'C{i:02} / {f}')
        if not proof:
            small=im[::10,::10].astype('i2')
            if prev is not None and f not in [s[0] for s in spans(i)]:
                diff=float(abs(small-prev).mean())
                if diff>27:changes.append([f,round(diff,2)])
            prev=small
            proc.stdin.write(im.tobytes())
    if not proof:
        proc.stdin.close()
        assert proc.wait()==0
        (root/f'c{i:02}.json').write_text(json.dumps(dict(scene=i,start=lo,end=hi,changes=changes)))
    print(i,lo,hi,changes,flush=True)
    page.save(root/f'c{i:02}.jpg',quality=92)
if __name__=='__main__':
    if sys.argv[1]=='proof':
        for i in CAM:render(i,216,True)
    else:render(int(sys.argv[1]),540,False)
