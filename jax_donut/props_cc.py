"""CC0 set dressing and SunnyBuns' CC BY 4.0 duck. See DECOR.md."""
from engine import *
import trimesh
@lru_cache(None)
def load_prop(name):
    model=trimesh.load('duck-plush.glb' if name=='duck' else f'decor/{name}/model.gltf',force='scene',process=False)
    low,high=model.bounds
    origin=(low+high)/2
    origin[1]=low[1]
    names=[]
    print(name,'size',high-low,flush=True)
    for i,node in enumerate(model.graph.nodes_geometry):
        mat,geo_id=model.graph[node]
        mesh=model.geometry[geo_id].copy()
        mesh.apply_transform(mat)
        key=f'cc-{name}-{i}'
        uv=np.array(mesh.visual.uv)
        uv[:,1]=1-uv[:,1]
        material=mesh.visual.material
        im=material.baseColorTexture
        if im is None:
            if name=="wall_clock" or material.alphaMode=="BLEND":continue
            im=Image.new("RGB",(8,8),tuple(material.main_color[:3]))
        if name=='sofa_02':
            from PIL import ImageOps
            im=ImageOps.colorize(ImageOps.autocontrast(im.convert('L'),cutoff=2),'#133135','#77b6a9')
        texture(key,im.convert('RGB'))
        texs[key].repeat_x=texs[key].repeat_y=True
        geo(key,mesh.vertices-origin,mesh.vertex_normals,uv,mesh.faces)
        if name!='duck':
            path=f'decor/{name}/textures/{name}'
            surface(key,path+'_nor_gl_1k.jpg',path+'_arm_1k.jpg')
        names.append(key)
    return names,high-low
def place(name,m,height=None,width=None,top=False,tint='ffffff'):
    parts,size=load_prop(name)
    scale=width/size[0] if width else height/size[1]
    world=m@S(scale)@T(0,-size[1] if top else 0,0)
    for key in parts:draw(key,world,tint,key)
def materials():
    from PIL import ImageOps
    road=Image.open('asphalt_Diffuse.jpg').convert('L')
    texture('asphalt',ImageOps.colorize(ImageOps.autocontrast(road,cutoff=1),'#989ba3','#f3f6ff'))
    texs['asphalt'].repeat_x=texs['asphalt'].repeat_y=True
    surface('asphalt','asphalt_nor_gl.jpg','asphalt_arm.jpg')
    for key in ('linen','wall','parquet','oak'):
        surface(key,key+'_nor_gl.jpg',key+'_arm.jpg')
    for name in ('linen','wall','parquet'):
        im=Image.open(name+'.jpg').convert('RGB')
        if name!='parquet':
            from PIL import ImageOps
            im=ImageOps.colorize(ImageOps.autocontrast(im.convert('L'),cutoff=1),'#968572' if name=='linen' else '#bcaa92','#ffffff')
        texture(name,im)
        texs[name].repeat_x=texs[name].repeat_y=True
