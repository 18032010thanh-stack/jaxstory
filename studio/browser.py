"""Build a self-contained catalog that also works offline, without a web server."""
from pathlib import Path
from base64 import b64encode
import json
import mimetypes
import catalog
import registry

def export(path):
    entries=list(catalog.entries())
    usage=registry.usage(entries)
    series=json.loads((catalog.ROOT/'studio/series.json').read_text())
    rejected={cut.split()[0].lower() for cut in series['rejected_cuts'] if cut.endswith(' V1')}
    rows=[]
    for p,r in entries:
        row=dict(r,name=p.stem,category=p.parent.name,uses=usage[r['id']])
        if r.get('episode','') and r['episode'].lower() in rejected and r.get('version',1)==1:
            row['historical']=True
        for u in row['uses']:
            if u['episode'] in rejected:
                u['rejected']=True
        if 'preview' in r:
            pic=catalog.ROOT/r['preview']
            row['image']='data:'+mimetypes.guess_type(pic)[0]+';base64,'+b64encode(pic.read_bytes()).decode()
        rows.append(row)
    rows.sort(key=lambda r:(r.get('appearance')!='approved', 'image' not in r,r['category'],r['name']))
    html=Path(__file__).with_name('browser.html').read_text()
    data=json.dumps(rows,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(html.replace('/* ASSETS */ []',data))
    print(f'{len(rows)} assets, {sum("image" in r for r in rows)} previews in {path}')
