"""Pre-render rectangular coverage only, from visible native triangle first-hit sample points; no images, camera render or replacement art."""
import bpy as b,math,json,sys,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
from collections import defaultdict
args=sys.argv[sys.argv.index('--')+1:];base=int(args[0]);ks=[int(i) for i in args[1].split(',')];dest=Path(args[2]);s=b.context.scene;d=b.context.evaluated_depsgraph_get();rolenames={'Mom','Dad','Redhead','Brother','Grandpa','Grandma','BabySister','NightStripeFather','PolkaNeighbor','StripeNeighborKid','OldStarNeighbor'}
def which(o):
 n=o.name.lower()
 for prefix,cat in [(('sign message','sign audience reply'),'sign-letters'),(('sign oak frame','sign ivory board','cough sign wood stick'),'sign'),(('handbell','bell handle','bell flared','bell clapper'),'bell'),(('dad couch stack',),'blankets'),(('pink felt upper',),'slipper-upper'),(('cream felt sole',),'slipper-sole'),(('glass thermometer','thermometer red','thermometer fine'),'thermometer'),(('dust','plume','end tag','flash'),'ending-effect')]:
  if n.startswith(prefix):return cat
 if n.startswith('folded sickbed linen'):return 'folded-linen'
 if n.startswith('banana candidate original'):return 'handled-banana'
 if n.startswith('second kenney banana'):return 'other-banana'
 if n.startswith(('ivory thermometer','thermometer bulb')):return 'thermometer'
 if n.startswith(('pillow feather','pillow released')):return 'released-feathers'
 if n.startswith(('dad ivory duvet pillow','pillow seam','pillow pipe','pillow piping')):return 'pillow'
 q=o
 while q:
  if q.name=='DAD | R6':return 'Dad'
  if q.name in rolenames:return q.name
  q=q.parent
 n=o.name.lower()
 for starts,ret in [(('pillow feather','pillow released'),'released-feathers'),(('s1 soft cream','s1 pink upper'),'slipper'),(('germ ',),'germ'),(('pillow','dad white pillow','dad pillow','dad ivory duvet pillow'),'pillow'),(('thermometer',),'thermometer'),(('clock ',),'clock'),(('banana candidate','second kenney banana'),'banana'),(('blue school bag','school front pouch','fabric loop','fabric bag'),'bag'),(('banana crate','crate kent','crate banana'),'crate'),(('bed ','mattress','apricot duvet'),'bed')]:
  if n.startswith(starts):return ret
 return 'set'
W,H=45,80;rows=[]
for k in ks:
 s.frame_set(k-base+1);C=s.camera.evaluated_get(d);P=C.matrix_world.translation;Q=C.matrix_world.to_quaternion();v=[];faces=[];labels=[];fr=C.data.view_frame(scene=s);mn=[min(p[i] for p in fr) for i in (0,1)];mx=[max(p[i] for p in fr) for i in (0,1)]
 for x in s.objects:
  ob=x.evaluated_get(d)
  if ob.hide_render or x.type not in ('MESH','FONT','CURVE'):continue
  if (ob.matrix_world.translation-P).length>C.data.clip_end*1.75:continue
  M=ob.matrix_world;me=ob.to_mesh();off=len(v);v.extend(M@p.co for p in me.vertices);me.calc_loop_triangles();faces.extend([tuple(off+i for i in t.vertices) for t in me.loop_triangles]);labels.extend([which(x)]*len(me.loop_triangles));ob.to_mesh_clear()
 tree=BVHTree.FromPolygons(v,faces,all_triangles=True);sets=defaultdict(list)
 for y in range(H):
  for x in range(W):
   loc=Q@Vector((mn[0]+(mx[0]-mn[0])*(x+.5)/W,mx[1]-(mx[1]-mn[1])*(y+.5)/H,fr[0].z));_,_,idx,_=tree.ray_cast(P,loc.normalized(),C.data.clip_end);sets[labels[idx] if idx is not None else 'none'].append((x,y))
 rows.append({'output_k':k,'source_F':2*k,'observed':{n:{'ltrb':[min(t[0] for t in a)/W,min(t[1] for t in a)/H,(max(t[0] for t in a)+1)/W,(max(t[1] for t in a)+1)/H],'hits':len(a)} for n,a in sets.items()}})
dest.write_text(json.dumps({'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'not_an_image':True,'ray_grid':[W,H],'rows':rows},indent=1));print('reviewed',len(rows),'actual native source-registered poses')
