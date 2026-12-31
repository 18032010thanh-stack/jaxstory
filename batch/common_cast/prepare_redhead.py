"""Prepare an immutable-authorized Redhead actor donor (no Blender render).

The destination must be fresh, private on the current machine, and outside public
checkout/artifact paths. This fetches only project-pinned GitHub data. If rendered
later, production rendering is exclusively a separately authorized GitHub job.
"""
import argparse, hashlib, json, os, re, subprocess, sys, urllib.parse, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE=Path(__file__).resolve().parent
def parse():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('private_dir',type=Path)
 p.add_argument('--blender',default='blender')
 p.add_argument('--verified-local-inputs',type=Path,help='Optional matching repo-shaped readonly cache; validated against same pins')
 return p.parse_args()
def main():
 a=parse(); root=a.private_dir.resolve()
 if root.exists(): raise SystemExit('Choose a new private output folder')
 manifest=json.loads((HERE/'inputs.json').read_text())
 root.mkdir(parents=True,mode=0o700)
 def fetch(row):
  path=row['path']; dst=root/'inputs'/path; dst.parent.mkdir(parents=True,exist_ok=True)
  local=(a.verified_local_inputs/path) if a.verified_local_inputs else None
  if local is not None:
   data=local.read_bytes()
  else:
   src='https://raw.githubusercontent.com/'+manifest['repo']+'/'+row['pin']+'/'+urllib.parse.quote(path)
   req=urllib.request.Request(src,headers={'User-Agent':'Jax-Family-Pinned-Donor'})
   with urllib.request.urlopen(req,timeout=75) as response:
    data=response.read(row['size']+1)
  h=hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()
  if h!=row['git_blob'] or len(data)!=row['size']: raise RuntimeError('Invalid immutable source input: '+path)
  dst.write_bytes(data)
 with ThreadPoolExecutor(max_workers=4) as t: list(t.map(fetch,manifest['inputs']))
 up=root/'inputs'; ts=up/'production-assets/source/teacher'
 subprocess.run([sys.executable,str(ts/'scripts/restore_transport.py'),'--group','cast','--output',str(root)],check=True)
 misc=root/'Misc'; misc.mkdir()
 archive=up/'handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip'
 with zipfile.ZipFile(archive) as z:
  for i in z.infolist():
   p=Path(i.filename)
   if p.parent.name=='Misc' and re.fullmatch(r'texture\.\d{4}\.png',p.name):
    target=misc/p.name
    if target.exists() or i.file_size>16*1024**2: raise RuntimeError('Invalid Misc member '+p.name)
    target.write_bytes(z.read(i))
 for n in (18,32):
  assert (misc/f'texture.{n:04d}.png').is_file(),'Canonical numbered Misc files missing'
 fabric=root/'fabric';fabric.mkdir()
 subprocess.run([sys.executable,str(up/'astra/pa10/fabric.py')],cwd=fabric,check=True)
 subprocess.run([sys.executable,str(HERE/'rear_wardrobe_redhead.py'),str(fabric)],check=True)
 subprocess.run([a.blender,'-b','--disable-autoexec','--python-exit-code','73','--python',str(HERE/'extract_redhead.py'),'--',
                 str(root/'cast/Teacher_C6_EDITABLE.blend'),str(misc),str(fabric),str(up/'astra/pa10/stage.py'),
                 str(ts/'scripts/relink_project_misc.py'),str(root/'Redhead_JaxFamily_Donor.blend')],check=True)
 print('Verified cast-only Redhead prepared. No Blender image rendering.')
if __name__=='__main__': main()
