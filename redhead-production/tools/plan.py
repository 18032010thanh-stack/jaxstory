"""Validate one Redhead episode contract and generate its German subtitle track."""
from pathlib import Path
import argparse
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
LIMITS = {'preview': (540, 960), 'master': (1080, 1920)}
PIN = json.loads((ROOT/'SOURCES.json').read_text())
SLUG = re.compile(r'^[a-z0-9][a-z0-9-]{0,63}$')
SHA = re.compile(r'^[0-9a-f]{64}$')


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def json_file(path):
    return json.loads(path.read_text())


def intervals(rows, stop, label):
    cur = 0
    for row in rows:
        lo, hi = row['frames']
        need(type(lo) is int and type(hi) is int and lo == cur and lo < hi <= stop,
             f'{label}: invalid or non-contiguous range {lo}:{hi}, expected start {cur}')
        cur = hi
    need(cur == stop and stop > 0, f'{label}: timeline does not cover 0:{stop}')


def validate(plan):
    need(plan['schema'] == 1 and plan['mode'] == 'original', 'Select original-episode schema 1')
    need(SLUG.fullmatch(plan['id']) is not None, 'Use a simple episode slug')
    need(plan['locale'] == 'de-CH' and plan['fps'] == 30, 'Use Swiss Standard German and 30 fps')
    need(plan['cast'].get('redhead') == 'Redhead', 'Redhead must be the lead')
    need(plan['family_ref'] == PIN['family']['sha'], 'Use the pinned Family identity')
    need(plan['premise'].strip() and plan['originality'].strip(), 'Missing premise or originality record')
    need(type(plan['frames']) is int, 'Frame count must be an integer')
    intervals(plan['scenes'], plan['frames'], 'episode')
    known = {r['file'] for r in json_file(ROOT/'motion-catalog.json')}
    ids = set()
    for scene in plan['scenes']:
        sid = scene['id']
        need(SLUG.fullmatch(sid) and sid not in ids, 'Duplicate or unsafe scene ID')
        ids.add(sid)
        need(scene['actors'] and set(scene['actors']) <= set(plan['cast']), f'{sid}: unknown actor')
        length = scene['frames'][1] - scene['frames'][0]
        intervals(scene['beats'], length, sid)
        if 'direction' in scene:
            from direction import validate_direction
            validate_direction(scene,length)
        for beat in scene['beats']:
            for field in ('cause', 'action', 'reaction', 'mute_read'):
                need(beat[field].strip(), f'{sid}: missing beat {field}')
        for motion in scene.get('motions', []):
            need(motion['actor'] in scene['actors'], f'{sid}: unbound Action actor')
            need(motion['file'] in known and motion['ref'] == PIN['motion']['sha'],
                 f'{sid}: unpinned or unknown donor Action')
            need(motion['source_fps'] == 60, f'{sid}: R6 Action timing requires 60 fps input')
        last = 0
        for cue in scene.get('dialogue', []):
            first, end = cue['frames']
            need(type(first) is int and type(end) is int and last <= first < end <= length,
                 f'{sid}: invalid or overlapping dialogue cues')
            need(cue['actor'] in scene['actors'] and cue['text'].strip() and 'ß' not in cue['text'],
                 f'{sid}: dialogue requires an actor and de-CH spelling')
            last = end
    if 'sound' in plan or plan.get('render_hold') or any('direction' in s for s in plan['scenes']):
        from direction import validate_audio
        validate_audio(plan)
    return plan


def prepare(plan_path, scene_id, native_root, profile):
    plan = validate(json_file(plan_path))
    scene = next((s for s in plan['scenes'] if s['id'] == scene_id), None)
    need(scene is not None, 'Scene not declared')
    native = scene.get('native')
    need(native and SHA.fullmatch(native['sha256']), 'Missing built and locked native scene')
    name = native['file']
    need(re.fullmatch(r'[A-Za-z0-9_-]+\.blend', name), 'Use a single packed .blend in the input root')
    approved_root = native_root.resolve()
    path = (approved_root/name).resolve()
    need(path.parent == approved_root and path.is_file(), 'Packed native input missing')
    need(sha(path) == native['sha256'], 'Packed native input SHA mismatch')
    need(scene.get('probes'), 'Declare actual story-critical native probes before rendering')
    if profile == 'master':
        approval = scene.get('preview_approval', {})
        need(approval.get('status') == 'PASS' and approval.get('reviewer', '').strip()
             and approval['reviewer'] != plan.get('producer') and approval.get('evidence', '').strip()
             and approval.get('native_sha256') == native['sha256']
             and SHA.fullmatch(approval.get('preview_sha256', '')), 'An independent review of this exact preview is required')
    return plan, scene, path


def stamp(frame):
    ms = (frame * 1000 + 15) // 30
    h, remainder = divmod(ms, 3600000)
    m, remainder = divmod(remainder, 60000)
    s, ms = divmod(remainder, 1000)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'


def subtitles(plan):
    result = []
    for scene in plan['scenes']:
        start = scene['frames'][0]
        for cue in scene.get('dialogue', []):
            first, end = cue['frames']
            result.append(f"{len(result)+1}\n{stamp(start+first)} --> {stamp(start+end)}\n{cue['text']}")
    return '\n\n'.join(result) + '\n' if result else ''


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('plan', type=Path)
    ap.add_argument('--scene')
    ap.add_argument('--native-root', type=Path)
    ap.add_argument('--profile', choices=LIMITS, default='preview')
    ap.add_argument('--srt', type=Path)
    args = ap.parse_args()
    plan = validate(json_file(args.plan))
    if args.srt:
        args.srt.write_text(subtitles(plan))
    if args.scene:
        need(args.native_root is not None, 'Provide --native-root')
        _, _, path = prepare(args.plan, args.scene, args.native_root, args.profile)
        print(path)
    else:
        print(f"PLAN_PASS {plan['id']} · {len(plan['scenes'])} scenes · {plan['frames']} frames")


if __name__ == '__main__':
    main()
