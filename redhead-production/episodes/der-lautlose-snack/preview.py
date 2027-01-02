"""Pin the complete packed scene and declare the S01 preflight checks."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from plan import sha, subtitles, validate


def main():
    work = Path(sys.argv[1])
    plan = validate(json.loads(Path(__file__).with_name('plan.json').read_text()))
    scene = next(scene for scene in plan['scenes'] if scene['id'] == 's01')
    scene['native'] = {'file': 'S01.blend', 'sha256': sha(work / 'S01.blend')}
    scene['probes'] = [
        {'kind': 'visible', 'object': 'Redhead | Head', 'frames': [0, 68], 'margin': .05},
        {'kind': 'visible', 'object': 'Crisp packet', 'point': [0, 0, .42],
         'frames': [150, 226], 'margin': .05},
        {'kind': 'plant', 'object': 'Right Leg sole witness', 'frames': [70, 84],
         'support': 'KitchenFloor', 'actor': 'redhead', 'foot': 'right', 'tolerance': .065},
        {'kind': 'plant', 'object': 'Left Leg sole witness', 'frames': [88, 103],
         'support': 'KitchenFloor', 'actor': 'redhead', 'foot': 'left', 'tolerance': .065},
    ]
    (work / 'plan.json').write_text(json.dumps(plan, indent=2) + '\n')
    (work / 'Redhead-Snack-S01.de-CH.srt').write_text(subtitles({'scenes': [scene]}))


if __name__ == '__main__':
    main()
