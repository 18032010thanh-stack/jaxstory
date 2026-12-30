"""Exact current H procedural geometry/pose replay, independently provisional
picture/physics approval; no source media, no external asset downloads."""
from pathlib import Path
import os,sys,json,hashlib
P=Path(__file__).resolve().parents[1];src=P/'scene07_dad_H.py';args=sys.argv[sys.argv.index('--')+1:]
mode=args[0];frames=sorted(set(map(int,args[1:])));assert mode in ('probe','render','metadata') and frames and min(frames)>=1936 and max(frames)<=2550
assert os.environ.get('S07_PROVISIONAL_ORIGINAL')=='1'
g={'__file__':str(src),'__name__':'S07_portable'};exec(compile(src.read_text().split("\nif __name__=='__main__':",1)[0],str(src),'exec'),g)
assert g['PROVISIONAL'] and not g['licensed_assets_available']
b=g['b'];S=g['S'];out=Path(os.environ['SLIPPER_CURRENT_OUTPUT']);out.mkdir(exist_ok=True,parents=True)
rows=[]
for f in frames:
 g['pose_scene'](f);g['camera_scene'](f);b.context.view_layer.update();rows.append(g['meta'](f))
 if mode!='metadata':
  S.render.filepath=str(out/f'f{f:05d}.png');b.ops.render.render(write_still=True)
(out/'actual_portable_native_state.json').write_text(json.dumps(dict(scene='S07-H',asset_mode='PROVISIONAL_ORIGINAL_ONLY',native_range=[min(frames),max(frames)],frames=rows),separators=(',',':'))+'\n')
print('Current H portable replay states',len(rows),'original provisional props',g['PROVISIONAL'],flush=True)
