"""Compare settled static home regions; animated water is excluded from numeric claims."""
from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image
H=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
names=['clip1-home','candidate-home','home-held-candidate1','home-held-baseline1','home-held-candidate2']
images={name:np.asarray(Image.open(B/('aaa17-planar-'+name)/'home_water.png').convert('RGB'),dtype=np.float32) for name in names}
rois=dict(aircraft=[865,205,1075,251],tail=[1200,159,1220,190],trunk=[59,267,95,283],sand=[400,410,630,500])
pairs=[('clip1-home','candidate-home'),('home-held-candidate1','home-held-baseline1'),('home-held-baseline1','home-held-candidate2'),('home-held-candidate1','home-held-candidate2')]
rows=[]
for a,b in pairs:
 stats={}
 for name,(x0,y0,x1,y1) in rois.items():
  d=np.abs(images[a][y0:y1,x0:x1]-images[b][y0:y1,x0:x1]);stats[name]=dict(mean_absolute_RGB_error=float(d.mean()),max_RGB_error=float(d.max()))
 rows.append(dict(before=a,after=b,regions=stats))
record=dict(result='HOME_STATIC_REGIONS_MEASURED',regions_xyxy=rois,pairs=rows,images={name:hashlib.sha256((B/('aaa17-planar-'+name)/'home_water.png').read_bytes()).hexdigest() for name in names},scope='RGB 0..255. Held comparisons use an unchanged camera, original material+disabled actor versus trial material+enabled actor. Initial camera-jump comparison has visibly differing texture detail and cannot isolate reflection effects. Texture residency is a suspected explanation, not separately instrumented. Animated water is visually reviewed only; no exact full-image match claimed.')
(H/'home-comparison.json').write_text(json.dumps(record,indent=2));print(json.dumps(rows,indent=2))
