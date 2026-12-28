from bench import *
def chunk(tag,part):
 new=tag=='Next'
 start=time.perf_counter()
 render=modern() if new else legacy()
 ready=time.perf_counter()
 if part==0:
  if new:faces()
  else:
   import engine as e,town,legacy as classic
   rows=[]
   for i,name in enumerate(FACES):
    town.town()
    classic.player((0,3,0,0,0,0,0,0,3,3,4,4,0,0,0,0),i,False)
    e.camera((0,4.44,0),2.25,0,1,0,.42)
    rows.append((f'{i+1:02}  '+V1[i],Image.fromarray(e.render()).crop((0,210,540,750))))
   sheet(rows,'Faces-V1.jpg',5,246,246)
 full=1<=part<=5
 first,last=(60*(part-1),60*part) if full else (0,45) if part==0 else (45*(part-5),45*(part-4))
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
