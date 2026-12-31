"""Build the exact family Dad/Redhead and three deliberately distinct R6 cast assets."""
from strength_core import *
import math
import numpy as np
def Dad(path):
    assert b.data.objects.get('DAD | R6') is None
    with b.data.libraries.load(str(path),link=False) as (src,out):
        out.objects=src.objects
    for o in out.objects:
        if o is not None and o.name not in S.objects:S.collection.objects.link(o)
    r=b.data.objects['DAD | R6']
    assert r.type=='ARMATURE' and r.get('family_actor_id')=='DadTank'
    assert all(q.scale==(1.,1.,1.) or all(abs(f-1)<1e-5 for f in q.scale) for q in r.pose.bones)
    return r
def support(src,n,clothes,skin,hair,sc,fit):
    # The previously approved Slipper brother and the C6 Lead were visually rejected
    # for this source. Use the exact six native control topology as a generic R6
    # template, but create a new, stable role with its own hairstyle/wardrobe.
    def clone(o,parent=None):
        if o.name=='Redhead hair':return None
        q=o.copy();q.animation_data_clear()
        if o.type=='MESH':q.data=o.data.copy()
        q.name=(n+o.name[len('Redhead'):]) if o.name.startswith('Redhead') else n+' native face locator'
        S.collection.objects.link(q);q.parent=parent
        for prop in list(q.keys()):del q[prop]
        for c in o.children:clone(c,q)
        return q
    r=clone(src);r.location=(0,0,3*sc);r.scale=(sc,)*3
    r['family_actor_id']=n;r['character_asset_type']='new distinct source-led supporting character; native R6 topology'
    for part,k in [('Torso',clothes[0]),('Right Arm',clothes[1]),('Left Arm',clothes[1]),('Right Leg',clothes[2]),('Left Leg',clothes[2])]:
        o=b.data.objects[n+' | '+part];o.data.materials.clear();o.data.materials.append(mat(k))
    hd=b.data.objects[n+' | Head']
    skinm=mat(skin).copy()
    skinm.name=n+" neutral canonical MISC and skin"
    srcm=b.data.objects['Redhead | Head'].active_material
    tex0=next(y for y in srcm.node_tree.nodes if y.type=='TEX_IMAGE')
    tx=skinm.node_tree.nodes.new('ShaderNodeTexImage');tx.name='Original MISC state';tx.image=tex0.image
    skinm.node_tree.links.new(tx.outputs['Color'],skinm.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    hd.data.materials.clear();hd.data.materials.append(skinm)
    # Accessories authored once as stable R6 head children. The three hairstyles have
    # different silhouette, parting, length and offsets, not a recolored protagonist.
    p=hd
    if fit=='slick':
        ell(n+' compact crown',(0,.065,.45),(.605,.545,.32),hair,p,20,9)
        for i in range(5):
            ob=ell(n+' swept ridge '+str(i),(-.38+i*.15,-.22,.58+i*.013),(.28,.38,.14),('1d1920' if i%2 else hair),p,16,7)
            ob.rotation_euler.z=-.37+i*.05
        ell(n+' tidy sideburn',(-.51,-.02,.27),(.10,.27,.20),hair,p,14,7)
        shirt=b.data.objects[n+' | Torso']
        for i,w in enumerate(("don't","make","me mad")):
            text(n+' own shirt letters '+str(i),w,(0,-.509,.55-i*.32),.29,'dfdbc6',shirt)
        text(n+' angry shirt accent','!',(.31,-.514,-.43),.19,'d35b58',shirt)
    elif fit=='baby':
        ell(n+' short pearl crown',(0,.045,.45),(.62,.545,.32),hair,p,20,9)
        for i in range(7):
            q=ell(n+' tiny fringe tuft '+str(i),(-.45+.14*i,-.36,.45+.08*cos(i)),(.19,.28,.17),'f6f0eb' if i%2 else 'dddbe4',p,14,7)
            q.rotation_euler.y=.25*i-.55
        for i,w in enumerate(('LITTLE','SIS')):
            text(n+' stable baby shirt line '+str(i),w,(0,-.509,.25-i*.34),.36,'efeee7',b.data.objects[n+' | Torso'])
    elif fit=='bob':
        ell(n+' honey bob crown',(0,.05,.45),(.64,.54,.28),hair,p,18,8)
        for s in (-1,1):
            for i in range(3):
                q=ell(n+' asymmetric bob lock '+str(s)+' '+str(i),(s*(.36+i*.064),-.19+i*.21,.08-.08*i),(.24,.30,.59),'d8b76b' if i%2 else hair,p,16,8)
                q.rotation_euler.y=s*.17
        ell(n+' rear bob length',(0,.37,-.08),(.56,.32,.53),hair,p,18,8)
    elif fit=='short':
        ell(n+' neutral short back',(0,.10,.44),(.57,.51,.27),hair,p,18,8)
    elif fit=='cap':
        ell(n+' merchant caps crown',(0,.04,.48),(.59,.55,.28),hair,p,18,8)
        ell(n+' blue billed cap',(.01,-.43,.41),(.55,.39,.066),'6899b2',p,16,7)
    return r,hd

def compose_face(mid,skin,misc):
    p=misc/('texture.%04d.png'%mid);assert p.is_file(),p
    t=b.data.images.load(str(p),check_existing=False);t.scale(384,384)
    px=np.empty(384*384*4,np.float32);t.pixels.foreach_get(px);b.data.images.remove(t)
    rgba=px.reshape(-1,4);alpha=rgba[:,3:4].copy()
    rgba[:,:3]=rgba[:,:3]*alpha+np.asarray(skin,np.float32)*(1-alpha);rgba[:,3]=1
    im=b.data.images.new('Actual canonical Misc '+str(mid),384,384,alpha=True,float_buffer=True)
    im.pixels.foreach_set(rgba.ravel());im.update();im.pack();im['canonical_misc']=mid
    return im
def expressions(r,head,ids,skin,misc,preserve_first=False):
    t=head.active_material.node_tree; nodes=t.nodes; link=t.links.new
    t0=next(x for x in nodes if x.type=='TEX_IMAGE' and x.image)
    base=ids[0]
    if not preserve_first:t0.image=compose_face(base,skin,misc)
    targets=[a.to_socket for a in t.links if a.from_node==t0 and a.from_socket==t0.outputs['Color']]
    assert targets
    r['canonical_misc']=base
    r['canonical_misc_states']=list(ids)
    node=t0
    for mid in ids[1:]:
        tx=nodes.new('ShaderNodeTexImage')
        tx.image=compose_face(mid,skin,misc)
        tx.name='Authorized canonical MISC '+str(mid)
        m=nodes.new('ShaderNodeMixRGB');m.name='Exact integer face transition '+str(mid)
        link(node.outputs[0],m.inputs[1]);link(tx.outputs['Color'],m.inputs[2])
        fc=m.inputs[0].driver_add('default_value');d=fc.driver
        d.type='SCRIPTED';d.expression='floor(slot+0.5)=='+str(mid)
        var=d.variables.new();var.name='slot';var.type='SINGLE_PROP';tar=var.targets[0]
        tar.id=r;tar.data_path='["canonical_misc"]'
        node=m
    for to in targets:link(node.outputs[0],to)
def face(r,f,v):
    r['canonical_misc']=v;k(r,f,'["canonical_misc"]')
def dad_original_hair_response():
    """Episode-local lighting response, on the exact approved Pal's active carrier."""
    ob=b.data.objects['Pal Hair | 63690008']
    ma=ob.active_material
    tr=ma.node_tree;out=next(n for n in tr.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    bs=out.inputs['Surface'].links[0].from_node
    assert bs.type=='BSDF_PRINCIPLED'
    base=bs.inputs['Base Color']; old=base.links[0].from_socket
    img=old.node.image
    assert img.name=='Pal Hair authorized 63690008, copper color trim' and img.packed_file
    import hashlib
    raw=np.empty(img.size[0]*img.size[1]*4,np.float32);img.pixels.foreach_get(raw)
    digest=hashlib.sha256(raw.tobytes()).hexdigest()
    assert digest=='1df0290592e72828b7d5a925510770ff2e7169eb462c3ff93ffd035ee7680c71',digest
    x=tr.nodes.new('ShaderNodeHueSaturation');x.name='FAM01 Pal exact original pigment, lower warm diffuse response'
    x.inputs['Hue'].default_value=.5;x.inputs['Saturation'].default_value=1
    x.inputs['Value'].default_value=.60;x.inputs['Fac'].default_value=1
    tr.links.new(old,x.inputs['Color']);tr.links.new(x.outputs['Color'],base)
    bs.inputs['Specular IOR Level'].default_value=.11;bs.inputs['Roughness'].default_value=.74
    ob['ep01_pal_original_decoded_pixel_sha256']=digest

def dad_original_warm_skin_response(D):
    """Render same native pigment more naturally; never paint new face pixels."""
    found={}
    for ob in D.children_recursive:
        if ob.type!='MESH':continue
        if ob.name=='R6 | Head' or (' | sculpt' in ob.name and ((' Arm ' in ob.name) or (' Hand ' in ob.name))):
            found[ob.active_material]=ob.name=='R6 | Head'
    assert len(found)==2,[(m.name,v) for m,v in found.items()]
    for ma,on_face in found.items():
        tr=ma.node_tree;n=tr.nodes
        o=next(q for q in n if q.type=='OUTPUT_MATERIAL' and q.is_active_output)
        bs=o.inputs['Surface'].links[0].from_node
        assert bs.type=='BSDF_PRINCIPLED'
        base=bs.inputs['Base Color']; old=base.links[0].from_socket if base.is_linked else None
        x=n.new('ShaderNodeHueSaturation');x.name='FAM01 original warm skin response'
        x.inputs['Hue'].default_value=.5;x.inputs['Saturation'].default_value=1.17
        x.inputs['Value'].default_value=.74 if on_face else .69
        if on_face:
            # In the existing Misc image skin is highly chromatic and the
            # original eyes/ink nearly neutral. Grade only that pigment,
            # preserving the exact unchanged active image and white/black ink.
            assert old
            sep=n.new('ShaderNodeSeparateColor');sep.mode='RGB'
            dif=n.new('ShaderNodeMath');dif.operation='SUBTRACT'
            mask=n.new('ShaderNodeMapRange');mask.clamp=True
            mask.inputs['From Min'].default_value=.075;mask.inputs['From Max'].default_value=.40
            tr.links.new(old,sep.inputs['Color'])
            tr.links.new(sep.outputs['Red'],dif.inputs[0]);tr.links.new(sep.outputs['Blue'],dif.inputs[1])
            tr.links.new(dif.outputs[0],mask.inputs['Value']);tr.links.new(mask.outputs[0],x.inputs['Fac'])
        else:
            assert old is None
            x.inputs['Color'].default_value=base.default_value
        if old:tr.links.new(old,x.inputs['Color'])
        tr.links.new(x.outputs['Color'],base)
        bs.inputs['Specular IOR Level'].default_value=.18
        bs.inputs['Roughness'].default_value=.66

def native_weak_shape(D):
    """Source-required temporary silhouette on the exact original R6 actor.

    Both pinned original Dad rigs have the same sculpt and no supplied weak key.
    Derive smooth local section contour only, not a second character: all base
    vertices, topology, UV, dimensions of the skeleton/hands, and original rig
    transforms remain unmodified. The complete powered geometry is value zero.
    """
    b.context.view_layer.update()
    weak=[]
    def smooth(a,b,x):
        t=max(0.,min(1.,(x-a)/(b-a)))
        return t*t*(3-2*t)
    def sections(o,n):
        basis=o.shape_key_add(name='Original exact Dad Basis',from_mix=False)
        key=o.shape_key_add(name=n,from_mix=False)
        W=o.matrix_world.copy();inv=W.inverted()
        return basis,key,W,inv
    for side in ('Left','Right'):
        sign=1 if side=='Right' else -1
        o=b.data.objects[side+' Arm | sculpt']; bone=D.pose.bones[side+' Arm']
        basis,state,W,inv=sections(o,'Story weak arm (original wrist and socket)')
        p0=D.matrix_world@bone.head;p1=D.matrix_world@bone.tail
        d=p1-p0;ll=d.length;axis=d.normalized()
        for i,v in enumerate(basis.data):
            q=W@v.co; axial=(q-p0).dot(axis); u=axial/ll
            # Smooth cylindrical upper arm around the native bone. Bias the
            # surface inward at the shoulder seam only, preserve the wrist join.
            f=.40+.56*smooth(.67,.99,u)
            f+=.05*(1-smooth(-.20,.18,u))
            center=p0+axis*axial
            inward=.51*(1-smooth(.07,.54,u))
            q=center+(q-center)*min(.978,f)+V((-sign*inward,0,0))
            state.data[i].co=inv@q
        state.value=1;weak.append(state)
        o=b.data.objects[side+' Leg | sculpt'];bone=D.pose.bones[side+' Leg']
        basis,state,W,inv=sections(o,'Story weak trouser volume (original shoes and hips)')
        p0=D.matrix_world@bone.head;p1=D.matrix_world@bone.tail
        axis=(p1-p0).normalized();ll=(p1-p0).length
        for i,v in enumerate(basis.data):
            q=W@v.co; axial=(q-p0).dot(axis); u=axial/ll
            center=p0+axis*axial
            # Feet and support geometry retained at the exact original value.
            f=.66+.34*smooth(.61,.94,u)+.08*(1-smooth(-.21,.16,u))
            state.data[i].co=inv@(center+(q-center)*min(1.,f))
        state.value=1;weak.append(state)
    o=b.data.objects['Torso | sculpt']
    basis,state,W,inv=sections(o,'Story weak torso (smooth ribcage and exact neck seam)')
    base=[W@q.co for q in basis.data];lo=min(q.z for q in base);high=max(q.z for q in base)
    anchor=D.matrix_world@V((0,0,0))
    def lerpkeys(x,knots):
        for (l,u),(r,v) in zip(knots,knots[1:]):
            if x<=r:return u+(v-u)*smooth(l,r,x)
        return knots[-1][1]
    for i,q in enumerate(base):
        u=(q.z-lo)/(high-lo)
        xx=q.x-anchor.x; yy=q.y-anchor.y
        # A source-observed smooth skinny cloth silhouette replaces visible
        # relief while weak. Harmonic ellipse leaves a small residual from the
        # original surface; hip/neck seams interpolate back toward their base.
        angle=math.atan2(yy*.95,xx*.61)
        target_w=lerpkeys(u,[(0,.37),(.13,.89),(.43,1.02),(.68,1.12),(.84,1.21),(.94,.90),(1,.62)])
        target_d=lerpkeys(u,[(0,.30),(.14,.46),(.45,.48),(.70,.51),(.84,.52),(.96,.53),(1,.45)])
        strength=.985*smooth(.025,.165,u)*(1-smooth(.90,.995,u))
        sn=math.sin(angle)
        # Near-planar front cloth cross-section removes the visible two-pec
        # surface ridge; retain the oval back plus original hip/neck seams.
        flat=math.copysign(abs(sn)**(.62 if sn<0 else .94),sn)
        cx,sy=math.cos(angle),math.sin(angle)
        px=xx*(1-strength)+target_w*cx*strength
        py=yy*(1-strength)+target_d*flat*strength
        # At the two actual native upper side sockets use the already
        # physically-tested R12 contour. This retains joined shoulder skin
        # in active poses without reintroducing broad front pectoral relief.
        original_socket=.82*smooth(.02,.15,u)*(1-smooth(.88,.98,u))
        old_width=lerpkeys(u,[(0,.37),(.13,.89),(.43,1.04),(.68,1.21),(.84,1.29),(.94,.93),(1,.62)])
        old_depth=lerpkeys(u,[(0,.30),(.14,.48),(.45,.50),(.70,.60),(.84,.57),(.96,.54),(1,.45)])
        bind=smooth(.61,.88,abs(cx))*smooth(.52,.72,u)*(1-smooth(.94,1.0,u))
        px=px*(1-bind)+(xx*(1-original_socket)+old_width*cx*original_socket)*bind
        py=py*(1-bind)+(yy*(1-original_socket)+old_depth*sy*original_socket)*bind
        q.x=anchor.x+px;q.y=anchor.y+py
        state.data[i].co=inv@q
    state.value=1;weak.append(state)
    return weak

def exact_palm_target(r,side,target,local_palm):
    """Retarget an intentional fixed prop contact using only native arm+hand rotations."""
    arm=r.pose.bones[side+' Arm'];wr=r.pose.bones[side+' Hand']
    mw=r.matrix_world
    cs=(mw@arm.matrix).translation;oldw=(mw@wr.matrix).translation;desired=V(target)
    a=(oldw-cs).length;z=(mw@wr.matrix@V(local_palm)-oldw).length
    dv=desired-cs;dd=dv.length
    if dd>=(a+z) or dd<=abs(a-z):return False
    along=dv/dd
    v=(oldw-cs)-along*(oldw-cs).dot(along)
    if v.length<1e-6:
        v=along.cross(V((0,0,1)))
        if v.length<1e-6:v=along.cross(V((0,1,0)))
    v.normalize()
    ax=(a*a-z*z+dd*dd)/(2*dd)
    neww=cs+along*ax+v*math.sqrt(max(0,a*a-ax*ax))
    quo=(mw@arm.matrix).to_quaternion()
    delta=(oldw-cs).rotation_difference(neww-cs)
    arm.rotation_mode='QUATERNION';arm.rotation_quaternion=arm.rotation_quaternion@(quo.inverted()@delta@quo)
    b.context.view_layer.update()
    w=(r.matrix_world@wr.matrix).translation
    before=(r.matrix_world@wr.matrix@V(local_palm))-w
    qo=(r.matrix_world@wr.matrix).to_quaternion()
    de=before.rotation_difference(desired-w)
    wr.rotation_mode='QUATERNION';wr.rotation_quaternion=wr.rotation_quaternion@(qo.inverted()@de@qo)
    b.context.view_layer.update()
    return (r.matrix_world@wr.matrix@V(local_palm)-desired).length<.025
