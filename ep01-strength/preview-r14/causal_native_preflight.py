"""Read actual reopened exact 149-frame R14 candidate, no rendering.

Broad source-semantic checks, plant/location/shape bounds, two prop actions.
Output is unapproved native evidence; source and rendered QA remain separate.
"""
from hashlib import sha256
from pathlib import Path
from collections import Counter
import bpy as b,json,math,sys,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as pj

S=b.context.scene;O=S.objects
dad=O['DAD | R6'];red=O['Redhead']
dr=O['Fridge lower authentic hinge'];door=O['Fridge lower heavy steel door'];dh=O['Fridge lower functional pull']
grips={a[0]:V(a[1]) for a in json.loads(S['native_genuine_redhead_door_contact_121_122'])}
oldgroup=['01A','01A2','01B']
sign=O['One physical reversible family placard'];plate=O['Two-sided ivory sign plate'];txt=O['Reverse help']
brush=next(i for i in O['Single real blue toothbrush'].children_recursive if i.type=='MESH')
lanes=[(0,24,'01A'),(25,36,'01A2'),(37,52,'01B'),(53,83,'01C'),
       (84,117,'01D'),(118,148,'01E')]

def world_decomp(ob,de):
    o=ob.evaluated_get(de);m=o.to_mesh()
    try:
        x=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',x)
        t=np.asarray(o.matrix_world,float)
        return x.reshape(-1,3)@t[:3,:3].T+t[:3,3],[p.vertices[:] for p in m.polygons]
    finally:o.to_mesh_clear()
def proj(cam,points):
    return np.array([pj(S,cam,V(q))[:] for q in points])
def bounds(cam,a):
    p=proj(cam,a)
    return [*map(float,p.min(axis=0)[:2]),*map(float,p.max(axis=0)[:2]),float(p[:,2].min())]
def rootpart(a,role):
    return O['R6 | Head' if a==dad else 'Redhead | Head'] if role=='head' else O['Pal Hair | 63690008' if a==dad else 'Redhead hair']
def surface(cam,de,point):
    ori=cam.matrix_world.translation.copy();bar=point-ori;d=bar.normalized();maxd=bar.length+.025
    for _ in range(72):
        yes,w,_,_,o,_=S.ray_cast(de,ori,d,distance=maxd)
        if not yes:return None
        if not o.hide_render:return o.name
        nex=w+d*.0006;maxd-=(nex-ori).length;ori=nex
        if maxd<=.0001:return None
    return 'PARSE_RAY_HOPS_EXCEEDED'
