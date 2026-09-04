"""Find which flythrough frame each reference was painted over.

The reference images are edits of frames from the flythrough video, but the comparison
poses only approximate them. Matching on structure removes the framing confound from
every colour measurement.
"""
import os, sys, json
import numpy as np
from PIL import Image
SP=os.environ["SEAPLANE_OUT"]; UP="references/art_target"
FR=os.path.join(SP,"fly_lo")
files=sorted(f for f in os.listdir(FR) if f.endswith(".jpg"))
print("frames:",len(files))
def sig(im,w=64,h=36):
    a=np.array(im.convert("L").resize((w,h)),float)
    a-=a.mean(); s=a.std()
    return a/(s if s>1e-6 else 1.0)
sigs=[]
for f in files:
    sigs.append(sig(Image.open(os.path.join(FR,f))))
S=np.stack(sigs).reshape(len(files),-1)
out={}
for ref in sorted(os.listdir(UP)):
    if not ref.endswith(".png"): continue
    r=sig(Image.open(os.path.join(UP,ref))).reshape(-1)
    corr=S@r/len(r)
    i=int(np.argmax(corr))
    out[ref]={"frame":files[i],"index":i,"corr":round(float(corr[i]),4)}
    print("%-28s -> %s  corr=%.3f"%(ref,files[i],corr[i]))
json.dump(out,open(os.path.join(SP,"frame_match.json"),"w"),indent=1)
