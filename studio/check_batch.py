"""Check the delivery against the episode clock and the viewer action."""
import json
from pathlib import Path

def validate(root,c):
    def read(key):return json.loads((Path(root)/(key+'.json')).read_text())
    frames=read('frames')
    audio=read('audio')
    video,sound=read('probe')['streams']
    assert frames['count']==c.END==int(video['nb_frames'])<=1200
    assert frames['min_raw_standard_deviation'][1]>=12 and not frames['identical_pairs']
    assert (video['width'],video['height'],video['avg_frame_rate'])==(1080,1920,'30/1')
    assert abs(float(sound['duration'])-c.END/30)<1/30 and int(sound['sample_rate'])==44100
    assert audio['music_start_frame']==audio['music_in']==0 and audio['first_frame_dbfs']>-60
    assert audio['music_speed']==.82 and not audio['original_pitch'] and audio['peak']<.89
    cues=audio['cues']
    hit=[q for q in cues if q['clip']=='click_run']
    assert len(hit)==1 and hit[0]['frame']==c.CLICK==c.REVEAL-29 and hit[0]['speed']==1.5
    assert abs(hit[0]['samples']*1.5/44100-1.423)<.002
    assert [q for q in cues if c.CLICK<=q['frame']<c.REVEAL]==hit
    assert all(q['frame']*1470+q['samples']<=c.CLICK*1470 for q in cues if q['frame']<c.CLICK)
    assert cues[0]['frame']==0 and len(cues)>=15
    assert all(any(q['frame']==f and q['track']=='effects' for q in cues) for f in c.CONFIG['taps'])
    assert min(v for f,v in audio['sections'])>-48
    print(c.CONFIG['title'],c.END/30,'seconds',len(cues),'cues')

def routes(episode):
    import engine
    from library.actions import setup
    from episodes.series_stage import count,ease
    from prevention import measure_tap
    c=episode.clock
    counts=[count(c,f) for f in range(c.REVEAL,c.REVEAL+42)]
    assert all(a<b for a,b in zip(counts,counts[1:])) and counts[0]<1000000<counts[-1]
    load=[round(99*ease((f-c.LOAD)/(c.CLICK-c.LOAD-1))) for f in range(c.LOAD,c.REVEAL)]
    assert load[0]==0 and load==sorted(load) and load[-29:]==[99]*29
    setup(1080)
    taps={}
    for f in c.CONFIG['taps']:
        episode.frame(f)
        taps[f]=measure_tap(episode.phone_tap(f))
    report=dict(taps=taps,load=load,subscribers=counts,study=c.CONFIG['sid'])
    Path('../out/routes.json').write_text(json.dumps(report,indent=2))