def visible_points(cam,de,x,N=58):
    z=x[::max(1,len(x)//N)];q=[surface(cam,de,V(y)) for y in z]
    return dict(Counter(str(v) for v in q))
def bvh(t):
    return BVHTree.FromPolygons(*t)
def hp(side):
    return dad.matrix_world@dad.pose.bones[side+' Hand'].matrix@V((.261*(1 if side=='Left' else -1),.27,-.027))

rows=[]
assert (S.frame_start,S.frame_end)==(1,149)
dface=((-.33,-.43,.10),(0,-.43,0),(.34,-.43,.10),(0,-.40,-.18))
room='Living coffee table top'
living_objs=[o for o in O if o.type=='MESH' and o.name.startswith('Living ') and not o.name.startswith(('Living rug',))]
foot='Redhead | Left Leg'
for i in range(149):
    S.frame_set(i+1);c=S.camera;de=b.context.evaluated_depsgraph_get();k=c.name.split()[0]
    assert k==next(z for x,y,z in lanes if x<=i<=y)
    role=red if k=='01E' else dad
    head=rootpart(role,'head');hair=rootpart(role,'hair')
    body=[o for o in role.children_recursive if o.type=='MESH' and not o.hide_render]
    face=(head.matrix_world.to_3x3()@V((0,-1,0))).normalized()
    choice=[world_decomp(o,de)[0] for o in (head,hair)]
    actor_box=bounds(c,np.concatenate(choice,axis=0))
    pcam=(c.matrix_world.translation-head.matrix_world.translation).normalized()
    r={'i':i,'camera':k,'role':role.name,'misc':int(role['canonical_misc']),
       'active_head_and_hair_box':actor_box,'actual_face_angle_dot':face.dot(pcam),
       'actual_face_anchor_hits':[surface(c,de,head.matrix_world@V(x)) for x in dface],
       'actor_origin':list(role.matrix_world.translation)}
    if k in oldgroup:
        r['dad_head_world']=list(head.matrix_world.translation)
        if k!='01B':
            hg=world_decomp(dh,de)
            r['fixed_handle_surface_hits']=visible_points(c,de,hg[0])
            r['dad_grip_distance']=(hp('Right')-(dh.matrix_world@V((-.232,-.091,-.225)))).length
    if k=='01C':
        pp=world_decomp(brush,de);a=O['Single real blue toothbrush'];W=np.asarray(a.matrix_world.inverted(),float)
        xx=pp[0]@W[:3,:3].T+W[:3,3]; blue=pp[0][xx[:,0]<.36]
        r['brush_details']={'projected_box':bounds(c,pp[0]),'cobalt_firsthits':visible_points(c,de,blue),
                           'right_grip_distance':(a.matrix_world@(V((-.243,.030,-.017))*(1.46/.87))-hp('Right')).length,
                           'lowest_z':float(pp[0][:,2].min())}
        real={}
        for fn in ('Basin hollow actual pan','Basin side strong lip','Bathroom mirror tinted face','Porcelain cistern','Tap chrome three-piece.001'):
            z=O[fn];mat=z.matrix_world
            # The inside surface is not always represented by visible boundary
            # verts. Its top face samples are actual physical material points.
            p,q=z.bound_box[0],z.bound_box[6]
            if fn.startswith('Basin hollow'):
                low,high=[min(v[k]for v in z.bound_box)for k in range(3)],[max(v[k]for v in z.bound_box)for k in range(3)]
                q=[mat@V((low[0]+(high[0]-low[0])*a,low[1]+(high[1]-low[1])*bb,high[2]))for a in (.22,.50,.78)for bb in (.17,.42,.67,.83)]
            else:q=[V(v)for v in world_decomp(z,de)[0]]
            eligible=[v for v in q if .015< pj(S,c,v).x <.985 and .015< pj(S,c,v).y <.985]
            own=[v for v in eligible if surface(c,de,v)==fn]
            real[fn]={'actual_own_firsthits':len(own),'in_frame_samples':len(eligible),'own_visible_projected_box':bounds(c,own)if own else None}
        r['brush_details']['physical_bath_context']=real
    if k=='01D':
        sig=dict()
        par=sign.matrix_world.translation.copy();parts=list(sign.children_recursive);sg=[world_decomp(o,de) for o in parts]
        allq=np.concatenate([x for x,_ in sg])
        pl=world_decomp(plate,de);let=world_decomp(txt,de)
        sig.update({'root':list(par),'center':list(plate.matrix_world.translation),
                    'grip_distances':[(par-hp(side)).length for side in ('Left','Right')],
                    'plate_box':bounds(c,pl[0]),'letter_box':bounds(c,let[0]),
                    'letter_firsthits':visible_points(c,de,let[0]),'world_low_high':list(map(float,(allq[:,2].min(),allq[:,2].max()))),
                    'plate_face_dot_vertical':abs(float((plate.matrix_world.to_3x3()@V((0,1,0))).normalized().z))})
        if i>=98:
            castTrees={o.name:bvh(world_decomp(o,de)) for o in body}
            sigTrees=[bvh(t) for t in sg]
            sig['part_actor_overlaps']={name:n for name,tree in castTrees.items()
                if (n:=sum(len(t.overlap(tree)) for t in sigTrees))}
            artT={z.name:bvh(world_decomp(z,de)) for z in living_objs}
            sig['part_art_overlaps']={name:n for name,tree in artT.items()
                if (n:=sum(len(t.overlap(tree)) for t in sigTrees))}
            table=world_decomp(O[room],de)[0]
            xl,yl,_=table.min(axis=0)
            xh,yh,zh=table.max(axis=0)
            val=[z-zh for x,y,z in allq if xl<=x<=xh and yl<=y<=yh]
            sig['coffee_table_top_z_clearance_under_any_sign_parts']=min(val,default=None)
        r['board_details']=sig
    if k=='01E':
        w=world_decomp(dh,de);p=world_decomp(door,de);dt=bvh(p)
        sb={o.name:visible_points(c,de,world_decomp(o,de)[0])
            for o in O if o.name.startswith('Fridge empty blue glass shelf')}
        target=dh.matrix_world@V((-.232,-.091,-.225));rl=O['Redhead Right Arm']
        r['fridge_details']={'door_yaw_deg':math.degrees(dr.rotation_quaternion.to_euler().z),
           'handle_firsthits':visible_points(c,de,w[0]),'handle_grip_firsthit':surface(c,de,target),
           'actual_grip_distance':(rl.matrix_world@grips[i]-target).length if i in grips else None,
           'shelves_actual_own_hits_total':sum(d.get(n,0) for n,d in sb.items()),
           'left_sole_anchor':list(O[foot].matrix_world@V((0,0,-1))),
           'solid_door_actor_overlap':{a.name:q for a in body if (q:=len(bvh(world_decomp(a,de)).overlap(dt)))},
           'actual_arm_almost_temple_distance':((rl.matrix_world@V((.45,-.1,-1.33)))-(head.matrix_world@V((.42,0,0)))).length}
    rows.append(r)

native=Path(b.data.filepath)
report={'unrendered_reopened_blender_numeric':True,'sha256':sha256(native.read_bytes()).hexdigest(),'frames':rows,
        'expected_output_scope':[0,148],'exterior_source_first_is_next_scope_149':True}
Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(report,indent=2)+'\n')
print('native reopened:',str(b.data.filepath),'head_min_margin',min(min(*r['active_head_and_hair_box'][:2],*[1-z for z in r['active_head_and_hair_box'][2:4]]) for r in rows))
for i in [13,25,30,36,47,52,53,63,75,83,84,90,97,98,99,100,102,104,107,110,113,115,117,118,120,121,122,123,125,127,130,132,135,139,148]:
    a=rows[i];d=a.get('board_details',{});f=a.get('fridge_details',{});b0=a.get('brush_details',{})
    print(i,a['camera'],round(a['actual_face_angle_dot'],3),a['actual_face_anchor_hits'], 'extras', list(d.items())[2:] if d else (f or b0))
