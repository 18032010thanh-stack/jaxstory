"""Rehydrate this episode's authorized transient inputs. Never renders.
The public GitHub artifact list must omit everything below native/ or prep/.
"""
import argparse,hashlib,json,os,shutil,subprocess,sys,urllib.request
from urllib.error import HTTPError,URLError
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE=Path(__file__).resolve().parent
REPO='18032010thanh-stack/jaxstory'
DAD_CODE_REF='fab215a8b29ad0964e01d9b3727cef7dae5b00ac'
DAD_CODE_BLOBS={'prepare_dad_approved.py':'bf803c61da7281cccf07f89c77d78b7860ea4a9b',
                'extract_tank_approved.py':'6692b7119d66b12bbcd9ad2cdadcd6d3a525f705'}
# Rear-corrected code revision; rendering gate still requires fresh review receipt.
REDHEAD='3cae1d3ccaf444e69d6f0fa5a22933d5932502b9'
CAST_PATH='batch/common_cast'
NODE_FILES=('README.md','extract_redhead.py','inputs.json','prepare_redhead.py','rear_wardrobe_redhead.py','rear-regression.json')
NODE_BLOB=('2339a42f29e54f15c4e445fc1a11030a8e9fb65c','46252e7bef1265f5237933c46d3853a80e3ecfe9','8dd8ead2baceb9ca7623ba842a3ea980d93d0e54','96edabbbadf5ce1b888195e0f7e15f43d0c66056','95306156501a7a21225a8302151c0ed5bb295fe8','ec02e587ecd603be1149dd12f28fde9cf2403f0b')
def req(stuff):
    url,dst,expected,mode,cap=stuff
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Jax-Family-Episode-Asset-Prep'}),timeout=75) as o:
            data=o.read(cap+1)
    except HTTPError as e:
        raise RuntimeError(f'canonical pinned recipe unavailable: {dst.name} (HTTP {e.code})') from e
    except (URLError,TimeoutError) as e:
        raise RuntimeError(f'canonical pinned recipe unavailable: {dst.name} ({type(e).__name__})') from e
    if len(data)>cap:raise RuntimeError("input too large "+dst.name)
    actual=hashlib.sha256(data).hexdigest() if mode=='sha256' else hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()
    if actual!=expected:raise RuntimeError("input failed exact digest "+dst.name)
    dst.write_bytes(data)
p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--blender',default='blender');p.add_argument('--scene',default='full')
a=p.parse_args()
out=a.root.resolve();out.mkdir(mode=0o700,parents=True)
cp=out/'prep'/'redhead-code';cp.mkdir(parents=True)
dadc=out/'prep'/'approved-dad-code';dadc.mkdir()
pp=out/'prep'/'props';pp.mkdir()
dst=out/'native';dst.mkdir()
(dst/'deps').mkdir()
download=f'https://raw.githubusercontent.com/{REPO}'
fetches=[(f'{download}/{REDHEAD}/{CAST_PATH}/{n}',cp/n,h,'git-blob',32_000) for n,h in zip(NODE_FILES,NODE_BLOB)]
fetches.extend((f'{download}/{DAD_CODE_REF}/batch/ep04-toys/{name}',dadc/name,sha,'git-blob',16_000) for name,sha in DAD_CODE_BLOBS.items())
manifest=json.loads((HERE/'prop-source-lock.json').read_text())
assert set(manifest)=={'toothbrush','banana','soccer'}
# The same small licensed source bytes are checked into the authorized isolated
# episode branch. Do not depend on external anti-hotlink/rate-limit behavior; no
# different asset and no bypass of any remote access control. Protected cast
# material still comes only from its existing, independently pinned recipes.
vendor=HERE/'assets'/'redistributable'
for n,v in manifest.items():
    src=vendor/(n+'.glb')
    if src.relative_to(HERE).as_posix()!=v['checkout_path']:raise RuntimeError('unexpected pinned checkout path: '+src.name)
    if not src.is_file() or src.is_symlink():raise RuntimeError('missing exact licensed checkout asset: '+src.name)
    raw=src.read_bytes()
    if len(raw)!=v['checkout_byte_count'] or len(raw)>10_000_000 or not raw.startswith(b'glTF') or hashlib.sha256(raw).hexdigest()!=v['sha256']:
        raise RuntimeError('pinned licensed checkout asset failed exact bytes: '+src.name)
    (pp/src.name).write_bytes(raw)
    print('Verified exact licensed checkout asset',src.name,v['sha256'],flush=True)
with ThreadPoolExecutor(max_workers=6) as ex:list(ex.map(req,fetches))
R=out/'prep'/'redhead-private'
subprocess.run([sys.executable,str(cp/'prepare_redhead.py'),str(R),'--blender',a.blender],check=True)
M=R/'Misc';D=dst/'deps'/'DadTank_JaxFamily_ApprovedSlipperE.blend'
dad_private=out/'prep'/'approved-dad-materialized'
subprocess.run([sys.executable,str(dadc/'prepare_dad_approved.py'),str(dad_private),str(M),'--blender',a.blender],check=True)
shutil.copyfile(dad_private/D.name,D)
V=dst/'Strength_V11_WORKING.blend'
subprocess.run([a.blender,'-b','--disable-autoexec',str(R/'Redhead_JaxFamily_Donor.blend'),'--threads','2','--python-exit-code','2','--python',str(HERE/'build_strength.py'),'--',str(D),str(M),str(pp),str(V),'--portable','--act',a.scene,'--cast-neutral',str(dst/'cast-neutral.blend')],check=True)
print('Actual Blender native episode prepared; no render and no QA approval claimed.')
