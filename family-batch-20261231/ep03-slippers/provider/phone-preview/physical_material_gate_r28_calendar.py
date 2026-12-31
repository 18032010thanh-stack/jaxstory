"""Fail closed on any new actual active visible material collision. These narrow expected contact
ranges are source-semantic candidates for independent A5 disposition, not automatic scene approval."""
import json,sys,hashlib
from pathlib import Path
p,support,out=map(Path,sys.argv[1:]);d=json.loads(p.read_text());proof=json.loads(support.read_text());assert proof['ordinals']==list(range(164)) and not proof['issues'];support_count={q['ordinal']:q['actual_bvh_tangent_pairs'] for q in proof['rows']}
assert d['ordinals']==list(range(164))
def allowed(f,ranges):return any(a<=f<=z for a,z in ranges)
# Only actual owning/reaching canonical hand geometry vs its exact existing held parcel/ribbon.
# No torso/legs/head, structural contacts, different actor overlaps or generic arm allowance.
H={
 ('Redhead | Right Arm','Calendar actual hinged day-count paper leaf'):[(18,20),(22,23),(25,27),(31,33)], # Actual source hand advances and releases hinged small paper only.
 ('Grandma | Left Arm','Family hook table gift colored carton 2'):[(0,16)],
 ('Grandma | Right Arm','Family hook table gift colored carton 2'):[(0,16)],
 ('Mom | Left Arm','Family hook table gift colored carton 0'):[(0,16)],
 ('Mom | Left Arm','Blue exchange recipient gift wrapped carton'):[(118,133)],
 ('Mom | Left Arm','Blue exchange recipient gift satin tie on top'):[(118,133)],
 ('Redhead | Left Arm','Narrator gift softened red lid'):[(0,16),(37,61)],
 ('Redhead | Left Arm','Narrator gift carton actual red box'):[(0,16),(37,61)],
 ('Redhead | Right Arm','Narrator gift softened red lid'):[(0,16),(37,61)],
 ('Redhead | Right Arm','Narrator gift carton actual red box'):[(0,16),(37,61)],
 ('Redhead | Right Arm','Blue exchange recipient gift satin tie on top'):[(80,126)],
 ('Redhead | Right Arm','Blue exchange recipient gift satin tie front'):[(80,126)],
 ('Redhead | Right Arm','Blue exchange recipient gift wrapped carton'):[(80,126)],
 ('stranger | Left Arm','Blue exchange recipient gift satin tie front'):[(62,94)],
 ('stranger | Left Arm','Blue exchange recipient gift satin tie on top'):[(62,94)],
 ('stranger | Left Arm','Blue exchange recipient gift wrapped carton'):[(62,94)],
}
T={}
for i in range(3):
 for tail in ('colored carton ','gold vertical ribbon '):
  T[tuple(sorted(('Family wrapping table top',f'Family hook table gift {tail}{i}')))]=[(0,16),(37,61)]
for n in ('Narrator gift carton actual red box','Narrator gift gold ribbon front'):
 T[tuple(sorted(('Family wrapping table top',n)))]=[(0,163)]
T[tuple(sorted(('Mesh','CC0 original mailbox cap split from production mesh')))]=[(0,163)]
roll_pair=tuple(sorted(('Family wrapping table top','Cream patterned outer gift wrapping roll')))
T[roll_pair]=[(0,163)] # Only exact actual supported cylinder tangent; independent QA still required.
issues=[];review={}
for q in d['pairs']:
 kind=q['kind'];a=q['actor_or_prop'];z=q['other'];ranges=H.get((a,z)) if kind=='actor_art' else T.get(tuple(sorted((a,z)))) if kind=='distinct_prop_art' else None
 if kind=='same_prop_assembly':
  review['same_assembly_pair_types']=review.get('same_assembly_pair_types',0)+1;continue
 if kind=='distinct_prop_art' and tuple(sorted((a,z)))==roll_pair and any(support_count.get(f)!=n for f,n in q['frames']):
  issues.append({'kind':kind,'a':a,'b':z,'frames':q['frames'],'reason':'current actual supported roll BVH counts differ from specific support receipt'})
 elif ranges is None:
  issues.append({'kind':kind,'a':a,'b':z,'frames':q['frames'],'reason':'not explicitly source-semantic candidate; material HOLD pending producer correction'})
 elif any(not allowed(f,ranges) for f,n in q['frames']):
  issues.append({'kind':kind,'a':a,'b':z,'frames':[y for y in q['frames'] if not allowed(y[0],ranges)],'reason':'unexpected frame outside exact source contact window'})
 else:review[kind]=review.get(kind,0)+1
out.write_text(json.dumps({'status':'narrow source-contact regression gate only; independent A5 manual physical and actual video QA still required','active_diagnostic_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'actual_roll_support_sha256':hashlib.sha256(support.read_bytes()).hexdigest(),'pairs_for_independent_review':review,'unexpected_material_pairs':issues},indent=2)+'\n')
print('Narrow source-contact gate unexpected pair types',len(issues),'known candidates',review)
if issues:
 for x in issues:print(x)
 raise SystemExit(1)
