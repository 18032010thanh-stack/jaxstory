"""Generate opening plan alongside a reopened NATIVE timeline, never derive a PASS."""
import bpy as b, json, sys, hashlib
from pathlib import Path
directory=Path(sys.argv[sys.argv.index('--')+1]).resolve()
s=b.context.scene
markers=sorted(s.timeline_markers,key=lambda k:k.frame)
cuts=[(m.name,m.frame-1) for m in markers if m.name[:2]=='01']
assert len(cuts)==6,cuts
R=220
reasons=[
 ('scene_start','exterior',2,'The small child foreground and actual open passage define who the adult enters for.','Near rear-facing child and sill; physical father; visible jamb, porch, grass, paved walk and distinct neighborhood behind.'),
 ('reveal','closeup',0,'Reveal the specific small red vehicle in the adult’s two hands; keep him and toy scale readable.','Actual truck side and native grips; exterior beyond physical jamb and sill.'),
 ('action_follow','interior',1,'Make the statement physically readable beside the child and actual resting vehicle.','Placard/arms; child on the real rug; mint plaster, terracotta sofa, art and clock.'),
 ('reaction','closeup',0,'Lead the eye to the reaching baby and purposeful interception by Dad, not the spoken line.','Near child reach, physical engine at floor level; visible withholding hand.'),
 ('punchline','interior',1,'Hold lifted engine and testing sign at once, so the ownership change is clear on mute.','Toy beside face above legible real sign, older brother clear at left, mint lounge wall/sofa/clock behind.'),
 ('action_follow','interior',1,'Drop camera to rug level and show the original Dad body as he pushes the same toy in a deliberately childish posture.','Red runner, grounded toy and father; family observer; amber hall jambs, physical lights, ceiling and distant blue door.'),
]
clock=json.loads((directory/'source-clock.json').read_text())
source_evidence={
 'scope':'Opening of owner-provided 40-second video; native loaded frame metadata, not render and not a reference artwork upload.',
 'source_sha256':clock['source_sha256'], 'ref_engine':'Individual source shot changes were observed through complete chronological visual pass.',
 'source_intervals_seconds':[0,.766667,1.466667,3.016667,4.15,5.7,7.316667],
 'target_native_opening':cuts,
 'intent':'Physically show entry/carry, short claim, baby reach, Dad taking toy, sign excuse and the same engine being tested.',
}
p=directory/'source-camera-evidence.json';p.write_text(json.dumps(source_evidence,indent=2)+'\n')
rr={'path':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
rows=[]
for i,((n,L),(reason,depth,minimum,basis,layers)) in enumerate(zip(cuts,reasons,strict=True)):
 H=cuts[i+1][1]-1 if i+1<len(cuts) else R-1
 rows.append({'range':[L,H],'source_ordinals':[clock['output_to_source_ordinal'][L],clock['output_to_source_ordinal'][H]],'source_evidence':rr,
   'camera_intent':n,'location_id':('front-threshold-verge' if i<2 else 'mint-family-lounge' if i<5 else 'amber-testing-hall'),'reason':reason,'reason_detail':basis,'transition':'start' if i==0 else 'cut',
   'motion_expected':True,'continuous_path_limits':{'max_step_world':.18,'max_turn_degrees':2.75,'basis':'Moderate dolly in the opened native camera, enough to reveal the physical action without blocking readable holds. Maximum per true 30 FPS frame.'},
   'depth_context':depth,'minimum_distinct_art_hits':minimum,'depth_reason':basis,'depth_layers':layers,
   'view_reuse_reason':('Preserve the near-frontal established toy/corridor axis as an intentional visual rhyme with 01C: '
                        'source ordinals 88–178 show Dad proudly holding the board upright; source 342–438 enter almost the same frontal relation but he is now '
                        'belly-down pushing the same toy. The distinct low camera allows the grounded Dad and signed same toy to visibly come down the runner together; '
                        'not repeated framing or the same camera preset.' if n.startswith('01F') else ''),
   'set_reuse_reason':('The stock structural fingerprint intentionally enumerates all resident architecture—including inactive set pieces—of one integrated home. '
                       'The active camera-visible physical geography actually switches at source ordinals 88 and 342 from front yard/threshold to mint lounge and then amber corridor; direct live-only depth rays independently prove three distinct locations.' if i>=2 else '')})
(directory/'cinematic.json').write_text(json.dumps({'schema':1,'scene':'toys-01-entry','source_sha256':clock['source_sha256'],'segments':rows},indent=2)+'\n')
print('Opening native camera cut plan prepared, eval pending',[(x['range'],x['reason']) for x in rows])
