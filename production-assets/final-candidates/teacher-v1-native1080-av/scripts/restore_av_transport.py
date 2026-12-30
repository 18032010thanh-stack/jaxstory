#!/usr/bin/env python3
"""Restore one actual generated-only native AV or compact proxy, verify every part and exact reassembled bytes."""
from pathlib import Path
import argparse,hashlib,json
R=Path(__file__).resolve().parent.parent
p=argparse.ArgumentParser();p.add_argument('--kind',required=True,choices=['native1080_actual_AV','compact_review_AV']);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
m=json.loads((R/'TRANSPORT.json').read_text());q=next(x for x in m['files'] if x['kind']==a.kind);a.output.parent.mkdir(parents=True,exist_ok=True);assert not a.output.exists(),'refuse overwrite';tmp=a.output.with_suffix(a.output.suffix+'.tmp');assert not tmp.exists()
hash0=hashlib.sha256();n=0
with tmp.open('xb') as fd:
 for part in q['parts']:
  x=R/part['file'];b=x.read_bytes();assert len(b)==part['bytes'] and hashlib.sha256(b).hexdigest()==part['sha256'];fd.write(b);hash0.update(b);n+=len(b)
assert n==q['actual_size_bytes'] and hash0.hexdigest()==q['sha256'];tmp.rename(a.output);print(n,hash0.hexdigest(),a.output)
