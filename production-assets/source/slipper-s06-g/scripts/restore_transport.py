"""Restore verified Blender sources from ordered, checksum-checked transport parts."""
import argparse, hashlib, json, shutil, subprocess, tarfile, tempfile
from pathlib import Path, PurePosixPath

def digest(p):
    sha=hashlib.sha256()
    with p.open('rb') as f:
        while block:=f.read(1<<20):sha.update(block)
    return sha.hexdigest()

def check(p,spec):
    if not p.is_file() or p.is_symlink() or p.stat().st_size!=spec['bytes'] or digest(p)!=spec['sha256']:
        raise ValueError(f'Length/SHA mismatch: {p.name}')

def safe_path(s):
    p=PurePosixPath(s)
    if not s or p.is_absolute() or not p.parts or '..' in p.parts or '\\' in s:
        raise ValueError(f'Unsafe path: {s}')
    return p

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--group',required=True)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    origin=Path(__file__).resolve().parent.parent
    root=args.output.resolve()
    manifest=json.loads((origin/'TRANSPORT.json').read_text())
    g=manifest['groups'].get(args.group)
    if g is None:p.error(f'Choose one of {", ".join(manifest["groups"])}')
    root.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root,prefix='.restore-') as temp:
        work=Path(temp)
        archive=work/'parts.tar.zst'
        with archive.open('wb') as out:
            for part in g['parts']:
                f=origin/safe_path(part['path']);check(f,part)
                with f.open('rb') as src:shutil.copyfileobj(src,out,1<<20)
        check(archive,g['archive'])
        tar=work/'archive.tar'
        # --long=27 is a maximum 128 MiB transport decode window; no networking or code execution from members.
        with tar.open('wb') as out:subprocess.run(['zstd','-qdc','--long=27',str(archive)],stdout=out,check=True)
        remaining={x['path']:x for x in g['files']}
        decoded=[]
        with tarfile.open(tar,'r:') as t:
            for m in t:
                safe=safe_path(m.name); expected=remaining.pop(m.name,None)
                if not m.isreg() or expected is None or m.size!=expected['bytes']:
                    raise ValueError(f'Unexpected archive member: {m.name}')
                dst=(root/safe).resolve()
                if not dst.is_relative_to(root):raise ValueError(f'Unsafe target: {m.name}')
                if (root/safe).is_symlink():raise ValueError(f'No symlink target allowed: {m.name}')
                f=work/f'member_{len(decoded):03d}'
                with t.extractfile(m) as inp,f.open('wb') as out:shutil.copyfileobj(inp,out,1<<20)
                check(f,expected);decoded.append((f,dst,expected))
        if remaining:raise ValueError('Archive omits manifest files')
        # Check every destination before creating/replacing anything.
        for _,dst,expected in decoded:
            if dst.exists():check(dst,expected)
        for f,dst,expected in decoded:
            if not dst.exists():
                dst.parent.mkdir(parents=True,exist_ok=True);f.replace(dst)
            print(f'{dst.relative_to(root)}  {expected["bytes"]}  sha256:{expected["sha256"]}')
if __name__=='__main__':main()
