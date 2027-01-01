"""Rebuild the opening on an ephemeral worker using its OWN cast receipts. No render/no auto-sign."""
import subprocess as sp,sys,os,json,argparse,hashlib
from pathlib import Path
def main():
 q=argparse.ArgumentParser();q.add_argument('--repo',type=Path,required=True);q.add_argument('--stage',type=Path,required=True);q.add_argument('--cast-stage',type=Path,required=True);q.add_argument('--blender',default='blender');a=q.parse_args();s=a.cast_stage.resolve(strict=True);work=a.stage.resolve();py=sys.executable;base=Path(__file__).resolve().parent;ind=json.loads((s/'cast-index.local.json').read_bytes());assert ind['source_pin']=='b4cb036572b96b840bb7bb04b553ddd0688717d7'
 actors={}
 for k in ('Dad','Redhead'):
  ref=ind['actors'][k];p=(s/ref['path']).resolve(strict=True);assert p.is_relative_to(s) and hashlib.sha256(p.read_bytes()).hexdigest()==ref['sha256'];actors[k]=p
 rr=s/'redhead/proof/actor-clean-reopen.json';dr=s/'Dad-receipt.json';assert dr.is_file() and rr.is_file()
 sp.run([py,str(base/'prepare_scene.py'),'--repo',str(a.repo),'--stage',str(work),'--dad-native',str(actors['Dad']),'--redhead-native',str(actors['Redhead']),'--blender',a.blender],check=True)
 sp.run([py,str(base/'collect_fresh.py'),'--repo',str(a.repo),'--stage',str(work),'--dad-receipt',str(dr),'--redhead-receipt',str(rr),'--blender',a.blender],check=True)
if __name__=='__main__':main()
