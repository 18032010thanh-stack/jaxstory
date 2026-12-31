"""Exact EP04 opening authoring corrections; no rendering and no acceptance claims.
Rigid licensed props, canonical actor topology, source-native beat ownership, and source clock unchanged.
Phases are evaluation-built deterministically; the exported scene itself has ordinary native Blender keys.
"""
import bpy as b,math
from mathutils import Vector as V,Quaternion as Q
from mathutils.bvhtree import BVHTree

def active_custody():
 S=b.context.scene;O=b.data.objects;dad=O['DAD | R6'];baby=O['BabySister'];red=O['Redhead'];toy=O['P01 unique carry-size fire engine']
 gates=[O['First claim sign'],O['First gate sign']]
 def key(o,k,f,x):setattr(o,k,x);o.keyframe_insert(k,frame=f)
 def gapfloor(o,parts,plane):
  ev=b.context.evaluated_depsgraph_get();low=100.0
  for p in parts:
   obj=p.evaluated_get(ev);g=obj.to_mesh()
   try:low=min(low,min((obj.matrix_world@v.co).z for v in g.vertices))
   finally:obj.to_mesh_clear()
  return low-plane
 def move(o,rows):
  for f,x,y,yaw in rows:
   S.frame_set(f);key(o,'location',f,(x,y,o.location.z))
   if yaw is not None:key(o,'rotation_quaternion',f,Q((0,0,1),math.radians(yaw))@Q((1,0,0),math.radians(-11)))
  for fc in o.animation_data.action.fcurves:
   if fc.data_path=='location' and fc.array_index in (0,1) or fc.data_path=='rotation_quaternion' and o==baby:
    # Remove older anchor/spline keys within this corrective span except freshly authored timestamps.
    chosen={f for f,*_ in rows}
    for k in list(fc.keyframe_points):
     if rows[0][0]<=k.co.x<=rows[-1][0] and int(round(k.co.x)) not in chosen:fc.keyframe_points.remove(k)
    for k in fc.keyframe_points:
     if rows[0][0]<=k.co.x<=rows[-1][0]:k.interpolation='LINEAR'
 # Toddler extends a hand from the side; legs/torso/head stay clearly outside the toy volume.
 move(baby,[(1,2.57,2.14,-34),(44,2.61,2.20,-42),(91,2.60,2.19,-44),(100,2.49,2.18,-61),
            (111,2.50,2.16,-58),(125,2.65,2.09,-38),(171,2.67,1.96,-38),(220,2.67,1.96,-38)])
 # Keep narrator outside the gate sign, physically circling around at far depth between beats.
 move(red,[(90,-3.50,2.11,None),(101,-3.78,3.58,None),(120,-3.69,5.98,None),(148,-3.28,6.18,None),
           (162,-.62,6.75,None),(173,2.10,5.44,None),(185,2.83,2.83,None),(195,2.92,1.98,None),(220,2.89,1.91,None)])
 # Re-seat baby after yaw/pose correction on the real hall rug/support plane.
 bs=[o for o in baby.children_recursive if o.type=='MESH']
 adjust=[]
 for f in range(1,221):
  S.frame_set(f);d=b.context.evaluated_depsgraph_get()
  z=min((e.matrix_world@V(q)).z for p in bs for e in [p.evaluated_get(d)] for q in e.bound_box)
  adjust.append((f,baby.location.z+max(-.16,min(.22,.043-z))))
 for f,z in adjust:
  baby.location.z=z;baby.keyframe_insert('location',index=2,frame=f)
 # Extend the same floor-supported runner under actual push path, away from human footprints.
 rug=O['Entry rug'];rug.location.y=-.92;rug.scale.y=1.29
 for o in S.objects:
  if o.name.startswith('Hall rug selvedge'):o.location.y=-.92;o.scale.y=1.29
 # The carry position clears the torso. The incoming and floor-supported props remain the same unique GLB instance.
 for f in range(1,45):
  S.frame_set(f);r=toy.location.copy()
  if f<44:
   r.y-=.80
  else:r.y-=.42
  key(toy,'location',f,r)
 # This same toy is physically in front of Dad's head, never under his skull.
 for f in range(172,221):
  u=(f-172)/48
  key(toy,'location',f,(-.86,-4.51-.27*u,.046))
  key(toy,'rotation_quaternion',f,Q((0,0,1),math.radians(4+2*u)))
 # Use the actual native shoulder and wrist lengths; trim only offending pose angles.
 def D(side):
  return dad.matrix_world@dad.pose.bones[side+' Hand'].matrix@V((-.261 if side=='Right' else .261,.27,-.027))
 def aim(side,target):
  pb=dad.pose.bones[side+' Arm']
  basis=dad.matrix_world@pb.parent.matrix@pb.parent.bone.matrix_local.inverted()@pb.bone.matrix_local
  pb.rotation_quaternion=V((0,1,0)).rotation_difference(basis.inverted()@V(target))
 def fixfloor(side,target,f):
  pb=dad.pose.bones[side+' Arm']
  parts=[O[side+' Arm | sculpt'],O[side+' Hand | sculpt']]
  for _ in range(5):
   aim(side,target);b.context.view_layer.update()
   g=gapfloor(dad,parts,.043)
   if g>=.002:break
   target.z+=max(.06,-.60*g)
  pb.keyframe_insert('rotation_quaternion',frame=f)
  pose=D(side)
  return [f,side,list(pose),g]
 rows=[]
 for f in range(172,221):
  S.frame_set(f);b.context.view_layer.update()
  for side,dx in [('Left',-.47),('Right',.49)]:
   t=V((toy.location.x+dx,toy.location.y+1.06,1.00+.055*math.sin(f*.40)))
   rows.append(fixfloor(side,t,f))
 # Rotate the sign so surface clears the body; hand contact will be evaluated, not inferred.
 for sign,fir,last in [(gates[0],45,91),(gates[1],126,171)]:
  for f in range(fir,last+1):
   S.frame_set(f);b.context.view_layer.update()
   old=sign.location.copy()
   if sign==gates[0]:
    mid=(D('Left')+D('Right'))*.5;old.y=mid.y-.34
   else:
    old.y=D('Left').y-.33
    old.x=D('Left').x-.19
   key(sign,'location',f,old)
 # Restage only the camera that needs to show the moved genuine push toy; unchanged clocks.
 c=O['01F Prone push below eye level'];c.animation_data_clear();c.data.lens=29
 for f,p,look in [(172,(4.86,-6.88,2.65),(-.12,-1.48,1.81)),(220,(4.66,-6.73,2.62),(-.19,-1.59,1.78))]:
  key(c,'location',f,p);key(c,'rotation_quaternion',f,(V(look)-V(p)).to_track_quat('-Z','Y'))
 for obj in (toy,dad,c,*gates):
  for fc in obj.animation_data.action.fcurves:
   if fc.data_path not in ('location','rotation_quaternion','pose.bones["Left Arm"].rotation_quaternion','pose.bones["Right Arm"].rotation_quaternion'):continue
   for k in fc.keyframe_points:
    if 1<=k.co.x<=220:k.interpolation='LINEAR'
 return rows

