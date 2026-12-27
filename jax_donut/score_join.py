import json, subprocess, cv2, wave
from pathlib import Path
from PIL import Image
import imageio_ffmpeg as ff
cues=json.loads(Path('sound/cues.json').read_text())
assert len(cues)==52
p=Path('release')
p.mkdir(exist_ok=True)
Path('parts.txt').write_text(''.join("file 'views/part%d.mp4'\n"%i for i in range(4)))
movie=p/'JAX-Diem-doi-tien.mp4'
subprocess.run([ff.get_ffmpeg_exe(),'-loglevel','error','-f','concat','-safe','0','-i','parts.txt','-i','sound/mix.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','128k','-movflags','faststart',str(movie)],check=True)
stream=cv2.VideoCapture(str(movie))
assert int(stream.get(7))==cues[-1]['end']
assert abs(stream.get(5)-30)<.01
assert int(stream.get(3))==720 and int(stream.get(4))==1280
with wave.open('sound/mix.wav') as src:
    assert src.getnframes()==cues[-1]['end']*800
def stamp(f):
    ms=round(f/30*1000)
    return '00:%02d:%02d,%03d'%(ms//60000,(ms//1000)%60,ms%1000)
srt=[]
sheet=Image.new('RGB',(6*216,4*384))
j=0
for i,c in enumerate(cues,1):
    for a,b,line in c['lines']:srt.append(f'{len(srt)+1}\n{stamp(a)} --> {stamp(b)}\n{line}\n\n')
    if i in [1,2,4,5,6,10,11,13,16,17,19,22,24,29,31,32,33,37,39,42,44,45,50,52]:
        stream.set(1,c['start']+int((c['end']-c['start'])*(.62 if i in [39,45,50] else .23)))
        ok,frame=stream.read()
        assert ok and frame.std()>10
        sheet.paste(Image.fromarray(frame[:,:,::-1]).resize((216,384)),(j%6*216,j//6*384));j+=1
sheet.save(p/'Review.jpg',quality=95)
(p/'Diem-doi-tien.srt').write_text(''.join(srt))
print(movie.stat().st_size,'bytes',stream.get(7),'frames',stream.get(7)/30,'seconds')
