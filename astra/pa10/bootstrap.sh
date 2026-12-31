set -euo pipefail
test "$GITHUB_ACTIONS" = true
test "$(git -C pinned rev-parse HEAD)" = 528cd2dfec61b8ef20bd9cd8731ceacacb4be310
base="$(pwd)"
work="$RUNNER_TEMP/astra"
mkdir -p "$work"/{panel,job}
cd "$work"
sudo apt-get -o Acquire::Retries=3 update -qq > apt.log
sudo apt-get -o Acquire::Retries=3 install -y -qq --no-install-recommends python3-pil zstd unzip fonts-dejavu-core libegl1 libgl1 libxi6 libxfixes3 libxkbcommon0 libxrender1 libsm6 libxxf86vm1 libxinerama1 libxcursor1 libxrandr2 libxkbcommon-x11-0 libxext6 libdbus-1-3 >> apt.log
file=blender-4.3.2-linux-x64.tar.xz
for url in https://download.blender.org/release/Blender4.3 https://ftp.halifax.rwth-aachen.de/blender/release/Blender4.3 https://mirrors.dotsrc.org/blender/release/Blender4.3; do
  if curl -fsSL --connect-timeout 20 --max-time 180 "$url/blender-4.3.2.sha256" -o sums &&
     curl -fsSL --connect-timeout 20 --max-time 240 "$url/$file" -o "$file" &&
     grep "$file$" sums | sha256sum -c -; then break; fi
done
grep "$file$" sums | sha256sum -c -
tar xf "$file"
echo "$work/blender-4.3.2-linux-x64" >> "$GITHUB_PATH"
pin=80a4d152e7f34c38513b5b0d8279552b41dc468f
curl -fLsS --retry 3 "https://raw.githubusercontent.com/$GITHUB_REPOSITORY/$pin/handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip" -o panel.zip
test "$(git hash-object panel.zip)" = 56b3a1e85ab8344bce2a63cc3ffa8ddb258703bc
unzip -qo panel.zip -d panel
src="$base/pinned/production-assets/source"
python3 "$src/teacher/scripts/restore_transport.py" --group cast --output "$work" > restore.log
for scene in scene03; do
  python3 "$src/teacher-$scene/scripts/restore_transport.py" --group "$scene" --output "$work" >> restore.log
done
/usr/bin/python3 - <<'PY'
from PIL import Image,ImageDraw,ImageFont
for idx,pair in enumerate('101115-101115 087879-FFF1CE A4D4F5-84B3DA 624780-E1C7EF A14558-FFE1C9 255688-648AC2 456751-B0D3AA C7793D-644258 344659-B8C8DC 806495-F1D8EF 386F86-FFD990 A76167-FADB99'.split()):
 teal,cream=['#'+v for v in pair.split('-')]
 gold,navy=('#FFB631','#163148') if idx else ('#34343E','#282930')
 for part in ['body','arm']:
  im=Image.new('RGB',(1024,1024),teal if part=='body' else cream)
  d=ImageDraw.Draw(im)
  if part=='body':
   for x in (0,1000):d.rectangle((x,0,x+24,1024),'#06525b')
   d.rectangle((481,0,543,1024),'#095462')
   d.rectangle((485,0,490,1024),'#59b7a8')
   for r,c in [(219,navy),(202,cream),(192,gold),(180,navy),(166,cream)]:
    d.ellipse((512-r,-76-r,512+r,-76+r),c)
   for y in range(215,920,143):
    d.ellipse((499,y,525,y+26),navy)
    d.ellipse((501,y,523,y+22),cream)
   d.text((746,305),'W',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',161),anchor='mm',fill=gold,stroke_width=15,stroke_fill=navy)
   d.text((746,305),'W',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',161),anchor='mm',fill=gold,stroke_width=7,stroke_fill=cream)
   for x,sgn in [(112,1),(912,-1)]:
    d.line((x,800,x+135*sgn,655),navy,30)
    d.line((x,800,x+135*sgn,655),cream,12)
  else:
   for y,h,c in [(190,65,teal),(270,24,gold),(310,24,teal)]:
    d.rectangle((0,y,1024,y+h),c)
  for y,c in [(903,navy),(937,cream),(951,gold),(974,navy)]:d.rectangle((0,y,1024,1024),c)
  if idx%3==0:
   im.paste(teal,(0,0,1024,1024))
   if part=='body':
    d.rectangle((507,0,517,1024),'#A4A4AE')
    d.rounded_rectangle((494,100,530,171),8,'#D6D4CC')
    d.rectangle((505,121,519,148),teal)
    for x in (110,914):d.line((x,810,x+(126 if x<512 else -126),655),gold,17)
   d.rectangle((0,940,1024,957),gold)
  elif idx%3==2 and part=='body':
   im.paste(teal,(0,0,1024,1024))
   for y,c in [(0,navy),(83,'white')]:
    d.polygon([(0,180+y),(512,385+y),(1024,180+y),(1024,240+y),(512,445+y),(0,240+y)],c)
   d.ellipse((314,-275,710,119),navy)
   d.ellipse((331,-260,693,99),'white')
  im.save(str(idx)+part+'.png')
PY
