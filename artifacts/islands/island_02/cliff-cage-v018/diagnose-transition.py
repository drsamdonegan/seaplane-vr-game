"""Read-only chart/physical projection diagnosis of Cage17's actual crossings."""
from pathlib import Path
import numpy as np,json,runpy
H=Path(__file__).parent;OLD=H.with_name('cliff-cage-v017')
def run():
    q=json.loads((OLD/'config.json').read_text());lib=runpy.run_path(str(OLD/'evaluator.py'));d=np.load(OLD/'SM_Island02_Sector_05.npz');v=d['blender_vertices_m'].astype(float);ref=d['before_vertices'];f=d['triangles'];chart=d['stable_chart'];top=d['top_values'];diagnostic=lib['diagnostic'](q,ref,top,chart)
    xy=chart[:,:2]*[1,-1]-q['centre_xy_m'];u=(np.arctan2(xy[:,1],xy[:,0])-np.radians(q['chart_angle_deg']))*q['chart_radius_m']
    hit_pairs=json.loads((OLD/'geometry-review.json').read_text())['records'][1]['proper_intersections'];cap=len(f)-int(d['common_cap_face_count']);ids=np.unique(np.array(hit_pairs));ids=ids[ids<cap]
    def norm(x,tri):return np.cross(x[tri[:,1]]-x[tri[:,0]],x[tri[:,2]]-x[tri[:,0]])
    original=norm(ref,f[ids]);deformed=norm(v,f[ids]);chartn=norm(np.c_[u,ref[:,2],np.zeros(len(ref))],f[ids]);w=diagnostic['weight'][f[ids]]
    rows=[]
    for k,i in enumerate(ids):
        rows.append(dict(face=int(i),parent=int(d['parent_faces'][i]),u=u[f[i]].tolist(),z=v[f[i],2].tolist(),weight=w[k].tolist(),original_normal=original[k].tolist(),deformed_normal=deformed[k].tolist(),chart_area2=float(chartn[k,2]),original_positions=ref[f[i]].tolist(),deformed_positions=v[f[i]].tolist()))
    result=dict(result='ACTUAL_FOLD_PROJECTION_DIAGNOSIS',surface_faces=len(ids),original_positive_x=int((original[:,0]>0).sum()),deformed_positive_x=int((deformed[:,0]>0).sum()),chart_negative=int((chartn[:,2]<0).sum()),all_full_weight_faces=int(np.all(w>.999999,axis=1).sum()),u_percentiles=np.percentile(u[f[ids]].mean(1),[0,25,50,75,100]).tolist(),z_percentiles=np.percentile(v[f[ids],2].mean(1),[0,25,50,75,100]).tolist(),rows=rows)
    (H/'transition-diagnosis.json').write_text(json.dumps(result,indent=2)+'\n');return {k:v for k,v in result.items() if k!='rows'}
if __name__=='__main__':print(json.dumps(run(),indent=2))
