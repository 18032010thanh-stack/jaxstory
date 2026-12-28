from bench import *
def chunk(tag,part):
 new=tag=='Next'
 start=time.perf_counter()
 render=modern() if new else legacy()
 ready=time.perf_counter()
 if part==0 and new:faces()
 full=part!=0
 first,last=(100*(part-1),100*part) if full else (0,225)
 name=f'{tag}-{part}'
 times=[];proof=[]
 writer=imageio_ffmpeg.write_frames(str(out/(name+'.mp4')),(W,W*16//9),fps=30,codec='libx264',macro_block_size=1,output_params=['-crf','15','-preset','veryfast','-movflags','+faststart'])
 writer.send(None)
 for f in range(first,last):
  view=camera_at(f,*actors(f),not full)
  t=time.perf_counter()
  im=render(f,view)
  times.append(time.perf_counter()-t)
  writer.send(im.tobytes())
  if f%20==0:log(name,f,round(sum(times)/len(times),3))
  if f%12==0 or f in [25,59,86,87,99,101,103,105,109,123,124,151,152,166,170,171,199,214,215,251,252,299]:
   proof.append((str(f),im))
 writer.close()
 sheet(proof,name+'.jpg',6,162,288)
 (out/(name+'.json')).write_text(json.dumps({'setup':ready-start,'times':times}))
 log(name,'seconds',sum(times),'setup',ready-start)
if __name__=='__main__':chunk(sys.argv[1],int(sys.argv[2]))
