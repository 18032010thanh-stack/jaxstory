"""Rehydrate EP02's exact approved source dependencies on a private work path.
No source MP4/audio, key, retired sound library, T1 map, cloud rendering or public
packed native output. Staging inputs are either content-verified local or fetch-only.
"""
import argparse, hashlib, json, re, shutil, subprocess, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE=Path(__file__).resolve().parent
DAD_SHA='185881115e4cac44fa2794e9909e5bda55c524f5e305a97e29e34d4876a322b4'
DAD_URL='https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/80a4d152e7f34c38513b5b0d8279552b41dc468f/lab/Dad-Tank-V2.blend'
def pull(url, maxbytes):
 parsed=urllib.parse.urlparse(url)
 assert parsed.scheme=='https' and parsed.hostname in ('raw.githubusercontent.com','www.getcarve.app')
 req=urllib.request.Request(url,headers={'User-Agent':'Jax-Family-Immutable-Stage'})
 with urllib.request.urlopen(req,timeout=60) as r:
  data=r.read(maxbytes+1)
 assert len(data)<=maxbytes
 return data
def digest(data,h):return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest() if len(h)==40 else hashlib.sha256(data).hexdigest()
def run():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('private_dir',type=Path)
 p.add_argument('--common-cast',type=Path,required=True,help='Root-approved current common immutable Redhead recipe directory')
 p.add_argument('--dad-recipe',type=Path,required=True,help='Root-approved original muscular Dad extraction code')
 p.add_argument('--blend',default='blender')
 p.add_argument('--variant',choices=('v11','v12'),default='v11')
 p.add_argument('--threads',type=int,default=3)
 a=p.parse_args()
 root=a.private_dir.resolve()
 if root.exists():raise SystemExit('Choose fresh scratch directory outside all public artifacts')
 root.mkdir(parents=True,mode=0o700)
 up=root/'upstream'
 def row(x):
  dst=up/x['path'];dst.parent.mkdir(exist_ok=True,parents=True)
  data=pull(x['url'],x['bytes'])
  if len(data)!=x['bytes'] or digest(data,x['verified'])!=x['verified']:raise ValueError('Immutable source mismatch: '+x['path'])
  dst.write_bytes(data)
 def get_dad():
  data=pull(DAD_URL,6_379_299)
  assert digest(data,DAD_SHA)==DAD_SHA
  (root/'Canonical-Dad.blend').write_bytes(data)
 with ThreadPoolExecutor(max_workers=8) as pool:
  dad_pending=pool.submit(get_dad)
  list(pool.map(row,json.loads((HERE/'inputs.json').read_text())))
  dad_pending.result()
 common=a.common_cast.resolve()
 argv=[sys.executable,str(common/'prepare_redhead.py'),str(root/'common'),'--blender',a.blend]
 subprocess.run(argv,check=True)
 scratch=root/'common'; misc=scratch/'Misc'
 exe=[a.blend,'-b','--disable-autoexec','-t',str(a.threads),'--python-exit-code','23','--python']
 subprocess.run(exe+[str(a.dad_recipe.resolve()),'--',str(root/'Canonical-Dad.blend'),str(misc),str(root/'DadTank.blend')],check=True)
 output=root/f'Parking_{a.variant}.blend'
 subprocess.run(exe+[str(HERE/'build_parking.py'),'--',str(up),str(scratch/'Redhead_JaxFamily_Donor.blend'),str(root/'DadTank.blend'),str(misc),a.variant,str(output)],check=True)
 subprocess.run([a.blend,'-b',str(output),'--disable-autoexec','-t',str(a.threads),'--python-exit-code','23','--python',
   str(HERE/'probe_parking.py'),'--',str(root/'numeric-reopen.json')],check=True)
 print(f'Native staged only: {a.variant}; checked reopen; do not publish a packed native; no pixels rendered in this script.')
if __name__=='__main__':run()
