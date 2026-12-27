import shutil,subprocess,cv2,imageio_ffmpeg as ff
from pathlib import Path
from PIL import Image
import locks3 as plan
exe=ff.get_ffmpeg_exe()
def run(*cmd):
    subprocess.run([exe,'-loglevel','error','-nostdin',*map(str,cmd)],check=True)
out=Path('release')
out.mkdir(exist_ok=True)
manifest=''
for j,(a,b) in enumerate(zip(plan.PART,plan.PART[1:])):
    src=f'views/p{j}.mp4'
    v=cv2.VideoCapture(src)
    assert (int(v.get(7)),v.get(3),v.get(4),v.get(5))==(b-a,720,1280,30),(src,v.get(7),a,b)
    v.release()
    manifest+=f"file '{src}'\nduration {(b-a)/30:.10f}\n"
Path('parts.txt').write_text(manifest)
film=out/'JAX-Diem-doi-tien-V3.mp4'
run('-f','concat','-safe',0,'-i','parts.txt','-i','JAX-Diem-doi-tien-V2.mp4','-map','0:v','-map','1:a:0','-c','copy','-movflags','faststart',film)
def stamp(n):
    n=round(n*1000/30)
    return f'00:{n//60000:02}:{n//1000%60:02},{n%1000:03}'
sub=[]
for scene in plan.cues():
    for a,b,line in scene['lines']:
        sub.append(f'{len(sub)+1}\n{stamp(a)} --> {stamp(b)}\n{line}\n\n')
(out/'Diem-doi-tien-V3.srt').write_text(''.join(sub))
shutil.copyfile('diem/locks.csv',out/'Moc-goc.csv')
stream=cv2.VideoCapture(str(film))
assert abs(stream.get(5)-30)<.001 and stream.get(7)==5370
picks=[9,47,91,254,453,658,848,945,1013,1161,1391,1730,2022,2253,2466,2636,3019,3095,3628,3702,3824,4105,4317,4588,4791,4936,5096,5164,5276,5366]
sheet=Image.new('RGB',(6*180,5*320))
for f in range(5370):
    valid,im=stream.read()
    assert valid,f
    if f in picks:
        j=picks.index(f)
        assert im.std()>10
        sheet.paste(Image.fromarray(im[:,:,::-1]).resize((180,320)),(j%6*180,j//6*320))
assert not stream.read()[0]
stream.release()
sheet.save(out/'Review.jpg',quality=94)
def gif(name,filters):
    run('-i',film,'-filter_complex',filters+',scale=225:400:flags=lanczos,split[a][b];[a]palettegen=max_colors=192[pal];[b][pal]paletteuse=dither=bayer:bayer_scale=4','-an','-loop','0',out/name)
gif('Xem-nhanh.gif',"select='lt(t,3.7)+between(t,26.4,29.8)+between(t,168.4,170.3)',setpts=N/30/TB,fps=12")
print(film,film.stat().st_size,'5370 frames decoded, 179 s')
