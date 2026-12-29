from pathlib import Path
import sys,math
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
import stage as st
from stage import *
b.ops.wm.open_mainfile(filepath=str(root/'lab/Dad-Tank-V2.blend'),use_scripts=False)
S=st.S=b.context.scene;A=st.A=b.data.objects['DAD | R6'];cam=S.camera;st.C=S.collection;st.cache={};st.mc={};st.B=color('100b14');st.W=color('ffffff')
A.animation_data_clear()
for p in A.pose.bones:p.matrix_basis.identity()
for o in S.objects:
 for m in o.modifiers:
  if m.type=='SUBSURF':m.show_render=False
S.render.resolution_x=640;S.render.resolution_y=360;S.display.render_aa='5';S.world.color=(.60,.70,.80)
S.render.image_settings.file_format='PNG';S.render.image_settings.compression=8
def rot(n,x=0,y=0,z=0):
 p=A.pose.bones[n];r=p.bone.matrix_local.to_quaternion();p.rotation_mode='QUATERNION';p.rotation_quaternion=r.inverted()@Q((0,0,1),rad(z))@Q((0,1,0),rad(y))@Q((1,0,0),rad(x))@r
def ease(t,a,d):
 u=max(0,min(1,(t-a)/d));return u*u*(3-2*u)
def e(t,a,d=.2):return ease(t,a,d)
def view(x,y,z,width,angle=0,high=2):
 v=V((x,y,z));cam.location=v+V((sin(angle)*25,-cos(angle)*25,high));cam.rotation_euler=(v-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=width
def joint(n):return b.data.objects[n]
def kid(n,x,y,scale,hair,outfit,shade,face='wow'):
 u=actor(n,(x,y,3*scale),scale,face,hair,outfit,ch=shade)
 for side in ['Left','Right']:joint(n+' '+side+' Leg').rotation_euler.x=rad(-86)
 return u
jax=kid('Jax',1.2,.3,1.09,'jax','jax/body.png',None)
bro=kid('Brother',-1.72,.48,.93,'ben','ziggy.png','201d28')
baby=kid('Baby',3.98,1.6,.74,'rosa',None,'f8e3ab','normal')
mom=kid('Mom',6.06,-.45,1.12,'mom','lead_f.png','e9dac3','normal')
h=next(o for o in joint('Mom Head').children if o.name.startswith('Face'))
smile=[o for o in h.children if o.location.z<-.1]
brows=[rod(h,(s*.07,-.616,.115),(s*.34,-.55,.223),.042,'46322d') for s in (-1,1)]
lip=oval(h,(0,-.61,-.212),(.24,.06,.066),st.B)
A.location.x=-6.2;A.location.z-=1.85
for side in ['Left','Right']:rot(side+' Leg',-84)
def play(f):
 t=f/12
 def arm(n,side,x,y,z=0):joint(n+' '+side+' Arm').rotation_euler=tuple(map(rad,(x,y,z)))
 def head(n,x,y,z):joint(n+' Head').rotation_euler=tuple(map(rad,(x,y,z)))
 q=e(t,.23,.35)-e(t,1.26,.22);drop=e(t,1.31,.25);point=e(t,2.91,.4)-e(t,4,.36);warn=e(t,5.72,.23);ask=e(t,3.78,.42);flip=e(t,6.5,.13)-e(t,6.63,.15);gulp=e(t,6.8,.24)
 pull=e(t,4.04,.34)-e(t,6.55,.22)+e(t,6.86,.23)
 A.rotation_euler.z=rad(31 if t<3.91 else 14)
 A['Face']=1 if (3.91<t<4.23 or 6.63<t<7.02) else 0 if t<1.27 else 1 if t<3.85 else 2 if t<6.4 else 3 ;A.update_tag()
 rot('Head',-6+16*drop-25*(e(t,1.86,.27))+24*gulp,4*q-9*ask,-12-11*q+10*e(t,2,.3)-27*flip)
 rot('Left Arm',-113+101*drop+5*sin(12*t)*(1-drop),-23+44*drop,23*(1-drop))
 rot('Right Arm',-25-116*ask+13*flip,-16+40*ask,15*ask+52*flip)
 rot('Right Hand',0,32,108*flip-14*gulp)
 rot('Torso',4*drop-7*ask+11*gulp,5*flip,0)
 jax.rotation_euler.z=rad(-21);bro.rotation_euler.z=rad(-16);baby.rotation_euler.z=rad(-21)
 head('Jax',-14-10*q+8*drop,8*q,-14-19*q+83*e(t,2.34,.3)-78*e(t,3.7,.3)+77*e(t,5.1,.3)-80*e(t,6.3,.25))
 arm('Jax','Left',-56-68*q,3+8*q,-3);arm('Jax','Right',-74-10*q,-15-24*q)
 head('Brother',-16-17*e(t,1.43,.22)+11*e(t,2,.25),-5,-23);head('Baby',-15,8,31*point-16)
 for n in ['Brother','Baby']:
  arm(n,'Left',-71,5);arm(n,'Right',-79,-8)
 mom.rotation_euler.z=rad(-120 if t<2.5 else -23)
 head('Mom',2-9*point,7*point-5*warn,-18*point-9*warn)
 arm('Mom','Right',-80,0);arm('Mom','Left',-75-39*point-89*warn,5+8*point+6*warn,-9)
 for o in smile:o.hide_render=t>=5.4
 for o in brows+[lip]:o.hide_render=t<5.4
 if 47<=f<65 or f>=77:
  rot('Right Arm',-108-1*pull,-6+18*pull,-39+59*pull)
  rot('Right Hand',-6,18,33*pull+40*flip)
  rot('Head',-1+5*pull+12*gulp,4-10*pull, -17+21*pull)
  rot('Torso',2-6*pull+9*gulp,3*flip,0)
 if f<16:view(-.6,0,3.86,18.5-.85*t,0,6)
 elif f<30:view(-4.23,0,5.12,11.6,.07,-2)
 elif f<47:view(5.56,-.3,4.36,7.5+.42*point,.05,1)
 elif f<65:view(-3.74,0,6.14+.12*e(t,4.35,.5),12.2-1.75*e(t,4.35,.5),.06,2)
 elif f<77:view(4.3,.1,4.73,10.3-1.8*warn,-.11,-2)
 else:view(-3.74,0,6.26,10.45,.06,2)

 b.context.view_layer.update()
 from bpy_extras.object_utils import world_to_camera_view
 st.A=A
 def project(n,v):
  p=world_to_camera_view(S,cam,st.at(n,v));return (round(p.x*960),round((1-p.y)*540))
 i=round(2*f)
 print('TRACK',i,*project('Head',(0,-.56,5.19)),*project('Right Hand',(1.49,0,1.7)),flush=True)
 S.render.filepath='/tmp/pop/%03d.png'%i;b.ops.render.render(write_still=True)
S.render.resolution_percentage=75;S.display.render_aa="FXAA"
for i in map(int,sys.argv[sys.argv.index('--')+1:]):play(i/2)
