"""Finish the continuous picture, then flip once and draw German captions upright."""
import os,sys,json,subprocess as sp,hashlib,wave
from pathlib import Path
import numpy as np
from PIL import Image,ImageFont,ImageDraw
from functools import lru_cache

assert os.environ.get('GITHUB_ACTIONS')=='true' and __debug__
ep=sys.argv[1]
sl=ep=='slipper'
n=1380 if sl else 1134
dst=Path('delivery')/ep
dst.mkdir(parents=True)
name=ep.upper()+'-DE-CH'
movie=dst/(name+'.mp4')
voice=Path('voice/dub.wav')
with wave.open(str(voice)) as w:
    assert (w.getframerate(),w.getnframes(),w.getnchannels())==(48000,n*1600,2)
timing=json.loads(Path('voice/timing.json').read_text())
def stamp(i):
    ms=round(i*1000/30)
    return f'00:00:{ms//1000:02},{ms%1000:03}'
def font(k):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',k)
@lru_cache(None)
def typeset(phrase):
    for k in (64,60,56,52,48):
        ft=font(k)
        if ft.getlength(phrase)<932:return phrase,ft
        words=phrase.split()
        if len(words)<2:continue
        pairs=[(' '.join(words[:i]),' '.join(words[i:])) for i in range(1,len(words))]
        pair=min(pairs,key=lambda p:max(map(ft.getlength,p)))
        if max(map(ft.getlength,pair))<932:return '\n'.join(pair),ft
    raise ValueError(phrase)
captions=['']*n
with (dst/(name+'.srt')).open('w') as f:
    for j,r in enumerate(timing,1):
        a,z=r['start'],r['end']
        text,_=typeset(r['caption'])
        assert 0<=a<z<=n and not any(captions[a:z]) and r['samples']<=(z-a)*1600
        print(f'{j}\n{stamp(a)} --> {stamp(z)}\n{text}\n',file=f)
        captions[a:z]=[r['caption']]*(z-a)
scenes=sorted(Path('picture').glob('S*.mkv'))
assert len(scenes)==(8 if sl else 7)
indices=[]
photos=set()
starts=[]
for p in scenes:
    d=json.loads(p.with_suffix('.json').read_text())
    starts.append(d['indices'][0])
    indices.extend(d['indices'])
    photos.update(d['photos'])
assert indices==list(range(n)) and bool(photos)==(not sl)
Path('join.txt').write_text(''.join(f"file '{p}'\n" for p in scenes))
ff=['ffmpeg','-nostdin','-v','error']
dec=sp.Popen(ff+['-threads','2','-f','concat','-safe','1','-i','join.txt','-vsync','0','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
enc=sp.Popen(ff+['-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',str(voice),'-map','0:v','-map','1:a','-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-metadata:s:a:0','language=deu','-c:a','aac','-b:a','224k','-movie_timescale','48000','-video_track_timescale','60000','-movflags','+faststart',str(movie)],stdin=sp.PIPE)
for i in range(n):
    im=Image.frombytes('RGB',(1080,1920),dec.stdout.read(1080*1920*3)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    draw=ImageDraw.Draw(im)
    if i in photos:draw.text((540,1696),'ICH GEGEN DEN BÄREN',fill='#533628',font=font(47),anchor='mm')
    if captions[i]:
        y=294
        if not sl and (70<=i<=113 or 165<=i<192 or 312<=i<365 or 490<=i<=527 or 760<=i<790 or 1034<=i<=1057):y=1370
        if (sl and (175<=i<232 or 638<=i<751)) or (not sl and (647<=i<731)):y=1480
        text,ft=typeset(captions[i])
        draw.multiline_text((540,y),text,fill='#fffdf7',font=ft,anchor='mm',align='center',spacing=16,stroke_width=6,stroke_fill='#201813')
    enc.stdin.write(im.tobytes())
assert not dec.stdout.read(1) and dec.wait()==0
enc.stdin.close()
assert enc.wait()==0 and movie.stat().st_size<100*1024**2
streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',movie]))['streams']
v,a=streams
assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1080,1920,'30/1',n)
assert a['tags']['language']=='deu' and a['sample_rate']=='48000'
assert all(abs(float(x['duration'])-n/30)<.002 and abs(float(x['start_time']))<.001 for x in streams)
pcm=np.frombuffer(sp.check_output(ff+['-i',movie,'-vn','-f','f32le','-']),'f').reshape(-1,2)[:n*1600]
assert len(pcm)==n*1600 and np.isfinite(pcm).all() and np.abs(pcm).max()<1.04
assert all(np.std(pcm[r['start']*1600:r['end']*1600])>.002 for r in timing)
video=sp.Popen(ff+['-i',movie,'-vf','scale=216:384','-vsync','0','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
picks=sorted(set(starts+[min(n-1,k+10) for k in starts]+[n-8,0,75,195,315,337,496,605,781,948,1045]))
board=Image.new('RGB',(4*216,384*((len(picks)+3)//4)))
last=None
static=[]
for i in range(n):
    im=Image.frombytes('RGB',(216,384),video.stdout.read(216*384*3))
    view=np.asarray(im.convert('L'),dtype=float)[93:266]
    if last is not None and np.abs(view-last).mean()<.05:static.append(i)
    last=view
    if i in picks:
        k=picks.index(i)
        board.paste(im,(216*(k%4),384*(k//4)))
assert not video.stdout.read(1) and video.wait()==0
# Flag unplanned multi-frame holds separately from the deliberate photo cutaways.
groups=[]
for i in static:
    if i in photos:continue
    if not groups or i>groups[-1][-1]+1:groups.append([])
    groups[-1].append(i)
review=[[g[0],g[-1]] for g in groups if len(g)>=8]
print('Holds to review',review)
board.save(dst/'Review.jpg',quality=94)
(dst/'QA.json').write_text(json.dumps(dict(frames=n,seconds=n/30,sha256=hashlib.file_digest(movie.open('rb'),'sha256').hexdigest(),
    caption_count=len(timing),locale='de-CH',voice='Piper de_DE-thorsten-high',scene_starts=starts,static_review=static,holds_excluding_photos=review,fast_cues=[c for c in timing if c['tempo']>1.6]),indent=2,ensure_ascii=False))
