"""Index small catalog stills from a reviewed sheet without rerendering."""
import argparse
import json
from pathlib import Path
from PIL import Image

def index(ep):
    root=Path('studio')
    meta=json.loads((root/'episodes'/f'{ep}.json').read_text())
    if meta.get('status')!='studio-reviewed':raise ValueError('Review the cut first')
    history=Path(meta['review'])
    times=json.loads((history/'timing.json').read_text())
    assert times['episode']==ep
    picks=times['review_frames']
    shots=json.loads((root/'episodes'/f'{ep}.scenes.json').read_text())['scenes']
    output=root/'library/catalog/previews'
    samples={'scene_'+ep+'_'+name:sum(shots[name]['frames'])//2 for name in times['changed']}
    if ep=='ep05':
        samples.update(film_pullback=725,ace_video_share=810,curbside_model=95,rapid_subscribe=890)
    with Image.open(history/'review.jpg') as sheet:
        assert sheet.size==(8*216,384*((len(picks)+7)//8))
        for name,f in samples.items():
            if f not in picks:continue
            i=picks.index(f)
            x,y=216*(i%8),384*(i//8)
            sheet.crop((x,y,x+216,y+384)).save(output/(name+'.jpg'),quality=90)
    print(ep,'indexed',len(times['changed']),'reviewed shots')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('episode')
    index(parser.parse_args().episode)
