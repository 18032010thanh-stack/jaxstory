"""Review a finite list of library stills on GitHub's standard hosted runner."""
import importlib
import json
import os
from pathlib import Path
import random
import sys

STUDIO = Path(__file__).resolve().parent
ROOT = STUDIO.parent
ASSETS = STUDIO / 'library/jax20'


def render_samples(jobs):
    if (os.getenv('GITHUB_ACTIONS'), os.getenv('RUNNER_ENVIRONMENT')) != ('true', 'github-hosted'):
        raise SystemExit('Only run on a free hosted Actions runner.')
    if not 1 <= len(jobs) <= 25 or len(jobs) != len(set(jobs)):
        raise ValueError('Select 1 to 25 unique samples.')
    os.chdir(ROOT / 'jax_donut')
    sys.path.insert(0, os.getcwd())
    import engine as engine
    from library import actions
    from library.jax20.AI1.cast import preview
    engine.setup(360)
    output = ROOT / 'out/kit/jax20'
    output.mkdir(exist_ok=True, parents=True)
    draw = engine.render

    def deny():
        raise RuntimeError('Only the inspector may draw a frame.')

    engine.render = deny
    for job in jobs:
        random.seed(27)
        engine.np.random.seed(27)
        engine.VP = None
        if job in ('CAST1', 'CAST2'):
            preview.compose(job)
        else:
            key, _, variant = job.partition('-')
            if key not in {f'S{i:02}' for i in range(1, 16)} or variant not in ('', 'open'):
                raise ValueError(job)
            group = 'AI' + str(1 + (int(key[1:]) - 1) // 5)
            plan = json.loads((ASSETS / group / key / 'plan.json').read_text())
            scene = importlib.import_module(f'library.jax20.{group}.{key}.scene')
            frame, camera = plan['preview_frame'], plan['preview_camera']
            if variant == 'open':
                frame = 0
                camera = (plan.get('cuts') or plan.get('shot_entries') or [{'camera':'shove'}])[0]['camera']
            print(job, frame, camera, flush=True)
            scene.compose(frame, camera)
        assert engine.queue and engine.VP is not None and engine.np.isfinite(engine.VP).all()
        pixels = draw()
        assert pixels.shape == (640, 360, 3) and pixels.std() > 10
        engine.Image.fromarray(pixels).save(output / (job + '.png'))


if __name__ == '__main__':
    render_samples(sys.argv[1:])
