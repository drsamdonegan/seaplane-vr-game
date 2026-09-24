"""Encode measured visibility as a numeric data texture, not a generated art image."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
H=Path(__file__).parent
rows=sum([json.loads((H/('arch-rays-%03d.json'%i)).read_text()) for i in (0,32,64,96)],[])
assert len(rows)==16384 and len({(r['x'],r['y']) for r in rows})==16384
field=np.zeros((128,128),dtype=np.float64)
for r in rows:field[r['y'],r['x']]=float(r['visible'])
for axis in (0,1):
 p=np.pad(field,[(1,1) if k==axis else (0,0) for k in (0,1)],mode='edge')
 field=(np.take(p,range(128),axis=axis)+2*np.take(p,range(1,129),axis=axis)+np.take(p,range(2,130),axis=axis))/4
out=H/'T_ArchSunVisibility01.png';assert not out.exists()
Image.fromarray(np.repeat(np.rint(field*255).astype('uint8')[:,:,None],3,axis=2)).save(out)
r=dict(result='ARCH_VISIBILITY_DATA_ENCODED',rays=len(rows),occluded=sum(not r['visible'] for r in rows),size=[128,128],local_min_m=[-60,-20],local_extent_m=[120,165],water_z_m=.02,filter='Separable [1,2,1]/4; one pass each axis',sha256=hashlib.sha256(out.read_bytes()).hexdigest(),linear=True)
(H/'arch-field.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
