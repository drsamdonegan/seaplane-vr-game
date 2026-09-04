"""Percentile-based material comparison -- fair where threshold classification is not.

The threshold classifier DEFINES foliage as G > R*1.08, so raising foliage red pushes the
corrected pixels out of the class and the deficit never closes. Here each image contributes
its OWN greenest / bluest / brightest N% of pixels, so both sides are sampled the same way
regardless of absolute values.
"""
import os, sys
import numpy as np
from PIL import Image
SP, UP = sys.argv[1], sys.argv[2]
pairs=[("REF_A_aerial_high.png","f.0004.png","aerial-high"),
       ("REF_B_aerial_low.png","f.0012.png","aerial-low"),
       ("REF_C_lagoon_wide.png","f.0020.png","lagoon-wide"),
       ("REF_D_seaplane_close.png","f.0028.png","seaplane-close"),
       ("REF_E_lagoon_topdown.png","f.0036.png","lagoon-topdown")]

def topn(a, score, frac):
    s = score(a).reshape(-1)
    k = max(1, int(len(s) * frac))
    idx = np.argpartition(-s, k - 1)[:k]
    return a.reshape(-1, 3)[idx].mean(0)

green = lambda a: a[...,1] - np.maximum(a[...,0], a[...,2])
blue  = lambda a: a[...,2] - a[...,0]
brite = lambda a: a.mean(2) - 2.0*(a.max(2) - a.min(2))     # bright + neutral => rock
skyf  = lambda a: (a[...,2] - a[...,0]) + 0.5*a.mean(2)     # bright + blue => sky

agg={}
for ref, ren, name in pairs:
    A=np.array(Image.open(os.path.join(UP,ref)).convert("RGB").resize((640,360)),float)
    B=np.array(Image.open(os.path.join(SP,"cmp",ren)).convert("RGB").resize((640,360)),float)
    for label, fn, frac in (("foliage",green,0.15),("water",blue,0.20),
                            ("rock",brite,0.12),("sky",skyf,0.08)):
        va, vb = topn(A,fn,frac), topn(B,fn,frac)
        d = vb-va
        agg.setdefault(label,[]).append(d)
        print("%-15s %-8s ref(%5.1f,%5.1f,%5.1f)  render(%5.1f,%5.1f,%5.1f)  %+5.1f/%+5.1f/%+5.1f"%(
            name,label,va[0],va[1],va[2],vb[0],vb[1],vb[2],d[0],d[1],d[2]))
print()
print("PERCENTILE-MATCHED AVERAGE DELTA:")
for k,v in agg.items():
    m=np.mean(v,axis=0)
    print("   %-8s %+6.1f / %+6.1f / %+6.1f"%(k,m[0],m[1],m[2]))
