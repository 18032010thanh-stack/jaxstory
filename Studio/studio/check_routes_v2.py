"""Test continuous world tracks and actual screen calls on the Actions EGL worker."""
from episodes.ep03v2 import *
from episodes import ep03v2
from unittest.mock import patch
from library import actions
import engine
import json
def crossings(track):
 return [i for i in range(1,len(track)) if (track[i-1,1]-ENTRY)*(track[i,1]-ENTRY)<=0]
def test():
 data={}
 for code in ('j','a','b','c','n'):
  tr=np.array([route(f,code) for f in range(END)])
  speed=np.linalg.norm(np.diff(tr,axis=0),axis=1)
  assert speed.max()<.54,(code,speed.max())
  data[code]={'start':tr[0].tolist(),'crossings':crossings(tr),'max_distance_per_frame':float(speed.max())}
  for f in data[code]['crossings']:assert abs(tr[f,0])<3.04,(f,tr[f])
  if code in ('a','b'):
   assert tr[0,0]>=4 and np.all(tr[:425]==tr[0])
   assert tr[430,1]<ENTRY<tr[490,1] and tr[565,1]<ENTRY
  elif code in ('c','n'):
   assert tr[530,1]>ENTRY>tr[660,1]
  else:assert not speed.max()
 for side,release in [(-1,544),(1,541)]:
  tr=np.array([fan_phone(f,side)[:3,3] for f in range(release,620)])
  assert tr[0,1]>4 and tr[-1,1]<.17 and tr[-1,2]<8 and tr[:,1].min()>.05
  assert np.linalg.norm(np.diff(tr,axis=0),axis=1).max()<.7
  assert np.linalg.norm(tr[-1]-tr[-2])<.01
 for f in range(LOAD,975):
  with patch.object(ep03v2,'board') as tv,patch.object(actions,'phone') as mobile,patch.object(ep03v2,'render',return_value=None),patch.object(ep03v2,'set_home',return_value=None):
   frame(f)
   engine.queue.clear()
   tv.assert_called_once();mobile.assert_called_once()
   _,count,_,progress,_,goal=tv.call_args.args
   _,n,name,mode=mobile.call_args.args
   assert goal==100 and name=='Jax'
   if f<REVEAL:assert count==100 and n==progress and mode=='live_load'
   else:assert progress is None and count==n==screens(f)[0] and mode=='live_result'
 print('Positions, doorway, both phone landings and dual displays passed.',data)
 Path('../out/routes.json').write_text(json.dumps(data,indent=2))
if __name__=='__main__':test()
