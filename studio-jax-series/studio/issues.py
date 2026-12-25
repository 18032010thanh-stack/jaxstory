"""Search or record studio-specific regressions, with links to actual tests and samples."""
import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from catalog import ROOT, lookup

HISTORY = ROOT / 'studio/history'
DIRECTORY = HISTORY / 'incidents'


def entries():
    return [(p,json.loads(p.read_text())) for p in sorted(DIRECTORY.glob('*.json'))]


def check(item):
    assert re.fullmatch(r'BUG_\d{3,}', item['id'])
    assert item['status'] in {'open','resolved','monitor'}
    assert re.fullmatch('EP[0-9]+',item['episode'])
    version='v'+str(item['version']) if 'version' in item else ''
    meta = json.loads((ROOT/'studio/episodes'/(item['episode'].lower()+version+'.json')).read_text())
    assert all(type(f) is int and 0 <= f < meta['frame_count'] for f in item['frames'])
    assert item['cause'].strip() and item['check'].strip()
    assert item['status']=='open' or item['fix'].strip()
    for base, key in [(ROOT,item['source']), *((HISTORY,p) for p in item['evidence'])]:
        path = (base/key).resolve()
        assert path.is_relative_to(base) and path.is_file(),key
    for asset in item['assets']:
        lookup(asset)


def validate():
    records = entries()
    assert len(set(r['id'] for _,r in records)) == len(records)
    for p,r in records:
        check(r)
    print('Verified',len(records),'incident records and related sources.')


def report():
    rows = ['# Incident register','','Frame numbers start at zero. Monitor means an ongoing risk. Review evidence before reusing any affected clip. For preventive entries the episode and frames locate a reference or retest, including later corrected shots. Open the linked record for the cause and source. Keep approved films unchanged. Current production rules take precedence over historical settings.',
            '', '| ID and symptom | Status | Episode and frames | Fix or mitigation | Retest | Evidence |',
            '|---|---|---|---|---|---|']
    for p,r in sorted(entries(),key=lambda e:e[1]['id']):
        samples=', '.join(str(n) for n in r['frames'])
        edition=' V'+str(r['version']) if 'version' in r else ''
        files=' '.join(f'[{i}](../{path})' for i,path in enumerate(r['evidence'],1))
        rows.append(f"| [{r['id']} {p.stem.replace('_',' ')}]({p.name}) | {r['status']} | {r['episode']}{edition} {samples} | {r['fix']} | {r['check']} | {files} |")
    return '\n'.join(rows)+'\n'


def save(path,record):
    check(record)
    path.write_text(json.dumps(record,indent=2)+'\n')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest='cmd',required=True)
    commands.add_parser('check')
    find=commands.add_parser('find')
    find.add_argument('text',nargs='?',default='')
    find.add_argument('--frame',type=int)
    add=commands.add_parser('open')
    add.add_argument('name')
    add.add_argument('--version',type=int,default=argparse.SUPPRESS)
    for key in ('episode','source','cause','check'):
        add.add_argument('--'+key,required=True)
    add.add_argument('--frames',type=int,nargs='+',default=[])
    add.add_argument('--assets',nargs='+',default=[])
    add.add_argument('--evidence',nargs='+',default=[])
    close=commands.add_parser('resolve')
    close.add_argument('name')
    close.add_argument('--fix',required=True)
    close.add_argument('--evidence',nargs='+',required=True)
    a=parser.parse_args()
    if a.cmd=='check':
        return validate()
    if a.cmd=='find':
        for p,r in entries():
            if a.text.lower() not in (p.stem+' '+json.dumps(r)).lower():continue
            if a.frame is not None and a.frame not in r['frames']:continue
            print(r['id'],p.stem,r['episode'],r['status'],r['frames'])
            for k in ('cause','fix','check','source','assets','evidence'):
                if r[k]:print(' ',k,r[k])
        return
    assert re.fullmatch('[a-z0-9_]+',a.name)
    path=DIRECTORY/(a.name+'.json')
    now=datetime.now(timezone.utc).isoformat(timespec='seconds')
    if a.cmd=='open':
        if path.exists():parser.error('Incident already exists')
        seq=max((int(r['id'][4:]) for _,r in entries()),default=0)+1
        r={k:v for k,v in vars(a).items() if k not in ('cmd','name')}
        r.update(id=f'BUG_{seq:03}',status='open',fix='',opened=now)
    else:
        r=json.loads(path.read_text())
        if r['status']=='resolved':parser.error('Incident already resolved')
        r.update(status='resolved',fix=a.fix,closed=now)
        r['evidence'].extend(a.evidence)
    save(path,r)
    (DIRECTORY/'README.md').write_text(report())
    print(r['id'],path)


if __name__=='__main__':
    main()
