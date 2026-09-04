"""Framing-independent comparison: classify pixels into sky / foliage / rock / water by
colour and compare each class's mean between reference and render.

Whole-frame means are misleading here because the reference paintovers and the render do
not frame identical content -- a per-region diff swung from +103 to -115. Comparing like
material to like material tells us which SURFACE is wrong.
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

def classify(a):
    R,G,B=a[...,0],a[...,1],a[...,2]
    mx=a.max(2); mn=a.min(2); L=a.mean(2)
    fol=(G>R*1.08)&(G>B*1.08)&(L<190)
    sky=(B>R*1.25)&(L>150)&~fol
    wat=(B>R*1.12)&(L<=175)&~fol&~sky
    rock=((mx-mn)<70)&(L>95)&~fol&~sky&~wat
    return {"foliage":fol,"sky":sky,"water":wat,"rock":rock}

print("%-15s %-9s %-22s %-22s %s"%("shot","class","reference","render","delta"))
agg={}
for ref,ren,name in pairs:
    A=np.array(Image.open(os.path.join(UP,ref)).convert("RGB").resize((640,360)),float)
    B=np.array(Image.open(os.path.join(SP,"cmp",ren)).convert("RGB").resize((640,360)),float)
    ca,cb=classify(A),classify(B)
    for k in ("sky","rock","foliage","water"):
        ma,mb=ca[k],cb[k]
        if ma.sum()<400 or mb.sum()<400: continue
        va=A[ma].mean(0); vb=B[mb].mean(0); d=vb-va
        agg.setdefault(k,[]).append(d)
        print("%-15s %-9s (%5.1f,%5.1f,%5.1f)   (%5.1f,%5.1f,%5.1f)   %+5.1f/%+5.1f/%+5.1f  [%4.1f%% vs %4.1f%%]"%(
            name,k,va[0],va[1],va[2],vb[0],vb[1],vb[2],d[0],d[1],d[2],100*ma.mean(),100*mb.mean()))
print()
print("AVERAGE DELTA BY MATERIAL (render - reference):")
for k,v in agg.items():
    m=np.mean(v,axis=0)
    print("   %-9s %+6.1f / %+6.1f / %+6.1f"%(k,m[0],m[1],m[2]))
