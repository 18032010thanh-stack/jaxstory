"""EP04 V1.1 source-locked original wheel roll and actual source-led hallway motion. No render."""
import bpy as b,math,json,collections
from mathutils import Vector as V,Quaternion as Q
def PchipInterpolator(T,Y):
 d=[(b-a)/(w-z) for a,b,z,w in zip(Y,Y[1:],T,T[1:])]
 slopes=[d[0],*[0. if a*b<=0 else 2*a*b/(a+b) for a,b in zip(d,d[1:])],d[-1]]
 def value(k):
  i=next((i for i,a in enumerate(T[1:]) if k<=a),len(d)-1);h=T[i+1]-T[i];q=(k-T[i])/h
  return (2*q**3-3*q*q+1)*Y[i]+(q**3-2*q*q+q)*h*slopes[i]+(-2*q**3+3*q*q)*Y[i+1]+(q**3-q*q)*h*slopes[i+1]
 return value

def apply():
 S=b.context.scene; O=b.data.objects
 D=O['DAD | R6']; R=O['Redhead']; T=O['P01 unique carry-size fire engine']; C=O['01F Prone push below eye level']
 S.frame_set(197);b.context.view_layer.update()
 root197=R.location.copy();root197.x-=.128;r197=R.rotation_quaternion.copy();yt197=T.location.y; 
 feet0=[O['Redhead '+k+' Leg'].rotation_euler.copy() for k in ('Left','Right')]
 head=O['Redhead Head'];h197=head.rotation_euler.copy()
 rapt=[]
 for f in range(172,221):
  S.frame_set(f)
  rapt.append((f,D.location.copy(),T.location.copy(),head.rotation_euler.copy(), C.location.copy(),C.rotation_quaternion.copy()))
 shape=PchipInterpolator((172,179,187,197,207,220),(2.48,2.48,1.66,0.,-.91,-1.71))
 def key(o,path,value,f):
  setattr(o,path,value);o.keyframe_insert(path,frame=f)
 def lin(o,props,begin,end):
  for fc in o.animation_data.action.fcurves:
   if fc.data_path not in props:continue
   for k in fc.keyframe_points:
    if begin<=k.co.x<=end:k.interpolation='LINEAR'
   fc.update()
 # Root and same unique toy travel together with exactly retained native relative distance from R25;
 # at f197 world Dad, prop, observer and camera values remain byte-semantic equivalent.
 for f,base,prop,oldh,oldcp,oldcq in rapt:
  S.frame_set(f)
  new_y=float(yt197+shape(f));delta=V((0,new_y-prop.y,0))
  key(D,'location',base+delta,f)
  key(T,'location',prop+delta,f)
  key(R,'location',root197,f);key(R,'rotation_quaternion',r197,f)
  for side,q in zip(('Left','Right'),feet0):key(O['Redhead '+side+' Leg'],'rotation_euler',q,f)
  # At source he first watches the toy to his left; chin follows and previous arms give alarm
  # before he returns to exact camera-visible motion witness. Feet remain in actual contact.
  h=oldh.copy()
  if f<197:
   u=min(1,max(0,(197-f)/25));h.z-=math.radians(9)*u
  else:
   u=min(1,max(0,(f-197)/23));h.z-=math.radians(9)*u
  if f==197:h=h197
  key(head,'rotation_euler',h,f)
  # Maintain same lens and original focal 197 composition, then allow a subtle target follow;
  # no extra shot. At cut-onset the body/prop depth creates naturally wider composition.
  u=max(0.,(f-197)/23)
  newq=oldcq if u==0 else (Q((0,0,1),math.radians(-2.7)*u*u)@oldcq).normalized()
  key(C,'rotation_quaternion',newq,f)
 for ob,props in [(D,{'location'}),(T,{'location'}),(R,{'location','rotation_quaternion'}),(head,{'rotation_euler'}),(C,{'rotation_quaternion'}),*[(O['Redhead '+side+' Leg'],{'rotation_euler'}) for side in ('Left','Right')]]:
  lin(ob,props,172,220)

 S=b.context.scene; O=b.data.objects;T=O['P01 unique carry-size fire engine'];m=O[T.name+' mesh 0']
 assert len(m.data.vertices)==17086 and T['asset_sha256']=='fc5e943794929889aed96ff6c7dc24e35a01e81352fe7196df6bcc19ac0e4a68'
 points=[v.co.copy() for v in m.data.vertices]
 links0=[set() for _ in points]
 for edge in m.data.edges:
  u,v=edge.vertices;links0[u].add(v);links0[v].add(u)
 seen=set();parts=[]
 for i in range(len(points)):
  if i in seen:continue
  comp=[];agenda=[i];seen.add(i)
  while agenda:
   x=agenda.pop();comp.append(x)
   for y in links0[x]:
    if y not in seen:seen.add(y);agenda.append(y)
  vs=[points[i] for i in comp]
  parts.append({'vertices':len(comp),'min':tuple(min(v[i] for v in vs) for i in range(3)),'max':tuple(max(v[i] for v in vs) for i in range(3)),'indices':sorted(comp)})
 parts.sort(key=lambda x:-x['vertices'])
 tread_ids=[10,13,15,22]
 points=[v.co.copy() for v in m.data.vertices]
 topmap=[]
 for i in tread_ids:
  p=parts[i]
  a,z=map(V,(p['min'],p['max']));c=(a+z)/2
  assert abs(c.x)>.57 and abs(c.y)>.45 and -.53<c.z<-.47
  topmap.append((i,c,min((z.z-a.z)*.5,(z.y-a.y)*.53)))
 assert len(topmap)==4
 grp={}
 for i,p in enumerate(parts):
  a,z=map(V,(p['min'],p['max']));cp=(a+z)/2
  k,(_,ctr,radius)=min(enumerate(topmap,start=1),key=lambda row: (row[1][1]-cp).length)
  radial=max(math.hypot(points[v].y-ctr.y,points[v].z-ctr.z) for v in p['indices'])
  signed=all(points[v].x*ctr.x>0 for v in p['indices'])
  width=max(abs(v) for v in (a.x-ctr.x,z.x-ctr.x))
  if signed and width<=.065 and radial<=max(.308,radius*1.19) and z.z<-.20:
   grp[i]=k
 assert all(i in grp for i in tread_ids),grp
 jmap=[0]*len(points)
 for i,k in grp.items():
  for v in parts[i]['indices']: jmap[v]=k
 counts=dict(collections.Counter(jmap))
 assert all(counts[k]>=170 for k in range(1,5)),counts
 m.data=m.data.copy()
 attr=m.data.attributes.new('family_original_wheel_group','INT','POINT')
 attr.data.foreach_set('value',jmap)
 nd=b.data.node_groups.new('Jax true original P01 rolling wheels','GeometryNodeTree')
 nd.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 ang=nd.interface.new_socket(name='Wheel Rotation Radians',in_out='INPUT',socket_type='NodeSocketFloat');ang.min_value=-60.;ang.max_value=60.
 nd.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 nodes=nd.nodes;links=nd.links;src=nodes.new('NodeGroupInput');dst=nodes.new('NodeGroupOutput')
 at=nodes.new('GeometryNodeInputNamedAttribute');at.data_type='INT';at.inputs['Name'].default_value=attr.name
 pt=nodes.new('GeometryNodeInputPosition')
 chain=src.outputs['Geometry']
 for group,(_,center,radius) in enumerate(topmap,start=1):
  comp=nodes.new('FunctionNodeCompare');comp.data_type='INT';comp.operation='EQUAL'
  active=[i for i in comp.inputs if i.enabled and i.name in ('A','B')]
  assert len(active)==2 and active[0].name=='A'
  links.new(at.outputs['Attribute'],active[0]);active[1].default_value=group
  rot=nodes.new('ShaderNodeVectorRotate');rot.rotation_type='X_AXIS';rot.inputs['Center'].default_value=center
  links.new(pt.outputs['Position'],rot.inputs['Vector']);links.new(src.outputs['Wheel Rotation Radians'],rot.inputs['Angle'])
  solve=nodes.new('GeometryNodeSetPosition');links.new(comp.outputs['Result'],solve.inputs['Selection'])
  links.new(rot.outputs['Vector'],solve.inputs['Position']);links.new(chain,solve.inputs['Geometry']);chain=solve.outputs['Geometry']
 links.new(chain,dst.inputs['Geometry'])
 modifier=m.modifiers.new('P01 wheel spin on existing licensed parts','NODES');modifier.node_group=nd
 identifier=ang.identifier; data_path='['+json.dumps(identifier)+']'
 m['original_wheel_roll_provenance']='All wheel surfaces are existing disconnected imported source geometry. Four original shafts, no replacement shell, UV or material changes.'
 m['wheel_role_style']='01F source f342–438 only'
 t=197;S.frame_set(t);anchor=T.location.y
 radius=sum(mm[2] for mm in topmap)/len(topmap)*m.matrix_world.to_scale().z
 assert .20<radius<.36,radius
 for f in (1,171,*range(172,221),221):
  S.frame_set(f);val0=(anchor-T.location.y)/radius if 172<=f<=220 else 0.
  modifier[identifier]=val0
  modifier.keyframe_insert(data_path=data_path,frame=f)
 path='modifiers['+json.dumps(modifier.name)+']'+data_path
 curves=[line for line in m.animation_data.action.fcurves if line.data_path==path]
 assert len(curves)==1
 for k in curves[0].keyframe_points:k.interpolation='LINEAR'
 curves[0].update()
 def geo(o):
  ev=o.evaluated_get(b.context.evaluated_depsgraph_get()); mesh=ev.to_mesh()
  try:return [ev.matrix_world@v.co for v in mesh.vertices]
  finally:ev.to_mesh_clear()
 rows=[]
 for f in range(172,221):
  S.frame_set(f); b.context.view_layer.update()
  vals=geo(m)
  prior_min=min(v.z for v in vals)
  if f!=197:
   key=T.location.copy()
   key.z+=.046-prior_min
   T.location=key;T.keyframe_insert('location',frame=f);b.context.view_layer.update()
  vals=geo(m)
  rows.append(dict(blender_frame=f,actual_min=min(v.z for v in vals),previous_pre_correction=prior_min,actual_blender_rads=float(modifier[identifier]),toy_forward_y=T.location.y,known_radius_native=radius))
 assert max(abs(v['actual_min']-.046) for v in rows)<.0024,(rows[0],rows[-1])
 # Allowed mechanical motion is active only for source shot, exact visual witness phase left at rest.
 assert abs(rows[197-172]['actual_blender_rads'])<1e-7
 return {"wheels":dict(counts),"rows":rows,"planned_scope":[171,219]}
