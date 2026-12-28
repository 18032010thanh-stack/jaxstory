"""Stream evaluated Blender geometry into the original JAX GL renderer in memory."""
from time import perf_counter
from PIL import Image
import numpy as np
from beat import expression
import bridge as b
import engine as gl
import stage
import town

def field(collection, name, width, dtype='f'):
    result = np.empty((len(collection), width), dtype=dtype)
    collection.foreach_get(name, result.ravel())
    return result

class Skin:
    """Topology and UVs are static. Stream positions and normals once per frame."""
    def __init__(self, obj):
        mesh = obj.data
        mesh.calc_loop_triangles()
        loops = field(mesh.loops, 'vertex_index', 1, 'i').ravel()
        triangles = field(mesh.loop_triangles, 'loops', 3, 'i')
        uv = field(mesh.uv_layers.active.data, 'uv', 2)
        uv[:, 1] = 1 - uv[:, 1]
        self.corners = loops
        # JAX's imported limbs have mirrored winding. Orient each normal outwards
        # once in bind space, before the elbow or knee bends.
        v = field(mesh.vertices, 'co', 3)
        n = field(mesh.vertices, 'normal', 3)
        centre = (v.min(0) + v.max(0)) * .5
        self.sign = np.where(((v-centre)*n).sum(1) < 0, -1., 1.).astype('f')[:,None]
        self.data = np.empty((len(loops), 8), dtype='f')
        self.data[:,6:] = uv
        self.vbo = gl.ctx.buffer(reserve=self.data.nbytes, dynamic=True)
        self.ibo = gl.ctx.buffer(triangles)
        self.name = 'fk/' + obj.name
        gl.meshes[self.name] = (
            gl.ctx.vertex_array(gl.prog, [(self.vbo, '3f 3f 2f', 'pos', 'norm', 'uv')], self.ibo),
            gl.ctx.vertex_array(gl.dp, [(self.vbo, '3f 20x', 'pos')], self.ibo))
    def upload(self, mesh):
        v = field(mesh.vertices, 'co', 3)
        n = field(mesh.vertices, 'normal', 3)
        assert v.shape == n.shape == (len(self.sign),3) and np.isfinite(v).all()
        self.data[:,:3] = v[self.corners]
        self.data[:,3:6] = (n*self.sign)[self.corners]
        self.vbo.write(self.data)
        return self.name

def setup(width):
    gl.setup(width)
    names = {id(value): key for key, value in gl.meshes.items()}
    parts = []
    for d,(_,objects,_) in enumerate(b.players):
        stage.actor('d' if d else 'j',gl.I,sit=False)
        for (obj,group,_),(va,_,rgb,tex,kind,cast) in zip(objects,gl.queue,strict=True):
            skin = Skin(obj) if group in ('arm','leg') else None
            parts.append((d,obj,skin,names[id(va)],rgb,tex,kind,cast))
        gl.queue.clear()
    static = []
    town.town()
    static.extend(gl.queue)
    gl.queue.clear()
    splits = []
    def render(f, view):
        start = perf_counter()
        faces = [expression(f,d) for d in range(2)]
        b.sc.frame_set(f)
        for d in range(2):
            b.play(f,d,faces[d])
        graph = b.b.context.evaluated_depsgraph_get()
        posed = perf_counter()
        gl.queue.extend(static)
        for d,obj,skin,name,rgb,tex,kind,cast in parts:
            ev = obj.evaluated_get(graph)
            m = np.asarray(ev.matrix_world,dtype='f')
            if skin:
                name = skin.upload(ev.data)
            if kind == 3:
                tex = 'HD/' + str(faces[d])
                if tex not in gl.texs:
                    with Image.open(b.tmp / f'{faces[d]}.png') as pic:
                        gl.texture(tex,pic)
            gl.queue.append((gl.meshes[name],m.T.tobytes(),rgb,tex,kind,cast))
        gl.camera(view[:3],*view[3:])
        queued = perf_counter()
        frame = Image.fromarray(gl.render())
        splits.append((posed-start,queued-posed,perf_counter()-queued))
        return frame
    return render, splits
