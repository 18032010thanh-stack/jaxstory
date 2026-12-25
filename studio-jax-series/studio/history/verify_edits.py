"""Compare the contents of completed builds. Run after refreshing scene_runs.json."""
from scene_runs import load
import sys

def verify(old,new,expected,audio_change=False):
    a,b=old['metrics'],new['metrics']
    assert a['count']==b['count']==1160
    assert set(a['changed'])<=set(old['segments'])
    assert len(old['segments'])==len(new['segments'])==33 and old['segments'].keys()==new['segments'].keys()
    delta={k for k,v in old['segments'].items() if v!=new['segments'][k]}
    assert delta==expected,(delta,expected)
    assert (a['audio_sha256']!=b['audio_sha256'])==audio_change
    assert (a['video_sha256']!=b['video_sha256'])==bool(expected)
    print(old['id'],new['id'],len(delta),'changed shots,',33-len(delta),'identical streams. Audio changed:',audio_change)

if __name__=='__main__':
    records={str(r['id']):r for r in load()}
    cold,camera,original,heading,sound,restored=[records[key] for key in sys.argv[1:]]
    verify(cold,camera,{'subscribe_loading'})
    verify(camera,original,{'subscribe_loading'})
    verify(cold,original,set())
    verify(original,heading,{'subscriber_goal'})
    verify(heading,sound,set(),True)
    verify(cold,restored,set())
    assert camera['metrics']['rendered']==original['metrics']['rendered']==80
    assert heading['metrics']['recomposed']==53 and not heading['metrics']['rendered']
    assert sound['metrics']['reused']==1160
