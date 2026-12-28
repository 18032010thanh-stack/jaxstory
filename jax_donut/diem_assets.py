"""JAX Studio 2df1195 • subsets of backlot.py and furnishings.py."""
from stage import *
ROOT=Path('diem')
ASSETS={p.stem:p for p in ROOT.glob('*/*.glb')}

@lru_cache(None)
def load(name):
    p=ASSETS[name]
    b=p.read_bytes()
    end=20+int.from_bytes(b[12:16],'little')
    doc=json.loads(b[20:end])
    def rows(i):
        a=doc['accessors'][i]
        v=doc['bufferViews'][a['bufferView']]
        start=end+8+v.get('byteOffset',0)+a.get('byteOffset',0)
        dt=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        w={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
        return np.ndarray((a['count'],w),dt,buffer=b,offset=start,strides=(v.get('byteStride',w*dt.itemsize),dt.itemsize))
    output=[]
    def visit(i,parent):
        n=doc['nodes'][i]
        assert n.get('rotation',[0,0,0,1])==[0,0,0,1] and 'matrix' not in n
        m=parent@T(*n.get('translation',(0,0,0)))@S(*n.get('scale',(1,1,1)))
        if 'mesh' in n:
            for q in doc['meshes'][n['mesh']]['primitives']:
                a=q['attributes']
                key='kit05'+name+str(len(output))
                geo(key,rows(a['POSITION']),rows(a['NORMAL']),rows(a['TEXCOORD_0']),rows(q['indices']))
                material=doc['materials'][q['material']]['pbrMetallicRoughness']
                color=''.join('%02x'%round(v*255) for v in material.get('baseColorFactor',[1,1,1])[:3])
                tex=''
                if 'baseColorTexture' in material:
                    tex='palette_'+p.parent.name
                    if tex not in texs:texture(tex,Image.open(p.parent/'Textures/colormap.png'),False)
                output.append((key,m,color,tex,'wheel' in n.get('name','')))
        for child in n.get('children',[]):visit(child,m)
    for i in doc['scenes'][0]['nodes']:visit(i,I)
    return output

def kit(name,m,spin=0):
    for g,local,c,t,wheel in load(name):
        pose=m@local
        draw(g,pose@X(spin) if wheel else pose,c,t,2 if not t else 0)

def sofa(m):
 box(m@T(0,.89,0),7.38,1.48,2.73,'176672')
 box(m@T(0,2.34,-1.01),7.41,2.14,.84,'287c85')
 for s in [-1,1]:
  box(m@T(3.46*s,1.48,0),.65,1.94,3.12,'218693')
  box(m@T(1.59*s,1.67,.24),3.07,.42,2.24,'4ab8b2')
  box(m@T(2.29*s,2.68,-.17)@Z(9*s)@X(-13),1.31,1.39,.45,'ffac50' if s>0 else 'ffd8bb')

def rug(m):
 for w,h,c in [(15,.01,'ce7346'),(14.56,.022,'fff0ce'),(13.81,.032,'f4ab6c'),(13.6,.04,'ffe7be')]:
  cyl(m@T(0,h,0),w,.014,w*.74,c)

