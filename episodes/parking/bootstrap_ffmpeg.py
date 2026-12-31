"""Fetch only the fixed, unmodified FFmpeg executable shipped with pinned imageio-ffmpeg 0.6.0. Only hosted picture workers need this: no apt update, Python install or remote executable script."""
import hashlib,os,pathlib,tempfile,time,urllib.request,zipfile
base='https://files.pythonhosted.org/packages/a0/2d/43c8522a2038e9d0e7dbdf3a61195ecc31ca576fb1527a528c877e87d973/imageio_ffmpeg-0.6.0-py3-none-manylinux2014_x86_64.whl'
wh='c7e46fcec401dd990405049d2e2f475e2b397779df2519b544b8aab515195282';eh='e7e7fb30477f717e6f55f9180a70386c62677ef8a4d4d1a5d948f4098aa3eb99';member='imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v7.0.2'
out=pathlib.Path(os.environ['RUNNER_TEMP'])/'parking-ffbin';out.mkdir(exist_ok=True);dst=out/'ffmpeg';st=time.monotonic()
for i in range(3):
 try:
  with urllib.request.urlopen(base,timeout=35) as r, tempfile.TemporaryFile() as f:
   assert r.geturl().startswith('https://files.pythonhosted.org/');n=0
   while b:=r.read(2**20):n+=len(b);assert n<=29498237;f.write(b)
   f.seek(0);assert n==29498237 and hashlib.file_digest(f,'sha256').hexdigest()==wh;f.seek(0)
   with zipfile.ZipFile(f) as z:data=z.read(member);assert hashlib.sha256(data).hexdigest()==eh;dst.write_bytes(data);dst.chmod(0o755)
  break
 except (OSError,TimeoutError):
  if i==2:raise
  time.sleep(1+i)
with open(os.environ['GITHUB_PATH'],'a') as o:o.write(str(out)+'\n')
print('Native packaging FFmpeg 7.0.2; two SHA256 verified, elapsed_s=',round(time.monotonic()-st,2),flush=True)
