"""Six perspective depth tiles per point light. CPU culling uses mesh bounds."""
import numpy as np
class ShadowAtlas:
    def __init__(self,ctx):
        self.ctx=ctx
        self.size=None
        self.bounds={}
        self.lights=[]
    def register(self,va,points):
        low,high=points.min(axis=0),points.max(axis=0)
        self.bounds[id(va)]=((low+high)*.5,(high-low)*.5)
    def draw(self,queue,dp):
        n=len(self.lights)
        size=384 if n>4 else 512
        dims=(size*12,size*max(1,(n+1)//2))
        if self.size!=dims:
            if self.size:
                self.fb.release()
                self.depth.release()
            self.depth=self.ctx.depth_texture(dims)
            self.depth.repeat_x=self.depth.repeat_y=False
            self.fb=self.ctx.framebuffer(depth_attachment=self.depth)
            self.size=dims
        self.fb.use()
        self.fb.clear(depth=1)
        if not n:return
        draws=[];centres=[];radii=[]
        for va,raw,col,tex,k,cast in queue:
            if not cast or k in (-4,-3,1) or tex.startswith('cc-modern_ceiling_lamp'):continue
            m=np.frombuffer(raw,'f').reshape(4,4).T
            center,ext=self.bounds[id(va)]
            centres.append(m[:3,:3]@center+m[:3,3])
            radii.append(np.linalg.norm(abs(m[:3,:3])@ext))
            draws.append((va[1],raw))
        if not draws:return
        radii=np.array(radii);centres=np.array(centres)
        for i,(pos,far,color) in enumerate(self.lights):
            d=centres-pos
            dist=np.linalg.norm(d,axis=1)
            valid=(dist<far+radii)&~((dist<.8)&(radii<1.5))
            near=.10
            p=np.array([[1,0,0,0],[0,1,0,0],[0,0,(far+near)/(far-near),-2*near*far/(far-near)],[0,0,1,0]],'f')
            for face in range(6):
                axis=face//2
                sign=1 if face%2==0 else -1
                u,v=((2,1),(0,2),(0,1))[axis]
                view=np.eye(4,dtype='f')
                view[:3,:3]=np.eye(3)[[u,v,axis]]
                view[2]*=sign
                view[:3,3]=-view[:3,:3]@pos
                vp=p@view
                dp['vp'].write(vp.T.tobytes())
                self.fb.viewport=((6*(i%2)+face)*size,(i//2)*size,size,size)
                z=d[:,axis]*sign
                hit=valid&(z+radii>near)&(np.maximum(abs(d[:,u]),abs(d[:,v]))<z+1.415*radii)
                for index in np.flatnonzero(hit):
                    va,raw=draws[index]
                    dp['model'].write(raw)
                    va.render()
