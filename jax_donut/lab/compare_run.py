"""Timed render in a fresh process for each backend on the same runner."""
import hashlib, json, sys, time
from pathlib import Path
from bench import W, legacy, modern, sheet, out, log, actors, camera_at, expression
import imageio_ffmpeg

def pose_digest():
    # Outside the timer. Cross-check placement and every skinned vertex.
    import bridge as b
    import numpy as np
    graph = b.b.context.evaluated_depsgraph_get()
    h = hashlib.sha256()
    for _,parts,_ in b.players:
        for obj,kind,_ in parts:
            ev = obj.evaluated_get(graph)
            h.update(np.asarray(ev.matrix_world,dtype='f').round(4).tobytes())
            if kind in ('arm','leg'):
                xyz = np.empty(len(ev.data.vertices)*3,dtype='f')
                ev.data.vertices.foreach_get('co', xyz)
                assert np.isfinite(xyz).all()
                h.update(xyz.round(4).tobytes())
    return h.hexdigest()

def run(tag,part):
    start=time.perf_counter()
    splits=[]; checks=[]
    if tag=='V1':
        render=legacy()
    elif tag=='R6':
        import r6, r6_take, r6_checks
        render,state=r6.setup(W,r6_take.choreography,expression)
        assert 'bpy' not in sys.modules
    else:
        render=modern()
        if tag=='Hybrid':
            import hybrid
            render,splits=hybrid.setup(W)
    setup=time.perf_counter()-start
    name=f'{tag}-{part}'
    times=[]; proof=[]; hashes=[]; digest=hashlib.sha256()
    writer=imageio_ffmpeg.write_frames(str(out/(name+'.mp4')),(W,W*16//9),fps=30,codec='libx264',macro_block_size=1,output_params=['-crf','15','-preset','veryfast','-movflags','+faststart'])
    writer.send(None)
    for f in range(60*(part-1),60*part):
        view=camera_at(f,*actors(f),False)
        digest.update(json.dumps([f,view,expression(f,0),expression(f,1)]).encode())
        t=time.perf_counter()
        im=render(f,view)
        times.append(time.perf_counter()-t)
        if tag in ('Hybrid','Next'): hashes.append(pose_digest())
        if tag=='R6': checks.append(r6_checks.audit(f,state))
        assert im.size==(540,960)
        writer.send(im.tobytes())
        if f%10==0 or f in (24,25,59,74,75,86,87,96,99,101,105,108,109,123,124,144,151,152,166,171,195,214,215,251,252,299):
            proof.append((str(f),im))
    writer.close()
    sheet(proof,name+'.jpg',5,180,320)
    stats=dict(checks=checks,setup=setup,times=times,components=splits,poses=hashes,timeline=digest.hexdigest())
    (out/(name+'.json')).write_text(json.dumps(stats))
    log(name, 'setup',round(setup,3),'frames',round(sum(times),3))

if __name__=='__main__':
    run(sys.argv[1],int(sys.argv[2]))
