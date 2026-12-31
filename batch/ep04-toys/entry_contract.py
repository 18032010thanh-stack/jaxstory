"""Compiles the EP04 opening Jax Family contract from native/neutral evidence.
Requires genuine collector results and approved cast evidence; never approves physics.
"""
import hashlib,json,sys
from pathlib import Path
D=Path(sys.argv[1])
def read(x):return json.loads((D/x).read_text())
def ref(x):
 p=D/x
 assert p.is_file(),x
 return {'path':x,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def out(x,d):(D/x).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
native,donor,clock,story,props=map(read,('native-evidence.json','donor.json','source-clock.json','source-beats.json','prop_sources.json'))
assert native['method']==donor['method']=='actual-loaded-blender-style-v1'
assert native['frame_range']==[0,219]
assert set(native['actor_identities'])==set(donor['actor_identities'])
diff={a:[k for k,v in h.items() if donor['actor_identities'][a][k]!=v] for a,h in native['actor_identities'].items()}
if any(diff.values()):raise SystemExit('Protected cast donor evidence differs: '+str(diff))
actors={
 'Redhead':('son','source-old-black-haired-older-brother','older_black_hair_son','older narrator brother','Doorway witness at opening, grades Dad in playroom, discovers street and concludes visual callback','Owner-directed canonical recast based on the consistent older son narration and relationship, retains his actions and reaction order.','TCH-REDHEAD corrected shared 53000847590'),
 'DadTank':('dad','source-muscular-father','muscular_dad','muscular father and perpetual tester','Doorway, hallway, playroom and lawn; adult with native auburn Pal','Same father holds toy, withholds it, tests on belly then repeats with real truck/jet. Slipper-E original Dad exact approved reuse.','SL.CH.DAD_TANK exact owner cast-E'),
 'BabySister':('sister','source-white-haired-baby-sister','other','white-haired baby sister independent of the younger brother','Floor, nursery crib, hallway and fire truck story actor','Same toddler reaches, complains, reclaims, then reaches again. The source explicitly labels baby sister.','BABY_SISTER native authorized original R6 and Rosa haircut'),
 'WindowMom':('mom','source-window-mother','other','white-haired mother opens curtains','Window room','Independent mother opens curtain about 27.2s; she does not narrate and is not the sister.','WINDOW_MOM authorized R6'),
 'RespondingFirefighterA':('fire_a','source-left-firefighter','other','left firefighter rider','Rear of full-sized truck','Distinct original supporting responder, visible only after real truck reveal.','EP04_RESPONDER_A authorized R6'),
 'RespondingFirefighterB':('fire_b','source-right-firefighter','other','right firefighter rider','Rear of full-sized truck','Distinct original supporting responder, visible only after real truck reveal.','EP04_RESPONDER_B authorized R6'),
 'Commuter0':('commuter_0','source-commuter-left','other','first commuter carrying steering wheel','Municipal road and curb','World seen after vehicles vanish; separate background identity, not Jax family.','EP04_COMMUTER_0 authorized R6'),
 'Commuter1':('commuter_1','source-commuter-middle','other','middle commuter carrying steering wheel','Municipal road and curb','World seen after vehicles vanish; separate background identity, not Jax family.','EP04_COMMUTER_1 authorized R6'),
 'Commuter2':('commuter_2','source-commuter-right','other','last commuter carrying steering wheel','Municipal road and curb','World seen after vehicles vanish; separate background identity, not Jax family.','EP04_COMMUTER_2 authorized R6'),
}
rolefile=ref('source-beats.json')
source={slug:{'source_actor_id':sid,'role':role,'location':loc,'family_role':kind,'story_lead':actor=='Redhead','whole_source_role_rationale':why,'role_evidence':rolefile} for actor,(slug,sid,kind,role,loc,why,did) in actors.items()}
targets={}
mapping={}
for actor,(slug,sid,kind,role,loc,why,did) in actors.items():
 dest={'donor_id':did,'donor_source_actor_id':None if actor=='Redhead' else sid,'canonical_actor_id':actor,
       'family_role':'redhead_older_main' if actor=='Redhead' else kind,'story_assignment':'lead' if actor=='Redhead' else role,
       'wardrobe':'preserve','outfit_intent':'Preserve preflight approved cast baseline; actual material and mesh protected. '+why,'identity_overrides':{}}
 if actor=='Redhead':
  dest.update({'outfit_elements':{'outer':'red_black_streetwear_jacket','inner':'black_shirt','necklace':'star','pants':'jeans'},'outfit_witness':ref('redhead-outfit-witness.json')})
 targets[actor]=dest
 mapping[slug]={'actor':actor,'change_intent':'canonical_family_recast' if actor=='Redhead' else 'retain_role','why':why}
beats=[]
rq={'entry':['son','dad','sister'],'collector':['son','dad','sister'],'takeback':['son','dad','sister'],'silent_town':['son','mom','commuter_0','commuter_1','commuter_2'],'full_size':['son','dad','sister','fire_a','fire_b']}
pr={'entry':['toy_red_firetruck','first_pledge','testing_excuse'],'collector':['toy_train','teddy','engineer_cap','sharing_grade'],'takeback':['toy_red_firetruck','engineer_cap'],'silent_town':[],'full_size':['full_firetruck','testing_callback','flight_payoff']}
for r in story['beats']:
 beats.append({'source_ordinals':r['ord'],'roles':rq[r['id']],'event':r['cause'],'intent':r['goal']+' '+r['payoff'],'prop_ids':pr[r['id']]})
# Compare authored intended fixed world placement, not an echo of actual measured native coordinates.
anchor={'scene':'toys-01-entry','role':'son','output_ordinal':71,'part_id':'root','expected_world_xyz':[-3.51,2.08,2.655],'tolerance':.19,'why':'Older son remains to camera-left reacting to the father’s initial pledge; the tiny distinct sister remains right/lower.'}
c={'schema':1,'style':'stylized_3d_roblox_cartoon','duration_policy':'source_clock_unchanged','source_sha256':clock['source_sha256'],
 'source_clock_sha256':ref('source-clock.json')['sha256'],'story_sha256':rolefile['sha256'],'donor_snapshot_sha256':ref('donor.json')['sha256'],
 'source_roles':source,'targets':targets,'mapping':mapping,'beats':beats,'role_anchors':[anchor],
 'project':{'id':'jax_family','branch':'jax-family','commit':'b4cb036572b96b840bb7bb04b553ddd0688717d7','lifecycle':'new','canonical_donor_evidence':ref('canonical-donor-evidence.json')},
 'language_policy':{'mode':'owner_vi_batch_20261231','episode_id':'EP04','batch_id':'jax-family-batch-20261231','script':'vi','voice':'vi','subtitle':'vi',
                    'owner_approval':ref('language-policy-approval.json'),'why':'Owner explicitly requested Vietnamese dialogue and subtitle for the current four source episodes only.'},
 'dialogue_script':ref('dialogue-vi.srt'),'script_language_review':'Timed Vietnamese adaptation of actual source captions and all chronological visual cues. No protected source audio used to reproduce code-generated music. No rendered dialogue or pronunciation approval.'}
out('contract.json',c)
asset={'selfbuilt-architecture':{'category':'architecture','method':'self_build','provenance':'Original signed numeric room/set authoring in native producer recipe','fit_note':'Architecture built to real doorway clearance, actual rug support and original authored camera lane.'},
'selfbuilt-props':{'category':'other','method':'self_build','provenance':'Original handwritten wooden boards and simple décor','fit_note':'Actual 3D sign grip plane & printable Vietnamese face dimension matched to loaded actor; not licensed branded image.'}}
for name,p in props.items():
 k='licensed-'+p['sha256'][:12]
 asset[k]={'category':'specialized_small' if name in ('toy-firetruck','toy-train','plush') else 'large_prop','method':'free_licensed',
     'provenance':p['author']+' GLB exact downloaded artifact '+p['sha256'],'fit_note':'Mesh scaled uniformly to physical set role and never swapped for a source screenshot; distinct toy/real model semantics.',
     'source_url':p['license_evidence'],'license':p['license'],'license_evidence':ref('prop_sources.json'),
     'search_attempts':[{'query':'Free CC0 exact '+name+' 3D Blender prop','outcome':'Official CC0 download verified and uniquely pinned.'}]}
out('assets.json',{'schema':1,'assets':asset})
print('Opening native contract draft generated; physical/cinematic QA are independent')
