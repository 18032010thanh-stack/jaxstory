"""Native 5-frame buffers around every cut; candidate evidence, not an automatic approval or render."""
import bpy as b,sys,json,math
from pathlib import Path
from mathutils import Vector as V
S=b.context.scene
P=Path(sys.argv[-1]);U=2.6
names=['Redhead','Mom','Brother','Grandma','Dad canonical scale-to-scene convention','stranger','neighborA','neighborB','neighborC']
controlled=['Blue exchange recipient gift','Original distinct pink pair on closet shelf','Mom first returned pink pair','Causal outgoing blue package','Wrap Dad tall box','Mailbox actual front hatch kinetic hinge','Lounge front door hinge','Closet heavy hinge -1','Closet heavy hinge 1']
markers=sorted(S.timeline_markers,key=lambda m:m.frame)
span=sorted({f for m in markers[1:] for f in range(max(S.frame_start,m.frame-5),min(S.frame_end,m.frame+4)+1)})
def values(ob):
 if not ob:return None
 p=ob.matrix_world.translation/U
 q=ob.matrix_world.to_quaternion()
 return {'hidden':bool(ob.hide_render),'xyz_m':[round(v,5) for v in p],'rotation_wxyz':[round(v,6) for v in q]}
F={}
for f in span:
 S.frame_set(f);b.context.view_layer.update()
 data={'camera':S.camera.name,'actor_roots':{},'props':{n:values(S.objects.get(n)) for n in controlled}}
 for n in names:
  d=S.objects[n]
  if n=='Dad canonical scale-to-scene convention':k='R6 | Head';v=S.objects['DAD | R6']
  else:k=n+' | Head';v=d
  data['actor_roots'][n]={**values(d),'hidden':bool(v.hide_render),'head':values(S.objects[k])}
 F[f]=data
diagnostics=[]
for j,m in enumerate(markers[1:],1):
 before=F[m.frame-1];after=F[m.frame]
 assert m.camera.name==after['camera']
 for key in ('actor_roots','props'):
  for n,a in before[key].items():
   z=after[key][n]
   if not a or not z or a['hidden'] or z['hidden']:continue
   delta=math.dist(a['xyz_m'],z['xyz_m'])
   if delta>.24:
    diagnostics.append({'frame':m.frame,'from':markers[j-1].name,'to':m.name,'name':n,'movement_join_m':round(delta,4),'why':'Examine matching source continuity. Intentional editorial insert/cross-location may qualify, not a silent geometry teleport.'})
P.write_text(json.dumps({'status':'candidate-native-cut-evidence-not-approval','frames_for_review':len(F),'cuts':len(markers)-1,'measured':F,'candidate_position_jumps':diagnostics},indent=2)+'\n')
print('Native seam samples, cuts, candidates: ',len(F),len(markers)-1,len(diagnostics))
for d in diagnostics:print(d)
