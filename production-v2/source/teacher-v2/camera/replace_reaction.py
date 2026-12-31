from encode import *
src=Path('receipts/04_full.jsonl');ret=Path('receipts/reaction_full.log')
old={r['output']:r for r in map(json.loads,src.read_text().splitlines())}
new={r['output']:r for r in map(json.loads,ret.read_text().splitlines())}
assert sorted(new)==list(range(353,394))
for i,r in new.items():
 assert r['sha256']==sha(Path('reaction_frames',r['file']).read_bytes())
 assert r['source_f']==old[i]['source_f'] and r['misc_images']==old[i]['misc_images']
 assert r['new_beated_frame']==old[i]['new_beated_frame']
a=Path('earlier/03');a.mkdir(parents=True,exist_ok=True)
(a/'04_full.jsonl').write_bytes(src.read_bytes())
for i,r in new.items():
 im=Path('frames',r['file']);im.rename(a/im.name)
 Path('reaction_frames',r['file']).rename(im)
 old[i]=r
src.write_text(''.join(json.dumps(r)+'\n' for r in old.values()))
