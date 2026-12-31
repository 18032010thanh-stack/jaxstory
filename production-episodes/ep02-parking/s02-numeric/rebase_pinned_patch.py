"""Precisely reapply explicit approved S02 delta text, not unrelated stale scope."""
import hashlib,re,sys
from pathlib import Path
base,patch,out=map(Path,sys.argv[1:])
assert hashlib.file_digest(base.open('rb'),'sha256').hexdigest()=='47d2484ba8d6a3612fb0300afb41ad4622233155920916ea7908c9da75f2a7ef'
assert hashlib.file_digest(patch.open('rb'),'sha256').hexdigest()=='ed5487ec3a1b0c73cf8482991d1e49c3d3d45b219613b8e3e7fbbe84c9e8cc96'
raw=patch.read_text().splitlines(keepends=True)
assert raw[0]=='--- a/production-episodes/ep02-parking/build_parking.py\n' and raw[1]=='+++ b/production-episodes/ep02-parking/build_parking.py\n'
s=base.read_text();old=[];new=[];replacements=[]
def flush():
 global s
 if not old and not new:return
 a=''.join(old);z=''.join(new)
 assert a and z and s.count(a)==1,(a,z)
 assert all('01A ' not in h and '01B ' not in h for h in (a,z))
 s=s.replace(a,z,1)
 replacements.append((a,z))
 old.clear();new.clear()
for line in raw[2:]:
 if line[0] in {' ','@'}:flush()
 elif line[0]=='-':old.append(line[1:])
 elif line[0]=='+':new.append(line[1:])
 else:raise ValueError(f'Unexpected pinned patch line: {line}')
flush()
assert len(replacements)==8,len(replacements)
assert s.count('S.frame_start=1;S.frame_end=1386;S.render.fps=30')==1
assert 'b.ops.render.render' not in s
out.write_text(s)
print('Exact explicit S02-only deltas:',len(replacements),hashlib.file_digest(out.open('rb'),'sha256').hexdigest())
