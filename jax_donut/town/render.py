"""Render a short establishing shot from a protected crop of one environment plate."""
import json
from pathlib import Path
import subprocess

FPS = 30
FRAMES = 66
PLATE = 'Thi-tran-ngap.png'
OUTPUT = Path('out')


def run(*args):
    subprocess.run(args, check=True)


def main():
    OUTPUT.mkdir(exist_ok=True)
    plate_info = subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_entries', 'stream=width,height',
        '-of', 'json', PLATE,
    ], text=True)
    source = json.loads(plate_info)['streams'][0]
    assert abs(source['width'] / source['height'] - 9 / 16) < .01, source

    # Work on a 9:16 canvas with spare pixels on all four edges.
    # Smoothly descend and push toward the center alley.
    t = f'on/{FRAMES - 1}'
    ease = f'({t})*({t})*(3-2*({t}))'
    zoom = f'1.10+0.066*({ease})'
    center_x = f'iw*(.484+.028*({ease}))'
    center_y = f'ih*(.482+.035*({ease}))'
    vf = (
        'scale=2160:3840:force_original_aspect_ratio=increase:flags=lanczos,'
        'crop=2160:3840,'
        f"zoompan=z='{zoom}':x='{center_x}-iw/zoom/2':"
        f"y='{center_y}-ih/zoom/2':d={FRAMES}:s=720x1280:fps={FPS}"
    )
    for i in range(FRAMES):
        u = i / (FRAMES - 1)
        weight = u * u * (3 - 2 * u)
        half = .5 / (1.10 + .066 * weight)
        assert all(half < center < 1 - half for center in (
            .484 + .028 * weight, .482 + .035 * weight,
        )), i

    video = str(OUTPUT / 'Toan-canh-thi-tran.mp4')
    run('ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', PLATE,
        '-vf', vf, '-frames:v', str(FRAMES), '-an', '-c:v', 'libx264',
        '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p',
        '-movflags', '+faststart', video)
    run('ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', video,
        '-vf', "select='eq(n,0)+eq(n,33)+eq(n,65)',scale=320:568,tile=3x1",
        '-frames:v', '1', str(OUTPUT / 'Kiem-tra-khung-hinh.jpg'))


if __name__ == '__main__':
    main()
