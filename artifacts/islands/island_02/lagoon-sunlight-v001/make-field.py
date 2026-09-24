"""Encode native ray visibility as a numeric linear data texture, not an art image."""
from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image
H=Path(__file__).parent
rows=sum([json.loads((H/('samples-%03d.json'%i)).read_text(encoding='utf-8')) for i in (0,32,64,96)],[])
assert len(rows)==16384 and len({(r['x'],r['y']) for r in rows})==16384
field=np.zeros((128,128),dtype=np.float64)
for r in rows:field[r['y'],r['x']]=float(r['visible'])
# A 3x3 binomial reconstruction filter removes grid stair steps at this 1.8m spacing.
for axis in (0,1):
 p=np.pad(field,[(1,1) if k==axis else (0,0) for k in (0,1)],mode='edge')
 field=(np.take(p,range(128),axis=axis)+2*np.take(p,range(1,129),axis=axis)+np.take(p,range(2,130),axis=axis))/4
out=H/'T_LagoonSunVisibility01.png';assert not out.exists()
Image.fromarray(np.repeat(np.rint(field*255).astype('uint8')[:,:,None],3,axis=2)).save(out)
(H/'field.json').write_text(json.dumps(dict(result='NATIVE_RAY_VISIBILITY_FIELD_ENCODED',rays=16384,visible=sum(r['visible'] for r in rows),size=[128,128],linear=True,y_increases_down_image=True,reconstruction='Separable [1,2,1]/4 kernel, one pass each axis',sha256=hashlib.sha256(out.read_bytes()).hexdigest(),fixed_sun=json.loads((H/'inspection.json').read_text(encoding='utf-8'))['sun_to_light']),indent=2)+'\n',encoding='utf-8')
print('SUN_VISIBILITY_DATA_READY')
