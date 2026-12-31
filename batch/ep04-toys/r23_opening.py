"""R23 self-built opening geography + source-intent blocking, after canonical R21 pose solver.
Runs in pinned Blender for native authoring only. This file does not render.
"""
from math import sin, cos, radians as rad, atan2
import bpy as b
from mathutils import Vector as V, Quaternion as Q
from mathutils.bvhtree import BVHTree

def apply(api):
 box,ball,line,empty,roof,mat=[api[k] for k in ('box','ball','line','empty','roof','mat')]
 S=b.context.scene;O=b.data.objects;root=O['SET Entry and stairless hall']
 d=O['DAD | R6']; baby=O['BabySister']; red=O['Redhead']; prod=O['P01 unique carry-size fire engine']; car=O[prod.name+' mesh 0']
 def key(o,path,f,value,idx=-1):
  setattr(o,path,value);o.keyframe_insert(path,index=idx,frame=f)
 def curves(o,path,lo,hi,indexes=None):
  for c in o.animation_data.action.fcurves:
   if c.data_path==path and (indexes is None or c.array_index in indexes):
    for k in list(c.keyframe_points)[::-1]:
     if lo-1e-5<=k.co.x<=hi+1e-5:c.keyframe_points.remove(k,fast=True)
    c.update()
 def lin(o,ps,lo,hi,mode='LINEAR'):
  for c in o.animation_data.action.fcurves:
   if c.data_path in ps:
    for k in c.keyframe_points:
     if lo<=k.co.x<=hi:k.interpolation=mode
    c.update()
 def visible(objects,acts):
  for o in objects:
   if o.animation_data and o.animation_data.action:curves(o,'hide_render',1,220)
   for frame,v in acts:key(o,'hide_render',frame,not v)
   lin(o,{'hide_render'},1,221,'CONSTANT')
 def show(z,windows):
  v=[(1,False),*[(i,s) for a,f in windows for i,s in ((a,True),(f+1,False))]]
  visible([z,*z.children_recursive],v)
 def lamp(obj,acts):
  for f,w,rgb in acts:
   key(obj.data,'energy',f,w);key(obj.data,'color',f,rgb)
  lin(obj.data,{'energy','color'},1,221,'CONSTANT')
 def look(c,lens,rows):
  c.animation_data_clear();c.data.lens=lens
  for f,l,t in rows:
   key(c,'location',f,l);key(c,'rotation_quaternion',f,(V(t)-V(l)).to_track_quat('-Z','Y'))
  lin(c,{'location','rotation_quaternion'},1,221)
 def seat(o,f,z0):
  dg=b.context.evaluated_depsgraph_get()
  feet=[O[o.name+' | '+x+' Leg'].evaluated_get(dg) for x in ('Left','Right')]
  z=min((p.matrix_world@v.co).z for p in feet for v in p.data.vertices)
  loc=o.location.copy();loc.z+=z0-z;key(o,'location',f,loc,2)
 def authored(o,path,a,c):
  curves(o,path,a,c); 
 def geo(o,dg):
  eo=o.evaluated_get(dg); g=eo.to_mesh()
  try:return [eo.matrix_world@v.co for v in g.vertices],[tuple(p.vertices) for p in g.polygons]
  finally:eo.to_mesh_clear()
 # Real porch, grass-side walk, street foundation, hand-built deep housing/tree silhouettes, and a controlled blue sky card beyond the geometry.
 lawn=empty('R23 Entry exterior yard and street',(0,0,0),root)
 box('R23 Entry exterior continuous lawn',(0,22,-.236),(78,29,.44),'75a853',lawn,.10)
 box('R23 Entry exterior porch deck',(0,8.93,-.079),(8.0,2.12,.154),'c39a78',lawn,.045)
 box('R23 Entry exterior stone walk',(0,15.83,-.016),(3.02,13.8,.025),'c4bca9',lawn,.010)
 box('R23 Entry exterior street foundation',(0,25.1,-.021),(79,6.25,.067),'727e87',lawn,.07)
 box('R23 Entry exterior pavement',(0,28.86,.039),(79,1.35,.098),'c9c0ab',lawn,.036)
 box('R23 Entry exterior teal sky horizon',(0,51,10.9),(92,.10,44),mat('397fad',.96,em=.47),lawn)
 for n,x,c in [(1,-19,'eab575'),(2,-7.7,'ca734d'),(3,7.3,'d3b473'),(4,19,'7eaf9b')]:
  z=empty('R23 Entry exterior distance cottage '+str(n),(x,31.4+.68*n,0),lawn)
  box('R23 Entry exterior cottage cladding',(0,0,2.27),(8.8,3.7,4.54),c,z,.12)
  roof('R23 Entry exterior cottage gable',(0,0,4.51),9.33,4.13,1.42,('86665a','743f36','897d60','6b6965')[n-1],z)
  for dx in (-2.29,2.32):
   box('R23 Entry exterior cottage window casing',(dx,-1.88,2.49),(1.50,.09,1.70),'ecdbc1',z,.035)
   box('R23 Entry exterior cottage warm glazing',(dx,-1.94,2.49),(1.30,.06,1.49),'726b59',z,.025)
   box('R23 Entry exterior cottage glazing mullion',(dx,-1.98,2.49),(.08,.04,1.50),'dfc8a6',z,.01)
 for i,(x,y) in enumerate(((-15.7,26.1),(-9,27.7),(-4.1,31.0),(10.4,26.4),(15.5,29.1),(22.2,26.2))):
  box('R23 Entry exterior young tree trunk',(x,y,1.60),(.29,.35,3.2),'765944',lawn,.08)
  for j,(dx,dy,dz) in enumerate(((-.76,0,0),(.82,.12,.14),(.02,.24,.95))):
   ball('R23 Entry exterior layered tree crown',(x+dx,y+dy,3.55+dz),(1.21,1.09,1.36),('42794c','5c9152','699d58')[j],lawn,N=12,K=8)
 show(lawn,[(1,44)])
 # Close exterior threshold scene as a real room. Raised physical ceiling never crosses active cast.
 top=empty('R23 Entry architecture closure',(0,0,0),root)
 box('R23 Entry threshold true ceiling',(0,.54,9.31),(15.2,16.52,.36),'e5d7bc',top,.035)
 for x in (-7.46,7.46):
  box('R23 Entry wall-top plaster closure',(x,1,8.35),(.21,15,1.79),'a6ba9c',top,.028)
 box('R23 Entry upper transom plaster',(0,7.94,9.75),(15.3,.30,1.0),'a4bb99',top,.035)
 show(top,[(1,44)])
 # Separate mint lounge architecture on this shot's true world space; not a reused flattened entry image.
 room=empty('R23 Mint family lounge separate source geography',(0,0,0),root)
 box('R23 Lounge mint back wall',(0,8.48,4.70),(16.0,.25,9.40),'8eb8a9',room,.025)
 box('R23 Lounge mint right shoulder',(7.73,1,4.72),(.25,15.0,9.44),'93bdae',room,.025)
 box('R23 Lounge mint left shoulder',(-7.73,1,4.72),(.25,15.0,9.44),'88ae9e',room,.025)
 box('R23 Lounge physically shaded ceiling',(0,1,9.25),(16.0,15.1,.25),'e0d6be',room,.022)
 box('R23 Lounge cream baseboard',(0,8.29,.24),(15.95,.11,.48),'d0b99d',room,.023)
 box('R23 Lounge crown from actual ceiling',(0,8.28,8.92),(15.9,.19,.20),'f4e7cf',room,.023)
 box('R23 Lounge support matched rug',(0,.08,.018),(14.93,13.55,.036),'d3ba9b',room,.027)
 # Sofa is a real low-poly object well behind every current actor. Warm accents frame, not compete with, the gag.
 box('R23 Lounge terracotta sofa back',(.20,8.04,1.97),(7.52,.37,2.34),'a24b41',room,.15)
 box('R23 Lounge terracotta sofa base',(.20,7.66,.26),(7.54,.95,.48),'6c4238',room,.07)
 box('R23 Lounge terracotta sofa seat',(.20,7.66,.74),(7.46,.94,.52),'b66050',room,.138)
 for x in (-3.61,4.0):
  box('R23 Lounge soft sofa arm',(x,7.63,.98),(.41,.96,1.22),'aa5748',room,.133)
 for x,z,accent in ((-5.3,5.70,'d3ab75'),(-2.55,6.06,'658790'),(4.65,5.86,'ca986c')):
  box('R23 Lounge handmade art frame',(x,8.28,z),(1.67,.13,1.57),'8e6344',room,.042)
  box('R23 Lounge abstract art warm paper',(x,8.19,z),(1.48,.06,1.37),'f4dcc2',room,.018)
  box('R23 Lounge abstract art color inset',(x-.12,8.15,z-.09),(.82,.033,.77),accent,room,.026)
 box('R23 Lounge circular wall clock back',(2.48,8.22,6.32),(1.44,.16,1.44),'90583d',room,.30)
 face=ball('R23 Lounge wall clock pale face',(2.48,8.11,6.32),(.65,.04,.65),'e6cda4',room,N=24,K=12)
 line('R23 Lounge clock short hand',(2.48,8.05,6.32),(2.70,8.05,6.52),.039,'805440',room)
 line('R23 Lounge clock long hand',(2.48,8.05,6.32),(2.47,8.05,6.66),.032,'5e4b3f',room)
 show(room,[(45,171)])
 # Visual joke needs a second recognizable geography: prone push is down a long amber hallway.
 hall=empty('R23 Warm amber hall distinct prone axis',(0,0,0),root)
 box('R23 Hall native maple floor extension',(0,-9.80,-.15),(13.5,5.61,.30),'a88467',hall,.008)
 box('R23 Hall runner foreground extension',(0,-8.66,.018),(8.0,5.16,.036),'a54848',hall,.058)
 box('R23 Hall real amber end wall',(0,8.5,4.4),(12.6,.20,8.8),'d6ad76',hall,.028)
 for x in (-6.29,6.29):
  box('R23 Hall amber longitudinal side',(x,-.94,4.39),(.22,20.9,8.82),'d7af78',hall,.026)
  box('R23 Hall baseboard',(x*.986,-.94,.24),(.15,20.7,.48),'e8d0a1',hall,.023)
  for y in (-5.18,.40,5.96):
   box('R23 Hall real raised jamb block',(x*.984,y,3.70),(.21,.24,7.4),'efcf9d',hall,.033)
 box('R23 Hall true low-view ceiling',(0,-.93,8.61),(12.8,20.85,.23),'e6d4b2',hall,.02)
 for y in (-2.7,2.7,7.3):
  box('R23 Hall shaded ceiling light box',(0,y,8.44),(.64,.74,.13),mat('f4ddaf',.62,em=.35),hall,.045)
 box('R23 Hall far blue-grey room door',(0,8.34,3.05),(3.1,.12,6.08),'6a8997',hall,.054)
 box('R23 Hall far door top rail',(0,8.21,6.10),(3.32,.23,.18),'efcea7',hall,.029)
 show(hall,[(172,220)])
 # Hide only old visual entry shell at lounge/hall hard cuts. Other episodes/scopes restore the old authored layer.
 shell=[x for x in root.children_recursive if x.name.startswith(('Entry west wall','Entry east wall','Entry seam header','Door clear stained casing','Door stained lintel','Door real thickness','Door inset panel','Bronze knob','Entry hall inner panel','Entry hall outer panel'))]
 visible(shell,[(1,True),(45,False),(221,True)])
 visible([O['Entry rug'],*[x for x in O if x.name.startswith('Hall rug selvedge')]],[(1,True),(45,False),(172,True)])
 # Light the source scene, not different skin or hair: reduced cool fill and warm directional window bounce, tied to actual cuts.
 lamp(O['Distinct sequence key 0'],[(1,690,(1,.78,.60)),(45,575,(1,.84,.66)),(172,590,(1,.78,.58)),(221,1100,(1,.89,.79))])
 lamp(O['Broad soft fill 0'],[(1,320,(.85,.86,1)),(45,277,(.89,.90,1)),(172,255,(.95,.87,.75)),(221,700,(.82,.89,1))])
 # Original does not show the inexplicably cropped actor in arrival/carry. Same older role only becomes an active on-screen witness in the lounge.
 visible([red,*red.children_recursive],[(1,False),(45,True),(92,False),(126,True)])
 visible([baby,*baby.children_recursive],[(1,True),(172,False),(221,True)])
 look(O['01A Arrival silhouette'],47,[(1,(3.12,-3.84,3.91),(.12,7.76,3.85)),(23,(2.99,-3.58,3.89),(.13,7.28,3.8))])
 look(O['01B Carryable toy register'],40,[(24,(3.45,-2.97,4.00),(.05,6.10,4.27)),(44,(3.20,-2.85,3.96),(.06,5.55,4.15))])
 # Keep authentic toddler body + hair; use physically meaningful root/head eyeline and existing seated posture.
 # Camera sees her from behind in the opening/recipient/denial; the existing reaching beat is preserved.
 ranges=[(1,44),(45,90),(126,171)]
 h=O['BabySister Head']
 original_baby={};original_h={}
 for f in range(1,222):
  S.frame_set(f);original_baby[f]=(baby.location.copy(),baby.rotation_quaternion.copy());original_h[f]=h.rotation_euler.copy()
 def aim_xy(camera,nx,ny,z):
  matrix=camera.matrix_world
  corners=camera.data.view_frame(scene=S)
  v0,v1,v2=corners[:3]
  t=V((v2.x+(v1.x-v2.x)*nx,v1.y+(v0.y-v1.y)*ny,v1.z))
  v=matrix.to_quaternion()@t;p=matrix.translation+v*((z-matrix.translation.z)/v.z)
  return p.x,p.y
 for m in ('location','rotation_quaternion'):curves(baby,m,1,220)
 curves(h,'rotation_euler',1,220)
 blendf=None
 for f in range(1,221):
  S.frame_set(f);p0,q0=original_baby[f];e0=original_h[f]
  section=next(((a,z) for a,z in ranges if a<=f<=z),None)
  if section:
   a,z=section;t=(f-a)/max(1,z-a)
   if a==1:
    x,y=aim_xy(S.camera,.165+.015*t,.098 if f<24 else .085,1.55)
   elif a==45:x,y=2.02+.025*t,1.42+.10*t
   else:x,y=2.61-.04*t,1.65+.085*t
   p=V((x,y,p0.z));target=d.location.copy();toward=target-p;az=atan2(toward.x,-toward.y)
   q=Q((0,0,1),az)@Q((1,0,0),rad(-2 if a==1 else -4))
   ne=(-rad(5+2*sin(t*3.14)),0,rad(1.6*sin(t*3.14)))
   if a==45 and f>=87:
    u=(f-86)/5;p=p.lerp(p0,u);q=q.slerp(q0,u)
   key(baby,'location',f,p);key(baby,'rotation_quaternion',f,q);key(h,'rotation_euler',f,ne)
   b.context.view_layer.update();seat(baby,f,.048)
  else:
   key(baby,'location',f,p0);key(baby,'rotation_quaternion',f,q0);key(h,'rotation_euler',f,e0)
 lin(baby,{'location','rotation_quaternion'},1,220);lin(h,{'rotation_euler'},1,220)
 # Redhead stays on the left outside Dad's sign silhouette and looks at Dad's choice, not the room.
 # Preserve source cut border and later stable hallway keys exactly.
 horigin={};rorigin={};rh=O['Redhead Head']
 for f in range(125,173):
  S.frame_set(f);horigin[f]=rh.rotation_euler.copy();rorigin[f]=(red.location.copy(),red.rotation_quaternion.copy())
 for q,p in [(red,'location'),(red,'rotation_quaternion'),(rh,'rotation_euler')]:curves(q,p,126,171)
 for f in range(126,172):
  S.frame_set(f);t=(f-126)/45;p=V((-4.05+.05*t,3.43+.10*t,rorigin[f][0].z))
  key(red,'location',f,p);key(red,'rotation_quaternion',f,Q((0,0,1),rad(12+2*t)))
  key(rh,'rotation_euler',f,(-rad(6+3*t),0,rad(46+4*t)))
  b.context.view_layer.update();seat(red,f,.047)
 lin(red,{'location','rotation_quaternion'},126,171);lin(rh,{'rotation_euler'},126,171)
 # Move the same real truck sideways while maintaining *exact* rigid hand-to-toy relation via native wrist pivot.
 # Open yaw slowly through lift before old nuisance frontal silhouette, keep genuine wrist/correctness explicitly measured.
 palm=d.pose.bones['Right Hand'];original={}
 for f in range(115,172):
  S.frame_set(f);original[f]=(prod.location.copy(),prod.rotation_quaternion.copy(),palm.rotation_quaternion.copy())
 out=[]
 for f in range(115,172):
  S.frame_set(f);pt,rt,hw=original[f]
  t=max(0,min(1,(f-117)/10)); yaw=rad(73*t*t*(3-2*t))
  base=d.matrix_world@palm.parent.matrix@palm.parent.bone.matrix_local.inverted()@palm.bone.matrix_local
  axis=Q((0,0,1),yaw); bw=base.to_quaternion(); p=base.translation.copy()
  key(palm,'rotation_quaternion',f,bw.inverted()@axis@bw@hw)
  key(prod,'location',f,p+axis@(pt-p));key(prod,'rotation_quaternion',f,axis@rt)
  if f in (115,125,126,144,171):out.append({'frame':f,'intentional_world_yaw_deg':yaw*180/3.141592653589793,'base_wrist_pivot':list(p)})
 lin(d,{'pose.bones["Right Hand"].rotation_quaternion'},115,171);lin(prod,{'location','rotation_quaternion'},115,171)
 # Livery is original hand-authored red/ivory side marking on the *same* licensed 3D shell.
 # No new mesh/UV/action/scale. Retain the GLB wheels, cabin, ladder, axles, and full original base normal map.
 sh=car.data.materials[0].copy();sh.name='EP04 licensed Mint original shell plus authored ivory rescue stripe';car.data.materials[0]=sh
 nt=sh.node_tree; n=nt.nodes; l=nt.links
 pc=next(q for q in n if q.type=='BSDF_PRINCIPLED').inputs['Base Color']
 source=pc.links[0].from_socket
 uv=n.new('ShaderNodeTexCoord');spe=n.new('ShaderNodeSeparateXYZ');l.new(uv.outputs['Generated'],spe.inputs[0])
 def mul(a,c):
  el=n.new('ShaderNodeMath');el.operation='MULTIPLY';l.new(a,el.inputs[0]);l.new(c,el.inputs[1]);return el.outputs[0]
 def compare(op,s,value):
  el=n.new('ShaderNodeMath');el.operation=op;l.new(s,el.inputs[0]);el.inputs[1].default_value=value;return el.outputs[0]
 def between(x,lo,hi):
  return mul(compare('GREATER_THAN',x,lo),compare('LESS_THAN',x,hi))
 add=n.new('ShaderNodeMath');add.operation='MAXIMUM';l.new(compare('GREATER_THAN',spe.outputs['X'],.833),add.inputs[0]);l.new(compare('LESS_THAN',spe.outputs['X'],.167),add.inputs[1])
 mask=mul(add.outputs[0],mul(between(spe.outputs['Y'],.17,.875),between(spe.outputs['Z'],.408,.461)))
 stripe=n.new('ShaderNodeMixRGB');stripe.name='Genuine red rescue toy side reflective ivory stripe';l.new(mask,stripe.inputs[0]);l.new(source,stripe.inputs[1]);stripe.inputs[2].default_value=(.72,.64,.44,1);l.new(stripe.outputs[0],pc)
 car['visual_prop_augmentation']='Hand-authored side livery only, no physical changes; CC0 Mint source mesh unchanged'
 # Modest actual lens variation: level threshold entrance/lens and real closer register, lateral lounge and low axial payoff.
 look(O['01C Dad announces recipient'],27,[(45,(.48,-6.50,4.13),(-.35,3.97,3.40)),(91,(.17,-6.29,4.08),(-.32,3.81,3.38))])
 look(O['01E Excuse sign and lifted toy'],26,[(126,(-.86,-7.28,4.44),(-.17,3.18,3.83)),(171,(-.63,-6.86,4.31),(-.12,3.12,3.77))])
 look(O['01F Prone push below eye level'],30,[(172,(1.80,-10.62,3.18),(.22,-2.40,2.08)),(220,(1.61,-10.50,3.05),(.22,-2.47,2.01))])
 # Original first prone frame already shows the expectant Dad grin. The stock transition briefly looked
 # down between cut and settled belly hold: adopt the same native, stable early-prone neck pose at onset.
 S.frame_set(176);settled=d.pose.bones['Head'].rotation_quaternion.copy()
 for f in range(172,176):
  S.frame_set(f);key(d.pose.bones['Head'],'rotation_quaternion',f,settled)
 # Fill two short native gaps between already visible neck anchors. These precise corrections
 # prevent a source-required grin from disappearing into Pal hair; no shape change or actor movement.
 head=d.pose.bones['Head']
 poses={}
 for first,last in ((194,199),(209,214)):
  S.frame_set(first);a=head.rotation_quaternion.normalized()
  S.frame_set(last);z=head.rotation_quaternion.normalized()
  for frame in range(first+1,last):
   poses[frame]=a.slerp(z,(frame-first)/(last-first))
 for frame,q in sorted(poses.items()):
  S.frame_set(frame);key(head,'rotation_quaternion',frame,q)
 lin(d,{'pose.bones["Head"].rotation_quaternion'},172,220)
 # 01D retained its own camera, while the lower hall camera preserves the source optical rhyme.
 S['r23_opening']='Unapproved real geometry, camera, and source eyeline correction; no artistic acceptance or rendering.'
 S.frame_set(1);b.context.view_layer.update()
 return {'render_called':False,'root_scope':[[1,44,'threshold'],[45,171,'lounge'],[172,220,'hall']],'wrist_anchors':out}
