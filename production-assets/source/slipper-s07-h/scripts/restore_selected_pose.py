"""Verify all checksummed transport members while restoring only the selected
native pose(s). Streaming zstd/tar, no large duplicate uncompressed archive."""
import argparse,hashlib,json,shutil,subprocess,tarfile,tempfile
from pathlib import Path,PurePosixPath
def sha(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  while x:=f.read(1<<20):h.update(x)
 return h.hexdigest()
def check(p,x):assert p.is_file() and not p.is_symlink() and p.stat().st_size==x['bytes'] and sha(p)==x['sha256'],p.name
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--group',required=True);p.add_argument('--output',required=True,type=Path);p.add_argument('--member',action='append',help='Exact member path, e.g. native/S07_F2520_reopen.blend. Omit for all.')
a=p.parse_args();origin=Path(__file__).resolve().parent.parent;g=json.loads((origin/'TRANSPORT.json').read_text())['groups'][a.group];root=a.output.resolve();root.mkdir(exist_ok=True,parents=True)
spec={x['path']:x for x in g['files']};wanted=set(a.member or spec);assert wanted<=set(spec)
with tempfile.TemporaryDirectory(prefix='.slipper-restore-',dir=root)as d:
 W=Path(d);packed=W/'transport.tar.zst'
 with packed.open('wb')as out:
  for x in g['parts']:
   src=origin/x['path'];check(src,x)
   with src.open('rb')as i:shutil.copyfileobj(i,out,1<<20)
 check(packed,g['archive'])
 proc=subprocess.Popen(['zstd','-qdc','--long=27',str(packed)],stdout=subprocess.PIPE)
 seen=set();restored={}
 with tarfile.open(fileobj=proc.stdout,mode='r|')as t:
  for m in t:
   q=PurePosixPath(m.name);assert not q.is_absolute() and '..' not in q.parts and '\\' not in m.name and m.isreg() and m.name in spec and m.name not in seen
   x=spec[m.name];assert m.size==x['bytes'];seen.add(m.name);h=hashlib.sha256();n=0;tmp=W/f'selected_{len(restored)}' if m.name in wanted else None
   dst=tmp.open('wb') if tmp else None
   try:
    with t.extractfile(m)as f:
     while z:=f.read(1<<20):
      n+=len(z);h.update(z)
      if dst:dst.write(z)
   finally:
    if dst:dst.close()
   assert n==x['bytes'] and h.hexdigest()==x['sha256'],m.name
   if tmp:restored[m.name]=tmp
 assert proc.wait()==0 and seen==set(spec) and set(restored)==wanted
 for name,tmp in restored.items():
  dest=(root/name).resolve();assert dest.is_relative_to(root) and not (root/name).is_symlink();dest.parent.mkdir(exist_ok=True,parents=True)
  if dest.exists():check(dest,spec[name])
  else:tmp.replace(dest)
  print('Restored exact',name,spec[name]['sha256'],flush=True)
