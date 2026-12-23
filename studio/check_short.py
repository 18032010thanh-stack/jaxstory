import json
def verify(root,clock,hits):
    def read(name):return json.loads((root/(name+'.json')).read_text())
    v,a=read('probe')['streams']
    raw=read('frames')
    assert raw['count']==int(v['nb_frames'])==clock.END<=1200
    assert not raw['identical_pairs'] and raw['min_raw_standard_deviation'][1]>=12
    assert (v['width'],v['height'],v['avg_frame_rate'],a['channels'],int(a['sample_rate']))==(1080,1920,'30/1',2,44100)
    assert abs(float(a['duration'])-clock.END/30)<1/30
    audio=read('audio')
    assert audio['music_start_frame']==audio['music_in']==0 and audio['music_speed']==.82 and not audio['original_pitch']
    assert audio['peak']<.89 and audio['first_frame_dbfs']>-60 and min(x for i,x in audio['sections'])>-40
    cues=audio['cues']
    assert set(hits)<={(c['frame'],c['clip']) for c in cues}
    clicks=[c for c in cues if c['clip']=='click_run']
    assert len(clicks)==1 and clicks[0]['speed']==1.5 and clicks[0]['frame']==clock.CLICK
    assert clicks[0]['samples']==41837 and clock.REVEAL-clock.CLICK==29
    assert [c for c in cues if clock.CLICK<=c['frame']<clock.REVEAL]==clicks
    assert all(c['frame']*1470+c['samples']<=clock.CLICK*1470 for c in cues if c['frame']<clock.CLICK)
    assert {c['clip'] for c in cues if c['frame']==clock.REVEAL}=={'bell_9','reveal'}
    pct=[clock.screens(f)[1] for f in range(clock.LOAD,clock.REVEAL)]
    assert pct[0]==0 and pct==sorted(pct) and pct[-30:]==[99]*30
    count=[clock.screens(f)[0] for f in range(clock.REVEAL,clock.REVEAL+51)]
    assert all(y>x for x,y in zip(count,count[1:])) and count[0]<1000000<count[-1]
    print('Verified',clock.END,'frames,',len(cues),'cues, full rapid recording and growth through 1M.')
