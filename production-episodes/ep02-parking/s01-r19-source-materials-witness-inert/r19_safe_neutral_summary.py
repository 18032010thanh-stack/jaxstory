"""Provider-only independent current same-runtime neutral proof, public-safe JSON only.
Neither a target hash substitution nor an actual witness/stage approval.
"""
import hashlib,json,os,shutil,sys
from pathlib import Path
from PIL import __version__ as pillow
target,neutral,out=map(Path,sys.argv[1:])
assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REPOSITORY')=='18032010thanh-stack/jaxstory'
assert target.resolve()!=neutral.resolve()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
d=json.loads((neutral/'donor.json').read_text())
n=json.loads((target/'native.json').read_text())
assert d['method']==n['method']=='actual-loaded-blender-style-v1'
assert d['frame_range']==[0,0] and n['frame_range']==[0,146]
assert d['native_sha256']==sha(neutral/'Authorized_Cast_Only.blend')
assert n['native_sha256']==sha(target/'Parking_R19_Stock1080_Witness.blend') and d['native_sha256']!=n['native_sha256']
roles={'Redhead','DadTank','BabySister','KarenDriver'}
assert set(d['actor_identities'])==set(n['actor_identities'])==roles
checked={role:sorted(d['actor_identities'][role]) for role in sorted(roles)}
diff={role:{name:[d['actor_identities'][role].get(name),n['actor_identities'][role].get(name)]
             for name in sorted(set(d['actor_identities'][role])|set(n['actor_identities'][role]))
             if d['actor_identities'][role].get(name)!=n['actor_identities'][role].get(name)}
      for role in sorted(roles)}
mismatch={k:v for k,v in diff.items() if v}
r={'schema':1,'method':'independent canonical cast, rebuilt truly unposed before episode action from separately rehydrated exact original inputs; stock one ordinal',
   'status':'HOLD_ACTOR_IDENTITY_MISMATCH' if mismatch else 'EXACT_DONOR_NUMERIC_MATCH_INDEPENDENT_QA_PENDING',
   'run_id':int(os.environ['GITHUB_RUN_ID']),'run_attempt':int(os.environ['GITHUB_RUN_ATTEMPT']),
   'workflow_commit':os.environ['GITHUB_SHA'],'pillow':pillow,'source_actor_construction':['approved Redhead', 'owner-approved Slipper Cast-E Dad', 'pinned R6 BabySister', 'pinned R6 KarenDriver'],
   'common_cast_pin':'3cae1d3ccaf444e69d6f0fa5a22933d5932502b9','approved_dad_bundle_sha256':'a504aaaf6cab73ec20d24e2098957a73d7c6530f6267594f62f31a4a08f3b666',
   'neutral_native_sha256':d['native_sha256'],'donor_sha256':sha(neutral/'donor.json'),
   'production_native_sha256':n['native_sha256'],'production_snapshot_sha256':sha(target/'native.json'),
   'matched_identity_fields':checked,'mismatched_fields':mismatch}
out.mkdir(exist_ok=True)
shutil.copyfile(neutral/'donor.json',out/'donor.json')
(out/'donor-provenance.json').write_text(json.dumps(r,indent=2)+'\n')
# The same genuine independently rebuilt provider bytes are also an actual
# immutable manual evidence dependency. Do not prewrite donor.json: the
# separately authorized eight-file gate must publish and bind those bytes.
assert 'donor-provenance.json' in json.loads((target/'spec.json').read_text())['dependencies']
locked_prov=target/'donor-provenance.json'
assert not locked_prov.exists() and not locked_prov.is_symlink()
shutil.copyfile(out/'donor-provenance.json',locked_prov)
assert sha(locked_prov)==sha(out/'donor-provenance.json')
# Fail closed before the live 840s review if any known actual numeric evidence
# is absent from the immutable job slots or differs from uploaded readback.
# donor.json is a pending central gate file: actual fresh neutral bytes verified
# here and later accepted only by Root/A5 exact eight-file decision.
expected=('native.json','donor.json','donor-provenance.json','r15-actual-world-ground.json','r14-occupancy-full-sweep.json','r15-authored-motion.json','r15-authoring-source-admission.json','r19-actual-stock1080-opto-numerics.json','r19-full1080-current-front-face.json','r19-current-material-world-probe.json','r19-current-source-style-binding.json','r19-source-materials-native-proof.json','r19_source_materials_recipe.json','r19-accepted-local-native-basis.json','r19-full1080-native-basis.json','s01-face-preflight.json','s01-targeted-physical.json')
deps=set(json.loads((target/'spec.json').read_text())['dependencies'])
assert set(expected)<=deps, sorted(set(expected)-deps)
refs={}
for name in expected:
    p=out/name if name=='donor.json' else target/name
    assert p.is_file() and not p.is_symlink(),name
    if name=='native.json':
        import gzip
        assert p.read_bytes()==gzip.decompress((out/'native-numeric.json.gz').read_bytes())
    elif name!='donor.json':assert sha(p)==sha(out/name),name
    refs[name]={'path':name,'sha256':sha(p),'central_gate_file_pending':name=='donor.json'}
(out/'manual-proof-inventory.json').write_text(json.dumps({'schema':1,'locked_current_expected_manual_proof_refs':refs,'actual_pending_central_donor_bytes_sha256':sha(out/'donor.json'),'no_gate_or_visual_approval':True},indent=2)+'\n')
print('Actual current manual proof lock coverage',len(refs),'exact named dependencies, same byte readback',flush=True)
print('Independent neutral exact comparison',r['status'],sum(len(x) for x in checked.values()),flush=True)
# GitHub uploads evidence even on mismatch; independent review gate will not
# begin and no pixels render if this record legitimately identifies a mismatch.
