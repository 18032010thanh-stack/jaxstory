from score_story import story
from score_sets import *
from cast_profile import verify, CAST
import engine, subprocess, sys, imageio_ffmpeg as ff
verify(list(CAST))
cues=json.loads(Path('sound/cues.json').read_text())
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
            y=round(H*(.85 if i in [1,7,13,25,30,39,40,45] else .756))
            p.text((W//2,y+round(W*.005)),s,anchor='mm',font=font(size),fill='#1c1626',stroke_width=round(W*.013),stroke_fill='#1c1626')
            p.text((W//2,y),s,anchor='mm',font=font(size),fill=color,stroke_width=round(W*.009),stroke_fill='#181425')
def frame(i,f):
    c=cues[i-1]
    n=c['end']-c['start']
    v=(c['lines'][-1][0]-c['start'])/n if len(c['lines'])>1 else .57
    story(i,(f-c['start'])/30,(f-c['start'])/n,v)
    im=Image.fromarray(render())
    subtitle(im,f,c,i)
    return im
if review:
    for group in range(4):
        board=Image.new('RGB',(7*180,4*320))
        for j in range(13):
            i=group*13+j+1
            c=cues[i-1]
            for k,q in enumerate((.18,.79)):
                f=int(c['start']+(c['end']-c['start'])*q)
                im=frame(i,f).resize((180,320))
                ImageDraw.Draw(im).text((4,4),str(i),font=font(15),fill='white',stroke_width=2,stroke_fill='black')
                a=j+14*k
                board.paste(im,(a%7*180,a//7*320))
        board.save('views/Scene%d.jpg'%group,quality=93)
else:
    part=int(sys.argv[1])
    proc=subprocess.Popen([ff.get_ffmpeg_exe(),'-v','error','-f','rawvideo','-s','720x1280','-pix_fmt','rgb24','-r','30','-i','-','-an','-c:v','libx264','-threads','2','-crf','16','-preset','veryfast','-pix_fmt','yuv420p','views/part%d.mp4'%part],stdin=subprocess.PIPE)
    for i,c in enumerate(cues,1):
        if (i-1)%52//13!=part:continue
        print(i,flush=True)
        for f in range(c['start'],c['end']):
            proc.stdin.write(frame(i,f).tobytes())
    proc.stdin.close()
    assert proc.wait()==0
