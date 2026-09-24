"""Apply the explicit geological cage through the protected original-column chart."""
from pathlib import Path
import numpy as np,runpy,json,hashlib
H=Path(__file__).parent
def make(arrays,q):
    proof=json.loads((H/'cage-build.json').read_text());assert hashlib.sha256((H/'face-cage.npz').read_bytes()).hexdigest()==proof['face_cage_sha256']
    evaluate=runpy.run_path(str(H/'evaluator.py'))['make'](q);names=list(arrays)
    charts={name:runpy.run_path(str(H/'stable-chart.py'))['make'](name,q) for name in names}
    def deform(name,v):
        n=v.copy();ids=np.arange(33640).reshape(145,232)[:,3:132].ravel();g=v[:33640].reshape(145,232,3);top=np.repeat(g[:,131,2],129)
        n[ids]=evaluate(charts[name][ids].astype(float),v[ids].astype(float),top).astype(np.float32)
        if name==names[0]:n[:232]=v[:232]
        if name==names[-1]:n[144*232:145*232]=v[144*232:145*232]
        displacement=float(np.linalg.norm(n-v,axis=1).max());assert displacement<q['maximum_displacement_m'];return n
    return deform,json.loads((H/'fragment-layout.json').read_text())