def claimant_clearance():
 S=b.context.scene;O=b.data.objects
 dad=O['DAD | R6']; baby=O['BabySister']; red=O['Redhead']
 toy=O['P01 unique carry-size fire engine']; sign=O['First gate sign']; cam=O['01F Prone push below eye level']
 def scope(obj,path,a,z,inds=None):
  for fc in obj.animation_data.action.fcurves:
   if fc.data_path!=path or (inds is not None and fc.array_index not in inds):continue
   for i in range(len(fc.keyframe_points)-1,-1,-1):
    k=fc.keyframe_points[i]
    if a<=k.co.x<=z:fc.keyframe_points.remove(k,fast=True)
   fc.update()
 def key(o,k,f,x,idx=-1):
  setattr(o,k,x);o.keyframe_insert(k,index=idx,frame=f)
 def lin(obj,p,a,z):
  for fc in obj.animation_data.action.fcurves:
   if fc.data_path!=p:continue
   for point in fc.keyframe_points:
    if a<=point.co.x<=z:point.interpolation='LINEAR'
   fc.update()
 def blend(rows,f):
  for left,right in zip(rows,rows[1:]):
   a,*na=left; z,*nz=right
   if a<=f<=z:
    u=(f-a)/(z-a)
    return [q+(w-q)*u for q,w in zip(na,nz)]
  return list(rows[-1][1:])
 def vertices(obj,d):
  o=obj.evaluated_get(d);m=o.to_mesh()
  try:return [o.matrix_world@v.co for v in m.vertices]
  finally:o.to_mesh_clear()
 def minz(objects):
  d=b.context.evaluated_depsgraph_get()
  return min(p.z for ob in objects for p in vertices(ob,d))
 def B(parts):
  return [O[x] for x in parts]
 # Fix original overlapping location curves; the frozen toy must not follow the toddler.
 # This is mesh-independent actor blocking—not changing original mesh/rig.
 scope(baby,'location',1,220,(0,1));scope(baby,'rotation_quaternion',1,220)
 route=[(1,2.57,2.14,-34),(44,2.61,2.20,-42),(88,2.63,2.20,-42),(91,2.61,2.19,-45),(100,2.49,2.18,-61),(111,2.50,2.16,-58),(125,2.65,2.09,-38),(171,2.67,1.96,-38),(220,2.67,1.96,-38)]
 for fr,x,y,yaw in route:
  S.frame_set(fr); key(baby,'location',fr,V((x,y,baby.location.z)),0);key(baby,'location',fr,V((x,y,baby.location.z)),1)
  key(baby,'rotation_quaternion',fr,Q((0,0,1),math.radians(yaw))@Q((1,0,0),math.radians(-11)))
 for name in ('location','rotation_quaternion'):lin(baby,name,1,220)
 # Exact same red toy, wheels on runner; anchor every frame until real latching begins at115-style motion.
 scope(toy,'location',45,109);scope(toy,'rotation_quaternion',45,109)
 for fr in (45,109):
  key(toy,'location',fr,(.64,2.58,.053));key(toy,'rotation_quaternion',fr,Q((0,0,1),math.radians(-13)))
 # The father's visibly extending right leg bends outward/back around toy, same original skeleton.
 base={}
 for f in range(92,117):
  S.frame_set(f)
  bone=dad.pose.bones['Right Leg']
  base[f]=bone.rotation_quaternion.copy()
 for f in range(92,117):
  S.frame_set(f);bone=dad.pose.bones['Right Leg']
  u=blend([(92,0),(95,1),(110,1),(116,0)],f)[0]
  rz=Q((0,0,1),math.radians(-38*u))
  rx=Q((1,0,0),math.radians(21*u))
  key(bone,'rotation_quaternion',f,base[f]@rz@rx)
 lin(dad,'pose.bones["Right Leg"].rotation_quaternion',92,116)
 # Slide the printed board only as its holder repositions before the prone cut.
 for f in range(160,172):
  S.frame_set(f);old=sign.location.copy();old.y-=.52*((f-159)/12)**2
  key(sign,'location',f,old)
 # Rounded edge of same toy is clearly forward of Dad's hair on the first prone frame, no body prop resize.
 for f in range(172,221):
  S.frame_set(f);p=toy.location.copy();p.y-=.18*max(0,1-(f-172)/15)
  key(toy,'location',f,p)
 # Higher per-sole rule avoids mesh penetration through bevel on runner endpoint.
 feet=B(['Redhead | Left Leg','Redhead | Right Leg'])
 re=[]
 for f in range(211,221):
  S.frame_set(f); re.append((f,red.location.z+(.0505-minz(feet))))
 for f,z in re:
  S.frame_set(f);p=red.location.copy();p.z=z;key(red,'location',f,p,2)
 # Ensure exact mesh floor support continuous for restored claimant along corrected route.
 feet=B(['BabySister | Left Leg','BabySister | Right Leg'])
 find=[]
 for f in range(1,221):
  S.frame_set(f); find.append((f,baby.location.z+(.049-minz(feet))))
 for f,z in find:
  S.frame_set(f);p=baby.location.copy();p.z=z;key(baby,'location',f,p,2)
 lin(red,'location',211,220);lin(baby,'location',1,220);lin(toy,'location',45,220);lin(sign,'location',160,171)

