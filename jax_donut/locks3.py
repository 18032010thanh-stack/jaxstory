"""Frame numbers at 30 fps, end exclusive. Unmatched material stays in its parent scene."""
import json,csv
from pathlib import Path
from bisect import bisect_right
V2=json.loads(Path('diem/v2_lines.json').read_text())
START=[0,111,212,348,516,678,792,948,1090,1143,1281,1416,1462,1666,1801,1914,2046,2179,2350,2556,2665,2746,2825,2857,2985,3112,3196,3276,3335,3384,3543,3639,3711,3751,3959,4003,4072,4179,4258,4345,4451,4519,4599,4666,4804,4884,4977,5052,5106,5145,5235,5303,5370]
assert len(START)==53 and all(b>a for a,b in zip(START,START[1:]))
EXTRA=[27,73,817,855,999,1039,1188,1222]
for row in list(csv.reader(Path('diem/locks.csv').open(encoding='utf-8-sig')))[1:]:
    assert int(row[3]) in START+EXTRA,row
    if row[4]:assert START.index(int(row[3]))==([x['start'] for x in V2]+[5370]).index(int(row[4]))
def segment(f):
    j=bisect_right(START,f)-1
    return j,(f-START[j])/(START[j+1]-START[j])
def cues():
    out=[]
    for j,x in enumerate(V2):
        a,b=START[j:j+2]
        def adj(t):return a+(t-x['start'])*(b-a)/(x['end']-x['start'])
        out.append(dict(start=a,end=b,lines=[[adj(t),adj(e),s] for t,e,s in x['lines']]))
    return out
PART=[0,678,1281,1914,2556,3196,3780,4451,4884,5370]
