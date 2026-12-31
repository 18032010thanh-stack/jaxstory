"""Strict missing-only full-resolution recovery. No 15Hz or cross-customer pictures can enter this process."""
import os,sys,subprocess as sp,json,math
from pathlib import Path as P
from recovery_plan import inventory
import production_hd as prod
root=prod.D;tmp=prod.T;repo=os.environ['GITHUB_REPOSITORY'];here=os.environ['GITHUB_RUN_ID'];sha=os.environ['GITHUB_SHA'];fixed=52871053559;fixedsha='3311b97d42cbec0b98486c8e02d81395e3d865db';args=json.loads((root/'ci/recovery-request.json').read_text())
def ao(run):return json.loads(prod.o(['gh','api',f'repos/{repo}/actions/runs/{run}']))
def artifacts(run):
 pages=json.loads(prod.o(['gh','api','--paginate','--slurp',f'repos/{repo}/actions/runs/{run}/artifacts?per_page=100']));return [z for p in pages for z in p['artifacts']]
def acfg():
 assert args['source_run']==fixed and args['source_sha']==fixedsha and args['variants'] and all(v in [1,2] for v in args['variants'])
 old=ao(fixed);assert old['head_sha']==fixedsha and old['head_branch']=='episode/20261231-tall-v1-v2' and old['status']=='completed' and old['path']=='.github/workflows/tall-20261231-production.yml',('source not terminated or not ours',old['status'])
 source=artifacts(fixed);ans=inventory(source,fixed,fixedsha);assert not ans['ambiguities'];return source,ans
def fetch(run,name,d):
 d.mkdir(exist_ok=True);prod.go(['gh','run','download',str(run),'-R',repo,'--name',name,'--dir',str(d)]);prod.go(['sha256sum','-c','checksums.txt'],cwd=d);return json.loads((d/'proof.json').read_text()),json.loads((d/'picture-frames.json').read_text())
def discover():
 source,ans=acfg();finished={z['name'] for z in source if not z.get('expired')};vs=[v for v in args['variants'] if f'Tall-TRUE-1080p60-V{v}-COMPLETE-SILENT-CANDIDATE' not in finished]
 need=[dict(v=z['v'],scene=z['scene'],missing=[i['k'] for i in z['missing']],keep=z['retained']) for z in ans['missing_groups'] if z['v'] in vs]
 with open(os.environ['GITHUB_OUTPUT'],'a') as w:
  w.write('any_missing='+str(bool(need)).lower()+'\n');w.write('any_assembly='+str(bool(vs)).lower()+'\n');w.write('jobs='+json.dumps(need or [dict(v=1,scene='A',missing=[],keep=[])],separators=(',',':'))+'\n');w.write('variants='+json.dumps(vs or [1],separators=(',',':'))+'\n')
 print('VERIFIED_EXISTING',len(ans['ready']),'MISSING_ONLY',need,'UNFINISHED_PROGRAMS',vs)
def preflight():
 source,ans=acfg();cfg=json.loads(os.environ['RECOVER_SCENE']);s=prod.s;v=prod.v;live=next(z for z in ans['missing_groups'] if z['scene']==s and z['v']==v);assert cfg['missing']==[q['k'] for q in live['missing']] and cfg['keep']==live['retained'];prod.prepare();state=json.loads((tmp/'native-edit.json').read_text());witness=[]
 for k in cfg['keep']:
  name=f'Tall-True60-{s}-V{v}-chunk{k}';folder=tmp/f'kept-{k}';proof,imgs=fetch(fixed,name,folder);assert proof['producer_run']==str(fixed) and proof['producer_sha']==fixedsha and proof['active_engine']=='BLENDER_EEVEE_NEXT' and proof['samples']==2 and proof['native_size']==[1080,1920] and proof['fps']==60
  a=k*120+1;hi=min(a+119,prod.length[s]);assert [i['native_frame'] for i in imgs]==list(range(a,hi+1))
  assert {key:q['categories'] for key,q in proof['canonical_source_roles'].items()}=={key:q['categories'] for key,q in state['semantics'].items()}
  # Two actual pixels/frames about the boundary of every kept packet, not a nominal same-host claim.
  for ix in (0,len(imgs)-1):
   i=imgs[ix];f=i['native_frame'];tag=i['exact_native_role'];md=tmp/f'overlap-{k}-{f}';md.mkdir();prod.bld(root/'code/motion_review.py',state['paths'][tag],{'EP_ENGINE':'BLENDER_EEVEE_NEXT','EP_PERCENT':'100','EP_SAMPLES':'2','EP_LOCK':'none','EP_STEP':'1','EP_START':str(f),'EP_END':str(f),'EP_OUTPUT':str(md)})
   got=prod.fq(['ffmpeg','-nostdin','-v','error','-i',str(md/'00000.png')]);assert got==[i['rgb_sha256']],('Do not merge incompatible runners',s,v,k,f,got,i['rgb_sha256']);witness.append(dict(k=k,native=f,prior=i['rgb_sha256'],current=got[0]))
 (tmp/'resume-overlap.json').write_text(json.dumps(dict(old_run=fixed,source_head=fixedsha,kept=cfg['keep'],missing=cfg['missing'],same_raster=witness),indent=1));print('MISSING_ONLY_GATE',s,v,len(witness))
def region(k):
 cfg=json.loads(os.environ['RECOVER_SCENE']);assert k in cfg['missing'];prod.chunk(k);folder=tmp/f'shard{k:02d}';fi=folder/'resume-overlap.json';fi.write_bytes((tmp/'resume-overlap.json').read_bytes());with_checks=folder/'checksums.txt';with_checks.write_text(with_checks.read_text()+prod.h(fi)+'  '+fi.name+'\n')
def assemble():
 _,ans=acfg();ready={(z['v'],z['scene'],z['k']) for z in ans['ready']};v=prod.v;table={}
 for s,n in prod.length.items():
  for k in range(math.ceil(n/120)):
   original=(v,s,k) in ready;table[f'{s}:{v}:{k}']={'run':str(fixed if original else here),'sha':fixedsha if original else sha}
 (tmp/'producer-map.json').write_text(json.dumps(table));os.environ['VERIFIED_RERUN_SOURCE_MAP']=str(tmp/'producer-map.json');prod.assemble()
if __name__=='__main__':
 action=sys.argv[1]
 if action=='discover':discover()
 elif action=='prepare':preflight()
 elif action=='chunk':region(int(sys.argv[2]))
 elif action=='assemble':assemble()
