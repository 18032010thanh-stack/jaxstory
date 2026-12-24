"""Validate Zero Budget, the trailer soundtrack and the live counter."""
from episodes.ep05_clock import *
import json,sys
from pathlib import Path

def check(root):
    def read(s):return json.loads((root/(s+'.json')).read_text())
    frames=read('frames')
    audio=read('audio')
    video,sound=read('probe')['streams']
    assert frames['count']==END==int(video['nb_frames'])<=1200
    assert frames['min_raw_standard_deviation'][1]>=12 and not frames['identical_pairs']
    assert (video['width'],video['height'],video['avg_frame_rate'])==(1080,1920,'30/1')
    assert abs(float(sound['duration'])-END/30)<1/30 and int(sound['sample_rate'])==44100
    assert audio['music_start_frame']==audio['music_in']==0 and audio['first_frame_dbfs']>-60
    assert audio['music_speed']==.82 and not audio['original_pitch']
    old=root.name in ("ep05_v1","ep05_v2")
    click=865 if old else CLICK
    cues=audio['cues']
    hit=[c for c in cues if c['clip']=='click_run']
    assert len(hit)==1 and hit[0]['frame']==click
    assert [c for c in cues if click<=c['frame']<REVEAL]==hit
    assert {c['clip'] for c in cues if c['frame']==REVEAL}=={'reveal','bell_9'}
    assert all(c['frame']*1470+c['samples']<=click*1470 for c in cues if c['frame']<click)
    assert hit[0]['speed']==(1 if old else 1.5)
    assert abs(hit[0]['samples']*hit[0]['speed']/44100-1.423)<.002
    if not old:
        assert any(c['frame']==802 and c['clip']=='tap_1' for c in cues)
        pct=[screens(f)[1] for f in range(LOAD,REVEAL)]
        assert pct[0]==0 and pct==sorted(pct) and pct[48:]==[99]*32
    counts=[screens(f)[0] for f in range(REVEAL,END)]
    assert all(a<b for a,b in zip(counts,counts[1:])) and counts[0]<1000000<counts[-1]
    assert screens(952)[0]>1000000 and audio['peak']<.89
    opening={('box',39),('boom',45)} if root.name=='ep05_v1' else {('box',61),('boom',69),('box',121),('box',126)}
    assert opening|{('horn',4),('chirp',256),('thump',406),('tap_2',445),
            ('boom',569),('launch',668),('pop',693),('squeak',696),('snap',1104)}<={(c['clip'],c['frame']) for c in cues}
    assert len(CUTS)==27 and all(b>a for a,b in zip(CUTS,CUTS[1:]))
    assert min(v for f,v in audio['sections'])>-39
    print('Verified',END/30,'seconds,',len(cues),'cues, live count past 1M on phone, rising to',screens(1085)[0],'on badge')
if __name__=='__main__':check(Path(sys.argv[1]))
