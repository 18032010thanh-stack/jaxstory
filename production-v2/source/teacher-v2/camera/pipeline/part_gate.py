"""Check only this task's actual Blender output points before its native pass."""
from pathlib import Path
import json, math, os, sys
from plan import JOBS
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'preflight'))
from rules import faults, holds
assert os.environ['GITHUB_ACTIONS']=='true' and __debug__
def verify(n,rows):
    order=[1,12,13,14,2,3,4,5,6,7,8,9,10,11]
    limits=[0,55,77,99,120,200,289,391,552,622,759,841,1000,1077,1180]
    pos=order.index(n)
    assert [r['i'] for r in rows]==list(range(limits[pos],limits[pos+1])),('COVERAGE',n,len(rows))
    assert {r['n'] for r in rows}==set(JOBS[n]),('JOBS',n)
    for i,row in enumerate(rows):
        issues=faults(row)
        if row['i']==60:
            assert 'BLOCK_STYLE' in faults(dict(row,block_style=False))
            assert 'DE_CH_TEXT' in faults(dict(row,locale_leaks=['THẦY DUY']))
        if 806<=row['i']<=820 and math.dist(rows[i-1]['pos'],row['pos'])>1.2:
            issues.append('DOLLY_STEP')
        if issues:raise ValueError(f"Part {n} frame {row['i']} {issues}")
    return {'part':n,'frames':len(rows),'review_holds':holds(rows)}

if __name__=='__main__':
    rows=sorted((json.loads(l) for p in Path('proof').glob('*.jsonl') for l in p.read_text().splitlines()), key=lambda x:x['i'])
    report=verify(int(sys.argv[1]),rows)
    print(report)
    with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as out:print(report,file=out)
