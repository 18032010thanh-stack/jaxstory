"""Sample poses or render native portrait footage with built-in captions."""
import sys,subprocess,json
import numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
from imageio_ffmpeg import get_ffmpeg_exe
from story import SHOTS,TOTAL
import engine as e
import props_cc
from cast_profile import verify,CAST
from action import frame
import travel

def main():
    verify(CAST)
    proof=sys.argv[1]=='proof'
    width=270 if proof else 1080
    e.setup(width)
    props_cc.materials()
    out=Path('picture')
    out.mkdir(exist_ok=True)
    if proof:
        for j in range(0,len(SHOTS),6):
            sheet=Image.new('RGB',(3*180,6*342),'#192334')
            for y,row in enumerate(SHOTS[j:j+6]):
                print(row['scene'],row['name'],flush=True)
                a,b=row['start'],row['end']
                for x,f in enumerate([a,(a+b)//2,b-1]):
                    im=frame(row,f)
                    sheet.paste(im.resize((180,320)),(x*180,y*342))
                    ImageDraw.Draw(sheet).text((x*180+4,y*342+322),f"{row['name']} / {f}",fill='white')
            sheet.save(out/f'proof-{j//6:02}.jpg',quality=93)
        return
    i=int(sys.argv[2])
    a,b=TOTAL*i//20,TOTAL*(i+1)//20
    path=out/f'part-{i:02}.mp4'
    ff=[get_ffmpeg_exe(),'-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30',
        '-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-threads','3','-crf','16','-bf','0','-g','45',
        '-pix_fmt','yuv420p','-video_track_timescale','90000',str(path)]
    proc=subprocess.Popen(ff,stdin=subprocess.PIPE)
    motion=[]
    with proc.stdin:
        for f in range(a,b):
            row=next(r for r in SHOTS if r['start']<=f<r['end'])
            travel.poses.clear()
            im=frame(row,f)
            for role,(m,plant) in travel.poses.items():
                center=m['body'][:,3]
                clip=e.VP@center
                foot=None
                if plant:
                    side=plant[0]
                    leg=m[f'leg{side}']
                    anchor=leg[:,3]-leg[:,1]
                    low=leg[1,3]-abs(leg[1,1])-.5*(abs(leg[1,0])+abs(leg[1,2]))
                    foot=[side,float(anchor[0]),float(anchor[2]),float(low)]
                motion.append([row['name'],role,f,float(center[0]),float(center[2]),
                               float(.5+.5*clip[0]/clip[3]),foot])
            assert im.size==(1080,1920) and im.mode=='RGB'
            if f%30==0:print(f,row['name'],flush=True)
            proc.stdin.write(im.tobytes())
    assert proc.wait()==0
    path.with_suffix('.json').write_text(json.dumps(motion))
    path.with_suffix('.txt').write_text(f'{a} {b}\n')
if __name__=='__main__':main()
