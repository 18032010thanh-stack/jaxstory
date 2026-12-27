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

def evidence(observed, plate, transform):
    ref = cv2.warpPerspective(plate,transform,(width,height))
    ref = ref * [.85,.82,.84]
    edges = cv2.Canny(ref.astype('uint8'),25,64)
    detailed = cv2.dilate(edges,np.ones((7,7),np.uint8))>0
    valid = np.max(ref,axis=2)>40
    matching = np.mean(abs(observed-ref),axis=2)<14
    return float(np.mean(matching & valid & detailed))

def check(path):
    video = cv2.VideoCapture(str(path))
    scores = []
    selected = []
    metrics = []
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
        gray = cv2.cvtColor(observed,cv2.COLOR_BGR2GRAY).astype(np.int16)
        metrics.append([np.mean(abs(np.diff(gray,axis=1))>25),np.mean(gray>246)])
        matches = [evidence(observed, plate, transform) for plate in plates]
        best = int(np.argmax(matches))
        scores.append((n, matches[best] if best == n//120 else 0.))
    assert not video.read()[0]
    video.release()
    results = []
    for i,name in enumerate(names):
        group = [(n,s) for n,s in scores if n//120==i]
        coverage = sum(s>.025 for _,s in group)/len(group)
        results.append(dict(scene=i+1,wall=name,frames=len(group),
            matched_frames=sum(s>.025 for _,s in group),
            fraction=round(coverage,3),passed=coverage>=.75))
    return results,np.hstack(selected),np.median(metrics,axis=0).tolist()

def passed(rows):
    return all(row['passed'] for row in rows)

current = Path('views/Vien-bi-01-04.mp4')
baseline = Path('../baseline/Vien-bi-01-04.mp4')
new,new_images,new_metrics = check(current)
old,old_images,old_metrics = check(baseline)
wrong,wrong_images,_ = check('repeated.mp4')
samples = json.loads(Path('reference_stats.json').read_text())['samples']
reference = np.asarray([metrics for source_id, second, metrics in samples], dtype=float)
assert reference.shape == (16, 2)
report = dict(faces='JAX classic V1 / art.face',previous=old,current=new,repeated_wall_control=wrong,
              metrics=['horizontal_luma_edges_gt25','luma_gt246'],
              reference_median=np.median(reference,axis=0).tolist(),
              previous_median=old_metrics,current_median=new_metrics,
              style_review='manual', excluded='floor inserts at frames 92–119 and 456–479')
Path('views/check.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
cv2.imwrite('views/Before-after.jpg',np.vstack([old_images,new_images]))
cv2.imwrite('views/Repeated.jpg',wrong_images)
summary = [
    f"V1 | {len(projections)} frames | visual style review required",
    "Walls: " + ", ".join(f"{row['wall']} {row['matched_frames']}/{row['frames']}" for row in new),
    f"Previous rejected: {not passed(old)} | repeated rejected: {all(not row['passed'] for row in wrong[1:])}",
]
Path('views/summary.txt').write_text('\n'.join(summary) + '\n')
assert len(projections)==480
assert not passed(old), 'Old render unexpectedly cleared wall checks'
assert all(not row['passed'] for row in wrong[1:]), 'Repeated wall escaped detection'
assert passed(new), 'Check wall coverage in check.json'
