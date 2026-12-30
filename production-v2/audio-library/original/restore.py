"""Restore the original-only audio library from ordered immutable parts."""
import argparse, hashlib, json, pathlib, tempfile, zipfile
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--output', type=pathlib.Path, default=pathlib.Path.cwd())
args=p.parse_args()
root=pathlib.Path(__file__).resolve().parent
j=json.loads((root/'TRANSPORT.json').read_text())
def basename(name):
    n=pathlib.Path(name)
    if n.name!=name:raise ValueError('invalid basename')
    return n
args.output.mkdir(parents=True,exist_ok=True)
dest=args.output/basename(j['archive'])
if dest.exists():raise FileExistsError(dest)
with tempfile.NamedTemporaryFile(dir=args.output,delete=False) as tmp:
    scratch=pathlib.Path(tmp.name)
    h=hashlib.sha256(); n=0
    try:
        for row in j['parts']:
            f=root/basename(row['file'])
            data=f.read_bytes()
            if len(data)!=row['size_bytes'] or hashlib.sha256(data).hexdigest()!=row['sha256']:raise ValueError(f'bad part {f.name}')
            tmp.write(data);h.update(data);n+=len(data)
        tmp.flush()
        if n!=j['size_bytes'] or h.hexdigest()!=j['sha256']:raise ValueError('restored archive hash mismatch')
        with zipfile.ZipFile(scratch) as z:
            bad=z.testzip()
            if bad is not None:raise ValueError(f'bad ZIP member {bad}')
        scratch.replace(dest)
    except BaseException:
        scratch.unlink(missing_ok=True);raise
print(dest.name,n,h.hexdigest())
