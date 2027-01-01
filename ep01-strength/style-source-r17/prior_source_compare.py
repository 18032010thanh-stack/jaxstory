"""Freeze genuine previous R16 donor and compare newly authorized source look only, without a render."""
import sys,os,json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'s01-r16-motion-groups'))
import group_prepare as old
PLAN=old.read(HERE.parent/'s01-r16-motion-groups'/'group-plan.json')
def need(x,m):
 if not x:raise ValueError(m)
def h(p):return old.h(p)
def r(p):return old.read(p)
def w(p,d):assert not p.exists();p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def archive(path,download=False):return old.prior(path,PLAN,download)
def freeze(job,path):
 prior,oldnative=archive(path,True);fresh=r(job/'fresh-donor.json');canon=json.loads(prior['donor.json'])
 need(fresh['actor_identities']==canon['actor_identities']==oldnative['actor_identities'],'fresh independent current neutral differs from prior actual canonical donor')
 old.exact_write(job/'donor.json',prior['donor.json'])
 print('Fresh independent current neutral exact48 authentic prior donor fields; old actual bytes frozen only after match')
def check(job,path):
 prior,on=archive(path);n=r(job/'native.json');pal=r(job/'owner-palette-proof.json');a=pal['applied']
 need(n['frame_range']==[0,148] and n['native_sha256']==h(job/'Strength_V11_WORKING.blend'),'current native scope differs')
 need(n['actor_identities']==on['actor_identities']==r(job/'fresh-donor.json')['actor_identities']==r(job/'donor.json')['actor_identities'],'protected actual cast changed')
 need(h(job/'donor.json')==PLAN['canonical_actual_r16_provider']['canonical_donor_sha256'] and (job/'contract.json').read_bytes()==prior['contract.json'],'actual common full source story/roles/canonical source contract changed')
 for k in ('roles','prop_anchors','cameras','camera_render_mapping','resolution','blender_first_frame','fps','engine'):
  need(n[k]==on[k],'source fixed mapping differs '+k)
 allowed=set(a['authored_source_surface_materials'])|set(a['source_key_fill_lighting']);lamp=a['source_practical']['object']
 union=set();counts={}
 for i in range(149):
  k=str(i)
  need(n['frames'][k]['fixed']==on['frames'][k]['fixed'] and n['diagnostics'][k]==on['diagnostics'][k] and n['cinematic'][k]==on['cinematic'][k],'actual prior source fixed pose/physical/camera differs at '+k)
  oa=on['frames'][k]['art'];na=n['frames'][k]['art'];need(set(na)==set(oa)|{lamp},'non-source new geometry or missing set object')
  changed={x for x in oa if oa[x]!=na[x]}
  need(changed<=allowed,'unapproved material/light change at '+k+': '+str(sorted(changed-allowed)))
  union|=changed;counts[k]=len(changed)
 need({'Family mint living room floor','Kitchen stone service counter','Fridge deeply shaded rear liner'}<=union,'actual source textures/liner not changed')
 oldv=json.loads(prior['actual-candidate-visibility.json']);newv=r(job/'actual-candidate-visibility.json')
 need(newv['native_sha256']==n['native_sha256']and newv['input_numeric_sha256']==h(job/'native.json') and newv['rows']==oldv['rows'],'actual source occupancy/physical candidates changed')
 special={}
 for name,key in old.SPECIAL.items():
  if name in ('owner-palette-proof.json','preview-raster-contract.json'):continue
  c=r(job/name);p0=json.loads(prior[name])
  need(c.pop(key)==n['native_sha256'] and p0.pop(key)==on['native_sha256'],'fresh actual physical binding differs '+name)
  # Two specialized native reports deliberately include the SIX source room lamps.
  # Accept only those exact separately authored actual light fields, never ignore source geometry or physical rows.
  if name=='source-cues-native-review.json':
   before=p0.pop('kitchen_lights');after=c.pop('kitchen_lights')
   need(set(before)==set(after)=={'Morning kitchen key','Morning kitchen fill'} and all(abs(after[x]-a['source_key_fill_lighting'][x]['after'][1])<1e-4 and abs(before[x]-a['source_key_fill_lighting'][x]['before'][1])<1e-4 for x in before),'actual kitchen light energies differ from source-specific authored target')
  elif name=='ceiling-source-cues.json':
   for room in c['enclosures']:
    new=c['enclosures'][room].pop('actor_cavity_lamps_inside');oldroom=p0['enclosures'][room].pop('actor_cavity_lamps_inside')
    od={x['name']:x for x in oldroom};nd={x['name']:x for x in new}
    need(set(od)==set(nd) and len(nd)==2,'actual scoped source lamps missing')
    for x,y in nd.items():
     q=a['source_key_fill_lighting'][x];u=q['after'];v=q['before'];op=od[x]['point']
     expected=[op[i]+u[0][i]-v[0][i]for i in range(3)]
     need(abs(y['energy']-u[1])<1e-4 and abs(y['size']-u[2])<1e-4 and max(abs(a-b)for a,b in zip(y['point'],expected))<1e-4,'actual source cavity light differs from approved source position '+x)
  need(c==p0,'actual directly re-evaluated causal/physical source report differs '+name)
  special[name]=h(job/name)
 rr={'schema':1,'current_native_sha256':n['native_sha256'],'current_snapshot_sha256':h(job/'native.json'),'same_actual_r16_full_source_fixed_cinematic_diagnostics_visibility':149,'same_actual_current_protected_canonical_actor_fields':48,'fresh_independent_neutral_sha256':h(job/'fresh-donor.json'),'canonical_donor_sha256':h(job/'donor.json'),'common_source_contract_sha256':h(job/'contract.json'),'actual_current_source_environment_changed_names':sorted(union),'only_source_local_new_practical_light':lamp,'current_per_frame_changed_art_counts':counts,'actual_source_physical_reports_except_native_file_id_and_declared_source_lamps_exact':special,'current_palette_author_sha256':pal['author_proof_sha256'],'prior_actual_r16_snapshot_sha256':PLAN['canonical_actual_r16_provider']['raw_native_sha256'],'no_art_stage_approval':True}
 w(job/'source-look-art-delta.json',rr);return rr
if __name__=='__main__':
 mode,j,z=sys.argv[1:];j,z=Path(j).resolve(),Path(z).resolve()
 assert os.getenv('GITHUB_ACTIONS')=='true' and os.getenv('GITHUB_JOB')=='ep01-strength-r17-style'
 if mode=='freeze':freeze(j,z)
 else:raise ValueError('independent preflight only')
