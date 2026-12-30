"""Persistent source-loaded complete-scene physical preflight and actual render.
All native source PTS, original bodies, real structures, true support/pins.
"""
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
import sys,os,json,math,itertools,collections,time,hashlib
P=Path(__file__).resolve().parents[1];REV='G';src=P/f'scene06_bank_{REV}.py';g={'__file__':str(src),'__name__':'s06_guard'};os.environ['SCENE06_OUT']=f'audit/.S06_{REV}_guard';exec(compile(src.read_text().split("\nif __name__=='__main__':",1)[0],str(src),'exec'),g);b=g['b'];roles=['Son','Robber A','Robber B','Officer'];partnames=('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg');eps=.003;local_cache={};cache={};paircache={}
def bb(v):return [[min(q[i] for q in v) for i in range(3)],[max(q[i] for q in v) for i in range(3)]]
def tree(o):
 key=tuple(x for row in o.matrix_world for x in row);prev=cache.get(o.name)
 if prev and prev[0]==key:return prev[1]
 if o.name not in local_cache:local_cache[o.name]=([x.co.copy() for x in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
 verts,faces=local_cache[o.name];v=[o.matrix_world@x for x in verts];q=(v,bb(v),BVHTree.FromPolygons(v,faces),o.name,key);cache[o.name]=(key,q);return q
def near(a,z):return all(min(a[1][1][i],z[1][1][i])-max(a[1][0][i],z[1][0][i])>eps for i in range(3))
def signed(v,t):
 p,n,_,d=t.find_nearest(v);return 0 if p is None else (-d if (v-p).dot(n)<-eps else d)
def overlap(a,z):
 if not near(a,z):return 0
 k=(a[3],a[4],z[3],z[4],'cross')
 if k not in paircache:paircache[k]=len(a[2].overlap(z[2]))
 return paircache[k]
def distance(a,z):
 # Actual nearest vertices from both physical mesh surfaces.
 p=[z[2].find_nearest(v)[3] for v in a[0]]+[a[2].find_nearest(v)[3] for v in z[0]];return min(q for q in p if q is not None)
g['pose_scene'](1603);g['camera_scene'](1603);b.context.view_layer.update()
prop=[g['sole'],g['strap'],*g['baggeo'],g['mg']];propSet=set(prop)
structure=[o for o in g['bank'].children_recursive if o.type=='MESH' and not o.get('VFX_only') and o not in propSet];st={o.name:(o,tree(o),o.matrix_world.inverted_safe(),bb([v.co for v in o.data.vertices])) for o in structure}
grid=collections.defaultdict(set);step=1.6
def cells(bound):
 a,z=bound;return itertools.product(*(range(math.floor(a[i]/step),math.floor(z[i]/step)+1) for i in range(3)))
for n,(o,t,inv,lb) in st.items():
 for k in cells(t[1]):grid[k].add(n)
def structures(a):
 out=[];names=set().union(*(grid[k] for k in cells(a[1])))
 for k in names:
  o,z,inv,lb=st[k]
  if not near(a,z):continue
  key=(a[3],a[4],z[3],z[4],'solid')
  if key not in paircache:
   av=[inv@v for v in a[0]];vbb=bb(av)
   if any(min(vbb[1][i],lb[1][i])-max(vbb[0][i],lb[0][i])<=eps for i in range(3)):paircache[key]=None
   else:
    v=len(a[2].overlap(z[2]));dep=min([signed(p,z[2]) for p in a[0] if all(z[1][0][i]-eps<=p[i]<=z[1][1][i]+eps for i in range(3))] or [0]);paircache[key]=[a[3],k,v,dep] if v or dep<-eps else None
  if paircache[key]:out.append(paircache[key])
 return out
actors={n:[o for o in b.data.objects[n].children_recursive if o.type=='MESH' and not o.hide_render and not o.get('VFX_only')] for n in roles};floors=[tree(g[k]) for k in ('pave','inside','road','opwalk','grass')];bankfloor=tree(g['pave']);oldfloor=tree(g['p']['p']['teacherDesk'])
def supportverts(vv,floorlist,tol=.015):
 lo=min(v.z for v in vv);q=[]
 for v in vv:
  if v.z-lo>tol:continue
  for t in floorlist:
   p0,n,ix,d=t[2].ray_cast(v+V((0,0,.04)),V((0,0,-1)),.17)
   if p0 is not None and n.z>.5:q.append(v.z-p0.z)
 return dict(lowest_z=lo,count=len(q),min_gap=min(q,default=None),max_gap=max(q,default=None))
def ray(pt,floorlist):
 hits=[]
 for t in floorlist:
  p0,n,ix,d=t[2].ray_cast(pt+V((0,0,.04)),V((0,0,-1)),.17)
  if p0 is not None and n.z>.5:hits.append(pt.z-p0.z)
 return min(hits,key=abs) if hits else None
KEYS=[1603,1618,1630,1655,1660,1682,1683,1703,1753,1754,1764,1765,1770,1790,1815,1816,1824,1825,1826,1838,1844,1848,1849,1853,1855,1857,1860,1866,1876,1877,1898,1905,1906,1918,1935]
def assess(scan,label):
 rr=[];last_stance={};start=time.monotonic()
 for f in scan:
  g['pose_scene'](f);g['camera_scene'](f);b.context.view_layer.update();av={n:{o.name:tree(o) for o in oo if not o.hide_render} for n,oo in actors.items()};pp={o.name:tree(o) for o in prop};bad=[];head=[];cross=[];noncarrier=[];prop_pair=[];support_bad=[];grip_bad=[];contact={};rays={};m=g['meta'](f)
  for n,mm in av.items():
   for ns,a in mm.items():
    if ns==n+' | Head' or 'optical rims' in ns or 'beanie' in ns.lower() or (' cap' in ns.lower()):
     for k in ('Left Arm','Right Arm'):
      v=overlap(a,mm[n+' | '+k])
      if v:head.append([ns,n+' | '+k,v])
    bad+=structures(a)
  ab={n:bb([V(q) for a in mm.values() for q in a[1]]) for n,mm in av.items()}
  for na,nb in itertools.combinations(av,2):
   if any(min(ab[na][1][i],ab[nb][1][i])-max(ab[na][0][i],ab[nb][0][i])<=eps for i in range(3)):continue
   for a,at in av[na].items():
    for z,zt in av[nb].items():
     v=overlap(at,zt)
     if v:cross.append([a,z,v])
  for o in prop:
   pt=pp[o.name];bad+=structures(pt)
   for n,mm in av.items():
    for a,z in mm.items():
     bodypart=a.startswith(n+' | ') and a.rsplit(' | ',1)[-1] in partnames;headpart=('optical rims' in a or 'beanie' in a.lower() or ' cap' in a.lower() or a==n+' | Head')
     if not (bodypart or headpart):continue
     if o in (g['sole'],g['strap']) and a=='Son | Left Arm' and (m['sole_carrier'].startswith('SL.CH.SON') or f==1765):
      if f==1765:
       v=overlap(pt,z);dep=min([signed(vv,z[2]) for vv in pt[0] if all(z[1][0][i]-eps<=vv[i]<=z[1][1][i]+eps for i in range(3))] or [0]);contact.setdefault('sole_actual_release_contact',[]).append([o.name,v,dep])
       if dep<-.18:noncarrier.append([o.name,a,'deep release overlap',dep])
      continue
     if o in (g['sole'],g['strap']) and ((n=='Robber B' and 1824<=f<=1826) or (n=='Robber A' and 1843<=f<=1845)) and headpart:
      v=overlap(pt,z);contact.setdefault('comic_intentional_contact',[]).append(dict(target=a,mesh=o.name,overlap=v,nearest_distance=distance(pt,z)));continue
     if o in g['baggeo'] and o.name==g['bags'].get(n,(None,None))[1].name if n in g['bags'] else False:
      if a in (n+' | Left Arm',n+' | Right Arm') and m['bag_states'][n]['carrier'].startswith(n):continue
     if o==g['mg'] and ((f<=1908 and n=='Officer' and a==n+' | Right Arm') or (f>=1906 and n=='Son' and a==n+' | Left Arm')):
      if 1906<=f<=1908 and n=='Officer':
       v=overlap(pt,z);dep=min([signed(vv,z[2]) for vv in pt[0] if all(z[1][0][i]-eps<=vv[i]<=z[1][1][i]+eps for i in range(3))] or [0]);contact.setdefault('award_actual_transfer_contact',[]).append([o.name,v,dep])
       if dep<-.18:noncarrier.append([o.name,a,'deep award transfer overlap',dep])
      continue
     v=overlap(pt,z)
     if v:noncarrier.append([o.name,a,v])
  groups=[[g['sole'],g['strap']],g['baggeo'][:1],g['baggeo'][1:],[g['mg']]]
  for aa,zz in itertools.combinations(groups,2):
   for o in aa:
    for p0 in zz:
     award=(o==g['mg'] or p0==g['mg']) and (o in (g['sole'],g['strap']) or p0 in (g['sole'],g['strap']))
     if award and f>=1906:continue
     v=overlap(pp[o.name],pp[p0.name])
     if v and award and 1903<=f<=1905:
      m0=pp[g['mg'].name];ot=pp[p0.name if o==g['mg'] else o.name];dep=min([signed(vv,ot[2]) for vv in m0[0] if all(ot[1][0][i]-eps<=vv[i]<=ot[1][1][i]+eps for i in range(3))] or [0]);contact.setdefault('true award loop approaches same sole',[]).append([v,dep])
      if dep>=-.14:continue
     if v:prop_pair.append([o.name,p0.name,v])
  for n in roles:
   mm=av[n]
   if n in m['gaits']:
    s=m['gaits'][n];k=s['support_side'];U=g['Jr'][n];actual=None
    if k!='BOTH':
     o=b.data.objects[n+' | '+k];vi=s['support_id'];v=o.matrix_world@o.data.vertices[vi].co;anchor=V(s['planned_contact']);pind=(v-anchor).length;key=(n,k,s['anchor_s'],vi,tuple(s['planned_contact']));drift=(v-last_stance.setdefault(key,v.copy())).length;gap=ray(v,floors);actual=dict(support_side=k,vertex=vi,actual=list(v),anchor=list(anchor),pin=pind,drift=drift,gap=gap)
     if gap is None or abs(gap-.002)>.012 or pind>1e-5 or drift>1e-5:support_bad.append([n,actual])
    else:
     ss={k:supportverts(mm[n+' | '+k][0],floors) for k in ('Left Leg','Right Leg')};actual=ss
     if any(t['count']==0 for t in ss.values()):support_bad.append([n,ss])
    rays[n]=actual
   elif n in m['falls']:
    x=m['falls'][n];v=V(x['actual_support']);gap=ray(v,[bankfloor]);rays[n]=dict(**x,gap=gap)
    if gap is None or abs(gap-.002)>.015 or x['actual_pin']>1e-5 or x['support_lowest_z']<-.006:support_bad.append([n,rays[n]])
   else:
    ss={k:supportverts(mm[n+' | '+k][0],floors) for k in ('Left Leg','Right Leg')};rays[n]=ss
    if any(t['count']==0 or t['min_gap']<-.003 or t['min_gap']>.018 for t in ss.values()):support_bad.append([n,ss])
  for n,(root,o) in g['bags'].items():
   pt=pp[o.name];car=m['bag_states'][n]['carrier']
   if car=='BANK_PAVEMENT':
    r=supportverts(pt[0],[bankfloor]);rays['bag '+n]=r
    if r['count']==0 or r['min_gap']<-.003 or r['min_gap']>.018:support_bad.append(['bag '+n,r])
   elif car.startswith(n):
    U=g['Jr'][n];pin=(g['palm'](U,'Left Arm')+g['palm'](U,'Right Arm'))*.5;actual=root.matrix_world@V((0,0,1.20));pinerr=(actual-pin).length;d={k:distance(pt,av[n][n+' | '+k]) for k in ('Left Arm','Right Arm')};contact['bag '+n]=dict(pin=pinerr,surface_distance=d)
    if pinerr>1e-5 or min(d.values())>.20:grip_bad.append(['bag '+n,contact['bag '+n]])
  if m['sole_pin'] is not None and m['sole_pin']>1e-5:grip_bad.append(['sole pin',m['sole_pin']])
  if m['medal_pin'] is not None:
   dd=distance(pp[g['mg'].name],av['Officer']['Officer | Right Arm']);contact['Officer actual medal palm_surface']=dict(pin=m['medal_pin'],distance=dd)
   if m['medal_pin']>1e-5 or dd>.18:grip_bad.append(['medal palm',contact['Officer actual medal palm_surface']])
  if f>=1906:
   delta=max(abs(m['medal_same_sole_local'][i][j]-g['medalLocal'][i][j]) for i in range(4) for j in range(4));d=min(distance(pp[g['mg'].name],pp[o.name]) for o in (g['sole'],g['strap']));contact['medal_touch']=dict(attach_delta=delta,actual_surface_distance=d)
   if delta>1e-5 or d>.20:grip_bad.append(['medal touch',contact['medal_touch']])
  if f in (1825,1844):
   n='Robber B' if f==1825 else 'Robber A';ds=[]
   for z,a in av[n].items():
    if z==n+' | Head' or 'beanie' in z.lower():
     for o in (g['sole'],g['strap']):ds.append(distance(pp[o.name],a))
   dv=min(ds);contact['actual_hit_surface_distance']=dv
   if dv>.23:grip_bad.append(['comic tap missing contact',n,dv])
  pv=[o.matrix_world@v.co for o in g['phone_geometry'] for v in o.data.vertices]+[o.matrix_world@q.center for o in g['phone_geometry'] for q in o.data.polygons];phsupport=supportverts(pv,[oldfloor]);rays['previous_same_phone_offscreen_rest']=phsupport
  if phsupport['count']==0 or phsupport['min_gap']<-.003 or phsupport['min_gap']>.020:support_bad.append(['prior phone offscreen source table',phsupport])
  cam=g['cam'];pts=[cam.matrix_world.translation]+[cam.matrix_world@(v*(.12/abs(v.z))) for v in cam.data.view_frame(scene=g['S'])];lens=[]
  for n,t in list((k,x[1]) for k,x in st.items())+[(k,v) for mm in av.values() for k,v in mm.items()]+[(k,v) for k,v in pp.items()]:
   for v in pts:
    if all(t[1][0][i]<v[i]<t[1][1][i] for i in range(3)) and signed(v,t[2])<-eps:lens.append(n);break
  legacy=[o.name for o in b.context.scene.objects if o.type=='MESH' and not o.hide_render and o.name.startswith(('Who me','Brain freeze','Fine','Nope','Showoff','System crash'))]
  m.update(structure=bad,head=head,cross=cross,noncarrier=noncarrier,prop_pair=prop_pair,support_bad=support_bad,grip_bad=grip_bad,lens=lens,legacy=legacy,support_rays=rays,contact=contact)
  if REV=='G' and ((1683<=f<=1753) or (1816<=f<=1876)):
   def bounds(oo):
    vv=[g['land'](o.matrix_world@V(v)) for o in oo for v in o.bound_box]
    return [min(v[0] for v in vv),min(v[1] for v in vv),max(v[0] for v in vv),max(v[1] for v in vv),min(v[2] for v in vv)]
   if f<1754:
    hh=[o for o in actors['Son'] if o.name=='Son | Head' or 'optical rims' in o.name or ('hair' in o.name.lower() and not o.hide_render)]
    m['camera_readability']=dict(head_optics=bounds(hh),same_sole=bounds([g['sole'],g['strap']]),actual_lens=g['cam'].data.lens,actual_shift=[g['cam'].data.shift_x,g['cam'].data.shift_y])
   else:
    m['camera_readability']={n:bounds([o for o in actors[n] if o.name==n+' | Head' or 'beanie' in o.name.lower()]) for n in ('Robber A','Robber B')};m['camera_readability']['actual_lens']=g['cam'].data.lens;m['camera_readability']['same_sole']=bounds([g['sole'],g['strap']])
    ds=[pp[o.name][2].find_nearest(cam.matrix_world.translation)[3] for o in (g['sole'],g['strap'])];m['camera_readability']['true_camera_to_same_sole_surface']=min(x for x in ds if x is not None)
   m['camera_readability']['actual_camera_clip_end']=cam.data.clip_end
  rr.append(m)
  if len(rr)==1 or f%30==0 or f in (1825,1844,1906):print('S06',f,'structure',len(bad),bad[:2],'head',len(head),head[:1],'cross',len(cross),cross[:2],'noncarrier',len(noncarrier),noncarrier[:2],'prop',len(prop_pair),prop_pair[:2],'support',len(support_bad),support_bad[:1],'grip',len(grip_bad),grip_bad[:2],'lens',lens[:2],flush=True)
 keys=('structure','head','cross','noncarrier','prop_pair','support_bad','grip_bad','lens','legacy');issues={k:[(m['f'],m[k]) for m in rr if m[k]] for k in keys};report=dict(scene='S06',rev=REV,label=label,checked_native=len(rr),solid_count=len(st),actual_source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),all_clear=not any(issues.values()),issues=issues,frames=rr,elapsed=time.monotonic()-start)
 (P/'audit'/f'S06_{REV}_{label}_guard.json').write_text(json.dumps(report,indent=2)+'\n');print('S06 GUARD',REV,label,len(rr),{k:len(v) for k,v in issues.items()},report['elapsed'],flush=True);return report
# Required genuine exact MISC bank actually loaded/packed fake user now.
bank_face_inventory={role:{str(k):dict(image=g['MISC'][role,k][1].name,packed=bool(g['MISC'][role,k][1].packed_file),fake_user=bool(g['MISC'][role,k][1].use_fake_user)) for k in ids} for role,ids in g['required'].items()};assert all(q['packed'] and q['fake_user'] for d in bank_face_inventory.values() for q in d.values());(P/'audit'/f'S06_{REV}_required_misc_inventory.json').write_text(json.dumps(bank_face_inventory,indent=2)+'\n')

args=sys.argv[sys.argv.index('--')+1:]
assert args and args[0] in ('full','snap','guard')
mode=args[0];frames=sorted({int(x) for x in args[1:]}) if args[1:] else list(range(1603,1936))
assert frames and all(1603<=f<=1935 for f in frames)
full=assess(list(range(1603,1936)),'portable_full')
assert full['all_clear']
if mode!='guard':
 out=Path(os.environ['SLIPPER_CURRENT_OUTPUT']);out.mkdir(parents=True,exist_ok=True)
 for f in frames:
  g['pose_scene'](f);g['camera_scene'](f);g['S'].render.filepath=str(out/f'f{f:05d}.png');b.ops.render.render(write_still=True)
print('Current native S06-G physical full replay passed and actual samples rendered',len(frames)if mode!='guard'else 0,flush=True)
