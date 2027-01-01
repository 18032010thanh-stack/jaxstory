"""Ray -> first genuine native surface IDs only. Produces geometry/framing statistics, not a raster."""
import bpy as b, numpy as np,os,math,json,time,hashlib
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
p=Path(__import__('os').environ['FAMILY_EPISODE_WORK']).resolve();ds=p/'S01';s=b.context.scene;d=b.context.evaluated_depsgraph_get();iv=json.loads((ds/'inventory.json').read_bytes());own={x['object']:n for n,v in iv['actors'].items() for x in v['parts']};src={
27:{'Dad':[102,165,270,374],'Dad hairFace':[162,165,230,238],'Dad limbs':[102,214,270,308],'Redhead':[0,212,91,432],'desktop':[100,320,270,480],'ceiling':19},
70:{'Dad':[0,130,123,480],'Dad limbs':[0,153,123,351],'monitor':[29,90,270,307],'desktop':[0,269,270,457],'keyboard':[93,315,170,352],'type':[131,144,256,267],'ceiling':1},
100:{'Dad':[0,168,255,399],'Dad hairFace':[110,168,177,230],'Dad limbs':[0,215,254,369],'Redhead':[0,200,59,332],'desktop':[0,305,234,480],'keyboard':[0,308,114,381],'ceiling':12},
136:{'Dad':[27,102,270,388],'Dad hairFace':[174,131,254,204],'Dad limbs':[27,103,270,332],'desktop':[151,329,270,454],'ceiling':19},
190:{'Dad':[0,60,270,470],'Dad hairFace':[173,60,270,192],'Dad limbs':[0,94,270,310],'desktop':[127,435,270,480],'ceiling':3}}
def labels(n):
 gs=[]
 if n in own:
  gs.append(own[n])
  if 'head' in n.lower().replace('redhead','') or 'hair' in n.lower():gs.append(own[n]+' hairFace')
  if 'Hand' in n or 'Arm' in n:gs.append(own[n]+' limbs')
 if n in ['Desk actual desktop','Joinery right hand writing return']:gs.append('desktop')
 if n=='Kenney keyboard':gs.append('keyboard')
 if n=='Kenney monitor' or n=='Anonymous profile display' or n.startswith(('Profile actual','Anonymous silhouette')):gs.append('monitor')
 if n.startswith('Profile actual') or n.endswith(' words'):gs+=['type',n]
 if 'ceiling' in n.lower():gs+=['ceiling']
 return gs
