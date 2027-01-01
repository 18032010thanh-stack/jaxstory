"""Verify every loaded object owned exactly once; erase only explicitly retired R9 furniture ID if it does not exist. No scene save, geometry change, or role-site edits."""
import bpy as b,os,json,hashlib
from pathlib import Path
s=b.context.scene;base=Path(os.environ.get('FAMILY_EPISODE_WORK')or Path(b.data.filepath).parent.parent).resolve();scene=base/'S01';f=scene/'inventory.json';iv=json.loads(f.read_bytes());act=[p['object']for ar in iv['actors'].values()for p in ar['parts']];others=act+iv['cameras']+list(iv['prop_anchors'].values());old=set(iv['art']);live={x.name for x in s.objects};stale=(set(others)|old)-live;extra=live-(set(others)|old);print('EXACT',len(live),'stale=',sorted(stale),'unassigned=',sorted(extra),flush=True);assert stale<={'Front desk foot 5.36'}and not extra and len(others+list(old))==len(set(others)|old)
for n in stale:iv['art'].pop(n)
if stale:f.write_text(json.dumps(iv,ensure_ascii=False,indent=1))
assert set(others)|set(iv['art'])==live
proof={'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'actual_object_count':len(live),'old_orphan_art_labels_removed':sorted(stale),'unregistered_live_objects':sorted(extra),'owner_count':len(others)+len(iv['art']),'final_inventory_sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
(base/'exact-inventory.json').write_text(json.dumps(proof,indent=1))
