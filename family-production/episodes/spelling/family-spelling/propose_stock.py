"""Read a *real completed* stock native snapshot and the same opened Blender file. Writes proposals, never a signature.
CLI: blender -b -t 1 "$J/native.blend" --disable-autoexec --python-exit-code 65 -P "$KIT/propose_stock.py" -- "$J" "$OUT/producer-candidates.json"
Each UNKNOWN visible pair is a blocker. A nominal label is not physical approval."""
from pathlib import Path
import bpy as b,json,hashlib,sys
args=sys.argv[sys.argv.index('--')+1:];job=Path(args[0]).resolve();out=Path(args[1]).resolve();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
spec=json.loads((job/'spec.json').read_text());shot=json.loads((job/spec['native_evidence']).read_text());assert shot['method']=='actual-loaded-blender-style-v1' and shot['native_sha256']==sha(Path(b.data.filepath)) and shot['inventory_sha256']==sha(job/spec['inventory'])
assert [int(k) for k in sorted(shot['frames'],key=int)]==list(range(365,540));s=b.context.scene;groups=[];unknown=[]
def classify(a,bv):
 ab={a,bv}
 if ab=={'BabySister | Left Arm','Wish card back'}:return 'Authentic infant holds wish-card corner; requires real limb/card contact confirmation.'
 if 'Rake handle' in ab and any(v in ab for v in ('Right Hand | sculpt','Left Hand | sculpt')):return 'Palm supports rake: true left at entrance, right after motivated cut; actual shaft must clear forearm.'
 if any('Leg' in v for v in ab) and ab.intersection({'Maple planks support','Entry floor','Porch','Maple family tabletop'}) and not a.startswith('Tapered maple'):return 'Foot at real floor/porch/table; compare measured sole-to-top height across actual poses. NOT approval for deep penetration.'
 if any(v.startswith('Tapered maple leg') for v in ab) and ab.intersection({'Maple family tabletop','Maple planks support'}):return 'Modeled furniture joint: leg/top support or furniture leg resting on wooden floor.'
 if 'Maple family tabletop' in ab and any(v.startswith('Alphabet ') for v in ab):return 'A real block lands on the tabletop only after its sequential fall. Compare intended landing times and floor endpoints.'
 if any(v.startswith('Violet entry leaf') for v in ab) and (any(v.startswith(('Door casing','Inset violet panel')) for v in ab) or 'Entry floor' in ab):return 'Hinge joint, threshold contact or attached raised panel, verify during swing.'
 if any(v.startswith('Inset violet panel') for v in ab) and any(v.startswith('Brass knob') for v in ab):return 'Brass knob mounted in original hinged entry leaf panel.'
 if any(v.startswith('Cake diagram tier') for v in ab) and all(v=='Wish card back' or v.startswith('Cake diagram tier') for v in ab):return 'Layered relief depicting birthday wish; shapes fixed to paper backing.'
 if any(v.startswith('Alphabet ') for v in ab) and any(v.endswith('inset ivory') for v in ab):return 'Letter block has an attached ivory face with an extruded letter.'
 if ab=={'Rake handle','Rake enamel comb'}:return 'Solid shaft joins head; no gap at the socket.'
 if 'Rake enamel comb' in ab and any(v.startswith('Rake tine') for v in ab):return 'Tooth seated in head of the same five-tine prop.'
 if any(v.startswith('Rake tine') for v in ab) and any(v.startswith('Candle wax') for v in ab) and a[-1]==bv[-1]:return 'Wax candle seated on its matching numbered rake tine.'
 if any(v.startswith('Candle wax') for v in ab) and any(v.startswith('Candle wick') for v in ab) and a[-1]==bv[-1]:return 'Wick inserted into corresponding wax body.'
 return None
for lo,hi in [(365,395),(396,444),(445,474),(475,498),(499,539)]:
 rows={}
 for k in range(lo,hi+1):
  s.frame_set(k-364);d=b.context.evaluated_depsgraph_get()
  for a,bv,n in shot['diagnostics'][str(k)]['intersection_candidates']:
   pa=rows.setdefault((a,bv),[]);pa.append([k,n,not s.objects[a].evaluated_get(d).hide_render,not s.objects[bv].evaluated_get(d).hide_render])
 proposals=[]
 for (a,bv),rr in sorted(rows.items()):
  live=[x for x in rr if x[2] and x[3]]
  if not live:status='FALSE_POSITIVE';why='At least one exact evaluated object is not render-enabled at every candidate occurrence in this interval.'
  else:
   why=classify(a,bv);status='INTENTIONAL_CONTACT' if why else 'UNKNOWN_REQUIRES_REPAIR_OR_DOCUMENTED_REVIEW'
   if not why:unknown.append([lo,hi,a,bv,[x[0] for x in live]]);why='Unclassified real visible triangle intersection. No signature or dispatch from this proposal.'
  proposals.append(dict(actor=a,art=bv,status=status,basis=why,actual_frames=rr))
 groups.append(dict(range=[lo,hi],reviewed_intersections=proposals))
out.write_text(json.dumps(dict(scope='Unsigned A3 per-range proposal only. Independent QA + Root review and source/optical/geometry checks mandatory before lock.',native_sha256=shot['native_sha256'],snapshot_sha256=sha(job/spec['native_evidence']),ranges=groups,unresolved_active=unknown,ready_for_review_not_acceptance=not unknown),indent=2));print('PROPOSAL_COUNTS',[(g['range'],len(g['reviewed_intersections']))for g in groups],len(unknown))
