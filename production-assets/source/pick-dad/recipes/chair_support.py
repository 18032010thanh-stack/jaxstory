"""Actual same source chair, no actor scaling or moving. Wedge-like conforming
red cushion supports underside of extended stock seated thighs at physically
sampled slope, leaves original outer seat front edge/base unchanged."""
import bpy as b
from mathutils import Vector as V,Quaternion as Q
def apply():
 P=b.data.objects;S=b.context.scene;seat=P['Rotating red chair seat'];pivot=P['SC03 actual swivel seat pivot'];b.context.view_layer.update();lm=pivot.matrix_world.inverted();vs=[lm@(seat.matrix_world@v.co) for v in seat.data.vertices];top=max(v.z for v in vs)
 x0,x1=-.94,.94;y0,y1=-.70,-.08
 # Source native chair actual dense underside floor: slope 0.14054 rise per
 # native y, center thigh gap = .27884+.14054*y above unchanged original seat.
 Z=lambda y:top+.27684+.14054*y
 verts=[(x0,y0,top-.001),(x1,y0,top-.001),(x1,y1,top-.001),(x0,y1,top-.001),(x0,y0,Z(y0)),(x1,y0,Z(y0)),(x1,y1,Z(y1)),(x0,y1,Z(y1))]
 fs=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 mesh=b.data.meshes.new('Own chair central shaped thigh support geometry');mesh.from_pydata(verts,[],fs);mesh.update();o=b.data.objects.new('SC03 physically conforming center thigh cushion',mesh);S.collection.objects.link(o);o.parent=pivot;o.data.materials.append(seat.active_material)
 b.context.view_layer.update()
 return o
