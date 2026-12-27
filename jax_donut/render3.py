from town3 import scene
import locks3 as locks
from score_sets import *
from cast_profile import verify, CAST
import engine, subprocess, sys, imageio_ffmpeg as ff
verify(list(CAST))
cues=locks.cues()
review=sys.argv[1]=='review'
W=360 if review else 720
H=W*16//9
setup(W)
Path('views').mkdir(exist_ok=True)
@lru_cache(None)
def cuts(text):
    groups=[];chunk=[]
    for a in text.split():
        if chunk and font(round(W*.089*TYPE_SCALE)).getlength(' '.join(chunk+[a]))>W*.89:
            groups.append(' '.join(chunk));chunk=[]
        chunk.append(a)
        if a[-1] in ',.!?' or len(chunk)>=3 or len(' '.join(chunk))>=12:
            groups.append(' '.join(chunk));chunk=[]
    if chunk:groups.append(' '.join(chunk))
    return groups
def subtitle(im,f,c,i):
    p=ImageDraw.Draw(im)
    for start,end,line in c['lines']:
        if start<=f<end:
            frac=(f-start)/(end-start)
            words=cuts(line)
            weights=[len(s.split())+.52*(s[-1] in ',.!?') for s in words]
            n=frac*sum(weights)
            for s,k in zip(words,weights):
                if n<k:break
                n-=k
            size=round(TYPE_SCALE*W*(.084+.005*sin(pi*clamp(n/k))))
            while p.textlength(s,font(size))>W*.89:size-=1
            color='#ffe255' if any(x in s.lower() for x in ('điểm','thương','vịt','mười','tả anh','chục')) else 'white'
            y=round(H*(.85 if i in [1,4,7,11,13,17,19,21,30,32,35,39,40,44,45,46,47,48,50,51,52] else .756))
            p.text((W//2,y+round(W*.005)),s,anchor='mm',font=font(size),fill='#1c1626',stroke_width=round(W*.013),stroke_fill='#1c1626')
            p.text((W//2,y),s,anchor='mm',font=font(size),fill=color,stroke_width=round(W*.009),stroke_fill='#181425')
def frame(f):
    j,u=locks.segment(f)
    scene(f)
    data=render()
    if f<6:
        data=cv2.GaussianBlur(data,(1+2*(6-f),)*2,(6-f)*W/1600)
    im=Image.fromarray(data)
    subtitle(im,f,cues[j],j+1)
    return im

def grid(seq,stem):
    for batch in range(0,len(seq),18):
        board=Image.new('RGB',(6*162,3*288))
        for k,f in enumerate(seq[batch:batch+18]):
            im=frame(f).resize((162,288))
            ImageDraw.Draw(im).text((3,3),str(f),font=font(14),fill='white',stroke_width=2,stroke_fill='black')
            board.paste(im,(k%6*162,k//6*288))
        board.save(f'views/{stem}{batch//18}.jpg',quality=92)
samples=[0,9,24,39,47,66,89,121,150,198,244,273,331,357,407,451,462,503,555,635,658,684,723,766,809,833,859,904,934,956,1017,1067,1095,1138,1163,1209,1252]
samples += [1302,1397,1440,1501,1539,1569,1654,1681,1735,1786,1860,1957,1993,2013,2030,2107,2167,2208,2256,2313,2366,2427,2459,2526,2575,2633,2687,2734,2770,2839,2884,2936,2967,3019,3038,3094,3137,3226,3265,3311,3372,3485]
samples += [3564,3624,3653,3706,3739,3818,3867,3911,3947,3983,4054,4106,4162,4236,4273,4301,4387,4434,4485,4541,4587,4612,4644,4719,4779,4821,4868,4902,4935,4959,5009,5060,5073,5097,5117,5138,5164,5179,5225,5252,5289,5310,5324,5365]
if review:
    grid(samples,'Review')
else:
    part=int(sys.argv[1]);a,b=locks.PART[part:part+2]
    proc=subprocess.Popen([ff.get_ffmpeg_exe(),'-v','error','-f','rawvideo','-s','720x1280','-pix_fmt','rgb24','-r','30','-i','-','-an','-c:v','libx264','-threads','2','-crf','16','-preset','veryfast','-pix_fmt','yuv420p',f'views/p{part}.mp4'],stdin=subprocess.PIPE)
    for f in range(a,b):
        if f%50==0:print(f,flush=True)
        proc.stdin.write(frame(f).tobytes())
    proc.stdin.close()
    assert proc.wait()==0
