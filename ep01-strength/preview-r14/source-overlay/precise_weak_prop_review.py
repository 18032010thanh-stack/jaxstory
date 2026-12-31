"""Read exact reopened evaluated contour and filmed optical contact; does not render."""
from hashlib import sha256
from pathlib import Path
from collections import Counter
import bpy as b,numpy as np,json,math,sys
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as project
S=b.context.scene;O=S.objects;D=O['DAD | R6'];P=O['Single real blue toothbrush'];B=next(q for q in P.children_recursive if q.type=='MESH')
G=O['One physical reversible family placard'];F=O['Two-sided ivory sign plate'];T=O['Reverse help'];h=O['R6 | Head'];HP=O['Pal Hair | 63690008']
parts={x:O[x+' | sculpt'] for x in ('Torso','Left Arm','Right Arm','Left Leg','Right Leg')}
def exact_world(o,d):
    e=o.evaluated_get(d);m=e.to_mesh()
    try:
        a=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',a)
        W=np.asarray(e.matrix_world,dtype=float);p=a.reshape(-1,3)@W[:3,:3].T+W[:3,3]
        return p,[list(q.vertices) for q in m.polygons]
    finally:e.to_mesh_clear()
def native_bounds(cam,points):
    p=np.array([project(S,cam,V(t))[:] for t in points])
    return [float(z) for z in [p[:,0].min(),p[:,1].min(),p[:,0].max(),p[:,1].max(),p[:,2].min()]]
def single(cam,dep,q):
    a=cam.matrix_world.translation.copy();vv=q-a;distance=vv.length+.03;u=vv.normalized()
    for _ in range(75):
        yes,pt,_,_,o,_=S.ray_cast(dep,a,u,distance=distance)
        if not yes:return None
        if not o.hide_render:return o.name
        v=pt+u*.0006;distance-=(v-a).length
        if distance<.0001:return None
        a=v
    return 'ray_hop_limit'
def occ(cam,dep,pts,pick=250):
    q=pts[::max(1,len(pts)//pick)]
    vals=Counter(single(cam,dep,V(r)) for r in q)
    return len(q),{str(k):v for k,v in vals.items()}
def palm(side):
    return D.matrix_world@D.pose.bones[side+' Hand'].matrix@V((.261*(1 if side=='Left' else -1),.270,-.027))
def points_weak_shape(o):
    bs=o.data.shape_keys.key_blocks
    values=[]
    for x in bs:
        a=np.empty(len(x.data)*3,np.float32);x.data.foreach_get('co',a)
        values.append(a.reshape(-1,3))
    target=values[1];base=values[0]
    cmp=np.empty(len(base)*3,np.float32);o.data.vertices.foreach_get('co',cmp)
    assert np.array_equal(base,cmp.reshape(-1,3))
    to=np.abs(target-base).max(axis=0)
    return {'bases_exact':True,'base_sha256':sha256(base.tobytes()).hexdigest(),'target_count':len(target),'base_count':len(base),'base_dims':np.ptp(base,axis=0).tolist(),'weak_dims':np.ptp(target,axis=0).tolist(),'offset_max':to.tolist()}
o=next(n for n in HP.active_material.node_tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
bs=o.inputs['Surface'].links[0].from_node
n=bs.inputs['Base Color'].links[0].from_node
im=n.inputs['Color'].links[0].from_node.image if n.type=='HUE_SAT' else n.image
img=np.empty(im.size[0]*im.size[1]*4,np.float32);im.pixels.foreach_get(img)
pal={'live_nodes':[o.type,bs.type,n.type],'image_sha256':sha256(img.tobytes()).hexdigest(),'specular':bs.inputs['Specular IOR Level'].default_value,'roughness':bs.inputs['Roughness'].default_value,'same_hue_gain':n.inputs['Value'].default_value if n.type=='HUE_SAT' else 1}
r=[]
for i in range(S.frame_start-1,S.frame_end):
    S.frame_set(i+1);c=S.camera;d=b.context.evaluated_depsgraph_get();tag=c.name.split()[0]
    row={'ordinal':i,'camera':c.name}
    if tag in ('01A','01A2','01B','01C','01D'):
        row.update(head=project(S,c,h.matrix_world.translation)[:],face_first_hits=[single(c,d,h.matrix_world@V(t)) for t in [(0,-.45,.12),(.3,-.44,.02),(-.3,-.44,.02),(0,-.44,-.22)]])
    if tag=='01C':
        bm,bf=exact_world(B,d);M=np.asarray(P.matrix_world.inverted(),dtype=float);orig=bm@M[:3,:3].T+M[:3,3]
        z=bm[orig[:,0]<.36];hg,bf2=exact_world(O['Right Hand | sculpt'],d)
        box=native_bounds(c,bm)
        brush_own=occ(c,d,z)
        H=BVHTree.FromPolygons(hg,bf2)
        near=[H.find_nearest(V(q))[3] for q in z[::max(1,len(z)//150)]]
        native_palm=palm('Right')
        gb=P.matrix_world@(V((-.243,.030,-.017))*(1.46/.87))
        row.update(brush_box=box,blue_handle_first_hits=brush_own,palm_at=project(S,c,native_palm)[:],
                   grip_distance=(gb-native_palm).length,grip_surface_min=min(near),
                   brush_intersections_with_hand=len(BVHTree.FromPolygons(bm,bf).overlap(H)))
    if tag=='01D':
        fv,ff=exact_world(F,d);tv,tf=exact_world(T,d)
        row.update(sign_plate_xyxy=native_bounds(c,fv),letters_xyxy=native_bounds(c,tv),
                   letter_first_hits=occ(c,d,tv),sign_grip_distance=(G.matrix_world.translation-palm('Left')).length,
                   face_net_up=float(np.min([project(S,c,V(q))[1] for q in tv]))-project(S,c,h.matrix_world.translation)[1])
    r.append(row)
extra={k:points_weak_shape(o) for k,o in parts.items() if o.data.shape_keys}
assert pal['live_nodes']==['OUTPUT_MATERIAL','BSDF_PRINCIPLED','HUE_SAT']
assert pal['image_sha256']=='1df0290592e72828b7d5a925510770ff2e7169eb462c3ff93ffd035ee7680c71'
f63,f90=r[63],r[90]
assert f63['brush_box'][2]-f63['brush_box'][0]>.10 and f63['blue_handle_first_hits'][1].get(B.name,0)>180
assert f63['grip_distance']<.004 and f63['brush_intersections_with_hand']>0
assert f90['letters_xyxy'][2]-f90['letters_xyxy'][0]>.24 and f90['letter_first_hits'][1].get(T.name,0)>220
assert f90['face_net_up']>.07 and f90['face_first_hits'].count(h.name)==4 and f90['sign_grip_distance']<.004
assert set(extra)==set(parts) and all(q['bases_exact'] for q in extra.values())
g={**pal,'shape':extra,'rows':r,'blender_production_rendered':False,'native_sha256':sha256(Path(b.data.filepath).read_bytes()).hexdigest()}
Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(g,sort_keys=True,indent=2)+'\n')
for i in (13,47,54,55,57,60,63,67,73,77,79,82,85,90,94,95,99,107,112,118,125):
    x=r[i]
    print(i,x['camera'],*[str((k,x[k])) for k in ['head','face_first_hits','brush_box','blue_handle_first_hits','grip_distance','brush_intersections_with_hand','letters_xyxy','letter_first_hits','face_net_up','sign_grip_distance'] if k in x])
print('head/pal:',pal,'shape:',extra)
