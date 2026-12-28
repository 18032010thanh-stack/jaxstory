from engine import *
from pathlib import Path
import trimesh
from asset_gate import check
decisions=json.loads(Path('assets.json').read_text())
check(decisions,['taxi','truck','scooter','boat','stand','chair','table'],ready=True)
@lru_cache(None)
def load_fleet(role):
    path=decisions[role]['model']
    model=trimesh.load(path,force='scene',process=False)
    if role=='scooter':
        # Exclude the circular display pedestal, retaining the source GLB.
        for node in list(model.graph.nodes_geometry):
            transform,idx=model.graph[node]
            obj=model.geometry[idx].copy().apply_transform(transform)
            if min(obj.extents[0],obj.extents[2])>3 and obj.extents[1]<.25:
                model.delete_geometry(idx)
        assert min(model.extents[0],model.extents[2])<2,model.extents
    low,high=model.bounds
    pivot=(low+high)/2
    pivot[1]=low[1]
    names=[]
    for i,node in enumerate(model.graph.nodes_geometry):
        trans,index=model.graph[node]
        mesh=model.geometry[index].copy()
        mesh.apply_transform(trans)
        m=mesh.visual.material
        k=f'fleet-{role}-{i}'
        im=m.baseColorTexture
        if im is None:
            color=np.array(m.main_color[:3])/255.
            color=np.clip(color**(1/2.2)*255,0,255).astype('uint8')
            if m.name=='Glass':color=(81,140,174)
            im=Image.new('RGB',(4,4),tuple(color))
        uv=mesh.visual.uv
        if uv is None:uv=np.zeros((len(mesh.vertices),2))
        else:uv=np.column_stack((uv[:,0],1-uv[:,1]))
        texture(k,im.convert('RGB'))
        texs[k].repeat_x=texs[k].repeat_y=True
        geo(k,mesh.vertices-pivot,mesh.vertex_normals,uv,mesh.faces)
        rough=m.roughnessFactor if m.roughnessFactor is not None else .68
        metal=m.metallicFactor if m.metallicFactor is not None else 0
        if role=='boat':rough,metal=.85,0
        if role=='taxi' and m.name=='Taxi_car':rough,metal=.32,.25
        if m.name=='Glass':rough,metal=.24,.34
        texture(k+'-arm',Image.new('RGB',(2,2),(255,int(255*max(.24,rough)),int(255*metal))))
        if 'neutral-normal' not in texs:texture('neutral-normal',Image.new('RGB',(2,2),(128,128,255)))
        pbr_maps[k]=('neutral-normal',k+'-arm')
        if m.name=='White_lights':headlights.add(k)
        names.append(k)
    print(role,'dimensions',high-low,flush=True)
    return names,high-low

headlights=set()
def fleet(role,pose,length,yaw=0):
    names,size=load_fleet(role)
    world=pose@Y(yaw)@S(length/max(size[0],size[2]))
    for k in names:draw(k,world,'fff4b0' if k in headlights else 'ffffff',k)
