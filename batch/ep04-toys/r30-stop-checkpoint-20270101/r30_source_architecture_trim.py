"""Source visual continuity for more faithful camera geometry; source rooms self-built.
No actor or prop changes or local raster. Actual native depth/collision proof after.
"""
import bpy as b,sys,json,math
from mathutils import Vector as V
from pathlib import Path
S=b.context.scene;O=b.data.objects

def rgb(h):
 def c(x):v=int(x,16)/255;return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
 return (*[c(h[i:i+2])for i in (0,2,4)],1)
def cuboid(n,center,dims,mat,parent,range0,bevel=.02):
 dx,dy,dz=[q/2 for q in dims];v=[(x*dx,y*dy,z*dz)for x,y,z in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))];f=[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]
 m=b.data.meshes.new(n+' mesh');m.from_pydata(v,[],f);m.update();m.materials.append(mat)
 o=b.data.objects.new(n,m);S.collection.objects.link(o);o.parent=parent;o.location=center
 if bevel:
  mod=o.modifiers.new('Source real wood/plaster edge round','BEVEL');mod.width=bevel;mod.segments=2
  mod=o.modifiers.new('Source smooth normal','WEIGHTED_NORMAL')
 a,z=range0
 for k,x in ((1,a!=1),(a,False),(z+1,True)):
  o.hide_render=x;o.keyframe_insert('hide_render',frame=k)
  o.hide_viewport=x;o.keyframe_insert('hide_viewport',frame=k)
 for c in o.animation_data.action.fcurves:
  for k in c.keyframe_points:k.interpolation='CONSTANT'
  c.update()
 return {'object':n,'local_position':center,'physical_dimensions':dims,'material':mat.name,'active_native_range':list(range0)}
def mat(name):return O[name].material_slots[0].material

def apply():
 rows=[];S.frame_set(144);lounge=O['R23 Mint family lounge separate source geography'];hall=O['R23 Warm amber hall distinct prone axis']
 # Prior actual lounge camera is behind the old front edge of the ceiling.
 # Fill only the real missing front section with same neutral plaster/paint;
 # contiguous underside z and same side walls, no invented scenery or cast move.
 rows.append(cuboid('R30 Source lounge continuous ceiling above camera',(0.,-10.27,9.25),(16.,7.47,.25),mat('R23 Lounge physically shaded ceiling'),lounge,(45,171),0.0))
 for i,x,n in ((0,-7.73,'R23 Lounge mint left shoulder'),(1,7.73,'R23 Lounge mint right shoulder')):
  rows.append(cuboid('R30 Source lounge near side closure '+str(i),(x,-10.27,4.72),(.25,7.53,9.44),mat(n),lounge,(45,171),0.0))
 # Exact long hallway backing continuity for real source tracked camera. No
 # physical floor/geometry under actor is changed; extension only connects old
 # near edge beyond all current actor world-contact positions.
 rows.append(cuboid('R30 Source hall continuous ceiling behind moving camera',(0.,-16.23,8.61),(12.8,9.76,.23),mat('R23 Hall true low-view ceiling'),hall,(172,220),0.0))
 rows.append(cuboid('R30 Source hall continuous maple floor behind camera',(0.,-16.82,-.15),(13.5,8.45,.30),mat('R23 Hall native maple floor extension'),hall,(172,220),.0))
 rows.append(cuboid('R30 Source hall continuous rich red runner behind camera',(0.,-16.11,.018),(8.0,9.73,.036),mat('R23 Hall runner foreground extension'),hall,(172,220),.0))
 for i,(x,n) in enumerate(((-6.29,'R23 Hall amber longitudinal side'),(6.29,'R23 Hall amber longitudinal side.001'))):
  rows.append(cuboid('R30 Source hall near side closure '+str(i),(x,-16.23,4.39),(.22,9.76,8.82),mat(n),hall,(172,220),0.0))
  rows.append(cuboid('R30 Source hall crown cream strip '+str(i),(x*.976,-.94,8.4),(.18,20.7,.20),mat('R23 Hall far door top rail'),hall,(172,220),.026))
 # Actual source hallway has white wainscot, white framed doors and wood.
 # Build discrete source-motivated door surfaces; no generic ornamental props.
 trim=mat('R23 Hall far door top rail');panel=trim.copy();panel.name='EP04 source cream real painted wood wainscot';
 for q in panel.node_tree.nodes:
  if q.type=='VALTORGB'and q.name.startswith('EP04 restrained source pigment variation'):
   c=rgb('F3E8D8')
   for i,e in enumerate(q.color_ramp.elements):e.color=tuple(x*(.96 if i==0 else 1.0)for x in c[:3])+(1.,)
 for i,x in enumerate((-6.13,6.13)):
  rows.append(cuboid('R30 Source hall lower cream wall '+str(i),(x,-.94,1.16),(.12,20.7,2.30),panel,hall,(172,220),.015))
  rows.append(cuboid('R30 Source hall cream chair rail '+str(i),(x*.989,-.94,2.32),(.18,20.7,.11),trim,hall,(172,220),.024))
  rows.append(cuboid('R30 Source hall continuous near baseboard '+str(i),(x,-16.16,.24),(.15,9.65,.48),trim,hall,(172,220),.02))
  rows.append(cuboid('R30 Source hall continuous near lower wall '+str(i),(x,-16.16,1.16),(.12,9.65,2.30),panel,hall,(172,220),.015))
 for i,x in enumerate((-1.62,1.62)):
  rows.append(cuboid('R30 Source blue far door cream vertical casing '+str(i),(x,8.16,3.06),(.21,.19,6.14),trim,hall,(172,220),.026))
 red=mat('R23 Hall far blue-grey room door').copy();red.name='EP04 source rich red hall timber door'
 for q in red.node_tree.nodes:
  if q.type=='VALTORGB'and q.name.startswith('EP04 restrained source pigment variation'):
   c=rgb('AE3525')
   for i,e in enumerate(q.color_ramp.elements):e.color=tuple(max(.0001,min(1,x*(.8 if i==0 else 1.14)))for x in c[:3])+(1.,)
 # Side red door is a physically real scene inset panel on the left wall;
 # front clear of white lower panel. Other side retains distinct original amber paint.
 rows.append(cuboid('R30 Source left side red timber door',(-5.99,1.2,3.04),(.14,3.0,6.04),red,hall,(172,220),.05))
 for i,y in enumerate((-.36,2.76)):
  rows.append(cuboid('R30 Source left red door cream vertical casing '+str(i),(-5.91,y,3.08),(.22,.23,6.17),trim,hall,(172,220),.026))
 rows.append(cuboid('R30 Source left red door cream header',(-5.91,1.2,6.19),(.22,3.30,.22),trim,hall,(172,220),.026))
 return rows
if __name__=='__main__':
 dest,proof=map(Path,sys.argv[sys.argv.index('--')+1:]);r=apply();proof.write_text(json.dumps({'new_room_architecture':r,'no_local_raster':True,'no_actor_rig_pose_changes':True,'source_style_approval':False},indent=2)+'\n');S.frame_set(144);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True,relative_remap=True)
