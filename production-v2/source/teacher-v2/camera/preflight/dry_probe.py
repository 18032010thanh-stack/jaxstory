"""Capture the V1 state before look changes, then observe the actual pose at the render boundary."""
from pathlib import Path
from mathutils import Vector
import ast, json, math
from rules import faults
def reject_render_calls(source):
    for node in ast.walk(ast.parse(source)):
        if isinstance(node,ast.Call) and ast.unparse(node.func).endswith('.render.render'):
            raise RuntimeError('Unintercepted render call')
def face(s,role):
    ob=s.objects.get(role+' | Head')
    if not ob or not ob.active_material or not ob.active_material.use_nodes:return None
    node=ob.active_material.node_tree.nodes.active
    return node.image.name if node and node.type=='TEX_IMAGE' and node.image else None
def led(s):
    ob=s.objects.get('Wearable live light')
    if ob and ob.active_material:
        return [ob.parent.name if ob.parent else '',list(ob.active_material.diffuse_color)]
def capture(s,n,f):
    return dict(led=led(s),v1=face(s,'Lead') if s.objects.get('Redhead | Head') else None)
def observe(s,n,f,i,k,base,ca,heads,hs,engine):
    cam=s.camera
    pos=cam.matrix_world.translation
    row=dict(i=i,f=f,n=n,k=k,source=base['v1'],actor=face(s,'Redhead'),led0=base['led'],led=led(s),
             pos=list(pos),delta=(pos-ca.translation).length,lens=cam.data.lens,
             exposure=s.view_settings.exposure,state=hs,engine=engine,
             res=[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage])
    if engine=='CYCLES':row.update(spp=s.cycles.samples,denoise=s.cycles.use_denoising,animated=s.cycles.use_animated_seed)
    if n==2:row['hardware']=sum(o.name.startswith('Radio |') for o in s.objects)
    row['wardrobe']={}
    for role in ('Redhead','Davis','Principal'):
        ob=s.objects.get(role+' | Torso')
        if not ob:continue
        mat=ob.active_material
        tex=mat.node_tree.nodes.active if mat and mat.use_nodes else None
        row['wardrobe'][role]=Path(tex.image.filepath).name if tex and tex.type=='TEX_IMAGE' and tex.image else ''
    if n==0:
        legs=[s.objects['Redhead | '+side+' Leg'] for side in ('Left','Right')]
        row['feet']=[min((o.matrix_world@Vector(v)).z for v in o.bound_box) for o in legs]
        row['angles']=[math.degrees(o.parent.matrix_basis.to_quaternion().angle) for o in legs]
        row['books']=[t for t in ('ALGEBRA','PHYSICS','SCIENCE','MATH') if s.objects.get('Westview '+t)]
    row['block_style']=bool(s.get('block_set')) and not cam.data.dof.use_dof and not s.display.shading.show_specular_highlight
    row['locale_leaks']=[o.name for o in s.objects if o.type=='FONT' and not o.hide_render and
                         any(t in o.data.body.upper() for t in ('THẦY','TOÁN','ĐANG PHÁT','GẤU CƯNG','DUY','TRƯỜNG','BẬT','ĐẠI SỐ','HIỆU TRƯỞNG','KIỂM TRA'))]
    row["old_name"]=[o.name for o in s.objects if o.type=="FONT" and "DAVIS" in o.data.body.upper() and not o.hide_render]
    row['backwards']=[o.name for o in s.objects if o.type=='FONT' and not o.hide_render and o.scale.x>=0]
    row['issues']=faults(row)
    with (Path(__file__).parent/'proof'/f'{n:02}.jsonl').open('a') as out:
        print(json.dumps(row,allow_nan=False),file=out)
