"""Index reusable assets by plain English names, preserving IDs across moves.

  python studio/catalog.py find tap
  python studio/catalog.py resolve tap_channel
  python studio/catalog.py rename tap_channel tap_subscribe
  python studio/catalog.py check
"""
from pathlib import Path
import argparse,ast,json,uuid,re
ROOT=Path(__file__).resolve().parents[1]
LIB=ROOT/'studio'/'library'
CAT=LIB/'catalog'
def entries():
 for p in sorted(CAT.glob('*/*.json')):
  yield p,json.loads(p.read_text())
def lookup(name):
 matches=[(p,r) for p,r in entries() if name in (p.stem,r['id'],*r.get('aliases',[]))]
 if len(matches)!=1:raise KeyError('Expected one entry for '+name)
 return matches[0]
def store(p,r):
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(r,indent=2)+'\n')
def add(kind,name,src,symbol,episode,frames,notes):
 if any(p.stem==name or name in r.get('aliases',[]) for p,r in entries()):return
 p=CAT/kind/(name+'.json')
 store(p,dict(id=str(uuid.uuid4()),source=src,entry=symbol,episode=episode,frames=frames,notes=notes))
def validate():
 names=set();ids=set()
 for p,r in entries():
  assert re.fullmatch('[a-z0-9_]+',p.stem),p
  assert r['id'] not in ids
  ids.add(r['id']);uuid.UUID(r['id'])
  for n in [p.stem]+r.get('aliases',[]):
   assert n not in names
   names.add(n)
  source=ROOT/r['source']
  assert source.is_file(),source
  if source.suffix=='.py':
   functions={n.name for n in ast.parse(source.read_text()).body if isinstance(n,ast.FunctionDef)}
   assert r['entry'] in functions,r
  assert re.fullmatch('EP[0-9]+',r['episode'])
  version='v'+str(r['version']) if 'version' in r else ''
  meta=json.loads((ROOT/'studio/episodes'/(r['episode'].lower()+version+'.json')).read_text())
  assert all(0<=f<meta['frame_count'] for f in r['frames'])
  if 'clip' in r:
   assert (ROOT/r['preview']).is_file() and (ROOT/r['data']).is_file()
   assert r['clip'] in (p.stem,*r.get('aliases',[]))
 print('Verified',len(ids),'catalog IDs and source references.')
def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('action',choices=['find','check','resolve','rename'])
 parser.add_argument('name',nargs='?',default='')
 parser.add_argument('new_name',nargs='?')
 a=parser.parse_args()
 if a.action=='check':validate()
 elif a.action=='find':
  for p,r in entries():
   if a.name.lower().replace(' ','_') in (p.stem+' '+p.parent.name+' '+r['notes']+' '+r.get('performer','')+' '+' '.join(r.get('aliases',[]))).lower().replace(' ','_'):
    print(p.stem,'-',r['notes'])
 elif a.action=='resolve':
  p,r=lookup(a.name);print(p.stem,r['source'],r['entry'],r['frames'])
  if 'clip' in r:print('play('+repr(r['clip'])+', seconds)',r['performer'],r['frame_count'],'frames',r['preview'])
 else:
  p,r=lookup(a.name)
  assert a.new_name and re.fullmatch('[a-z0-9_]+',a.new_name)
  assert not any(a.new_name in [q.stem,*d.get('aliases',[])] for q,d in entries())
  r.setdefault('aliases',[]).append(p.stem)
  target=p.with_name(a.new_name+'.json')
  p.rename(target);store(target,r);validate()
if __name__=='__main__':main()
