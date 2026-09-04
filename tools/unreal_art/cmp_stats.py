import numpy as np, sys, os
from PIL import Image
SP=sys.argv[1]; UP=sys.argv[2]
pairs=[("REF_A_aerial_high.png","f.0004.png","aerial-high"),
       ("REF_B_aerial_low.png","f.0012.png","aerial-low"),
       ("REF_C_lagoon_wide.png","f.0020.png","lagoon-wide"),
       ("REF_D_seaplane_close.png","f.0028.png","seaplane-close"),
       ("REF_E_lagoon_topdown.png","f.0036.png","lagoon-topdown")]
def stats(a):
    a=a.astype(float)
    h,w,_=a.shape
    def m(sl): 
        r=a[sl]; return tuple(round(float(x),1) for x in r.reshape(-1,3).mean(0))
    def sat(sl):
        r=a[sl].reshape(-1,3)
        mx=r.max(1); mn=r.min(1)
        return round(float(np.where(mx>0,(mx-mn)/np.maximum(mx,1),0).mean()),3)
    return {"all":m(slice(None)),"sat":sat(slice(None)),
            "top25":m((slice(0,h//4),)),"bot40":m((slice(int(h*.6),h),)),
            "bot40_sat":sat((slice(int(h*.6),h),)),
            "p05":round(float(np.percentile(a.mean(2),5)),1),
            "p50":round(float(np.percentile(a.mean(2),50)),1),
            "p95":round(float(np.percentile(a.mean(2),95)),1)}
for ref,ren,name in pairs:
    rp=os.path.join(UP,ref); np_=os.path.join(SP,"cmp",ren)
    if not (os.path.exists(rp) and os.path.exists(np_)): print("skip",name); continue
    R=np.array(Image.open(rp).convert("RGB").resize((640,360)))
    N=np.array(Image.open(np_).convert("RGB").resize((640,360)))
    sr,sn=stats(R),stats(N)
    print("=== %s ===" % name)
    for k in ("all","top25","bot40","sat","bot40_sat","p05","p50","p95"):
        print("   %-10s ref=%-22s render=%s" % (k,sr[k],sn[k]))