def causality_camera():
 O=b.data.objects;S=b.context.scene
 D=O['DAD | R6'];Baby=O['BabySister'];toy=O['P01 unique carry-size fire engine']
 gate=O['First gate sign']; claim=O['First claim sign']
 def key(o,path,f,val):
  setattr(o,path,val);o.keyframe_insert(path,frame=f)
 def inter(obj,paths,lo,hi):
  for fc in obj.animation_data.action.fcurves:
   if fc.data_path not in paths:continue
   for j in fc.keyframe_points:
    if lo<=j.co.x<=hi:j.interpolation='LINEAR'
   fc.update()
 def bl(rows,f):
  for a,c in zip(rows,rows[1:]):
   fa,*v=a;fz,*w=c
   if fa<=f<=fz:
    u=(f-fa)/(fz-fa);return [x+(y-x)*u for x,y in zip(v,w)]
  return rows[-1][1:]
 def armobj(side,target):
  ob=O['BabySister '+side+' Arm']
  origin=ob.matrix_world.translation
  return V((0,0,-1)).rotation_difference(ob.parent.matrix_world.to_3x3().inverted()@(V(target)-origin)).to_euler('XYZ')
 # First-cut crouch posture visibly clears the unique toy while keeping native leg length.
 S.frame_set(92);leg=D.pose.bones['Right Leg']
 key(leg,'rotation_quaternion',92,leg.rotation_quaternion.copy()@Q((0,0,1),math.radians(-33))@Q((1,0,0),math.radians(22)))
 # Real reach, then dejection; the toddler never inherits contact or moves the truck.
 for f in range(90,126):
  S.frame_set(f);a=O['BabySister Left Arm'];val=a.rotation_euler.to_quaternion()
  u=bl([(90,0),(94,.32),(102,.91),(108,.93),(113,.60),(118,.18),(125,0)],f)[0]
  t=(1.62,2.26,1.28+.10*max(0,min(1,(f-95)/12)))
  q=armobj('Left',t).to_quaternion()
  key(a,'rotation_euler',f,val.slerp(q,u).to_euler('XYZ',a.rotation_euler))
 inter(O['BabySister Left Arm'],{'rotation_euler'},90,125)
 # Preserve the same lifted toy until the actual edit; no anticipatory interpolation to next shot.
 S.frame_set(154);leadframe=154
 base={p:D.pose.bones[p].rotation_quaternion.copy() for p in ('Left Arm','Right Arm','Left Hand','Right Hand')}
 base_dad=D.location.copy();base_toy=toy.location.copy();base_gate=gate.location.copy()
 for f in range(155,172):
  S.frame_set(f);d=D.location-base_dad;s=math.sin((f-154)*.135)*.035
  for p,v in base.items():key(D.pose.bones[p],'rotation_quaternion',f,v)
  key(toy,'location',f,base_toy+d+V((0,s,.015*math.sin((f-154)*.19))))
  key(gate,'location',f,base_gate+d+V((0,.03*math.sin((f-154)*.13),0)))
 # Intentional contact surface is on outside of the vehicle, not through front windshield and cabin.
 for f in range(1,45):
  S.frame_set(f);v=toy.location.copy()
  v.y-=.32*min(1,(45-f)*.22)
  key(toy,'location',f,v)
 for f in range(172,221):
  S.frame_set(f);v=toy.location.copy()
  v.y-=.50
  key(toy,'location',f,v)
 # Keep print intact; hands on the back/edges, not through the text plane.
 for obj,a,c,g in [(claim,45,91,.34),(gate,126,171,.31)]:
  for f in range(a,c+1):
   S.frame_set(f);v=obj.location.copy()
   v.y-=g
   key(obj,'location',f,v)
  inter(obj,{'location'},a,c)
 inter(toy,{'location'},1,220)
 inter(D,{f'pose.bones["{p}"].rotation_quaternion' for p in base},154,171)
 def phot(n,lens,rows):
  c=O[n];c.animation_data_clear();c.data.lens=lens
  for f,loc,look in rows:
   key(c,'location',f,loc);key(c,'rotation_quaternion',f,(V(look)-V(loc)).to_track_quat('-Z','Y'))
  inter(c,{'location','rotation_quaternion'},rows[0][0],rows[-1][0])
 phot('01B Carryable toy register',27,[(24,(.87,-1.42,4.66),(.03,5.17,4.55)),(44,(.73,-1.26,4.55),(.03,4.71,4.42))])
 phot('01C Dad announces recipient',30,[(45,(1.15,-6.63,4.29),(-.20,3.75,3.38)),(91,(1.02,-6.36,4.30),(-.18,3.70,3.38))])
 phot('01D Small hand intercepted',25,[(92,(4.10,-4.89,2.55),(1.52,2.53,1.96)),(107,(4.31,-4.98,2.56),(1.48,1.88,2.16)),(125,(4.37,-5.18,3.31),(1.12,1.01,3.04))])
 phot('01F Prone push below eye level',30,[(172,(.93,-10.62,2.46),(.24,-2.40,2.01)),(220,(.85,-10.50,2.55),(.22,-2.47,1.98))])

