"""Original approved authored arm atlas recolor for the explicit source plot pallor only.
Exact two authored solid skin RGB regions changed; white cloth and gray cuff preserved byte-identical.
No face raster source or generated protected face assets in this recipe.
"""
from pathlib import Path
import numpy as np
from PIL import Image
import json,hashlib,argparse
D=Path(__file__).resolve().parent;parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--original',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();original=args.original;p=args.output;p.mkdir(parents=True,exist_ok=True);assert hashlib.sha256(original.read_bytes()).hexdigest()=='1b68607766405e51a4da81f72a8d496686c796ed10ba79c0f4a6efa5778cfd94'
im=np.array(Image.open(original).convert('RGB'),dtype=np.uint8)
colors=[((241,213,171),(215,238,216)),((242,211,165),(216,236,212))]
mask=np.zeros(im.shape[:2],bool);rows=[]
for base,target in colors:mask|=(im==np.array(base,dtype=np.uint8)).all(axis=2)
assert int(mask.sum())==207360
for step in range(1,17):
 out=im.copy();u=step/16
 for base,target in colors:
  m=(im==np.array(base,dtype=np.uint8)).all(axis=2);out[m]=np.rint((1-u)*np.array(base)+u*np.array(target)).astype('uint8')
 assert np.array_equal(out[~mask],im[~mask]) and np.count_nonzero(np.any(out!=im,axis=2))==int(mask.sum())
 dst=p/f'davis_skin_only_pallor_{step:02d}.png';Image.fromarray(out,'RGB').save(dst,compress_level=5);rows.append({'step':step,'authored_skin_pixels_only':int(mask.sum()),'original_other_cloth_pixels_identical':int(mask.size-mask.sum()),'sha256':hashlib.sha256(dst.read_bytes()).hexdigest()})
(p/'actual_palette_mask_evidence.json').write_text(json.dumps({'original_authorized_own_arm_atlas_sha256':hashlib.sha256(original.read_bytes()).hexdigest(),'skin_exact_RGB_regions':colors,'steps':rows},indent=2))
