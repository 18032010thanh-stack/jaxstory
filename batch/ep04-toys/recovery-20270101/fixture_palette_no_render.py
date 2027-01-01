"""Synthetic shader API test only; no production model or pixels."""
import sys
import bpy as b
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import r28_bright_cartoon_palette as art
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.render.engine='CYCLES'
common=b.data.materials.new('fixture physically reactive common');common.use_nodes=True
for n in (*art.LOUNGE,*art.HALL,*art.TIMED_HALL_ONLY,*art.ACTORS):
 b.ops.mesh.primitive_cube_add()
 o=b.context.object;o.name=n;o.data.materials.append(common)
for n in art.ACTORS:b.data.objects[n].location.x=4
r=art.apply(); assert r['protected_before_equals_after'] and len(r['changed_environment_objects'])==len(art.LOUNGE)+len(art.HALL)+len(art.TIMED_HALL_ONLY)
for name in art.ACTORS: assert b.data.objects[name].material_slots[0].material==common
assert not common.get('EP04_R28_camera_color')
rug=b.data.objects['Entry rug'].material_slots[0].material; tree=rug.node_tree
blend=tree.nodes['EP04 R28 camera ambient blend amount']
l=blend.inputs[0].links[0];assert l.from_node.type=='LIGHT_PATH' and l.from_socket.name=='Is Camera Ray'
for f,w in [(1,0),(171,0),(172,.45),(196,.45),(220,.45),(221,0)]:
 s.frame_set(f); assert abs(blend.inputs[1].default_value-w)<1e-6,(f,blend.inputs[1].default_value)
print('Synthetic no-render verified native shader camera ray isolation, protected assignments, 23 room slots and frame 172–220 only shared rug.') 
