"""Motivated punch-in on the two listeners with the same original rigs and gestures."""
from pathlib import Path
p=Path(__file__).with_name('render_v2.py')
src=p.read_text().replace("if k>0 and n in (4,11,20):","if (k>0 and n in (4,11,20)) or (n==4 and fp==576):").replace('if n==4 and k>=16:', 'if n==4 and (k>=16 or fp==576):').replace('P=h.lerp(c2,.30); E=loc+V((-.95,-.36,-.56))+V((.35,.12,.10))*roll','P=h.lerp(c2,.25)+V((0,0,-.44)); E=V((4.4,-7.5,7.05))+V((.18,.12,.08))*roll').replace('L=lens*.88','L=39.5')
src=src.replace("D/('frames' if mode=='full' else 'previews')","D/('reaction_frames' if mode=='full' else 'reaction_test')").replace("f'{n:02d}_{mode}.jsonl'","f'reaction_{mode}.log'").replace('frames=[0,ex//2] if ex else [0]','frames=[16,28,45,55] if ex else [0]').replace('else:frames=range(ex+1)','else:frames=range(16,ex+1) if ex else [0]')
src=src.replace("requests=[('Lead','Head',-6*env,29*env)", "requests=[('Orange','Head',-5*math.sin(math.pi*max(0,(u-.37)/.63)),-23*math.sin(math.pi*max(0,(u-.37)/.63))),('Lead','Head',-6*env,29*env)")
exec(compile(src,str(p),'exec'))
