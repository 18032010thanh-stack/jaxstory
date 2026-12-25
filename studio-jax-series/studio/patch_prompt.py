"""Replace the loading shot only, including the camera move into the lower prompt."""
from render03v2 import *
setup(W)
portrait_icons()
cmd='ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i pipe:0 -vf scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p -c:v ffv1 ../shot.mkv'
proc=subprocess.Popen(cmd.split(),stdin=subprocess.PIPE)
for f in range(LOAD,REVEAL):
 im=frame(f)
 src=im.copy()
 im=finish(im,f)
 assert np.array_equal(im[:1150],src[:1150])
 if f>=CLICK:
  assert np.any(im[1250:1480]!=src[1250:1480])
  if f>=CLICK+6:assert np.sum(im[1258:1400,275:805,0].astype(int)-im[1258:1400,275:805,1]>110)>35000
 else:assert np.array_equal(im,src)
 assert im[::12,::12].std()>12
 proc.stdin.write(im.tobytes())
proc.stdin.close()
assert proc.wait()==0
