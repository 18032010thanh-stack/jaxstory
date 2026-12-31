"""Reopen the exact provider-built native and check active state of every actual candidate.
The producer must never label candidates harmless automatically. This is numeric evidence.
"""
import bpy as b,sys,json,hashlib,collections
from pathlib import Path
root=Path(sys.argv[sys.argv.index('--')+1]).resolve()
native=Path(b.data.filepath).resolve();p=root/'native-evidence.json'
spec=json.loads((root/'spec.json').read_text());d=json.loads(p.read_text())
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
assert native==root/spec['native_blend'] and d['native_sha256']==sha(native)
assert d['frame_range']==spec['output_ordinals']
S=b.context.scene;records=collections.defaultdict(lambda:{'active':[],'hidden':[]})
start,end=spec['output_ordinals'];first=spec['blender_first_frame']
for n in range(start,end+1):
 S.frame_set(first+n-start);g=b.context.evaluated_depsgraph_get()
 for x,y,count in d['diagnostics'][str(n)]['intersection_candidates']:
  a=S.objects[x].evaluated_get(g);c=S.objects[y].evaluated_get(g)
  detail={'ordinal':n,'pairs':count,'actor_hidden':bool(a.hide_render),'art_hidden':bool(c.hide_render)}
  records[(x,y)]['hidden' if a.hide_render or c.hide_render else 'active'].append(detail)
pairs=[{'actor':a,'art':c,**z} for (a,c),z in sorted(records.items())]
o={'schema':1,'method':'actual-provider-loaded-native-render-visibility','native_sha256':d['native_sha256'],
   'native_evidence_sha256':sha(p),'frame_range':[start,end],'pairs':pairs,
   'active_pair_count':sum(bool(q['active']) for q in pairs),'hidden_only_pair_count':sum(not q['active'] for q in pairs)}
(root/'provider-candidate-visibility.json').write_text(json.dumps(o,indent=2)+'\n')
print('Actual provider active candidate pairs:',o['active_pair_count'],'hidden-only:',o['hidden_only_pair_count'],flush=True)
