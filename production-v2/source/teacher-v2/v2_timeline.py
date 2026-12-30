"""Editorial map from immutable source action ordinals to authored V2 output.
Extra frames are separately rendered 3D action/camera beats, not repeated PNGs.
"""
import json
from pathlib import Path
D=Path(__file__).resolve().parent
JOBS=json.loads((D/'repo/production-assets/final-candidates/teacher-v1-native1080-av/scripts/native1080_jobs.json').read_text())
# frame, added 30fps frames, editorial title
EXTRA={
  398:(50,'Desk dark, badge still red'),
  574:(55,'Two pupils realize whose voice that is'),
  1102:(38,'The paper lands; the red grade gets its punchline'),
  1516:(47,'Principal tries to recover his composure'),
  1620:(52,'Davis realizes everyone could hear'),
  2344:(58,'Phone landing; pause and embarrassed eye dart'),
}
COUNT=1180+sum(x[0] for x in EXTRA.values())
MAP={}
for f in range(0,2359,2):
 n=sum(1+x[0] for a,x in EXTRA.items() if a<f)+f//2-sum(1 for a in EXTRA if a<f)
 MAP[f]=n
assert MAP[2358]+1==COUNT
SCENES=[(0,239),(240,399),(400,577),(578,780),(781,1102),(1103,1242),(1243,1517),(1518,1681),(1682,1999),(2000,2153),(2154,2358)]
def clock(f):
 """Map authored source event ordinal to exact output frame/snapped clock."""
 return round(f/2)+sum(x[0] for a,x in EXTRA.items() if a<f)
if __name__=='__main__':
 print(COUNT,COUNT/30)
 for i,(a,z) in enumerate(SCENES,1):
  start=MAP[a+(a%2)];k=z-z%2;end=MAP[k]+(EXTRA[k][0] if k in EXTRA else 0)
  print(i,start,end,start/30,(end+1)/30)
