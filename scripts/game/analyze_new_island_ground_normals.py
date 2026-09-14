"""Compare inspected V25 ground face slopes with its native shading normals."""
from pathlib import Path
import gzip,hashlib,json
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    cfg=read(ROOT/'scripts/game/new_island_ground_streak_v1.json')
    folder=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/cfg['inspection_run']
    receipt=read(folder/'result.json');assert receipt['result']=='GROUND_STREAK_INSPECT_PASS'
    rows=[]
    for item in read(folder/'geometry-files.json'):
        path=folder/item['file'];assert sha(path)==item['sha256']
        data=json.loads(gzip.decompress(path.read_bytes()));v=np.asarray(data['vertices_cm']);n=np.asarray(data['normals']);t=np.asarray(data['triangles']).reshape(-1,3)
        cross=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);area=np.linalg.norm(cross,axis=1)
        z=np.abs(cross[:,2]/np.maximum(area,1e-12));length=np.linalg.norm(n,axis=1)
        nz=(n/np.maximum(length[:,None],1e-12))[t,2];mean=nz.mean(axis=1);maxz=nz.max(axis=1)
        count=lambda x:int(np.count_nonzero(x))
        row=dict(file=item['file'],triangles=len(t),normal_length_range=[float(length.min()),float(length.max())],
            face_z_quantiles=np.quantile(z,[0,.25,.5,.75,1]).tolist(),
            shading_z_quantiles=np.quantile(n[:,2],[0,.25,.5,.75,1]).tolist(),
            mean_dot_face=float(np.mean(np.abs(np.sum(cross/np.maximum(area[:,None],1e-12)*(n[t].mean(1)),axis=1)))),
            steep_faces_below_62=count(z<.62),steep_faces_with_mean_normal_above_86=count((z<.62)&(mean>.86)),
            steep_faces_with_any_normal_above_86=count((z<.62)&(maxz>.86)),
            normals_above_97=count(n[:,2]>.97),steep_area_m2=float(area[z<.62].sum()/20000))
        rows.append(row)
    boundaries=[]
    for terrain in read(folder/'terrain-bindings.json'):
        ground={}
        for section in terrain['sections']:
            d=json.loads(gzip.decompress((folder/section['file']).read_bytes()))
            for v,n in zip(d['vertices_cm'],d['normals']):ground[tuple(round(x,3) for x in v)]=np.asarray(n)
        for section in terrain.get('rock_boundaries',[]):
            d=json.loads(gzip.decompress((folder/section['file']).read_bytes()));v=np.asarray(d['vertices_cm']);n=np.asarray(d['normals']);t=np.asarray(d['triangles']).reshape(-1,3)
            shared=np.asarray(d['shared']);nz=n[shared,2];dots=[];delta=[]
            for i in shared:
                a=ground[tuple(round(x,3) for x in v[i])];dots.append(float(np.dot(a,n[i])));delta.append(float(abs(a[2]-n[i,2])))
            boundaries.append(dict(file=section['file'],shared_vertices=len(shared),rock_normal_z_above_86=int(np.count_nonzero(nz>.86)),
                rock_normal_z_above_97=int(np.count_nonzero(nz>.97)),normal_dot_minimum=min(dots),maximum_z_discontinuity=max(delta)))
    result=dict(result='GROUND_NORMALS_ANALYZED',inspection_sha256=sha(folder/'result.json'),rows=rows,material_boundaries=boundaries,
        note='Absolute local face Z compared with normalized imported vertex-normal Z. Inspected yaw-only/unit-scale terrain means the Z slope is also world Z. This numerical survey alone does not prove the visible streak cause.')
    (folder/'host-normal-analysis.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
