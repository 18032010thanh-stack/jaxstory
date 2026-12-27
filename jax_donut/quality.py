"""Check decoded pixels against each known wall at its actual camera projection."""
import json
from pathlib import Path
import cv2
import numpy as np

cv2.setNumThreads(1)
names = ['Bảng lớp','Căng tin','Hành lang','Cửa sổ']
source = cv2.imread('school-ai.png')
projections = np.load('cameras.npy')
edge = source.shape[1]//2
plates = [source[y+4:y+edge-4,x+4:x+edge-4] for y in (0,edge) for x in (0,edge)]
corners = np.float32([[-8,11.3,-3.48,1],[8,11.3,-3.48,1],[8,0,-3.48,1],[-8,0,-3.48,1]])
size = edge-9
uv = np.float32([[0,0],[size,0],[size,size],[0,size]])
width,height = 180,320
# Action inserts intentionally point at the floor.
def insert(frame):
    return 92 <= frame < 120 or frame >= 456

def check(path, candidates):
    video = cv2.VideoCapture(str(path))
    scores = []
    selected = []
    for n,matrix in enumerate(projections):
        ok,frame = video.read()
        if not ok or frame.shape[:2] != (1280,720):
            raise ValueError(f'Invalid video at frame {n}')
        if n in (12,126,248,370):
            selected.append(cv2.resize(frame,(270,480),interpolation=cv2.INTER_AREA))
        if insert(n):
            continue
        points = corners @ matrix.T
        screen = (points[:,:2]/points[:,3:4]*[1,-1]+1)*[width/2,height/2]
        transform = cv2.getPerspectiveTransform(uv,screen.astype('f'))
        observed = cv2.resize(frame,(width,height),interpolation=cv2.INTER_AREA)
        ref = cv2.warpPerspective(candidates[n//120],transform,(width,height))
        ref = ref * [.85,.82,.84]
        # Compare local texture as well as color. Exclude empty and featureless regions.
        edges = cv2.Canny(ref.astype('uint8'),25,64)
        detailed = cv2.dilate(edges,np.ones((7,7),np.uint8))>0
        valid = np.max(ref,axis=2)>40
        matching = np.mean(abs(observed-ref),axis=2)<14
        scores.append((n, float(np.mean(matching & valid & detailed))))
    assert not video.read()[0]
    video.release()
    results = []
    for i,name in enumerate(names):
        group = [(n,s) for n,s in scores if n//120==i]
        coverage = sum(s>.025 for _,s in group)/len(group)
        results.append(dict(scene=i+1,wall=name,frames=len(group),
            matched_frames=sum(s>.025 for _,s in group),
            fraction=round(coverage,3),passed=coverage>=.75))
    return results,np.hstack(selected)

def passed(rows):
    return all(row['passed'] for row in rows)

current = Path('views/Vien-bi-01-04.mp4')
baseline = Path('../baseline/Vien-bi-01-04.mp4')
new,new_images = check(current,plates)
old,old_images = check(baseline,plates)
wrong,_ = check(current,[plates[0]]*4)
report = dict(previous=old,current=new,repeated_wall_control=wrong,
              style_review='manual', excluded='floor inserts at frames 92–119 and 456–479')
print(json.dumps(report,ensure_ascii=False),flush=True)
Path('views/check.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
cv2.imwrite('views/Before-after.jpg',np.vstack([old_images,new_images]))
assert not passed(old), 'Old render unexpectedly cleared wall checks'
assert not passed(wrong), 'Repeated control unexpectedly passed'
assert passed(new), 'Check wall coverage in check.json'
