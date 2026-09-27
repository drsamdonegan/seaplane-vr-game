"""Measure actual captured sky pixels; creates no retouched review images."""
from pathlib import Path
import json
import numpy as np
from PIL import Image
H=Path(__file__).parent
def rgb(name):return np.asarray(Image.open(H/name).convert('RGB'),dtype=float)
a=rgb('baseline-sky-2.png');b=rgb('candidate-sky-2.png');black=rgb('no-sky-sky-2.png')
assert a.shape==b.shape==black.shape==(788,2038,3)
sky=(black.max(axis=2)<2)&(a.min(axis=2)>40)
# Fixed region containing the reproducible panorama seam above the arch.
roi=np.zeros(sky.shape,dtype=bool);roi[:220,1630:1740]=True;roi &= sky
values={}
for name,v in [('baseline',a),('candidate',b)]:
 y=v@np.array([.2126,.7152,.0722]);contrast=y-(np.roll(y,5,axis=1)+np.roll(y,-5,axis=1))*.5
 values[name]=dict(bright_line_pixels=int(np.count_nonzero(roi&(contrast>15))),max_line_contrast=float(contrast[roi].max()),p99_line_contrast=float(np.percentile(contrast[roi],99)))
diff=np.abs(a-b).max(axis=2)
values['sky_difference']=dict(pixels=int(sky.sum()),changed_gt_8=int(np.count_nonzero(sky&(diff>8))),median=float(np.median(diff[sky])),p99=float(np.percentile(diff[sky],99)))
assert values['baseline']['bright_line_pixels']>50
assert values['candidate']['bright_line_pixels']==0
(H/'seam-pixel-proof.json').write_text(json.dumps(dict(result='NATIVE_SKY_SEAM_REGRESSION_PASS',measurements=values),indent=2)+'\n')
print(json.dumps(values))
