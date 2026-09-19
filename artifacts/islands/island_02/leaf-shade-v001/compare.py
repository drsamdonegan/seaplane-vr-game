from pathlib import Path
from PIL import Image
import numpy as np,json
H=Path(__file__).parent;root=Path('D:/SeaplaneVR-Authoring/new-island/art-native');result={}
for view in ('canopy','overhead'):
 name='canopy_detail' if view=='canopy' else 'lagoon_overhead';a=np.asarray(Image.open(root/f'aaa19-leaf-ao-baseline-{view}/{name}.png').convert('RGB'),dtype=float);b=np.asarray(Image.open(root/f'aaa19-leaf-ao-{view}/{name}.png').convert('RGB'),dtype=float);mask=(a[:,:,1]>a[:,:,0]*1.1)&(a[:,:,1]>a[:,:,2]*1.3)&(a[:,:,1]>30);d=b-a;result[view]=dict(green_pixels=int(mask.sum()),mean_rgb_delta=d[mask].mean(axis=0).tolist(),mean_absolute=float(np.abs(d[mask]).mean()),changed_over_3=int((np.max(np.abs(d),axis=2)[mask]>3).sum()))
(H/'ao-image-comparison.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
