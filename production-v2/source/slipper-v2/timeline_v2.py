"""Pure render/editorial clock of Slipper V2, 30 fps picture + 48k audio."""
FOUT=30
SR=48000
CUTS={54:(42,'wary'),1100:(24,'phone'),1128:(39,'caller'),2182:(63,'mud'),2728:(105,'relief')}
NATIVE_COUNT=2759+2*sum(n for n,_ in CUTS.values())
FRAMES=(NATIVE_COUNT+1)//2
assert FRAMES==1653 and FRAMES/FOUT==55.1
def remap_native(n):
 return n+sum(2*v for k,(v,_) in CUTS.items() if k<n)
def out_frames(f):
 if f%2:return []
 n=remap_native(f)//2
 return [(n,f,None)] + [(n+k,f,CUTS[f][1]) for k in range(1,CUTS[f][0]+1)] if f in CUTS else [(n,f,None)]
def scene_bounds(a,b):
 start=(a+a%2);last=b-b%2;return remap_native(start)//2, remap_native(last)//2+CUTS.get(last,(0,''))[0]
