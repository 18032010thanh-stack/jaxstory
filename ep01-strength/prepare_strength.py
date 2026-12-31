"""Rehydrate this episode's authorized transient inputs. Never renders.
The public GitHub artifact list must omit everything below native/ or prep/.
"""
import argparse,hashlib,json,os,shutil,subprocess,sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE=Path(__file__).resolve().parent
REPO='18032010thanh-stack/jaxstory'
TANK_PIN='80a4d152e7f34c38513b5b0d8279552b41dc468f'
TANK_SHA='185881115e4cac44fa2794e9909e5bda55c524f5e305a97e29e34d4876a322b4'
# Rear-corrected code revision; rendering gate still requires fresh review receipt.
REDHEAD='3cae1d3ccaf444e69d6f0fa5a22933d5932502b9'
CAST_PATH='batch/common_cast'
NODE_FILES=('README.md','extract_redhead.py','inputs.json','prepare_redhead.py','rear_wardrobe_redhead.py','rear-regression.json')
NODE_BLOB=('2339a42f29e54f15c4e445fc1a11030a8e9fb65c','46252e7bef1265f5237933c46d3853a80e3ecfe9','8dd8ead2baceb9ca7623ba842a3ea980d93d0e54','96edabbbadf5ce1b888195e0f7e15f43d0c66056','95306156501a7a21225a8302151c0ed5bb295fe8','ec02e587ecd603be1149dd12f28fde9cf2403f0b')
def req(stuff):
    url,dst,expected,mode,cap=stuff
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Jax-Family-Episode-Asset-Prep'}),timeout=75) as o:
        data=o.read(cap+1)
    if len(data)>cap:raise RuntimeError("input too large "+dst.name)
    actual=hashlib.sha256(data).hexdigest() if mode=='sha256' else hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()
    if actual!=expected:raise RuntimeError("input failed exact digest "+dst.name)
    dst.write_bytes(data)
p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--blender',default='blender')
a=p.parse_args()
out=a.root.resolve();out.mkdir(mode=0o700,parents=True)
cp=out/'prep'/'redhead-code';cp.mkdir(parents=True)
pp=out/'prep'/'props';pp.mkdir()
dst=out/'native';dst.mkdir()
(dst/'deps').mkdir()
download=f'https://raw.githubusercontent.com/{REPO}'
T=out/'prep'/'Dad-Tank-V2.blend'
fetches=[(f'{download}/{REDHEAD}/{CAST_PATH}/{n}',cp/n,h,'git-blob',32_000) for n,h in zip(NODE_FILES,NODE_BLOB)]
fetches+=[(f'{download}/{TANK_PIN}/lab/Dad-Tank-V2.blend',T,TANK_SHA,'sha256',15_000_000)]
manifest=json.loads((HERE/'prop-source-lock.json').read_text())
fetches.extend((v['download'],pp/(n+'.glb'),v['sha256'],'sha256',10_000_000) for n,v in manifest.items())
with ThreadPoolExecutor(max_workers=6) as ex:list(ex.map(req,fetches))
R=out/'prep'/'redhead-private'
subprocess.run([sys.executable,str(cp/'prepare_redhead.py'),str(R),'--blender',a.blender],check=True)
M=R/'Misc';D=dst/'deps'/'DadTank_JaxFamily_Donor.blend'
subprocess.run([a.blender,'-b','--disable-autoexec','--python-exit-code','2','--python',str(HERE/'extract_tank.py'),'--',str(T),str(M),str(D)],check=True)
V=dst/'Strength_V11_WORKING.blend'
subprocess.run([a.blender,'-b','--disable-autoexec',str(R/'Redhead_JaxFamily_Donor.blend'),'--threads','2','--python-exit-code','2','--python',str(HERE/'build_strength.py'),'--',str(D),str(M),str(pp),str(V),'--portable'],check=True)
print('Actual Blender native episode prepared; no render and no QA approval claimed.')
