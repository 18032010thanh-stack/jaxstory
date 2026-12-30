"""S06 G final grouped scene correction over exact F verified actual.
Source-directed camera emphasis in two full narrative ranges and bounded
physical same rigid projectile tangent adjustment only at source hit beats.
All actors, stock pivots, shoreline, source release/award and other201 native
frames remain exact F. No new prop or body/structure changes.
"""
from pathlib import Path
import os,sys,json,hashlib,math
BASE=Path(__file__).resolve().parent;Fsrc=BASE/'scene06_bank_F.py';assert hashlib.sha256(Fsrc.read_bytes()).hexdigest()=='27f5027bdd26dd35d4861a5f5a35fa2cefc378c39aba2c4e82eaa44d8ae6261c';assert hashlib.sha256((BASE/'S06_E_award_withdrawal.json').read_bytes()).hexdigest()=='26a920ebde6c26d819d7664d67a836902b055f481e64922823a16ec3caad6046'
exec(compile(Fsrc.read_text().split("\nif __name__=='__main__':",1)[0],str(Fsrc),'exec'),globals())
from mathutils.bvhtree import BVHTree
FG_projectile=projectile;FG_pose=pose_scene;FG_camera=camera_scene;GCFG=BASE/'S06_G_camera_contact_config.json';GC=json.loads(GCFG.read_text())
def gtree(o):
 vv=[o.matrix_world@x.co for x in o.data.vertices];return vv,BVHTree.FromPolygons(vv,[tuple(p.vertices) for p in o.data.polygons])
def closest_pair(src,target):
 ss=[(o.name,*gtree(o)) for o in src];tt=[(o.name,*gtree(o)) for o in target];cand=[];ov=0
 for sn,sv,st in ss:
  for tn,tv,tr in tt:
   ov+=len(st.overlap(tr))
   # Real nearest vertices to opposite mesh surface (both directions).
   for v in sv:
    p0,n,i,dist=tr.find_nearest(v)
    if p0 is not None:cand.append((dist,p0-v,sn,tn,list(v),list(p0)))
   for v in tv:
    p0,n,i,dist=st.find_nearest(v)
    if p0 is not None:cand.append((dist,v-p0,sn,tn,list(p0),list(v)))
 return min(cand,key=lambda x:x[0]),ov
def solve_contact(f,role):
 FG_pose(f);FG_camera(f);b.context.view_layer.update();p0,q=FG_projectile(f);orig=[sole,strap];tgt=[o for o in b.data.objects[role].children_recursive if o.type=='MESH' and not o.hide_render and (o.name==role+' | Head' or 'beanie' in o.name.lower())];assert len(tgt)>=1
 nearest,ov=closest_pair(orig,tgt);dist=nearest[0];assert ov==0 and dist<.23;dv=nearest[1];safe=max(0,1-.008/max(.000001,dist));d=dv*safe
 def probe(frac):
  setshoe(p0+d*frac,q);b.context.view_layer.update();nn,ov=closest_pair(orig,tgt);return nn,ov
 now,n=probe(1.0);frac=1.;boundary=None
 if n:
  lo,hi=0.,1.
  for i in range(13):
   mid=(lo+hi)/2;c,k=probe(mid)
   if k:hi=mid
   else:lo=mid
  frac=lo;now,n=probe(frac);boundary=(hi-lo)*d.length
 assert n==0
 d*=frac;assert now[0]<=.016 or boundary is not None,(f,dist,now[0],boundary)
 record=dict(frame=f,target_role=role,original_source_surface_gap=dist,original_closest_pair=[nearest[2],nearest[3],nearest[4],nearest[5]],delta_world=list(d),corrected_actual_vertex_surface_gap=now[0],actual_overlap_triangles=0,exact_triangle_contact_boundary_bracket=boundary)
 setshoe(p0,q);b.context.view_layer.update();return record
actual_contact=[solve_contact(1825,'Robber B'),solve_contact(1844,'Robber A')]
if 'contact_corrections' in GC:
 for n,z in zip(actual_contact,GC['contact_corrections']):
  assert n['frame']==z['frame'] and max(abs(a-b) for a,b in zip(n['delta_world'],z['delta_world']))<1e-7
else:
 GC['contact_corrections']=actual_contact;GCFG.write_text(json.dumps(GC,indent=2)+'\n')
GDELTAS={k['frame']:V(k['delta_world']) for k in GC['contact_corrections']}
def projectile(f):
 p0,q=FG_projectile(f);wB=e(f,1822,1825)*(1-e(f,1825,1827));wA=e(f,1842,1844)*(1-e(f,1844,1847))
 if 1849<f<1876:
  c=GC['offscreen_rebound'];a0=FG_projectile(c['start'])[0];prev=FG_projectile(c['start']-1)[0];z0=FG_projectile(c['end'])[0];dt=c['end']-c['start'];u=(f-c['start'])/dt;c1=a0+(a0-prev)*(dt/3);c2=w(c['control2_local']);p0=cubic(a0,c1,c2,z0,u)
 return p0+GDELTAS[1825]*wB+GDELTAS[1844]*wA,q
def camera_scene(f):
 if 1683<=f<=1753:
  FG_camera(f);t=e(f,1683,1753);cc=GC['source_challenge_push'];setcam(w((-5.50,-10.1,4.25)),w((-5.45,-14.35,3.0)),cc['lens_base']+(cc['lens_final']-cc['lens_base'])*t)
  fit_eye(J['Head'].matrix_world@V((0,-.54,.44)),cc['eye_start'][0],cc['eye_start'][1]+(cc['eye_final'][1]-cc['eye_start'][1])*t);b.context.view_layer.update()
 elif 1816<=f<=1876:
  FG_camera(f);cc=GC['high_angle_native'][str(f)];setcam(w(cc['pos']),w(cc['aim']),cc['lens']);b.context.view_layer.update()
 else:FG_camera(f)
# Original F pose_scene uses global projectile function, now physically
# adjusted only at the two source comic hit cues above. Original source
# pose and hand/award/gait/other physical object code untouched.
print('S06 G actual small contact tangent',GC['contact_corrections'],flush=True)
if __name__=='__main__':
 ff=list(range(1603,1936)) if MODE=='motion' else FARGS or [1683,1703,1753,1816,1825,1835,1844,1849,1856,1866,1876];rr=[]
 for f in ff:
  pose_scene(f);camera_scene(f);rr.append(meta(f));S.render.filepath=str(OUT/f'f{f:05}.png');b.ops.render.render(write_still=True)
 (OUT/'camera_contact.json').write_text(json.dumps(dict(scene='S06-G',native_range=[min(ff),max(ff)],frames=rr),indent=2))
