from pathlib import Path
import hashlib,json,subprocess,concurrent.futures
def fetch(item):
    path,(url,checksum)=item
    assert url.startswith('https://dl.polyhaven.org/file/ph-assets/')
    p=Path(path)
    assert not p.is_absolute() and '..' not in p.parts
    p.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run(['curl','-fsSL','--retry','3','--max-time','45','-A','JaxStudio/1.0',url,'-o',path],check=True)
    assert hashlib.md5(p.read_bytes()).hexdigest()==checksum,path
with concurrent.futures.ThreadPoolExecutor(5) as pool:
    list(pool.map(fetch,json.load(open('sources.json')).items()))
