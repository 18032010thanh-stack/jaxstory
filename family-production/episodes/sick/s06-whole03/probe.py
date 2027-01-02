import bpy as b,sys,json,hashlib
from pathlib import Path
from collections import Counter,defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=b.context.scene;o=s.objects;c=s.camera;dg=b.context.evaluated_depsgraph_get();rr=[];nom=['OldStarNeighbor','StripeNeighborKid','PolkaNeighbor','NightStripeFather'];M=['Mom','Redhead'];end=Path(sys.argv[-1]);source=Path(b.data.filepath);cl=Counter()
def verts(z):
 ev=z.evaluated_get(dg);m=ev.to_mesh();v=[ev.matrix_world@x.co for x in m.vertices];ff=[tuple(p.vertices)for p in m.polygons];ev.to_mesh_clear();return v,ff
def tr(n):
 if n not in cache:
  v,ff=verts(o[n]);cache[n]=BVHTree.FromPolygons(v,ff)
 return cache[n]
for k in range(1041,1207):
 s.frame_set(k-1040);cache={};q={'k':k};pair=lambda x,y:len(tr(x).overlap(tr(y)))
 if k<1201:q.update(bell=pair('Right Hand | sculpt','handbell wood handle'),bell_brass=pair('Right Hand | sculpt','bell flared brass'),cap_hair=pair('soft ice bottle on Dad','Pal Hair | 63690008'))
 if 1117<=k<1201:q.update(sign=pair('Left Hand | sculpt','cough sign wood stick'),sign_hair=pair('Pal Hair | 63690008','sign ivory board'))
 if 1147<=k<1201:q.update(slipper_grip=sum(pair('Mom | Left Arm',n)for n in ['cream felt sole','pink felt upper']),slipper_torso=sum(pair('Mom | Torso',n)for n in ['cream felt sole','pink felt upper']),shoe_inside_head=sum(pair('Mom | Head',n)for n in ['cream felt sole','pink felt upper']))
 if k in [1041,1074,1075,1086,1116,1117,1146,1147,1184,1200]:
  grid=defaultdict(list);fr=c.data.view_frame(scene=s);xs=[p.x for p in fr];ys=[p.y for p in fr];quat=c.matrix_world.to_quaternion();p0=c.matrix_world.translation;W,H=90,160;dct={}
  for y in range(H):
   for x in range(W):
    direct=quat@Vector((min(xs)+(x+.5)/W*(max(xs)-min(xs)),max(ys)-(y+.5)/H*(max(ys)-min(ys)),fr[0].z));ok,pt,_,_,ob,_=s.ray_cast(dg,p0,direct.normalized(),distance=120.)
    if not ok:key='world'
    else:
     name=ob.name; key=next((n+':face' for n in nom+M if name==n+' | Head'),None)or next((n+':hair' for n in nom+M if n.lower()in name.lower()and 'hair'in name.lower()),None)or(name if name in {'soft ice bottle on Dad','ice bottle cork','R6 | Head','Pal Hair | 63690008','pink felt upper','cream felt sole','Right Hand | sculpt','Left Hand | sculpt','Left Leg | sculpt','Right Leg | sculpt','bell flared brass','Redhead | Right Arm'}else 'quilt'if name.startswith('Dad couch stack')else 'other')
    grid[key].append((x,y))
  q['camera']={n:[len(xx),[round((min(v[i]for v in xx)+.5)/(W if i==0 else H),3)for i in (0,1)]+[round((max(v[i]for v in xx)+.5)/(W if i==0 else H),3)for i in (0,1)]] for n,xx in grid.items()if n!='other'};q['camera']['old-boot-sites']=[next((n for n,v in grid.items() if (int(x*W),int(y*H))in v),'none')for x,y in [(.31,.93),(.63,.94)]]
 rr.append(q)
end.write_text(json.dumps({'native':hashlib.sha256(source.read_bytes()).hexdigest(),'provenance':'actual unrasterized closest 3D surface under optical path — source QA only, not final picture','rows':rr},separators=(',',':')))
