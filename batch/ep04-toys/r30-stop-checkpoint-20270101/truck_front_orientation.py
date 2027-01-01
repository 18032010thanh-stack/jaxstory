import bpy as b,numpy as np,sys,collections,json
from pathlib import Path
b.ops.wm.read_factory_settings(use_empty=True);b.ops.import_scene.gltf(filepath=sys.argv[sys.argv.index('--')+1]);o=next(x for x in b.data.objects if x.type=='MESH')
m=o.data;uv=m.uv_layers.active;ma=m.materials[0];n=next(x for x in ma.node_tree.nodes if x.type=='TEX_IMAGE' and any(t.to_socket.name=='Base Color'for t in x.outputs['Color'].links));im=n.image;w,h=im.size
rgba=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(rgba);rgba=rgba.reshape((h,w,4))
v=np.asarray([tuple(x.co)for x in m.vertices]);ids=np.array([x.vertex_index for x in m.loops],int);p=v[ids]
u=np.asarray([tuple(x.uv)for x in uv.data]);xy=np.floor(u*np.array([w,h])).astype(int);xy=np.minimum(np.maximum(xy,0),np.array([w-1,h-1]));c=rgba[xy[:,1],xy[:,0],:3]
# Actual cabin glass color in upper body (wheel darkness excluded) vs rear.
for side in (-1,1):
 for zlo,zhi in ((-.08,.08),(.08,.23),(.23,.34)):
  mask=(side*p[:,1]>.52)&(p[:,2]>zlo)&(p[:,2]<zhi)
  q=c[mask];red=(q[:,0]>1.6*np.maximum(q[:,1],q[:,2]))&(q[:,0]>.1)
  dark=np.max(q,axis=1)<.24
  print(side,zlo,zhi,len(q),'dark_frac',float(np.mean(dark)),'red_frac',float(np.mean(red)),'median',np.median(q,axis=0).tolist())
