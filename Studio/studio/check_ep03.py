"""Verify the EP03 story clock, cue sheet and encoded media report."""
from episodes.ep03_clock import *
from pathlib import Path
import json,sys

def check(out):
 def read(name):return json.loads((out/(name+'.json')).read_text())
 assert CUTS==sorted(set(CUTS)) and CUTS[-1]==END
 assert [screens(f)[0] for f in (0,14,27,201,751,777,1024)]==[97,98,99,98,99,100,1000000]
 assert screens(LOAD-1)==(100,None)
 pct=[screens(f)[1] for f in range(LOAD,REVEAL)]
 assert pct==sorted(pct) and pct[0]==0 and pct[17]==49 and pct[34:]==[99]*46
 assert screens(REVEAL)==(1000000,None)
 audio=read('audio')
 assert audio['music_start_frame']+REVEAL-audio['music_in']==928
 assert audio['music_speed']==.82 and not audio['original_pitch']
 cues=audio['cues']
 assert [(c['frame'],c['clip']) for c in cues if CLICK<=c['frame']<REVEAL]==[(CLICK,'click_run')]
 assert sum(c['clip']=='click_run' for c in cues)==1
 assert {c['clip'] for c in cues if c['frame']==REVEAL}=={'reveal','ding_2093'}
 assert [c['frame'] for c in cues if c['clip'].startswith('tap_')]==[201,751,777,876]
 frames=read('frames')
 assert {c['frame'] for c in cues if c['clip'].startswith('ding_') and 379<=c['frame']<431}=={414,420}
 assert frames['min_raw_standard_deviation'][1]>=12 and not frames['identical_pairs']
 if (out/'probe.json').exists():
  video,sound=read('probe')['streams']
  assert frames['count']==int(video['nb_frames'])==END
  assert (video['width'],video['height'],video['avg_frame_rate'])==(1080,1920,'30/1')
  assert abs(float(sound['duration'])-END/30)<1/30
 print('EP03 timeline and output checks passed.')
if __name__=='__main__':check(Path(sys.argv[1]))
