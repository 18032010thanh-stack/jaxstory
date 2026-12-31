"""Select a pinned equivalent reader without altering any remote or active workflow."""
import hashlib,json,os,shutil,sys
from pathlib import Path
wanted,active_s,stock_s,manifest_s,out_s=sys.argv[1:]
assert wanted in {'verified-cache','stock'}
active,stock,manifest,out=map(Path,(active_s,stock_s,manifest_s,out_s))
assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('RUNNER_ENVIRONMENT')=='github-hosted'
assert os.environ.get('GITHUB_REPOSITORY')=='18032010thanh-stack/jaxstory'
assert os.environ.get('GITHUB_RUN_ID','').isdigit()
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=json.loads(manifest.read_text())
assert not active.is_symlink() and not stock.is_symlink()
assert h(stock)==d['official_stock_code_sha256']
detected=h(active)
if wanted=='verified-cache' and detected==d['verified_cache_code_sha256']:
    using='verified-cache-exact-full-parity'
else:
    # Stock fallback is the exact already-existing original code, not an
    # arbitrary third implementation or an approval substitution. This write
    # is the activated runner's own scratch checkout, never a remote Git write.
    shutil.copyfile(stock,active)
    assert h(active)==d['official_stock_code_sha256']
    using='stock-requested' if wanted=='stock' else 'stock-fallback-code-digest-mismatch'
out.write_text(json.dumps({'requested':wanted,'effective':using,'active_code_sha256':h(active),
                           'checkout_initial_code_sha256':detected,
                           'equivalence_manifest_sha256':h(manifest),
                           'source_commit':os.environ.get('GITHUB_SHA'),
                           'note':'Collector selection is not physical/camera/renderer approval.'},indent=2)+'\n')
print('Actual native reader:',using)
