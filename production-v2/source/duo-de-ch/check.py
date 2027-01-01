from pathlib import Path
from PIL import ImageFont
import sys,json,os
assert __debug__ and os.environ.get('GITHUB_ACTIONS')=='true'
D=Path(__file__).resolve().parent
def verify(ep,cues):
    n=1380 if ep=='slipper' else 1134
    assert [c['start'] for c in cues]==sorted(set(c['start'] for c in cues))
    assert cues[-1]['end']==n and cues[0]['start'] in (0,1)
    raw=[line.split('\t') for line in (D/(ep+'.tsv')).read_text().splitlines()]
    assert len(raw)==len(cues)
    for i,(c,lock) in enumerate(zip(cues,raw)):
        assert [str(c['start']),c['role'],c['caption']]==lock
        if i:assert c['start']==cues[i-1]['end']
        assert 0<c['samples']<=(c['end']-c['start'])*1600
        assert 'ß' not in c['caption']
        words=c['caption'].split()
        ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',48)
        assert any(max(ft.getlength(' '.join(words[:k])),ft.getlength(' '.join(words[k:])))<932 for k in range(len(words)))
if __name__=='__main__':
    ep=sys.argv[1]
    cues=json.loads(Path('voice/timing.json').read_text())
    verify(ep,cues)
    for bad in [dict(start=2),dict(end=2000),dict(samples=9999999),dict(caption='TEST')]:
        try:verify(ep,[{**cues[0],**bad}]+cues[1:])
        except AssertionError:continue
        raise AssertionError(bad)
    src=(D/'finish.py').read_text()
    assert src.count('Image.Transpose.FLIP_LEFT_RIGHT')==1
    assert src.index('join.txt')<src.index('Image.Transpose.FLIP_LEFT_RIGHT')<src.index('draw.multiline_text')
    print('Timing, 4 regression cases, Swiss captions and mirror order passed')
