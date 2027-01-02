"""Check measured full-scene source cues and geometry on the exact present native, not a historical approval or simulated render."""
from pathlib import Path
import json,hashlib
def check(j):
 j=Path(j);read=lambda n:json.loads((j/n).read_text());digest=lambda n:hashlib.sha256((j/n).read_bytes()).hexdigest();nat=digest('native.blend')
 p=read('source-optical-and-custody.json');r=p['rows'];q=read('all-160-quilt-neighbor-clearance.json');s=read('actual-sign-window.json')['rows'];qk=list(range(1041,1207))
 assert p['native']==q['native']==nat and [a['k']for a in r]==qk and [a['k']for a in q['rows']]==qk[:160] and len(s)==166
 assert all(x['bell']>0 and x['bell_brass']==0 for x in r[:160])and all(x['sign']>0 and x['sign_hair']==0 for x in r[76:160])
 assert all(x['slipper_grip']>0 and not x['slipper_torso']and not x['shoe_inside_head']for x in r[106:160])
 assert all(not x['quilt']and not x['observers']for x in q['rows']),'unwanted quilt/window intersection'
 assert read('actual-cross-actors.json')['between_actors']=={} and all(a['bell']>0 and not a['brass']for a in s[:160])and all(a['sign']>0 and not a['wrong']for a in s[76:160])and all(not a['left_arm_window']for a in s[34:160])
 o=r[45]['camera'];c=r[143]['camera'];assert all(o.get(k,[0])[0]>=12 for k in ['OldStarNeighbor:face','StripeNeighborKid:face','PolkaNeighbor:face','NightStripeFather:face']) and o['Left Hand | sculpt'][0]>=14 and o['soft ice bottle on Dad'][0]>=100 and o['old-boot-sites']==['quilt','quilt'] and not any(k in o for k in ['Left Leg | sculpt','Right Leg | sculpt'])and c['pink felt upper'][0]>=100 and c['Mom:face'][0]>=125
 assert read('dependency-source-audit.json')['native_sha256']==nat

 f=read('actual-floor-and-walls.json');assert f['native']==nat and [z['k']for z in f['rows']]==qk and len(f['wall_objects'])==21 and f['floor_count']==100 and all(not z['wrong_hard_walls']for z in f['rows']),'actual active cast vs hard wall'
 for z in f['rows']:
  k=z['k']; expected=(8 if 1075<=k<=1200 else 0)+(4 if 1147<=k<=1200 else 0);assert len(z['support'])==expected and all(v['n']>=4 and not v['lost'] and .005<v['min']<.015 and v['max']<.035 and len(v['supports'])>0 for v in z['support'].values()),'all real sole samples must have physical floor or their own porch'
