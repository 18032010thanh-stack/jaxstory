"""Current exact D procedural stroke, using verified previous H outgoing pose."""
from pathlib import Path
import os,sys,json
P=Path(__file__).resolve().parents[1];src=P/'scene08_return_draft.py';args=sys.argv[sys.argv.index('--')+1:];mode=args[0];render_set=set(map(int,args[1:]));assert mode in ('smoke','full','metadata') and all(2551<=f<=2758 for f in render_set)
assert os.environ['S08_FAST_PACKED']=='1'
g={'__file__':str(src),'__name__':'S08_current_D_portable'};exec(compile(src.read_text(),str(src),'exec'),g)
b=g['b'];S=g['S'];out=Path(os.environ['SLIPPER_CURRENT_OUTPUT']);out.mkdir(exist_ok=True,parents=True);rows=[]
# Evaluate every native source state sequentially; only requested few frames
# rendered in smoke mode, to protect current highres production CPU.
for f in range(2551,2759):
 g['pose8'](f);g['camera8'](f);b.context.view_layer.update();rows.append(g['meta8'](f))
 if f in render_set:
  S.render.filepath=str(out/f'f{f:05d}.png');b.ops.render.render(write_still=True)
(out/'actual_portable_native_state.json').write_text(json.dumps(dict(scene='S08-D',range=[2551,2758],frames=rows),separators=(',',':'))+'\n')
print('Current D portable full state evaluation',len(rows),'actual rendered',len(render_set),flush=True)
