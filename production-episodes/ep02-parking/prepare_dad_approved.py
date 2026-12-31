"""Rebuild approved Dad actor from immutable existing project bits; never render."""
import argparse, hashlib, json, os, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
BASE='https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/b4cb036572b96b840bb7bb04b553ddd0688717d7/'
approval_path='production-assets/source/slipper/locked/CAST_E/APPROVAL.json'
upstream='production-assets/source/slipper/render/cast-pack-E/'
scripts='production-assets/source/slipper/hydrate_blend.py'
asset='assets/cast/dad/acc_63690008.png'
def get(rel,maximum,sha):
 r=urllib.request.Request(BASE+rel,headers={'User-Agent':'Jax-Family-Approved-Dad'})
 with urllib.request.urlopen(r,timeout=80) as response:d=response.read(maximum+1)
 assert len(d)<=maximum and hashlib.sha256(d).hexdigest()==sha,(rel,len(d))
 return d
def main():
 p=argparse.ArgumentParser();p.add_argument('workspace',type=Path,help='new private directory');p.add_argument('misc_dir',type=Path);p.add_argument('--blender',default='blender')
 a=p.parse_args();w=a.workspace.resolve();w.mkdir(mode=0o700,parents=True,exist_ok=False)
 a0=get(approval_path,8000,'6997f80bcb4234b9a7e27a42f18b26c5a00c1e10252b77b1c8642d86c95a0485');m=json.loads(a0)
 assert m['status']=='OWNER_CAST_APPROVED' and m['sha256']=='a504aaaf6cab73ec20d24e2098957a73d7c6530f6267594f62f31a4a08f3b666'
 def load_row(r):return get(upstream+r['file'],r['bytes'],r['sha256'])
 with ThreadPoolExecutor(4) as ex:da=b''.join(ex.map(load_row,m['parts']))
 assert len(da)==m['bytes'] and hashlib.sha256(da).hexdigest()==m['sha256']
 s=w/'approved-E.blend';s.write_bytes(da)
 r=w/'hydrate_blend.py';r.write_bytes(get(scripts,8000,'d0718dec7e1a23fbe4d9025249324dddd59b2e503d46ec9129d5734afc29c735'))
 t=w/asset;t.parent.mkdir(parents=True);t.write_bytes(get(asset,100000,'a11b20985d20b156348ed6a86edeabca7e1d65f1951044e36867833b2852921c'))
 c=w/'DadTank_JaxFamily_ApprovedSlipperE.blend'
 recipe=Path(__file__).resolve().with_name('extract_tank_approved.py')
 subprocess.run([a.blender,'-b','-t','4','--disable-autoexec','--python-exit-code','1','--python',str(recipe),'--',str(s),str(a.misc_dir.resolve()),str(w),str(r),str(c)],check=True)
 m=json.loads(c.with_suffix('.inventory.json').read_text())
 assert m['hair_pixels_sha256']=='1df0290592e72828b7d5a925510770ff2e7169eb462c3ff93ffd035ee7680c71'
 print('Exact previously approved source Dad, native prep only (no render)', m['out_sha256'])
if __name__=='__main__':main()
