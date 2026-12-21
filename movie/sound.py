"""Mix the episode from licensed music, the supplied laugh and recorded effects."""
import os
import subprocess
from blocking import WALKS

assert os.environ.get('GITHUB_ACTIONS') == 'true'
DURATION = 40.8

# Times follow picture events in bake.py. The last two columns are dB and pan.
cues = [
    (.30, 'whoosh_0', -17, -.28),
    (.48, 'hit_soft_light_1', -10, -.27),
    (1.08, 'metal_1', -12, 0),
    (1.15, 'bodyfall_1', -13, -.40),
    (4.19, 'cloth_1', -18, .30),
    (4.52, 'ui_toggle_0', -16, .20),
    (5.12, 'cloth_0', -16, -.24),
    (7.31, 'ui_maximize_2', -14, -.37),
    (10.51, 'ui_drop_0', -18, -.24),
    (13.23, 'ui_toggle_1', -10, 0),
    (13.27, 'ui_confirm_0', -10, 0),
    (15.27, 'whoosh_1', -18, -.28),
    (15.74, 'wood_knock_0', -19, -.24),
    (16.30, 'ui_toggle_0', -12, .18),
    (16.56, 'cloth_0', -18, -.25),
    (16.86, 'ui_pop_2', -19, -.31),
    (17.07, 'ui_pop_4', -19, .32),
    (17.95, 'whoosh_1', -19, .23),
    (18.14, 'ui_maximize_0', -18, -.26),
    (18.41, 'ui_maximize_2', -19, .29),
    (19.40, 'ui_pop_0', -4, -.38),
    (19.44, 'cloth_1', -11, -.37),
    (20.33, 'ui_pop_2', -18, -.31),
    (21.51, 'ui_maximize_2', -15, -.26),
    (22.45, 'ui_maximize_0', -13, -.08),
    (22.78, 'whoosh_0', -9, 0),
    (23.40, 'ui_drop_0', -9, 0),
    (24.38, 'ui_toggle_1', -11, .12),
    (24.62, 'ui_confirm_0', -10, 0),
    (26.08, 'cloth_0', -20, .32),
    (29.37, 'whoosh_1', -16, -.07),
    (29.60, 'ui_toggle_0', -14, 0),
    (30.30, 'ui_pop_2', -19, 0),
    (30.75, 'ui_pop_4', -18, 0),
    (31.43, 'ui_question_0', -15, 0),
    (31.82, 'ui_toggle_1', -9, .20),
    (32.55, 'ui_confirm_1', -7, 0),
    (32.63, 'ui_maximize_2', -15, 0),
    (37.51, 'ui_maximize_2', -15, -.32),
    (37.92, 'whoosh_1', -13, .12),
    (39.86, 'ui_pop_0', -11, -.30),
    (39.94, 'ui_pop_4', -7, .31),
]
for route in WALKS:
    samples = ('step_wood_1',) if route.floor == 'wood' else (
        'step_tile_0', 'step_tile_2', 'step_tile_1', 'step_tile_3')
    for index, landing in enumerate(route.footfalls()):
        if landing >= 0:
            strength = -15 if route.swing >= .30 else -20
            cues.append((landing, samples[index % len(samples)], strength, route.pan))
cues.sort()

# Use one input per cue to keep seeks and filters independent.
command = ['ffmpeg','-y','-loglevel','error','-i','out/silent.mp4',
           '-i','input/score.mp3','-i','input/laugh.mp3','-i','input/laugh.mp3']
# Use separate cuts of Royalty Funk. The reference has a harder opening,
# a quieter kitchen exchange, and renewed momentum on the classroom reveal.
duck = 'min(1,8*max(0,min(t-1.27,2.91-t)))'
pop_space = 'min(1,12*max(0,min(t-9.60,10.48-t)))'
upload_lift = 'min(1,2*max(0,t-13.95))'
cta_space = 'min(1,7*max(0,min(t-3.93,5.12-t)))'
filters = [
    '[1:a]aresample=48000,aformat=channel_layouts=stereo,asplit=3[intro][kitchen][finale]',
    '[intro]atrim=start=66.01:duration=9.79,asetpts=PTS-STARTPTS,'
    f"volume='0.43-0.24*({duck})':eval=frame,afade=t=out:st=9.46:d=0.33[music1]",
    '[kitchen]atrim=start=23.95:duration=18.17,asetpts=PTS-STARTPTS,'
    f"volume='0.45-0.26*({pop_space})+0.15*({upload_lift})':eval=frame,"
    'afade=t=in:d=0.31,afade=t=out:st=17.84:d=0.33,adelay=9460:all=1[music2]',
    '[finale]atrim=start=60.88:duration=13.5,asetpts=PTS-STARTPTS,'
    f"volume='0.35-0.21*({cta_space})':eval=frame,"
    'afade=t=in:d=0.25,adelay=27400:all=1[music3]',
]
labels = ['[music1]', '[music2]', '[music3]']
for index,(start,pan,tempo,db) in enumerate([(1.43,-.33,1.00,17),(1.70,.36,.93,14)]):
    label=f'laugh{index}'
    left=1-max(0,pan)*.62
    right=1-max(0,-pan)*.62
    filters.append(f'[{index+2}:a]atrim=start=0.34:end=1.23,asetpts=PTS-STARTPTS,'
                   f'aformat=channel_layouts=mono,aresample=48000,atempo={tempo},'
                   f'volume={db}dB,pan=stereo|FL={left}*c0|FR={right}*c0,'
                   f'adelay={round(start*1000)}:all=1[{label}]')
    labels.append(f'[{label}]')
for index,(time,name,db,pan) in enumerate(cues):
    command.extend(['-i',f'input/{name}.wav'])
    left=1-max(0,pan)*.64
    right=1-max(0,-pan)*.64
    label=f'cue{index}'
    filters.append(f'[{index+4}:a]aresample=48000,aformat=channel_layouts=mono,'
                   f'pan=stereo|FL={left}*c0|FR={right}*c0,volume={db}dB,'
                   f'adelay={round(time*1000)}:all=1[{label}]')
    labels.append(f'[{label}]')
filters.append(''.join(labels)+f'amix=inputs={len(labels)}:duration=longest:normalize=0,'
               'alimiter=limit=0.90:level=0:latency=1,afade=t=in:d=0.04,'
               'afade=t=out:st=40.38:d=0.42[a]')
subprocess.run(command+['-filter_complex',';'.join(filters),'-map','0:v','-map','[a]',
                        '-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000',
                        '-t',str(DURATION),'-metadata',
                        'comment=Song: LXNGVX, Maestro Chives - Royalty Funk [NCS Release]. Music provided by NoCopyrightSounds. https://ncs.io/royaltyfunk',
                        '-movflags','+faststart','out/EP01.mp4'],check=True)
