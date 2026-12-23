"""Kenney CC0 subset and tabletop kit. Use the original GLB stem for prop()."""
from library.press import dslr
from library.party_room import *
from pathlib import Path

ASSETS=Path('../studio/library/ep04')
texture('food04',Image.open(ASSETS/'food/Textures/colormap.png'),False)

@lru_cache(None)
def parts(name):
    # This subset of Kenney GLBs has one mesh, one unstrided buffer and no skeleton.
    path=ASSETS/('furniture' if name=='laptop' else 'food')/(name+'.glb')
    b=path.read_bytes()
    end=20+int.from_bytes(b[12:16],'little')
    doc=json.loads(b[20:end])
    def rows(i):
        a=doc['accessors'][i]
        view=doc['bufferViews'][a['bufferView']]
        n={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
        dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        start=end+8+view.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(b,dtype,a['count']*n,start).reshape(-1,n)
    output=[]
    for index,q in enumerate(doc['meshes'][0]['primitives']):
        attr=q['attributes']
        key='ep04_'+name+str(index)
        geo(key,rows(attr['POSITION']),rows(attr['NORMAL']),rows(attr['TEXCOORD_0']),rows(q['indices']))
        material=doc['materials'][q['material']]['pbrMetallicRoughness']
        color=''.join('%02x'%round(v*255) for v in material.get('baseColorFactor',[1,1,1])[:3])
        output.append((key,color,'food04' if 'baseColorTexture' in material else ''))
    return output

def prop(name,m):
    for key,col,tex in parts(name):draw(key,m,col,tex)

def tripod(base=I):
    # On the counter, with the back facing the viewer.
    m=base@T(-2.39,3.71,3.33)@Y(156)@S(.61)
    dslr(m,False)
    for i in range(3):
        p=base@T(-2.39,3.41,3.33)@Y(i*120)
        link(p[:3,3],(p@T(.58,-.89,0))[:3,3],.054,'1a2534')
    ball(base@T(-2.73,3.92,3.68),.106,.106,.106,'ff1b32')


def cone(m,n=3):
    prop('ice-cream-cne',m@S(3.63))
    for i in range(n):
        mint=i!=1
        prop('ice-cream-scoop-'+('mint' if mint else 'chocolate'),
             m@T(0,.87+.405*i,0)@S(3.7,4.39 if mint else 3.7,3.7))
