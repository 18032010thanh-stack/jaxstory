"""Assemble the full frame sequence, add security overlay, selectable captions and audio."""
from pathlib import Path
import subprocess as sp
from timing import poses

folder = Path(__file__).resolve().parent
out = Path('out/en04')
frames = out.parent/'comparison'
frames.mkdir(exist_ok=True)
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

# The adaptation has a new story. Pair selected gestures, not unrelated dialogue.
refs = [(6.66,10.0,1.33),(13,16.417,1.33),(20.25,11.333,1.25),
        (23.5,10,1.33),(34.75,11.333,1.25),(36.4,13.917,1.5)]
for num,(shot,ref,duration) in enumerate(refs):
    begin = round((ref-10)*12)
    label = f"STUDY   /   {ref:.2f} s"
    label2 = f"EN04   /   {shot:.2f} s"
    compare = ("[0:v]scale=480:270,setsar=1[a];[1:v]scale=480:270,setsar=1[b];"
               "[a][b]hstack=shortest=1,pad=960:310:0:40:color=0x121c26,"
               f"drawtext=font=DejaVuSans:text='{label}':x=18:y=11:fontsize=16:fontcolor=white,"
               f"drawtext=font=DejaVuSans:text='{label2}':x=498:y=11:fontsize=16:fontcolor=0x8ce9d4")
    sp.run(['ffmpeg','-y','-v','error','-framerate','12','-start_number',str(begin),
            '-i','handoff/source/dinner/%03d.png','-ss',str(shot),'-i',str(out/'EN04.mp4'),
            '-filter_complex',compare,'-frames:v',str(round(duration*12)),'-an',
            '-pix_fmt','yuv420p','-crf','16',str(frames/f'{num}.mp4')],check=True)
(frames/'files.txt').write_text(''.join(f"file '{n}.mp4'\n" for n in range(len(refs))))
sp.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(frames/'files.txt'),
        '-c','copy','-movflags','+faststart',str(out/'EN04-compare.mp4')],check=True)
side_by_side = (
    '[0:v][1:v]hstack=inputs=2:shortest=1,pad=1280:406:0:46:color=0x111c29,'
    "drawtext=font=DejaVuSans:text='EN04  /  V1':x=20:y=12:fontsize=20:fontcolor=white,"
    "drawtext=font=DejaVuSans:text='EN04  /  V2':x=660:y=12:fontsize=20:fontcolor=0x8ce9d4,"
    "drawbox=x=639:y=46:w=2:h=360:color=0x111c29:t=fill[v]"
)
sp.run(['ffmpeg','-y','-v','error','-i',str(folder/'review/EN04-v1.mp4'),
        '-i',str(out/'EN04.mp4'),'-filter_complex',side_by_side,
        '-map','[v]','-map','1:a','-c:a','copy','-c:v','libx264','-crf','16',
        '-pix_fmt','yuv420p','-movflags','+faststart',str(out/'EN04-before-after.mp4')],check=True)
for f in poses:
    (out/f'{f:03}.png').unlink()
