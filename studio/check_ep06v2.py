"""Check the MP4 receipt, the loading clock and the effects in each story beat."""
from episodes.ep06v2_clock import *
import json,sys
from pathlib import Path

def check(root):
    def read(key):return json.loads((root/(key+'.json')).read_text())
    frames=read('frames')
    audio=read('audio')
    video,sound=read('probe')['streams']
    assert frames['count']==END==int(video['nb_frames'])<=1200
    assert frames['min_raw_standard_deviation'][1]>=12 and not frames['identical_pairs']
    assert (video['width'],video['height'],video['avg_frame_rate'])==(1080,1920,'30/1')
    assert abs(float(sound['duration'])-END/30)<1/30 and int(sound['sample_rate'])==44100
    assert audio['music_start_frame']==audio['music_in']==0 and audio['first_frame_dbfs']>-60
    assert audio['music_speed']==.82 and not audio['original_pitch'] and audio['peak']<.89
    cues=audio['cues']
    hit=[c for c in cues if c['clip']=='click_run']
    assert len(hit)==1 and hit[0]['frame']==CLICK==REVEAL-29 and hit[0]['speed']==1.5
    assert abs(hit[0]['samples']*1.5/44100-1.423)<.002
    assert [c for c in cues if CLICK<=c['frame']<REVEAL]==hit
    assert all(c['frame']*1470+c['samples']<=CLICK*1470 for c in cues if c['frame']<CLICK)
    points=[screens(f)[1] for f in range(LOAD,REVEAL)]
    assert points[0]==0 and points==sorted(points) and points[-29:]==[99]*29
    counts=[screens(f)[0] for f in range(REVEAL,1128)]
    assert all(a<b for a,b in zip(counts,counts[1:])) and counts[0]<1000000<counts[-1]
    assert {(6,'ink'),(325,'scrawl'),(678,'chasm'),(836,'patter'),(736,'shock'),(745,'startle'),(757,'panic'),(898,'skid')}<={(c['frame'],c['clip']) for c in cues}
    assert min(v for f,v in audio['sections'])>-45
    print('EP06 V2',END/30,'seconds',len(cues),'cues',counts[-1],'subscribers')
if __name__=='__main__':check(Path(sys.argv[1]))
