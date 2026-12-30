"""Restore project-authorized face states, local-only. Do not commit rehydrated files."""
import argparse,hashlib,sys,json
from pathlib import Path
import bpy as b
import numpy as np

def restore(misc_dir):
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
        if 'authorized_pallor_step' in old:
            step=int(old['authorized_pallor_step']);sc=b.context.scene
            face_map=json.loads(sc['teacher_pallor_genuine_face_map'])
            if face_map.get(f'{mid}:{step}')!=name:raise ValueError('Unapproved complexion mapping')
            normal=np.asarray(json.loads(sc['teacher_pallor_original_skin_linear']),dtype=np.float32)
            pale=np.asarray(json.loads(sc['teacher_pallor_target_skin_linear']),dtype=np.float32)
            expected=normal*(1-step/16)+pale*(step/16)
            if np.max(np.abs(matte-expected))>=1e-7:raise ValueError('Unapproved complexion matte')
            # Exact original approved float32 linear interpolation of skin only,
            # official alpha/ink remains untouched in the composite below.
        rgba[:,:3]=rgba[:,:3]*a+matte*(1-a);rgba[:,3]=1
        im=b.data.images.new(name+'_authorized',w,h,float_buffer=True,alpha=True)
        im.colorspace_settings.name=old.colorspace_settings.name; im.alpha_mode=old.alpha_mode
        im.pixels.foreach_set(rgba.ravel());im.update();im.pack()
        im.use_fake_user=old.use_fake_user; old.user_remap(im);b.data.images.remove(old);im.name=name
        result.append((name,mid))
    if not result:
        raise ValueError('No unresolved MISC slots: use the released native staging .blend.')
    print(f'Rehydrated {len(result)} authorized MISC slots: {result}')
    return result

def main():
    pp=argparse.ArgumentParser(description=__doc__)
    pp.add_argument('--misc-dir',type=Path,required=True)
    pp.add_argument('--output',type=Path,required=True)
    a=pp.parse_args(sys.argv[sys.argv.index('--')+1:])
    if a.output.resolve()==Path(b.data.filepath).resolve():
        pp.error('Choose a separate verification/rehydration .blend path')
    restore(a.misc_dir.resolve())
    a.output.parent.mkdir(parents=True,exist_ok=True)
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(a.output.resolve()),compress=True)

if __name__=='__main__':
    main()
