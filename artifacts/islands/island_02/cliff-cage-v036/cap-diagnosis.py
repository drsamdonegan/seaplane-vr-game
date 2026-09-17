"""Offline readback of the rejected first build's exterior cap regression."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent
def run():
    d=np.load(H/'attempt-1/SM_Island02_Sector_04.npz');old=np.load(H.with_name('massing-v035')/'SM_Island02_Sector_04.npz');history=np.load(H.with_name('lagoon-shape-v002')/'SM_Island02_Sector_04.npz')
    xy=history['before_vertices'][:,:2].astype(float)*[1,-1]-[0,161.16];angle=np.arctan2(xy[:,1],xy[:,0]);at=abs(np.arctan2(np.sin(angle-angle[0]),np.cos(angle-angle[0])))<1e-6
    faces=np.all(at[history['before_triangles']],axis=1);assert faces.sum()==232;ids=np.unique(old['triangles'][faces]);delta=np.linalg.norm(d['blender_vertices_m'][ids]-old['blender_vertices_m'][ids],axis=1)
    r=dict(result='ATTEMPT1_REJECTED_EXTERIOR_CAP_MOVEMENT',external_vertices=len(ids),moved=int((delta>0).sum()),maximum_m=float(delta.max()),vertex_ids=ids[delta>0].tolist(),resolution='Exclude all vertices incident to either original cap, plus a 3m fade measured on the stable angular chart; rebuild from35. Existing common cap already exact.')
    (H/'cap-diagnosis.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r));return r
if __name__=='__main__':run()
