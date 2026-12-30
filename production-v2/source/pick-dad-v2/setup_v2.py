"""Assemble a clean editable V2 workspace from the pinned local V1 checkout.
Network-free. Original MISC face files are local-only and not copied here.
"""
from pathlib import Path
import argparse,json,shutil,hashlib,subprocess,sys
def digest(f): return hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
D=Path(__file__).resolve().parent
P=argparse.ArgumentParser();P.add_argument('--v1-checkout',type=Path,required=True);P.add_argument('--workspace',type=Path,required=True)
a=P.parse_args(); w=a.workspace.resolve(); s=a.v1_checkout.resolve()
if w.exists() and any(w.iterdir()):raise SystemExit('Choose a fresh empty workspace; no existing work will be overwritten.')
bind=json.loads((D/'SOURCE_BINDINGS.json').read_text())
if (s/'.git').exists():
 actual=subprocess.check_output(['git','-C',str(s),'rev-parse','HEAD'],text=True).strip()
 if actual!=bind['project_v1_commit']: raise SystemExit(f'Wrong V1 checkout commit: {actual}')
for key,d in bind['transport_dependencies'].items():
 f=s/key
 if not f.is_file() or digest(f)!=d:raise SystemExit(f'Wrong/missing pinned V1 dependency: {key}')
for key,d in bind['transport_dependencies'].items():
 n=w/'hydrated'/key;n.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(s/key,n)
base=w/'hydrated'/'production-assets'/'source'
for pkg,groups in bind['restore_groups'].items():
 for group in groups:
  subprocess.run([sys.executable,'scripts/restore_transport.py','--group',group,'--output','.'],cwd=base/pkg,check=True)
for key,d in bind['native_source_hashes'].items():
 f=base/key
 assert digest(f)==d,key
wd=w/'delivery';wd.mkdir(parents=True,exist_ok=True)
for name in bind['portable_recipe_files']:
 f=D/name
 if f.resolve()!=(wd/name).resolve():shutil.copy2(f,wd/name)
print('Pick Dad V2 pinned public-safe inputs verified and editable source expanded; authorized local MISC is still required for facial render.')
