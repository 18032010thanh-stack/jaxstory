"""Substitute the genuine GitHub 37-frame native shot, proving every RGB sample of its 173 neighbors is identical. No resampling, audio, source movie or interpolated/generated frame present."""
import pathlib,subprocess as sp,tempfile,hashlib
from PIL import Image,ImageChops,ImageStat
def splice(src,patch,before,dest,w=432,h=768,lo=311,hi=520,start=385,stop=421,require_all_changed=True):
 assert lo<start<=stop<hi;nb=w*h*3
 expected=[];pre=mid=post=changed=0;witness=None
 with tempfile.TemporaryDirectory() as td:
  tmp=pathlib.Path(td)
  def decode(f,d):
   sp.run(['ffmpeg','-v','error','-threads','2','-i',str(f),'-map','0:v:0','-pix_fmt','rgb24','-f','rawvideo',str(d)],check=True)
  decode(src,tmp/'base.rgb');decode(patch,tmp/'patch.rgb');assert (tmp/'base.rgb').stat().st_size==(hi-lo+1)*nb and (tmp/'patch.rgb').stat().st_size==(stop-start+1)*nb
  with (tmp/'base.rgb').open('rb') as old,(tmp/'patch.rgb').open('rb') as new,(tmp/'selected.rgb').open('wb') as out:
   for ordinal in range(lo,hi+1):
    a=old.read(nb);assert len(a)==nb
    if ordinal==start-1:
     with Image.open(before) as ix:
      assert ix.size==(w,h);witness=max(ImageStat.Stat(ImageChops.difference(Image.frombytes('RGB',(w,h),a),ix.convert('RGB'))).rms);assert witness<=1.0,(ordinal,witness)
    if start<=ordinal<=stop:
     b=new.read(nb);assert len(b)==nb;changed+=int(b!=a);mid+=1
    else:b=a;pre+=int(ordinal<start);post+=int(ordinal>stop)
    out.write(b);expected.append(hashlib.sha256(b).hexdigest())
   assert not old.read(1) and not new.read(1)
  assert (changed==stop-start+1 if require_all_changed else changed>0),(changed,stop-start+1)
  sp.run(['ffmpeg','-v','error','-nostdin','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{w}x{h}','-framerate','60','-i',str(tmp/'selected.rgb'),'-c:v','libx264rgb','-crf','0','-preset','veryfast','-pix_fmt','rgb24','-threads','4','-an',str(dest)],check=True)
  decode(dest,tmp/'verified.rgb')
  with (tmp/'verified.rgb').open('rb') as f:
   for hh in expected:assert hashlib.sha256(f.read(nb)).hexdigest()==hh
   assert not f.read(1)
 return {'native_frame_interval':[lo,hi],'corrected_interval':[start,stop],'unchanged_prefix_frames':pre,'new_native_frames_supplied':mid,'actual_visually_different_frames':changed,'unchanged_suffix_frames':post,'frames_pixel_matched_after_rejoining':len(expected),'before_witness_max_channel_rms_0_255':witness,'sha256_of_all_joined_rgb_frame_hashes':hashlib.sha256(''.join(expected).encode()).hexdigest()}
