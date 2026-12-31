"""JFX-RH-REAR-01: rear materials only; preserve exact approved front and side.

The known owner-authorized key image is frontal. The rear pieces are disclosed
production art, not copied/verified from an alleged approved back photo.
"""
import hashlib
ISSUE='JFX-RH-REAR-01'
SEED=110684
def image_payload(part,out):
    import numpy as np
    from PIL import Image, ImageDraw
    y,x=np.mgrid[:512,:512]
    rng=np.random.default_rng(SEED+ord(part[0]))
    if part=='body':
        v=np.sin(x*.036+np.sin(y*.026)*2.4)+np.cos(y*.048+x*.013)+np.sin(x*.09+y*.04)
        q=48+101*np.clip(.48+v*.32,0,1)+rng.normal(0,6,x.shape)
        A=np.stack((q,q*.094,q*.183),-1)
        im=Image.fromarray(np.clip(A,0,255).astype(np.uint8));d=ImageDraw.Draw(im)
        for side in (-1,1):
            def f(uv):return [(u if side==1 else 511-u,v) for u,v in uv]
            d.polygon(f([(0,0),(108,0),(65,110),(134,99),(0,333)]),fill='#17101a')
            d.polygon(f([(0,320),(184,134),(120,266),(185,226),(15,424),(82,318)]),fill='#d42036')
            d.polygon(f([(0,396),(128,301),(70,382),(142,340),(39,457),(0,461)]),fill='#611724')
        d.arc((96,-120,415,120),0,180,fill='#2a1020',width=16)
        d.line([(58,138),(151,103),(256,91),(361,103),(454,138)],fill='#36141e',width=9)
        d.line([(60,142),(151,107),(256,95),(361,107),(452,142)],fill='#a73c4a',width=2)
        d.line([(256,99),(252,313),(256,475)],fill='#5b1425',width=3)
        d.rectangle((0,476,511,511),fill='#15131a')
        d.line([(0,477),(511,477)],fill='#913744',width=3)
    else:
        f=np.exp(-((x-260)/184)**2-((y-250)/247)**2)
        q=f*37+4*np.sin(.97*(x+y))+rng.normal(0,4,x.shape)+6*np.sin(y*.14+np.sin(x*.018)*2)*f
        im=Image.fromarray(np.clip(q[:,:,None]+[19,27,42],0,255).astype(np.uint8));d=ImageDraw.Draw(im)
        d.rectangle((0,0,511,45),fill='#171925');d.line([(0,47),(511,47)], fill='#71655f',width=4)
        d.line([(0,87),(201,123),(299,124),(511,87)], fill='#655e62',width=3)
        if part=='L': outline=[(102,151),(367,151),(337,275),(235,325),(130,274),(102,151)]
        else: outline=[(409,151),(144,151),(174,275),(276,325),(381,274),(409,151)]
        d.polygon(outline,fill='#273047')
        d.line(outline,fill='#97837a',width=4)
        d.line(outline[1:4],fill='#514c52',width=2)
        d.line([(150,211),(236,244),(338,203)],fill='#504b4d',width=2)
        d.rectangle((0,477,511,511),fill='#161b26')
    im.save(out,format='PNG')
    return hashlib.sha256(out.read_bytes()).hexdigest()
def amend(out_dir):
    import bpy as b
    proof={}
    for part,n in [('body','Redhead | Torso'),('L','Redhead | Left Leg'),('R','Redhead | Right Leg')]:
        ob=b.data.objects[n];mat=ob.active_material
        assert mat['fabric']==f'11-{part}.png'
        t=mat.node_tree;N=t.nodes;L=t.links.new
        fr=next(z for z in N if z.type=='TEX_IMAGE' and z.image and z.image.filepath.endswith(f'11-{part}.png'))
        targets=[l.to_socket for l in t.links if l.from_node==fr and l.from_socket==fr.outputs['Color']]
        assert len(targets)==1 and fr.inputs['Vector'].is_linked
        fr_uv=fr.inputs['Vector'].links[0].from_socket
        file=out_dir/f'11-{part}-back.png'
        h=hashlib.sha256(file.read_bytes()).hexdigest()
        im=b.data.images.load(str(file.resolve()),check_existing=False);im.pack()
        bk=N.new('ShaderNodeTexImage');bk.name='Authored anatomical rear wardrobe';bk.image=im;bk.extension='EXTEND'
        L(fr_uv,bk.inputs['Vector'])
        geo=N.new('ShaderNodeNewGeometry');geo.label='Unchanged actual geometric face normal'
        vt=N.new('ShaderNodeVectorTransform');vt.vector_type='NORMAL';vt.convert_from='WORLD';vt.convert_to='OBJECT'
        L(geo.outputs['True Normal'],vt.inputs['Vector'])
        spl=N.new('ShaderNodeSeparateXYZ');L(vt.outputs[0],spl.inputs[0])
        gate=N.new('ShaderNodeMath');gate.operation='GREATER_THAN';gate.inputs[1].default_value=.55
        L(spl.outputs['Y'],gate.inputs[0])
        mix=N.new('ShaderNodeMixRGB');mix.name='Front approved unchanged; anatomical back only'
        L(gate.outputs[0],mix.inputs[0]);L(fr.outputs['Color'],mix.inputs[1]);L(bk.outputs['Color'],mix.inputs[2])
        for z in targets:L(mix.outputs[0],z)
        proof[n]={'approved_front':fr.image.name,'authorized_rear':file.name,'rear_sha256':h,'shader_gate':'True Normal, WORLD→OBJECT NORMAL, Y>0.55'}
    return {'issue':ISSUE,'approved_owner_image_is_front':True,'prior_approved_rear_found':False,'changed_only_rearward_shader_for':proof}

if __name__=='__main__':
    import sys
    from pathlib import Path
    out=Path(sys.argv[1])
    for p in ('body','L','R'):
        image_payload(p,out/f'11-{p}-back.png')
