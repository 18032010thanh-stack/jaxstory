"""Assemble the full frame sequence, add security overlay, selectable captions and audio."""
from pathlib import Path
import subprocess as sp
from timing import poses

folder = Path(__file__).resolve().parent
out = Path('out/en04')
for f in poses:
    image = out/f'{f:03}.png'
    if not image.is_file():
        raise FileNotFoundError(image)
cctv = "between(n,342,383)"
filters = [
    f"eq=saturation=0.37:contrast=1.07:enable='{cctv}'",
    f"drawbox=x=13:y=12:w=101:h=24:color=black@0.64:t=fill:enable='{cctv}'",
    f"drawbox=x=21:y=20:w=8:h=8:color=0xff4c4c:t=fill:enable='{cctv}'",
    f"drawtext=font=DejaVuSans:text='CAM 01':x=37:y=17:fontsize=14:fontcolor=white:enable='{cctv}'",
    f"drawtext=font=DejaVuSans:text='REPLAY':x=w-tw-20:y=h-34:fontsize=14:fontcolor=white:box=1:boxborderw=5:boxcolor=black@0.55:enable='{cctv}'",
    "drawtext=font=DejaVuSans:text='EARLIER':x=24:y=22:fontsize=15:fontcolor=white:box=1:boxborderw=6:boxcolor=black@0.55:enable='between(n,36,63)'",
]
sp.run(['ffmpeg','-y','-v','error','-framerate','12','-i',str(out/'%03d.png'),
        '-i',str(folder/'EN04.wav'),'-i',str(folder/'EN04.srt'),
        '-map','0:v','-map','1:a','-map','2:s','-vf',','.join(filters),
        '-c:v','libx264','-pix_fmt','yuv420p','-crf','15','-c:a','aac','-b:a','128k',
        '-c:s','mov_text','-metadata:s:s:0','language=eng','-movflags','+faststart',
        str(out/'EN04.mp4')],check=True)

for f in poses:
    (out/f'{f:03}.png').unlink()
