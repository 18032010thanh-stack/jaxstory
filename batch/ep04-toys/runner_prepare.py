"""Rebuild pinned private actor and set inputs in a fresh directory. This never renders.
Requires GitHub Actions for construction offered as runner proof, or --authoring-only
for a local numeric audit. Do not upload the generated .blend or cast source zip.
"""
import argparse, hashlib, json, os, subprocess, sys, urllib.request, re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE=Path(__file__).resolve().parent
REPO='https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/'
CENTRAL='dcfb4fa11baea903d06471bd58cd2376f04acdd7'
COMMON='batch/common_cast/'
COMMON_FILES={
 'extract_redhead.py':'46252e7bef1265f5237933c46d3853a80e3ecfe9',
 'inputs.json':'8dd8ead2baceb9ca7623ba842a3ea980d93d0e54',
 'prepare_redhead.py':'96edabbbadf5ce1b888195e0f7e15f43d0c66056',
 'rear_wardrobe_redhead.py':'95306156501a7a21225a8302151c0ed5bb295fe8',
}
def fetch(url,path,hexsum,mode,size=None):
 if mode not in ('git','sha256') or not re.fullmatch('[0-9a-f]{40}' if mode=='git' else '[0-9a-f]{64}',hexsum):
  raise ValueError(f'Malformed pinned digest for {path.name}')
 path.parent.mkdir(parents=True,exist_ok=True)
 req=urllib.request.Request(url,headers={'User-Agent':'Jax-Family-EP04-Pinned-Source'})
 with urllib.request.urlopen(req,timeout=90) as r: d=r.read((size or 30*1024*1024)+1)
 if size is not None and len(d)!=size:raise RuntimeError(f'Input size mismatch: {path.name}')
 if mode=='git': actual=hashlib.sha1(f'blob {len(d)}\0'.encode()+d).hexdigest()
 else:actual=hashlib.sha256(d).hexdigest()
 if actual!=hexsum:raise RuntimeError(f'Input hash mismatch: {path.name}')
 path.write_bytes(d)
def main():
 p=argparse.ArgumentParser();p.add_argument('workspace',type=Path);p.add_argument('--blender',default='blender');p.add_argument('--stage',choices=('v11','v12'),default='v11');p.add_argument('--authoring-only',action='store_true')
 a=p.parse_args();w=a.workspace.resolve();w.mkdir(mode=0o700,parents=True,exist_ok=False)
 if not a.authoring_only:
  assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_RUN_ID') and os.environ.get('GITHUB_REPOSITORY')=='18032010thanh-stack/jaxstory'
 jobs=[]
 for n,h in COMMON_FILES.items():jobs.append((REPO+CENTRAL+'/'+COMMON+n,w/'common-recipe'/n,h,'git'))
 for d in json.loads((HERE/'actor-stage-inputs.json').read_text()):jobs.append((d['url'],w/'stage'/d['path'],d['verified'],'git',d['bytes']))
 for name,d in json.loads((HERE/'prop_sources.json').read_text()).items():jobs.append((d['url'],w/'props'/(name+'.glb'),d['sha256'],'sha256',d['bytes']))
 solver=w/'private-tank-plant-solver.py'
 jobs.append((REPO+'b4cb036572b96b840bb7bb04b553ddd0688717d7/production-assets/source/slipper-s07-h/payload/audit/tank_plant_solver.py',solver,'179c99d416e87275404e777719cdb90b0ad5b99b2afde413b7bb0542d4b5946a','sha256',6220))
 with ThreadPoolExecutor(5) as pool:list(pool.map(lambda q:fetch(*q),jobs))
 os.environ['TOYS_TANK_PLANT_SOLVER']=str(solver)
 r=w/'private-redhead'
 subprocess.run([sys.executable,str(w/'common-recipe/prepare_redhead.py'),str(r),'--blender',a.blender],check=True)
 def blender(script,*argv):
  subprocess.run([a.blender,'-b','-t','4','--disable-autoexec','--python-exit-code','1','--python',str(HERE/script),'--',*map(str,argv)],check=True)
 d=w/'private-approved-dad'
 subprocess.run([sys.executable,str(HERE/'prepare_dad_approved.py'),str(d),str(r/'Misc'),'--blender',a.blender],check=True)
 dar=d/'DadTank_JaxFamily_ApprovedSlipperE.blend'
 native=w/'native.blend';os.environ['TOYS_DONOR_SNAPSHOT']=str(w/'neutral-cast-private.blend');blender('build_toys.py',w/'stage',r/'Redhead_JaxFamily_Donor.blend',dar,r/'Misc',w/'props',a.stage,native)
 assert native.is_file()
 print('EP04 assembly completed without rendering; native remains private.')
if __name__=='__main__':main()
