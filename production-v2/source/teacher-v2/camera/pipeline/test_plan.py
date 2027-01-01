"""Run in Actions. Exercise actual recipe edits in memory; never open Blender."""
import os
from plan import collect,signatures,choose,PARTS

assert os.environ['GITHUB_ACTIONS']=='true' and __debug__
inputs=collect()
base=signatures(inputs)
tests=[]
def check(label, keys=(), parts=(), audio=False, mute=False, remux=False, build=True, **opts):
    candidate=inputs.copy()
    for key in keys:
        candidate[key]+=' changed'
    if label=='dolly':
        candidate['lens.py']+='\n'
        candidate['lens.py']=candidate['lens.py'].replace('radius=5.3-', 'radius=5.4-')
    if label=='lightbox':
        candidate['vi_scene.py']=candidate['vi_scene.py'].replace('ĐANG PHÁT','ĐANG PHÁT SÓNG')
    got=choose(base,signatures(candidate),**opts)
    expected=dict(parts=list(parts),assemble=build,audio=audio,mute=mute,remux=remux)
    assert got==expected,(label,got,expected)
    tests.append(label)

check('unchanged',build=False)
check('unchanged even if expired',missing=['8'],build=False)
check('paper',['path.json'],[5],mute=True)
check('dolly',parts=[8],mute=True)
check('lightbox',parts=[2,11],mute=True)
check('outdoor',['exterior.py'],[4,10,11,12,13,14],mute=True)
check('caption style',['captions_vi.py'])
check('dialogue',['vi/lines.tsv'],audio=True)
check('audio mix',['vi/bed.py'],audio=True,remux=True)
check('grade',['light.py'],mute=True)
check('force one chunk',parts=[13],mute=True,force=[13])
check('manual join',mute=True,repack=True)
check('paper and missing plate',['path.json'],[5,9],mute=True,missing=['9'])
check('two changes',['vi/lines.tsv','path.json'],[5],audio=True,mute=True)
check('shared',['../render_v2.py'],PARTS,mute=True)
with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:
    print(f'**{len(tests)} kiểm thử chọn phần cần chạy** · '+', '.join(tests),file=f)
