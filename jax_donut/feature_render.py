from feature_stage import story
from score_sets import *
from cast_profile import verify, CAST
import engine, subprocess, sys, imageio_ffmpeg as ff
verify(list(CAST))
cues=json.loads(Path('sound/edit.json').read_text())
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
            y=round(H*(.85 if i in [1,7,11,13,17,19,21,30,32,35,39,40,44,45,51,52] else .756))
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
# The other six beats are the three signed-off takes. Never reshoot them.
groups=[(1,1),(4,8),(11,17),(18,23),(26,32),(33,39),(40,46),(47,52)]
def sequence(group):
    a,b=groups[group]
    return list(range(a,b+1))
if review:
    for j in range(4):
        board=Image.new('RGB',(6*180,4*320))
        for pos,i in enumerate([i for g in range(8) for i in sequence(g)][j*12:j*12+12]):
            c=cues[i-1]
            for k,p in enumerate((.2,.79)):
                frame_id=int(c['start']+(c['end']-c['start'])*p)
                im=frame(i,frame_id).resize((180,320))
                ImageDraw.Draw(im).text((3,3),str(i),font=font(14),fill='white',stroke_width=2,stroke_fill='black')
                idx=12*k+pos
                board.paste(im,(idx%6*180,idx//6*320))
        board.save(f'views/Review{j}.jpg',quality=92)
else:
    for group in ([0,1] if sys.argv[1]=='0' else [int(sys.argv[1])]):
        proc=subprocess.Popen([ff.get_ffmpeg_exe(),'-v','error','-f','rawvideo','-s','720x1280','-pix_fmt','rgb24','-r','30','-i','-','-an','-c:v','libx264','-threads','2','-crf','16','-preset','veryfast','-pix_fmt','yuv420p','views/part%d.mp4'%group],stdin=subprocess.PIPE)
        for i in sequence(group):
            c=cues[i-1]
            print(i,flush=True)
            for f in range(c['start'],c['end']):
                proc.stdin.write(frame(i,f).tobytes())
        proc.stdin.close()
        assert proc.wait()==0
