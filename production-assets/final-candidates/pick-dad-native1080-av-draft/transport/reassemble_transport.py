#!/usr/bin/env python3
"""Concatenate exact original AV MP4 transport and verify SHA for each part."""
from pathlib import Path
import argparse,hashlib,json
D=Path(__file__).resolve().parent
a=argparse.ArgumentParser();a.add_argument('--output',type=Path,required=True);args=a.parse_args()
q=json.load(open(D/'TRANSPORT_MANIFEST.json'));h=hashlib.sha256();n=0
with args.output.open('xb')as f:
 for p in q['parts']:
  b=(D/p['file']).read_bytes();assert len(b)==p['bytes'] and hashlib.sha256(b).hexdigest()==p['sha256']
  f.write(b);h.update(b);n+=len(b)
assert n==q['original_bytes'] and h.hexdigest()==q['original_sha256']
print('verified exact actual AV candidate',n,h.hexdigest())