def actual_sign_contact():
 O=b.data.objects;S=b.context.scene
 q=lambda deg:Q((0,0,1),math.radians(deg))
 def geometry(o,d):
  eo=o.evaluated_get(d);m=eo.to_mesh()
  try:return [eo.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]
  finally:eo.to_mesh_clear()
 def build(z):return BVHTree.FromPolygons(*z)
 def center(v):return sum(v,V())/len(v)
 def signGeometry(base,f):
  S.frame_set(f);d=b.context.evaluated_depsgraph_get()
  m=base.matrix_world.inverted()
  objects=[O[base.name+' '+a] for a in ('lacquered placard','print border','neutral print','word row 0','word row 1')]
  clean=[]
  for o in objects:
   v,ff=geometry(o,d); clean.append(([m@p for p in v],ff))
  return clean
 def apply(base,first,last,hands):
  cache=signGeometry(base,first)
  parts=[(n,O[n+' | sculpt']) for n in ('Left Hand','Right Hand','Left Arm','Right Arm')]
  rows=[];prev=None
  for f in range(first,last+1):
   S.frame_set(f);d=b.context.evaluated_depsgraph_get()
   p0=base.location.copy();q0=base.rotation_quaternion.copy()
   G={n:geometry(o,d) for n,o in parts};T={n:build(g) for n,g in G.items()}
   # Only outer edge/front extents: use actual native palm mesh boundary, not a guessed wrist origin.
   ps=[center(G[n+' Hand'][0]) for n in ('Left','Right')]
   a,c=ps;slope=max(-22,min(17,math.degrees(math.atan2(c.y-a.y,c.x-a.x))))
   poses=[q0,q(slope),q(slope-8),q(slope+8)] if len(hands)==2 else [q0,q0@q(7),q0@q(-7)]
   if prev:
    poses.insert(0,prev[1])
   dy0=[-.25,-.15,-.07,0,.07,.15,.25,.36,.48]
   if len(hands)==2: shifts=[0,-.13,.13]
   else: shifts=[0,-.18,.18]
   def calc(p,t,phy=True):
    groups=[]
    for vv,fac in cache:groups.append(build(([p+t@x for x in vv],fac)))
    shell,*printpieces=groups
    arm=sum(len(shell.overlap(T[h])) for h in ('Left Arm','Right Arm'))
    prints=sum(len(k.overlap(to)) for k in printpieces for to in T.values()) if not arm else 0
    counts={h:len(shell.overlap(T[h+' Hand'])) for h in hands}
    near={h:min(x[3] for v in G[h+' Hand'][0][::max(1,len(G[h+' Hand'][0])//70)] if (x:=shell.find_nearest(v))[3] is not None) for h in hands}
    # Rollouts seek true shell contact and no front/forearm. Discontinuity cost stable on same cut.
    if arm or prints: physical=1e4+10*(arm+prints)
    else:physical=0
    miss=sum(max(0,g-.014)*125 for g in near.values())
    inside=sum(max(0,g-130)*.06 for g in counts.values())
    dz=(p-p0).length
    nov=0 if prev is None else ((p-prev[0])-(p0-prev[2])).length*28+prev[1].rotation_difference(t).angle*3
    return physical+miss+inside+dz*6+nov+q0.rotation_difference(t).angle*5,arm,prints,counts,near
   best=None
   for j,t in enumerate(poses):
    for dy in dy0:
     p=p0+V((0,dy,0));result=calc(p,t)
     if best is None or result[0]<best[0]:best=(*result,p,t)
   # Small local 3D refinement only around stable winning rear placement.
   _,_,_,_,_,p,t=best
   for dx in shifts:
    for dy in (-.035,0,.035):
     for dz in (0,-.09,.09):
      x=p+V((dx,dy,dz));result=calc(x,t)
      if result[0]<best[0]:best=(*result,x,t)
   score,arm,prints,counts,near,p,t=best
   base.location=p;base.rotation_quaternion=t
   base.keyframe_insert('location',frame=f);base.keyframe_insert('rotation_quaternion',frame=f)
   prev=(p,t,p0)
   rows.append({'f':f,'forearm':arm,'front':prints,'shell_actual_counts':counts,'distance':near,'p':list(p),'q':list(t)})
  for fc in base.animation_data.action.fcurves:
   if fc.data_path in ('location','rotation_quaternion'):
    for j in fc.keyframe_points:
     if first<=j.co.x<=last:j.interpolation='LINEAR'
    fc.update()
  return rows
 return apply(O["First claim sign"],45,91,("Left","Right")),apply(O["First gate sign"],126,171,("Left",))

def belly_support():
 O=b.data.objects;S=b.context.scene
 D=O['DAD | R6'];torso=O['Torso | sculpt'];feet=[O['Left Leg | sculpt'],O['Right Leg | sculpt']]
 def low(o):
  d=b.context.evaluated_depsgraph_get();p=o.evaluated_get(d);m=p.to_mesh()
  try:return min((p.matrix_world@v.co).z for v in m.vertices)
  finally:p.to_mesh_clear()
 # Rack top is .036. Rest the torso on real floor to within 5 mm, not a posed bounding-box proxy.
 contact=.0405
 rows=[]
 for f in range(172,221):
  S.frame_set(f);pos=D.location.copy();pos.z+=contact-low(torso)
  D.location=pos;D.keyframe_insert('location',index=2,frame=f)
  b.context.view_layer.update()
  p=[]
  for side,ob in zip(('Left','Right'),feet):
   bone=D.pose.bones[side+' Leg'];initial=bone.rotation_quaternion.copy()
   cur=low(ob);best=(abs(cur-contact),initial,cur)
   if cur<.037:
    best=None
    candidates=[v*s for v in (1,2,3,4,5,7,10) for s in (1,-1)]
    for a in candidates:
     q=initial@Q((1,0,0),math.radians(a));bone.rotation_quaternion=q;b.context.view_layer.update();z=low(ob)
     if z>=contact and (best is None or abs(a)<best[0] or (abs(a)==best[0] and z<best[2])): best=(abs(a),q,z)
    if best is None:raise ValueError((f,side,'unable to correct exact old lower pose',cur))
    bone.rotation_quaternion=best[1];bone.keyframe_insert('rotation_quaternion',frame=f)
    b.context.view_layer.update()
   p.append(low(ob))
  rows.append({'frame':f,'torso_floor':low(torso),'true_limb_min':p,'origin_z':pos.z})
 for fc in D.animation_data.action.fcurves:
  if fc.data_path in ('location','pose.bones["Left Leg"].rotation_quaternion','pose.bones["Right Leg"].rotation_quaternion'):
   for k in fc.keyframe_points:
    if 171<=k.co.x<=220:k.interpolation='LINEAR'
   fc.update()
 return rows

def prone_head_clearance():
 O=b.data.objects;S=b.context.scene
 D=O['DAD | R6'];H=D.pose.bones['Head']
 meshes=[O['R6 | Head'],O['Pal Hair | 63690008']]
 def measure():
  g=b.context.evaluated_depsgraph_get()
  a={}
  for o in meshes:
   p=o.evaluated_get(g);m=p.to_mesh()
   try:a[o.name]=min((p.matrix_world@v.co).z for v in m.vertices)
   finally:p.to_mesh_clear()
  return a
 scores={i:[] for i in (0,4,-4,7,-7,12,-12,17,-17,23,-23,28,-28,32,-32)}
 for f in (172,180,185,193,197,200,205,212,220):
  S.frame_set(f);old=H.rotation_quaternion.copy()
  for d in scores:
   H.rotation_quaternion=old@Q((1,0,0),math.radians(d))
   b.context.view_layer.update();z=measure();scores[d].append(min(z.values()))
  print(f, {d:round(z[-1],2) for d,z in scores.items() if d%2!=0},flush=True)
 w=next(i for i,z in scores.items() if min(z)>=.085)
 print('Chosen smallest source-friendly rear neck pitch',w,flush=True)
 rows=[]
 for f in range(172,221):
  S.frame_set(f);old=H.rotation_quaternion.copy()
  H.rotation_quaternion=old@Q((1,0,0),math.radians(w))
  H.keyframe_insert('rotation_quaternion',frame=f);b.context.view_layer.update()
  r=measure(); rows.append({'frame':f,'mesh_clearance':r})
  if min(r.values())<.06:raise ValueError((f,r,w))
 for fc in D.animation_data.action.fcurves:
  if fc.data_path=='pose.bones["Head"].rotation_quaternion':
   for j in fc.keyframe_points:
    if 172<=j.co.x<=220:j.interpolation='LINEAR'
   fc.update()
 return {"pitch_offset_degrees":w,"rows":rows}

def final_carry_frame_custody():
 O=b.data.objects;S=b.context.scene
 D=O['DAD | R6'];T=O['P01 unique carry-size fire engine']
 def mid():
  return sum((D.matrix_world@D.pose.bones[z+' Hand'].matrix@V((-.261 if z=='Right' else .261,.270,-.027)) for z in ('Left','Right')),V())*.5
 S.frame_set(43);root=T.location.copy();r=T.rotation_quaternion.copy();p=mid()
 joints=(name for side in ('Left','Right') for name in (side+' Arm',side+' Hand'))
 old={n:D.pose.bones[n].rotation_quaternion.copy() for n in joints}
 S.frame_set(44)
 for n,q in old.items():
  a=D.pose.bones[n];a.rotation_quaternion=q;a.keyframe_insert('rotation_quaternion',frame=44)
 b.context.view_layer.update()
 T.location=root+mid()-p;T.rotation_quaternion=r
 T.keyframe_insert('location',frame=44);T.keyframe_insert('rotation_quaternion',frame=44)
 for fc in T.animation_data.action.fcurves:
  if fc.data_path in ('location','rotation_quaternion'):
   for n in fc.keyframe_points:
    if 43<=n.co.x<=45:n.interpolation='LINEAR'
   fc.update()

def attach():
 rows=active_custody()
 claimant_clearance()
 causality_camera()
 claim,gate=actual_sign_contact()
 support=belly_support()
 neck=prone_head_clearance()
 final_carry_frame_custody()
 return {'authoring_only': True, 'revision':'r19', 'titles_unchanged':True, 'source_output_ordinals':[0,218],
       'prone_torso_min_z': [min(r['torso_floor'] for r in support),max(r['torso_floor'] for r in support)],
       'claim_and_gate_fit': {'claim':claim,'gate':gate},'planted_prone':support,'r13_original_hands':rows,'r18_pitch_proof':neck}
