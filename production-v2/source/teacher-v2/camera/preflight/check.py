"""Static checks on the active recipe. Never import master.py or start its encoder."""
import ast, os, subprocess, json, sys, shutil
from pathlib import Path
from rules import faults, holds
from collections import defaultdict
from copy import deepcopy
assert os.getenv('GITHUB_ACTIONS')=='true' and __debug__
C=Path(__file__).resolve().parents[1]
def load_clock(src):
    env={}
    for node in ast.parse(src).body:
        if isinstance(node,ast.Assign) and getattr(node.targets[0],'id','') in ('trial','extra','bounds','old','clock','mirrored') or isinstance(node,ast.FunctionDef) and node.name=='exposure':
            exec(compile(ast.Module(body=[node],type_ignores=[]),'master.py','exec'),env)
    return env
def contract(src,backup,install):
    errors=[]
    env=load_clock(src)
    if env['bounds']!=[0,120,200,289,391,552,622,759,841,1000,1077,1180] or env['clock']!=[(2*i,0) for i in range(1180)]:errors.append('DURATION')
    wanted=[i+sum(n for t,n in [(199,50),(287,55),(551,38),(758,47),(810,52),(1172,58)] if i>t) for i in range(1180)]
    if env['old']!=wanted:errors.append('AUDIO_CLOCK')
    if not env['mirrored'] or not 0<src.find('cv.flip(img,1)')<src.find('paint(img,track[i])'):errors.append('SUBTITLE_ORDER')
    if any(env['exposure'](i)<q for i,q in [(0,15),(90,28),(810,30)]):errors.append('DARK_CUT')
    if 'a.mkdir(parents=True,exist_ok=True)' not in backup:errors.append('BACKUP_DIR')
    if 'sha256sum -c' not in install or install.count('https://')<2:errors.append('INSTALL')
    return errors

def static():
    for p in [*C.glob('*.py'),*C.parent.glob('*.py'),*Path(__file__).parent.glob('*.py')]:
        compile(p.read_text(),str(p),'exec')
    for p in C.glob('*.sh'):subprocess.run(['bash','-n',str(p)],check=True)
    for p in ['path.json','v1-words.json']:
        assert json.loads((C/p).read_text()),p
    s,b,d=[(C/name).read_text() for name in ('master.py','replace_reaction.py','install.sh')]
    err=contract(s,b,d)
    assert not err,err
    mutations={
        'DURATION':(s.replace('range(0,2359,2)','range(0,2959,2)'),b,d),
        'SUBTITLE_ORDER':(s.replace('mirrored=True','mirrored=False'),b,d),
        'AUDIO_CLOCK':(s.replace('398:50','398:49'),b,d),
        'DARK_CUT':(s.replace('(120,28)','(120,0)'),b,d),
        'BACKUP_DIR':(s,b.replace('parents=True,',''),d),
        'INSTALL':(s,b,d.replace('sha256sum -c','true'))}
    for code,case in mutations.items():
        assert code in contract(*case),code
    return list(mutations)

def summarize():
    caught=static()
    rows=sorted((json.loads(line) for p in Path('proof').glob('*.jsonl') for line in p.read_text().splitlines()),key=lambda r:r['i'])
    errors=defaultdict(list)
    if [r['i'] for r in rows]!=list(range(1180)):errors['COVERAGE'].append(len(rows))
    if {r['n'] for r in rows}!=set(range(22)):errors['SOURCE_JOBS'].append(-1)
    for row in rows:
        for code in faults(row):errors[code].append(row['i'])
    if rows and not errors.get('COVERAGE'):
        def test(code,i,**updates):
            r=deepcopy(rows[i]);r.update(updates)
            if code in faults(r) and code not in faults(rows[i]):caught.append(code)
            else:errors['MISSED_'+code].append(i)
        test('LED',810,led=['Personal mic LED stays ON',[1,.009,.003,1]])
        test('CAMERA',1010,pos=[0,0,0])
        test('BLOCK_STYLE',60,block_style=False)
        test('DE_CH_TEXT',60,locale_leaks=['Schule'])
        test('STANDING',0,angles=[43,34])
        test('V1_FACE',19,actor='wrong expression')
        test('CAST',0,source=None)
        test('CLOTH_Redhead',0,wardrobe={'Redhead':'0-body.png','Davis':'12-body.png'})
        test("VI_NAME",258,old_name=["Hand authored math board heading"])
        test('TEXT',0,backwards=['Math motto'])
        test('BOOKS',0,books=[])
        test('EXPOSURE',90,exposure=-4)
        from math import dist
        def jumps(positions):
            # Exclude the intentional cuts either side of the dolly.
            return [805+i for i in range(1,len(positions)) if dist(positions[i-1],positions[i])>1.2]
        path=[r['pos'] for r in rows[805:821]]
        if jumps(path):errors['DOLLY_STEP']=jumps(path)
        broken=path.copy();broken[6]=[0,-9.0,4.6];broken[5]=[0,-4.0,4.6]
        if 811 in jumps(broken):caught.append('DOLLY_STEP')
        else:errors['MISSED_DOLLY'].append(811)
        test('NOISE',60,spp=2,denoise=False)
        test('SEED_FLICKER',60,animated=True)
        test('MIC_DETAIL',125,hardware=0)
        test('CLOCK',199,k=1)
        test('RESOLUTION',0,res=[360,640,100])
        if holds([dict(rows[0],i=i) for i in range(16)])==[0]:caught.append('FREEZE_WARNING')
        else:errors['MISSED_FREEZE'].append(0)
    report=dict(commit=os.getenv('GITHUB_SHA'),frames=len(rows),jobs=sorted({r['n'] for r in rows}),errors=dict(errors),
                regressions=caught,review_static_poses_from_frame=holds(rows),status='FAIL' if errors else 'PASS')
    Path('preflight.json').write_text(json.dumps(report,indent=2))
    summary=f"{report['status']} | {len(rows)}/1180 frames | {len(caught)}/23 negative controls | static-pose warnings {holds(rows)}"
    print(summary)
    with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as out:
        print('### TEACHER 39 preflight\n',summary,'\n\n',', '.join(caught),file=out)
        for code,frames in errors.items():
            print(f'::error::{code} count={len(frames)} first={frames[:5]}')
            print(f'- {code} {len(frames)} occurrences, first {frames[:5]}',file=out)
    return bool(errors)
if __name__=='__main__':
    if sys.argv[1]=='static':print('Static checks:',static())
    elif sys.argv[1]=='summary':sys.exit(summarize())
    else:raise SystemExit('Choose static or summary')
