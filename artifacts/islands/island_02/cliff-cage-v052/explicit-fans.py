"""Preserve declared corner-normal fan boundaries before Blender encodes normals."""
import numpy as np
def edges(f,wanted,original):
 sharp=dict(original);owners={};added=0
 for face in range(len(f)):
  for i in range(3):
   j=(i+1)%3;va=int(f[face,i]);vb=int(f[face,j]);key=(min(va,vb),max(va,vb));norm=(wanted[face,i],wanted[face,j]) if va<vb else (wanted[face,j],wanted[face,i])
   if key in owners:
    before=owners.pop(key)
    if max(np.linalg.norm(norm[k]-before[k]) for k in (0,1))>1e-6:
     if not sharp.get(key,False):added+=1
     sharp[key]=True
   else:owners[key]=norm
 assert not owners,'Expected closed edge manifold';return sharp,added
