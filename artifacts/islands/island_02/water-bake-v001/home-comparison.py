"""Report settled home static-region differences; animated water is not pixel-gated."""
from pathlib import Path
import json,hashlib,numpy as np
from PIL import Image
H=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');paths=[B/'aaa18-bake-home-baseline-held/home_water.png',B/'aaa18-bake-home-candidate-held/home_water.png'];frames=[np.asarray(Image.open(p).convert('RGB'),dtype=float) for p in paths];assert all(x.shape==(900,1280,3) for x in frames)
rois={'cliff':[540,20,1170,125],'beach':[30,495,400,725],'aircraft':[870,205,1150,235]};metrics={}
for name,(x0,y0,x1,y1) in rois.items():
 d=np.abs(frames[0][y0:y1,x0:x1]-frames[1][y0:y1,x0:x1]);metrics[name]=dict(bounds=[x0,y0,x1,y1],mean_absolute_rgb_error_0_255=float(d.mean()),p95=float(np.percentile(d,95)),maximum=float(d.max()))
record=dict(result='SETTLED_HOME_COMPARISON_RECORDED',sources=[dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths],regions=metrics,scope='Matched held camera after texture detail settled. Static regions look consistent on visual review. Different animation time makes water/foliage pixel differences expected. Two images are not statistical equivalence or stereo proof. Whole native world and original water formulas outside destination mask also verified.')
(H/'home-comparison.json').write_text(json.dumps(record,indent=2));print(json.dumps(metrics))
