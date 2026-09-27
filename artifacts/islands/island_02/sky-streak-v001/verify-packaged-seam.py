"""Compare the reproducible sky-seam location in actual old/new packaged frames."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib
H=Path(__file__).parent;R=H.parents[3]
paths=[R/'gates/journey-package/runtime-home-refresh-review-1/arch.png',R/'gates/journey-package/runtime-aaa182-sky-review-1/arch.png']
rows=[]
for p in paths:
 a=np.asarray(Image.open(p).convert('RGB'),dtype=float);assert a.shape==(900,1600,3)
 y=a@np.array([.2126,.7152,.0722]);contrast=y-(np.roll(y,5,axis=1)+np.roll(y,-5,axis=1))*.5
 region=contrast[20:160,1210:1260]
 rows.append(dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bright_line_pixels=int(np.count_nonzero(region>15)),max_line_contrast=float(region.max())))
assert rows[0]['bright_line_pixels']>50 and rows[1]['bright_line_pixels']==0
(H/'packaged-seam-proof.json').write_text(json.dumps(dict(result='PACKAGED_SKY_SEAM_REGRESSION_PASS',roi_xyxy=[1210,20,1260,160],rows=rows),indent=2)+'\n');print(rows)
