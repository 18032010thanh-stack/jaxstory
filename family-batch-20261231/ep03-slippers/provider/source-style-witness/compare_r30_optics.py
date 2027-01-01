"""Verify all current source optical semantics, separating only the explicitly owner-changed calendar light cue data.
Actual source rays, camera, face/custody, props, floor and readability remain strict. No pixels/approval.
"""
import hashlib,json,copy
from pathlib import Path
def H(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def compare(job):
 oldp=job/'r29-control-actual-visual-rays.json';newp=job/'actual-visual-rays.json'
 a=job/'r30-style-author.json';l=job/'r30-style-loaded.json';cp=job/'r29-control-phone-resolution-proof.json'
 x,y,author,loaded,control=[json.loads(p.read_text())for p in (oldp,newp,a,l,cp)]
 assert x['native_sha256']==control['actual_phone_native_sha256'] and y['native_sha256']==loaded['actual_current_native_sha256']
 assert loaded['actual_author_sha256']==sha(a) and author['actual_before164_light_data']!=author['actual_after164_light_data']
 expected=[*range(17),*range(37,102),*range(134,164)]
 assert not x['issues']and not y['issues']and [v['ordinal']for v in x['observations']]==expected==[v['ordinal']for v in y['observations']]
 assert x['baseline_diagnostic_only'] is False and y['baseline_diagnostic_only'] is False
 assert {k:v for k,v in x.items()if k not in ('native_sha256','observations')}=={k:v for k,v in y.items()if k not in ('native_sha256','observations')}
 oldclean=[];newclean=[];changed=[]
 for u,v in zip(x['observations'],y['observations']):
  f=u['ordinal'];assert f==v['ordinal'] and set(u)==set(v)
  diff=[k for k in u if u[k]!=v[k]]
  if 134<=f<=163:
   assert diff==['actual_original_light_energies'],('current calendar nonlight optics changed or requested cue absent',f,diff)
   assert u['shot']==v['shot']=='source_calendar_isolation'
   assert u['actual_original_light_energies']=={n:o['energy']for n,o in author['actual_before164_light_data'][str(f)].items()}
   assert v['actual_original_light_energies']=={n:o['energy']for n,o in author['actual_after164_light_data'][str(f)].items()}
   assert len(u['actual_original_light_energies'])==len(v['actual_original_light_energies'])==6
   changed.append({'ordinal':f,'changed_keys':diff,'actual_old_control_energies':u['actual_original_light_energies'],'actual_current_owner_style_energies':v['actual_original_light_energies']})
   oldclean.append({k:w for k,w in u.items()if k!='actual_original_light_energies'})
   newclean.append({k:w for k,w in v.items()if k!='actual_original_light_energies'})
  else:
   assert not diff and 'actual_original_light_energies'not in u,('current source visibility or causal optical row changed',f,diff)
   oldclean.append(u);newclean.append(v)
 assert oldclean==newclean and len(changed)==30
 result={'status':'PASS actual current source optics exactly preserved outside explicit changed calendar light data; no visual approval','actual_historical_control_native_sha256':x['native_sha256'],'actual_current_native_sha256':y['native_sha256'],'actual_old_control_raw_sha256':sha(oldp),'actual_current_raw_optic_sha256':sha(newp),'actual_current_author_sha256':sha(a),'actual_current_loaded_sha256':sha(l),'actual_old_control_full_optic_semantic_sha256':H({k:v for k,v in x.items()if k!='native_sha256'}),'actual_current_full_optic_semantic_sha256':H({k:v for k,v in y.items()if k!='native_sha256'}),'actual_current_and_control_nonlight_optic_sha256':H(newclean),'actual_all112_current_source_visibility_nonlight_exact':True,'actual_current_and_control_all112_readability_issues_zero':True,'actual_current_30_calendar_source_light_dicts_exact_author_before_after':True,'explicit_changed_calendar_light_rows':changed,'no_pixel_or_stage_claim':True}
 return result,x
if __name__=='__main__':
 import sys
 p,out=map(Path,sys.argv[1:]);r,_=compare(p);assert not out.exists();out.write_text(json.dumps(r,indent=2)+'\n')
 print('Actual whole112 old control and current source optical/ray fields exact, 30 explicit light dictionaries each actual author before/after; no visual claim',flush=True)
