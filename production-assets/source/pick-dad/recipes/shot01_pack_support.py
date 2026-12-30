"""Retain exact float pixels for authorized local texture repacking."""
import struct
import numpy as np
def exact_exr(file,im):
 # Explicit uncompressed float scanlines maintain the Misc compositing buffer;
 # the general Image.save() can apply a display transform on float buffers.
 w,h=im.size;pix=np.empty(w*h*4,dtype=np.float32)
 im.pixels.foreach_get(pix);pix=pix.reshape((h,w,4))
 channels=[('A',3),('B',2),('G',1),('R',0)]
 def tag(n,t,d):return n.encode()+b'\0'+t.encode()+b'\0'+struct.pack('<I',len(d))+d
 ch=b''.join(n.encode()+b'\0'+struct.pack('<iB3xii',2,0,1,1) for n,k in channels)+b'\0'
 win=struct.pack('<iiii',0,0,w-1,h-1)
 header=struct.pack('<II',20000630,2)+tag('channels','chlist',ch)+tag('compression','compression',b'\0')+tag('dataWindow','box2i',win)+tag('displayWindow','box2i',win)+tag('lineOrder','lineOrder',b'\0')+tag('pixelAspectRatio','float',struct.pack('<f',1))+tag('screenWindowCenter','v2f',struct.pack('<ff',0,0))+tag('screenWindowWidth','float',struct.pack('<f',1))+b'\0'
 stride=4*4*w
 with file.open('wb') as out:
  out.write(header);out.write(struct.pack('<'+'Q'*h,*(len(header)+8*h+(stride+8)*j for j in range(h))))
  for y in range(h):
   out.write(struct.pack('<ii',y,stride));p=pix[h-1-y]
   for n,k in channels:out.write(p[:,k].astype('<f4').tobytes())
 return pix
