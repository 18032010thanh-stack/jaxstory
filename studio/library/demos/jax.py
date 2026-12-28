"""Build the offline playback sheet from the approved local picture master."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from studio.library.characters.jax.motion import CLIPS, sample, cup_offsets

HERE = Path(__file__).resolve().parent
FILM = HERE.parents[1]/'ben-may-film'
TAKES = [
    (18, 'pen', 'Giơ bút', 24, 'Tay nâng bút khi Jax dừng bước.'),
    (21, 'noodles', 'Đổi món', 88, 'Jax ngẩng đầu rồi quay sang bên khi thấy mì.'),
    (25, 'cup', 'Hạ ly', 44, 'Các góc dưới đây là phần điều chỉnh thêm ở vai phải khi hạ ly.'),
    (29, 'essay', 'Nhận ra nét chữ', 83, 'Máy cắt về Jax sau đoạn hồi tưởng.'),
    (45, 'fish', 'Bữa cá chiên', 96, 'Jax nhìn lên và mỉm cười sau khi thấy đĩa cá.'),
    (52, 'turn', 'Quay lại', 99, 'Đầu quay trước thân người. Hai tay giơ lên rồi Jax cúi đầu.'),
]


def make(master,output):
    report=json.loads((FILM/'qa-fullhd/report.json').read_text())
    with master.open('rb') as file:
        if hashlib.file_digest(file,'sha256').hexdigest()!=report['sha256']:
            raise ValueError('Use Ben-May-52-V2-FullHD-Silent.mp4 from the V2 release')
    plan=json.loads((FILM/'fullhd-plan.json').read_text())
    data=[]
    for scene,clip,title,focus,description in TAKES:
        start=plan['scenes'][scene-1]['start']
        length=60 if clip=='cup' else CLIPS[clip][0]
        with TemporaryDirectory() as tmp:
            subprocess.run(['ffmpeg','-loglevel','error','-threads','2','-ss',f'{start/30:.6f}',
                '-i',str(master),'-an','-frames:v',str(length),'-vf','scale=198:352:flags=lanczos',
                '-fps_mode','passthrough','-q:v','3','-start_number','0',tmp+'/%03d.jpg'],check=True)
            frames=[]
            for n in range(length):
                if clip=='cup':
                    points=[(0,122),(19,143),(36,163),(42,174),(59,199)]
                    beat=next(x+(y-x)*(n-a)/(b-a) for (a,x),(b,y) in zip(points,points[1:]) if a<=n<=b)
                    pitch,yaw=cup_offsets(beat)
                    row={'pitch':pitch,'yaw':yaw}
                else:
                    row=sample(clip,n)
                jpg=base64.b64encode((Path(tmp)/f'{n:03}.jpg').read_bytes()).decode('ascii')
                frames.append([row,jpg])
        data.append(dict(scene=scene,title=title,start=start,focus=focus,description=description,frames=frames))
    html=(HERE/'jax.template.html').read_text()
    output.write_text(html.replace('/*DATA*/null',json.dumps(data,ensure_ascii=False,separators=(',',':'))))


if __name__=='__main__':
    make(Path(sys.argv[1]),Path(sys.argv[2]))
