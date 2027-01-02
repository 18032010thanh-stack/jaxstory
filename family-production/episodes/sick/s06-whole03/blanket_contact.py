import bpy as b,json,sys,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
s=b.context.scene;d=b.context.evaluated_depsgraph_get();o=s.objects;rows=[]
def mesh(n):
 z=o[n].evaluated_get(d);m=z.to_mesh();v=[z.matrix_world@p.co for p in m.vertices];ff=[tuple(q.vertices)for q in m.polygons];z.to_mesh_clear();return [BVHTree.FromPolygons(v,ff),v]
layers=[z.name for z in o if z.name.startswith(('Dad couch stack folded','Dad couch stack stitched'))];q=['Right Leg | sculpt','Left Leg | sculpt','Left Arm | sculpt','Right Arm | sculpt','Right Hand | sculpt','Left Hand | sculpt','Pal Hair | 63690008','Torso | sculpt','cough sign wood stick','handbell wood handle','bell flared brass'];nr=['OldStarNeighbor','StripeNeighborKid','PolkaNeighbor','NightStripeFather'];F=['green living left return','green living right return'];F+=[z.name for z in o if z.name.startswith('sash')]
for k in range(1041,1201):
 s.frame_set(k-1040);cs={}
 def tgt(n):
  if n not in cs:cs[n]=mesh(n)
  return cs[n]
 def hit(n,p):return len(tgt(n)[0].overlap(tgt(p)[0]))
 record={'k':k,'quilt':{},'observers':{}}
 for n in q:
  if o[n].hide_render:continue
  rr={p:v for p in layers if (v:=hit(n,p))};record['quilt'].update({n:rr}if rr else {})
 if k>=1075:
  for p in nr:
   for n in ['Head','Torso','Left Arm','Right Arm']:
    nn=p+' | '+n;rr={f:v for f in F if(v:=hit(nn,f))};record['observers'].update({nn:rr}if rr else {})
 rows.append(record)
Path(sys.argv[-1]).write_text(json.dumps({'native':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'rows':rows},separators=(',',':')))
