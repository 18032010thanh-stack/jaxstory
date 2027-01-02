"""S01 exact source-cut optical continuity and actual selected prop grip; independent opposite proof not assumed."""
import bpy as b,sys,json,hashlib,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
s=b.context.scene;o=s.objects;dg=b.context.evaluated_depsgraph_get();out=Path(sys.argv[-1]);cam=s.camera;R=[(0,31),(32,60),(61,102),(103,162),(163,183)];groups={};rows=[];prev=None
def tree(z):
 e=z.evaluated_get(dg);m=e.to_mesh();vs=[e.matrix_world@v.co for v in m.vertices];t=BVHTree.FromPolygons(vs,[tuple(p.vertices)for p in m.polygons]);e.to_mesh_clear();return t
for k in range(184):
 f=k+1;s.frame_set(f);cur=cam.matrix_world;pos=cur.translation.copy();fw=cur.to_quaternion()@Vector((0,0,-1));up=cur.to_quaternion()@Vector((0,1,0));r=next((a,z)for a,z in R if a<=k<=z);box=groups.setdefault(r,[0,0]);w=o['Dad ivory duvet pillow'];wr={'k':k}
 if k!=r[0]:
  box[0]=max(box[0],(pos-prev[0]).length);box[1]=max(box[1],math.degrees(fw.angle(prev[1])),math.degrees(up.angle(prev[2])))
 if 103<=k<=140:
  cloth=tree(w);wr['palms']=[len(cloth.overlap(tree(o[t+' Hand | sculpt'])))for t in ('Left','Right')];wr['pillow_torso']=len(cloth.overlap(tree(o['Torso | sculpt'])))
 prev=pos,fw,up;rows.append(wr)
out.write_text(json.dumps({'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'range':[0,183],'source_cut_camera':[[*r,*v]for r,v in groups.items()],'frames':rows},separators=(',',':')))
