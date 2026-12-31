"""Current exact official v1 manifest/path/profile preflight before numerical advertisement.
This does not create job.json, fake runner authorization, or replace actual init/style validation.
"""
import sys,hashlib,json
from pathlib import Path
sys.path.insert(0,str(Path('production-v1-system').resolve()))
import v1
def check(root,expected_pending,neutral_donor):
    root=Path(root).resolve()
    spec_file=v1.safe(root,'spec.json');spec=v1.read(spec_file)
    clock=v1.read(v1.safe(root,spec['source_clock']))
    a,b=v1.profile(spec,clock)
    # Identical pinned v1.init lock-names rule; each original input remains in the set.
    names=['spec.json',spec['source_clock'],spec['native_blend'],*spec['dependencies']]
    v1.must(len(set(names))==len(names) and all(n not in {'job.json','.run.lock'} and
              not n.startswith(('chunks/','staging/','review/')) for n in names),'invalid or duplicate immutable input path')
    v1.must(set(expected_pending)<=set(names),'independent review file missing immutable manifest')
    present={};pending={}
    for name in names:
        path=v1.safe(root,name)
        if name in expected_pending:
            v1.must(not path.exists(),'independent approval file not yet permitted or would be overwritten')
            pending[name]='exact immutable approved file pending separate A5+Root gate'
        else:
            present[name]=v1.digest(path)
    v1.must(names.count(spec['source_clock'])==1 and spec['source_clock'] in present,'primary source clock not exactly once in immutable input')
    v1.must(spec['native_blend'] in present,'current native not immutable')
    v1.must(spec['donor_snapshot'] in pending,'independent donor must be installed by approval gate')
    actual_neutral=v1.digest(Path(neutral_donor))
    return {'status':'ACTUAL_IMMUTABLE_INPUT_NAMES_PROFILE_AND_EXISTING_PATHS_PRECHECK_PASS; exact review files still pending independent gate; no init or image authorization',
          'actual_pinned_official_v1_py_sha256':v1.digest(Path(v1.__file__)),
          'actual_job_spec_sha256':present['spec.json'],'scope':[a,b],
          'immutable_input_name_count':len(names),'present_immutable_input_sha256':present,'pending_independent_review_names':pending,
          'primary_source_clock_path':spec['source_clock'],'primary_source_clock_sha256':present[spec['source_clock']],
          'actual_independent_neutral_snapshot_sha256':actual_neutral}
