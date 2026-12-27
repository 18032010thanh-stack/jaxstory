"""Same frames, hero checks and contact sheets in preview and release."""
from takes import *
from cast_profile import verify
import subprocess,sys,wave
import imageio_ffmpeg as ff
verify(['jax','ben','dad','rosa'])
audio=json.loads(Path('sound/times.json').read_text())
preview=sys.argv[1]=='preview'
W=360 if preview else 720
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
    for start,end,pitch,line in c['lines']:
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
exe=ff.get_ffmpeg_exe()
names=['Pho','Rua-chen','Tra-sua']
samples=[[9,50,84,102,118,138,150,158,168,184,203,241],[5,26,47,73,85,96,111,129,144,166,182,212],[15,25,52,75,91,114,145,168,181,202,246,275]]
videos=[]
for i,(length,lines) in enumerate(audio):
    name=names[i]
    with wave.open(f'sound/{i}.wav') as w:assert w.getnframes()==length*800
    board=Image.new('RGB',(6*216,2*384))
    output=f'views/{name}.mp4'
    args=[exe,'-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','15' if preview else '30','-i','-','-i',f'sound/{i}.wav','-c:v','libx264','-crf','16','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','faststart',output]
    proc=subprocess.Popen(args,stdin=subprocess.PIPE)
    for f in range(length):
        TAKES[i](f)
        if preview and f%2 and f not in samples[i]:
            queue.clear()
            continue
        im=Image.fromarray(render())
        subtitle(im,f,{'lines':lines},1 if i!=1 else 0)
        if f in samples[i]:
            j=samples[i].index(f)
            pic=im.resize((216,384))
            ImageDraw.Draw(pic).text((5,3),str(f),font=font(15),stroke_width=2,stroke_fill='black',fill='white')
            board.paste(pic,(j%6*216,j//6*384))
        if not preview or f%2==0:proc.stdin.write(im.tobytes())
    proc.stdin.close()
    assert proc.wait()==0
    board.save(f'views/{name}.jpg',quality=94)
    videos.append(output)
    subprocess.run([exe,'-v','error','-i',output,'-an','-filter_complex','fps=12,scale=225:400:flags=lanczos,split[a][b];[a]palettegen=max_colors=192[pal];[b][pal]paletteuse=dither=bayer:bayer_scale=4','-loop','0',f'views/{name}.gif'],check=True)
    if preview:Path(output).unlink()
    print(name,length,flush=True)
if not preview:
    Path('cuts.list').write_text(''.join("file '"+f+"'\nduration %.8f\n"%(audio[i][0]/30) for i,f in enumerate(videos)))
    mix=Path('mix.wav')
    with wave.open(str(mix),'wb') as out:
        out.setparams((1,2,24000,0,'NONE',''))
        for n in range(3):
            with wave.open(f'sound/{n}.wav') as src:out.writeframes(src.readframes(src.getnframes()))
    master='views/JAX-Diem-V2-Test.mp4'
    subprocess.run([exe,'-v','error','-f','concat','-safe','0','-i','cuts.list','-i','mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','128k','-movflags','faststart',master],check=True)
    stream=cv2.VideoCapture(master)
    assert stream.get(7)==sum(a[0] for a in audio) and stream.get(5)==30
    print(stream.get(7),'frames')
