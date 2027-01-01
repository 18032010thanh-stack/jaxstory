from pathlib import Path
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
import numpy as np,json
p=Path(__import__('os').environ['FAMILY_EPISODE_WORK']).resolve()/'S01';font=FontProperties(fname=str(p/'deps/DejaVuSans-Bold.ttf'));fonttexts=['UNKNOWN ACCOUNT','Name:   ?','Picture:   none','Friends:   0','BOOO!','SO FAKE','NICE TRY','PILLOWS?'];g={}
for txt in fonttexts:
 ps=[a/80 for a in TextPath((0,0),txt,size=80,prop=font).to_polygons()]
 w=np.concatenate(ps);c=(w.min(0)+w.max(0))/2;g[txt]=[(a-c).tolist() for a in ps]
(p/'glyph-outlines.json').write_text(json.dumps(g,separators=(',',':')))
