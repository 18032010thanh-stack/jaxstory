"""Fail closed before an environment build. No network and no renderer required."""
from pathlib import Path
import json,hashlib,sys,copy
from urllib.parse import urlsplit

def require(ok,message):
    if not ok: raise ValueError(message)

def check(data,required,ready=False):
    require(required and set(required)<=set(data),'Missing comparison for '+str(set(required)-set(data)))
    for key,r in data.items():
        o=r['options']
        require(r['search'].strip() and len(r['reason'].strip())>=25,key+' needs a comparison')
        require(len({v['preview'] for v in o.values()})>=2,key+' needs two different previews')
        for c in o.values():
            require(c['author'] and c['name'] and c['license'] in ('CC0','CC BY','CC BY 4.0'),key+' license')
            for link in (c['preview'],c['url']):
                require(urlsplit(link).scheme=='https' and urlsplit(link).hostname,key+' source')
        n=r['choice']
        if n=='custom':
            require(set(r['rejections'])==set(o) and all(len(s.strip())>=16 for s in r['rejections'].values()),key+' needs rejection reasons')
            require(Path(r['builder']).is_file(),key+' missing builder')
            continue
        require(n in o,key+' invalid selection')
        c=o[n]
        p=Path(r['model'])
        require(not p.is_absolute() and '..' not in p.parts and n in str(p),key+' path')
        if c['license']!='CC0':
            credits=Path('../CREDITS.md').read_text()
            require(c['url'] in credits and c['author'] in credits and c['license']=='CC BY 4.0',key+' credit')
        if ready or p.suffix=='.glb':
            algo='sha256' if len(r['digest'])==64 else 'md5'
            require(hashlib.new(algo,p.read_bytes()).hexdigest()==r['digest'],key+' digest')
        else:require(json.load(open('sources.json'))[str(p)][1]==r['digest'],key+' manifest')

if __name__=='__main__':
    data=json.loads(Path('assets.json').read_text())
    required=sys.argv[1:]
    check(data,required)
    for error in ['missing','single','license','custom']:
        d=copy.deepcopy(data)
        r=d[required[0]]
        if error=='missing':del d[required[0]]
        if error=='single':r['options']=dict(list(r['options'].items())[:1])
        if error=='license':next(iter(r['options'].values()))['license']='NC'
        if error=='custom':r.update(choice='custom',rejections={})
        try:check(d,required)
        except ValueError:continue
        raise RuntimeError('negative test failed: '+error)
    print(len(data),'comparisons, 4 negative controls passed')
