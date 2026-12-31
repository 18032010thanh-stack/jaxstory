"""Known source calendar delta only; preserve exact other source states and true current evidence.
Old raw art index order already documented nondeterministic. No pixels or stage reuse."""
import copy
H='Calendar day-count physical top hinge'
L='Calendar actual hinged day-count paper leaf'
def cal(f):return 17<=int(f)<=36
def old_new_event_out(rows,key):
 q=[]
 for pair in rows:
  if H in (pair.get('a'),pair.get('b'),pair.get('actor_or_prop'),pair.get('other')) or L in (pair.get('a'),pair.get('b'),pair.get('actor_or_prop'),pair.get('other')):continue
  v=[x for x in pair[key]if not cal(x[0])]
  if v:q.append([pair.get('kind'),pair.get('a',pair.get('actor_or_prop')), pair.get('b',pair.get('other')),v])
 return sorted(q,key=lambda x:str(x[:3]))
def fixed_projection(N):
 q={}
 for f,frame in N['frames'].items():
  v=copy.deepcopy(frame['fixed']);v['prop_motion'].pop(H,None)
  if cal(f):
   # Native right arm local rotation only. Independent current same-run all-object freeze
   # establishes the exact other Redhead matrices/material/pose, not inferred from actor hash.
   v['cast'].pop('Redhead');v['actor_anchors']['Redhead'].pop('Redhead | Right Arm')
  q[f]=v
 return q
def diag_projection(N):
 q={}
 for f,v in N['diagnostics'].items():
  if cal(f):continue
  v=copy.deepcopy(v);v['camera_points'].pop(H,None);v['camera_points'].pop(L,None)
  v['intersection_candidates']=[p for p in v['intersection_candidates']if H not in p[:2]and L not in p[:2]]
  q[f]=v
 return q
def cine_projection(N):
 return {f:{k:v for k,v in q.items()if k!='set_structure' and(not cal(f)or k!='rays')}for f,q in N['cinematic'].items()}
def semantic_projection(N,S,O,A,V,C,Lv,G,W,Hfunc,content):
 return {'actor_identities':Hfunc(N['actor_identities']),'fixed_original_outside_arm_delta':Hfunc(fixed_projection(N)),'actual_diagnostics_outside_calendar':Hfunc(diag_projection(N)),'actual_cinematic_outside_page_rays':Hfunc(cine_projection(N)),
  'source_camera_render_mapping':Hfunc(N['camera_render_mapping']),'all164_shade_light_exact_state_hashes':Hfunc(S['actual_current_light_state_hashes']),'actual112_source_optics':Hfunc(content(O)),
  'active_physical_outside_calendar':Hfunc(old_new_event_out(A['pairs'],'frames')),'official_visible_outside_calendar':Hfunc(old_new_event_out(V['pairs'],'active')),
  'official_hidden_outside_calendar':Hfunc(old_new_event_out(V['pairs'],'hidden')),'actual_custody':Hfunc(content(C)),'live_face':Hfunc(content(Lv)),'true_ground':Hfunc(content(G)),'wrap_semantic':Hfunc(W)}
