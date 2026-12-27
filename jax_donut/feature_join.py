import json, subprocess, cv2
from pathlib import Path
from PIL import Image
import imageio_ffmpeg as ff
cues=json.loads(Path('sound/edit.json').read_text())
assert len(cues)==52
p=Path('release')
p.mkdir(exist_ok=True)
sequence=[(1,0),(2,'Pho'),(4,1),(9,'Rua-chen'),(11,2),(18,3),(24,'Tra-sua'),(26,4),(33,5),(40,6),(47,7)]
length=cues[-1]['end']
parts=[]
for j,(first,src) in enumerate(sequence):
    if isinstance(src,str):
        path=f'views/{src}.mp4'
        subprocess.run([ff.get_ffmpeg_exe(),'-loglevel','error','-i',f'approved/{src}.mp4','-map','0:v:0','-an','-c:v','copy',path],check=True)
    else:
        path=f'views/part{src}.mp4'
    end=cues[sequence[j+1][0]-1]['start'] if j+1<len(sequence) else length
    frames=end-cues[first-1]['start']
    clip=cv2.VideoCapture(path)
    assert (clip.get(3),clip.get(4),clip.get(7))==(720,1280,frames),(path,frames,clip.get(7))
    assert abs(clip.get(5)-30)<.01
    clip.release()
    parts.append(f"file '{path}'\nduration {frames/30:.9f}\n")
Path('parts.txt').write_text(''.join(parts))
movie=p/'JAX-Diem-doi-tien-V2.mp4'
subprocess.run([ff.get_ffmpeg_exe(),'-loglevel','error','-f','concat','-safe','0','-i','parts.txt','-i','sound/master.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','128k','-movflags','faststart',str(movie)],check=True)
stream=cv2.VideoCapture(str(movie))
assert int(stream.get(7))==cues[-1]['end']
assert abs(stream.get(5)-30)<.01
assert int(stream.get(3))==720 and int(stream.get(4))==1280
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
(p/'Diem-doi-tien-V2.srt').write_text(''.join(srt))
print(movie.stat().st_size,'bytes',stream.get(7),'frames',stream.get(7)/30,'seconds')

stream.release()
for first,take in sequence:
    if isinstance(take,int):continue
    a=cv2.VideoCapture('approved/'+take+'.mp4')
    b=cv2.VideoCapture(str(movie))
    for n in (1,int(a.get(7)//2),int(a.get(7)-2)):
        a.set(1,n)
        b.set(1,cues[first-1]['start']+n)
        ok,x=a.read()
        fine,y=b.read()
        assert ok and fine and cv2.norm(x,y,cv2.NORM_INF)==0,(take,n)
    a.release()
    b.release()
    print('Original frames matched:',take)
subprocess.run([ff.get_ffmpeg_exe(),'-loglevel','error','-ss',str(cues[47]['start']/30),'-t','7','-i',str(movie),'-filter_complex','fps=12,scale=225:400:flags=lanczos,split[a][b];[a]palettegen=max_colors=192[pal];[b][pal]paletteuse=dither=bayer:bayer_scale=4','-an','-loop','0',str(p/'Xem-nhanh.gif')],check=True)
