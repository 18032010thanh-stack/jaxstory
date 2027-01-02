"""Exact source: empty aperture through F2149, four neighbors appear together at F2150/k1075. Dad holds sign, not through his hair; original end tag contains no family people. No source-frame pixels embedded."""
import bpy as b,sys,json,math
from pathlib import Path
from mathutils import Vector
J=Path(sys.argv[-1]);J.mkdir(exist_ok=True,parents=True);s=b.context.scene;o=s.objects
family=['Mom','Redhead','Dad'];neigh=['NightStripeFather','PolkaNeighbor','StripeNeighborKid','OldStarNeighbor']
def key(z,f,k,val):setattr(z,k,val);z.keyframe_insert(k,frame=f)
def role(w):return o['DAD | R6' if w=='Dad' else w]
# Only replace source-inactive visibility; original hidden mesh variants must stay hidden. Read each frame's current native state BEFORE writing.
visibility={};positions={};prop_state={};source_sign_names=("sign oak frame","sign ivory board","sign message","sign audience reply","cough sign wood stick")
for k in range(1041,1207):
 s.frame_set(k-1040);prop_state[k]={n:(o[n].location.copy(),o[n].scale.copy())for n in source_sign_names};positions[k]={w:role(w).location.copy() for w in family+neigh};visibility[k]={w:{q.name:q.hide_render for q in b.data.collections['S06 native '+w].objects if q.type=='MESH'}for w in family+neigh}
for k in range(1041,1207):
 f=k-1040;s.frame_set(f)
 for w in family+neigh:
  present=(w=='Dad' or (w in neigh and k>=1075) or (w in ['Mom','Redhead'] and k>=1147))and k<1201
  for n,v in visibility[k][w].items():key(o[n],f,'hide_render',v if present else True)
  if w in neigh:
   if k<1079:
    i=neigh.index(w);vec=positions[1079][w].copy();vec.x+=.034*(math.sin(k*.90+i*1.9)-math.sin(1079*.90+i*1.9));key(role(w),f,'location',vec)
   elif k>=1201:key(role(w),f,'location',positions[1200][w])
  elif w in ('Mom','Redhead') and k<1147:
   # Original off-stage storage sat on the unrelated outdoor end-tag's ground. Keep all absent actors outside every physical production room.
   vec=positions[k][w].copy();vec.x+=235.;vec.y+=170.;key(role(w),f,'location',vec)
 # Sign at k1119 otherwise projects a little over the left screen border. Original label is inside with a slim wood rim.
 if 1117<=k<=1200:
  for name in ('sign oak frame','sign ivory board','sign message','sign audience reply'):
   z=o[name];q=prop_state[k][name][0].copy();q.x+=.10 if k<1147 else .18;q.z+=0 if k<1147 else .57;key(z,f,'location',q)
   if z.type=='MESH':
    sc=prop_state[k][name][1].copy();sc.x*=.94 if k<1147 else 1.17;sc.z*=1.0 if k<1147 else 1.15;key(z,f,'scale',sc)
  # Extend from above its 0.05 bottom to retain prior exact low-stem grip; board remains physically attached.
  if k>=1147:
   sh=o['cough sign wood stick'];sc=sh.scale.copy();sc.z=1.19;key(sh,f,'scale',sc);q=sh.location.copy();q.z=1.835;key(sh,f,'location',q)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str((J/'native.blend').resolve()),compress=True)
(J/'source-exact-neighbor-reveal.json').write_text(json.dumps({'source_absent_through_ordinal':2149,'source_first_present':2150,'mapped_output_first_present':1075,'roles':4,'method':'Checked original successive source frames F2146..2151; four heads appear together only in last two. Original right-edge cue and source cut retained.'},indent=1))
