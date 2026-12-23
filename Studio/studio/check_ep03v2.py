"""EP03 V2 delivery assertions for a 30 fps master."""
from episodes.ep03v2_clock import *
from pathlib import Path
import json,sys

def check(root):
 def read(key):return json.loads((root/(key+'.json')).read_text())
 assert CUTS==sorted(set(CUTS)) and CUTS[-1]==END
 assert [screens(f)[0] for f in BELLS]==COUNTS
 pct=[screens(f)[1] for f in range(LOAD,REVEAL)]
 assert pct==sorted(pct) and pct[0]==0 and pct[17]==49 and pct[34:]==[99]*46
 actual=[screens(f)[0] for f in range(REVEAL,END)]
 assert all(x<y for x,y in zip(actual,actual[1:])) and actual[0]<1000000<actual[-1]
 audio=read('audio')
 assert audio['music_start_frame']==audio['music_in']==0 and audio['first_frame_dbfs']>-60
 assert audio['music_speed']==.82 and not audio['original_pitch']
 cues=audio['cues']
 assert [(c['frame'],c['clip']) for c in cues if CLICK<=c['frame']<REVEAL]==[(CLICK,'click_run')]
 assert sum(c['clip']=='click_run' for c in cues)==1
 assert {c['clip'] for c in cues if c['frame']==REVEAL}=={'reveal','ding_2093'}
 assert [c['frame'] for c in cues if c['clip'].startswith('tap_')]==[181,722,752,816]
 assert [c['frame'] for c in cues if c['clip']=='drop']==[565,568]
 assert sum(c['clip']=='camera_shutter' for c in cues)==6
 frames=read('frames')
 assert frames['min_raw_standard_deviation'][1]>=12 and not frames['identical_pairs']
 if (root/'probe.json').exists():
  video,sound=read('probe')['streams']
  assert frames['count']==int(video['nb_frames'])==END
  assert (video['width'],video['height'],video['avg_frame_rate'])==(1080,1920,'30/1')
  assert abs(float(sound['duration'])-END/30)<1/30
 print('V2 picture, count, sound and timing passed')
if __name__=='__main__':check(Path(sys.argv[1]))
