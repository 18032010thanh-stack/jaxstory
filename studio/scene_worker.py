"""EGL worker. Only import the episode on runners that need new pixels."""
import importlib, json, subprocess, sys, time
from pathlib import Path
import numpy as np
import cv2

def encode(module, job):
    start, stop = job['frames']
    layered = 'overlay' in job
    overlay = job.get('overlay', {})
    from episodes.framing import framed
    if 'heading' in overlay:
        module.title = module.heading(overlay['heading'])
    plate = Path(job['plate'])
    if layered:
        plate.mkdir(parents=True, exist_ok=True)
    target = Path(job['target'])
    tmp = target.with_suffix('.tmp')
    # Independent GOPs. No B frames means raw H.264 can be timestamped in display order.
    cmd = ('ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i pipe:0 '
           '-vf scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p '
           '-c:v libx264 -preset veryfast -crf 15 -threads 3 -bf 0 -flags +cgop '
           '-x264-params repeat-headers=1:open-gop=0 -colorspace bt709 -color_trc bt709 '
           '-color_primaries bt709 -f h264').split()
    metrics = []
    before = time.monotonic()
    with framed(job['episode'],job['options']) as options, subprocess.Popen(cmd+[str(tmp)], stdin=subprocess.PIPE) as proc:
        for f in range(start,stop):
            file = plate/f'{f}.png'
            if job['recompose']:
                image = cv2.imread(str(file),cv2.IMREAD_COLOR)
                assert image is not None
            else:
                image = module.frame(f, **options)
                if layered:
                    # Write and read the same channel order, without a color conversion.
                    assert cv2.imwrite(str(file),image,[cv2.IMWRITE_PNG_COMPRESSION,1])
            assert image.shape == (1920,1080,3) and image.dtype == np.uint8
            small = image[::12,::12]
            assert small.std() >= 12, ('blank', f)
            if metrics:
                assert not np.array_equal(prev,small), ('frozen', f)
            prev = small.copy()
            metrics.append([f,round(float(small.std()),4)])
            if hasattr(module,'performance'):
                evidence=plate/'performance'/str(f)
                if job['recompose']:
                    sample=json.loads(evidence.read_text())
                else:
                    sample=module.performance()
                    if layered:
                        evidence.parent.mkdir(exist_ok=True)
                        evidence.write_text(json.dumps(sample))
                metrics[-1].append(sample)
            source = image.copy() if overlay.get('subscribe') else None
            image = module.finish(image,f)
            if source is not None:
                assert np.array_equal(image[:1150],source[:1150])
                assert bool(np.any(image[1250:1480] != source[1250:1480])) == (module.CLICK<=f<module.REVEAL)
            proc.stdin.write(image.tobytes())
            if f >= getattr(module,'REVEAL',sys.maxsize):
                for key in list(module.texs):
                    if key.startswith('live(') or key.endswith('live_result'):
                        module.texs.pop(key).release()
        proc.stdin.close()
        assert proc.wait()==0
    tmp.replace(target)
    target.with_suffix('.json').write_text(json.dumps(metrics))
    print(job['name'],stop-start,'frames',round(time.monotonic()-before,2),'s',flush=True)

if __name__=='__main__':
    plan=json.loads(Path(sys.argv[1]).read_text())
    from stage import select_cast
    select_cast(plan.get('cast_profile'))
    module=importlib.import_module(plan['renderer'])
    module.setup(1080)
    module.portrait_icons()
    for job in plan['jobs']:
        job['episode']=plan['episode']
        encode(module,job)
