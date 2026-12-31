"""Only allow same accepted R14 evaluated visuals into fresh whole motion review."""
import hashlib,json,sys
from pathlib import Path
q=Path(sys.argv[1])
r=lambda f:json.loads((q/f).read_text())
p=r('r14-motion-basis.json');a=r('native.json');v=r('s01-face-preflight.json');ph=r('s01-targeted-physical.json');f=r('r14-occupancy-full-sweep.json')
assert p['schema']==1 and p['episode']=='ep02-parking' and p['scene']=='s01'
assert r('spec.json')['production_trial_kind']=='whole_s01_v11_motion'
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
def h(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False,ensure_ascii=False).encode()).hexdigest()
given={k:h(v) for k,v in a.items() if k not in {'native_sha256','inventory_sha256'}}
assert given==p['exact_evaluated_state_sections'],sorted(k for k in set(given)|set(p['exact_evaluated_state_sections']) if given.get(k)!=p['exact_evaluated_state_sections'].get(k))
assert a['frame_range']==[0,146] and a['native_sha256']==sha(q/'Parking_v11.blend')==v['native_sha256']==ph['native_sha256']
assert f['native_sha256']==sha(q/'Parking_full_v11.blend')
assert not v['issues'] and not f['crosswalk_static_geometry_pairs'] and not f['vehicle_right_bay_future_clearance_candidates']
record={'schema':1,'method':'all loaded evaluated fields and full frame motion exactly match witnessed R14; current raw native and inventory transport can differ',
 'basis_sha256':sha(q/'r14-motion-basis.json'),'accepted_r14_snapshot_sha256':p['old_accepted_actual_provider']['snapshot_sha256'],
 'actual_new_native_sha256':a['native_sha256'],'actual_new_snapshot_sha256':sha(q/'native.json'),
 'exact_evaluated_state_fields':given,'scope':[0,146],'approval_status':'PENDING_FRESH_INDEPENDENT_A5_AND_ROOT'}
(q/'r14-motion-equivalence.json').write_text(json.dumps(record,indent=2)+'\n')
print('Exact evaluated R14 equivalence; no old render/admission approval carried over.')