seg=[int(k)for k in os.environ.get('SEG','27,70,100,136,190').split(',')];search=int(os.getenv('SEARCH','0'));X,Y=(28,50)if search else(108,192);gscore=np.array([270,480,270,480]);rr=np.random.default_rng(1669342);allout={};t=time.monotonic()
for k in seg:
 s.frame_set(k+1);cam=s.camera;cl=[];tri=[];vindex=0;parts=[];names=[];gps=[];bygroup={}
 for o in s.objects:
  if o.type not in ('MESH','FONT','CURVE') or o.hide_render or(search and o.parent and o.parent.type=='CAMERA'):continue
  e=o.evaluated_get(d);me=e.to_mesh()
  if not len(me.polygons):continue
  me.calc_loop_triangles();v=np.empty(3*len(me.vertices),np.float32);me.vertices.foreach_get('co',v);mt=np.array(e.matrix_world);vv=v.reshape(-1,3)@mt[:3,:3].T+mt[:3,3];tt=np.empty(3*len(me.loop_triangles),np.int32);me.loop_triangles.foreach_get('vertices',tt)
  names.append(o.name);ls=labels(o.name);gps.append(ls);cl.append(vv);tri.append(tt.reshape(-1,3)+vindex);vindex+=len(vv);parts.extend([len(names)-1]*(len(tt)//3));e.to_mesh_clear()
  for n in ls:bygroup.setdefault(n,[]).append(vv)
 tree=BVHTree.FromPolygons(np.vstack(cl),np.vstack(tri),all_triangles=True);null=len(names);gps.append(['WORLD']);names.append('WORLD');allcols=sorted({n for g in gps for n in g});ids={v:i for i,v in enumerate(allcols)};garr=np.zeros((len(names),len(ids)),bool)
 for i,row in enumerate(gps):
  for z in row:garr[i,ids[z]]=True
 xx=np.tile(np.arange(X),Y);yy=np.repeat(np.arange(Y),X);uvx=[(j+.5)/X-.5 for j in range(X)];uvy=[.5-(j+.5)/Y for j in range(Y)];tgt=src[k];refkey='monitor'if k==70 else'Dad hairFace';anchor=V(np.median(np.vstack(bygroup[refkey]),axis=0));cv=np.array(tgt[refkey])/gscore;cp=(cv[:2]+cv[2:])*.5
 def eval(pr):
  cx,cy,cz,yaw,pitch,L=pr;cx0=math.cos;sn=math.sin;fw=V((sn(yaw)*cx0(pitch),cx0(yaw)*cx0(pitch),sn(pitch)));right=V((cx0(yaw),-sn(yaw),0));up=right.cross(fw);orig=V((cx,cy,cz))+fw*cam.data.clip_start;ts=[];h=[right*(u*18/L)for u in uvx]
  for uv in uvy:
   base=fw+up*(uv*32/L)
   for x in h:
    a=tree.ray_cast(orig,base+x,129)[2];ts.append(parts[a]if a is not None else null)
  hits=garr[np.asarray(ts)];values={}
  for gi,nn in enumerate(allcols):
   a=hits[:,gi];cnt=a.sum()
   if cnt:values[nn]={'count':int(cnt),'area_pct':round(cnt*100/(X*Y),3),'bbox':[round(j,4)for j in [xx[a].min()/X,yy[a].min()/Y,(1+xx[a].max())/X,(1+yy[a].max())/Y]]}
  sc=0.
  for nn,box in tgt.items():
   if nn=='ceiling':sc+=2*(values.get(nn,{}).get('area_pct',0)/100-box/100)**2;continue
   if nn=='type'and k!=70:continue
   wt={'Dad':1.1,'Dad hairFace':2.,'Dad limbs':.5,'Redhead':1.5,'desktop':.9,'keyboard':.5,'monitor':1.65,'type':.72}.get(nn,.6);wg=np.array([.72,1,1,.9]);
   if nn=='Redhead'and k==27:wt=2.6;wg=np.array([.55,1.8,.6,1.7])
   if nn=='Redhead'and k==100:wt=1.0
   if nn=='desktop'and k!=100:wg=np.array([.55,.9,.3,.55])
   if nn not in values:sc+=wt*.88;continue
   vb=np.array(values[nn]['bbox']);ref=np.array(box)/gscore;sc+=wt*((vb-ref)**2@wg)
   if nn=='Dad' and k==70:
    h0=vb[3]-vb[1];sc+=1.8*max(0,.64-h0)**2+2*max(0,.12-values[nn]['area_pct']/100)**2
  if k in (136,190):sc+=9.*values.get('Redhead',{}).get('area_pct',0)/100
  if k in (100,190):sc+=7.*values.get('monitor',{}).get('area_pct',0)/100
  sc+=10.*values.get('WORLD',{}).get('area_pct',0)/100
  return float(sc),values
 def gen():
  if k==27:bounds=[(-9.9,11),(-25,-6),(3.9,10),(1.5,3.4)]
  elif k==70:bounds=[(-12,.8),(1.1,9.8),(4.1,9.8),(3.1,6.7)]
  elif k==100:bounds=[(1.,14.6),(-16,4.5),(4.4,11.7),(1.55,3.1)]
  elif k==136:bounds=[(-9.,10.),(-18,-6),(4.0,10),(2.1,4.5)]
  else:bounds=[(-6.,7.8),(-15.,-6),(3.7,9.7),(3.25,5.2)]
  x,y,z,scale=[rr.uniform(*r)for r in bounds];v=anchor-V((x,y,z));L=max(14,min(73,v.length*scale));fw=v.normalized();right=fw.cross(V((0,0,1))).normalized();up=right.cross(fw);target=cp+rr.uniform(-.06,.06,2);nw=(fw-right*((target[0]-.5)*18./L)+up*((target[1]-.5)*32./L)).normalized();return np.array([x,y,z,math.atan2(nw.x,nw.y),math.asin(nw.z),L])
 fwd=cam.matrix_world.to_quaternion()@V((0,0,-1));pp=np.array([*cam.matrix_world.translation,math.atan2(fwd.x,fwd.y),math.asin(fwd.z),cam.data.lens]);out=[]
 for i in range(search+1):
  if i==0:pr=pp
  elif i<search*.46 or i%5==1:pr=gen()
  else:pr=out[int(rr.integers(0,min(6,len(out))))][1]+rr.normal(0,[.77,.77,.40,.052,.035,2.6])*(1.3-i/search);pr[-1]=max(14,pr[-1])
  a,vs=eval(pr);out.append((a,pr,vs));out.sort(key=lambda z:z[0]);out=out[:7]
 sc,pr,vs=out[0];allout[k]={'pose':pr.tolist(),'score':sc,'actual_visible':vs};print(k,round(sc,4),{n:(r['bbox'],r['area_pct'])for n,r in vs.items()if n in ['Dad','Redhead','monitor','desktop','type','WORLD']},'elapsed',round(time.monotonic()-t,2),flush=True);(p/os.environ.get('REPORT','optical-measurements.json')).write_text(json.dumps({'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'geometry_only_no_pixels':True,'ray_grid':[X,Y],'source_rects':src,'rows':allout},indent=1))
