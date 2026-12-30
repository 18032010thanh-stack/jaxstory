"""Restore project-authorized face states, local-only. Do not commit rehydrated files."""
import argparse,hashlib,sys
from pathlib import Path
import bpy as b
import numpy as np

def restore(misc_dir,repo):
    result=[]
    for old in list(b.data.images):
        if not old.get('face_slots_need_relink'):
            continue
        name=old.name; mid=int(old['authorized_misc_id']); w,h=old.size
        p=misc_dir/f'texture.{mid:04d}.png'
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=old['authorized_source_sha256']:
            raise ValueError(f"Missing or mismatched canonical MISC state: {p.name}")
        src=b.data.images.load(str(p),check_existing=False)
        src.scale(w,h); rgba=np.empty(w*h*4,np.float32);src.pixels.foreach_get(rgba)
        b.data.images.remove(src)
        rgba=rgba.reshape((-1,4));a=rgba[:,3:4].copy()
        matte=np.asarray(old['base_matte_rgb'],dtype=np.float32)
        rgba[:,:3]=rgba[:,:3]*a+matte*(1-a);rgba[:,3]=1
        im=b.data.images.new(name+'_authorized',w,h,float_buffer=True,alpha=True)
        im.colorspace_settings.name=old.colorspace_settings.name; im.alpha_mode=old.alpha_mode
        im.pixels.foreach_set(rgba.ravel());im.update();im.pack()
        im.use_fake_user=old.use_fake_user; old.user_remap(im);b.data.images.remove(old);im.name=name
        result.append((name,mid))
    hair=[]
    for old in list(b.data.images):
        if not old.get('hair_slots_need_relink'):continue
        assert old['authorized_hair_kind']=='pal_hair_regrade'
        p=repo/old['authorized_hair_source_relative']
        assert p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==old['authorized_hair_source_sha256']
        src=b.data.images.load(str(p),check_existing=False)
        raw=np.empty(src.size[0]*src.size[1]*4,np.float32);src.pixels.foreach_get(raw)
        rgba=raw.reshape(-1,4);rgba[:,0]=np.clip(rgba[:,0]*1.32+.025,0,1);rgba[:,1]*=.72;rgba[:,2]*=.68
        im=b.data.images.new('Local authorized palette hair',*src.size,alpha=True)
        im.pixels.foreach_set(raw);im.update();im.pack();b.data.images.remove(src)
        name=old.name;im.use_fake_user=old.use_fake_user;old.user_remap(im);b.data.images.remove(old);im.name=name
        hair.append(name)
    if not result and not hair:
        raise ValueError('No unresolved official local texture slots.')
    print('Local authorized hair states restored:',hair,flush=True)
    print(f'Rehydrated {len(result)} authorized MISC slots: {result}')
    return result

def main():
    pp=argparse.ArgumentParser(description=__doc__)
    pp.add_argument('--misc-dir',type=Path,required=True)
    pp.add_argument('--output',type=Path,required=True)
    pp.add_argument('--repo',type=Path,required=True)
    pp.add_argument('--studio-light',type=Path)
    pp.add_argument('--render',type=Path)
    a=pp.parse_args(sys.argv[sys.argv.index('--')+1:])
    if a.output.resolve()==Path(b.data.filepath).resolve():
        pp.error('Choose a separate verification/rehydration .blend path')
    restore(a.misc_dir.resolve(),a.repo.resolve())
    if a.studio_light:
        b.context.preferences.studio_lights.load(str(a.studio_light.resolve()),'STUDIO')
        b.context.scene.display.shading.studio_light=a.studio_light.name
    a.output.parent.mkdir(parents=True,exist_ok=True)
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(a.output.resolve()),compress=True)
    if a.render:
        a.render.parent.mkdir(parents=True,exist_ok=True)
        b.context.scene.render.filepath=str(a.render.resolve());b.ops.render.render(write_still=True)

if __name__=='__main__':
    main()
