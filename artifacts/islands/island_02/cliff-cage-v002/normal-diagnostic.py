from pathlib import Path
import bpy,numpy as np,json
H=Path(__file__).parent
def run():
    assert Path(bpy.data.filepath).resolve()==(H/'DriftwoodCove_CliffCage.blend').resolve() and not bpy.data.is_dirty
    rows=[]
    for name in ('SM_Island02_Sector_04','SM_Island02_Sector_05'):
        m=bpy.data.objects[name].data;v=np.array([tuple(x.co) for x in m.vertices]);f=np.array([tuple(x.vertices) for x in m.polygons]);pn=np.array([tuple(x.normal) for x in m.polygons]);cn=np.array([tuple(x.vector) for x in m.corner_normals]).reshape(-1,3,3)
        dot=(cn*pn[:,None,:]).sum(2);angle=np.degrees(np.arccos(np.clip(dot,-1,1))).max(1);flat=np.array([not p.use_smooth for p in m.polygons]);ids=np.flatnonzero(flat&(angle>1));worst=ids[np.argsort(angle[ids])[-8:]]
        geom=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);area=np.linalg.norm(geom,axis=1)*.5;gn=geom/np.maximum(2*area[:,None],1e-12)
        rows.append(dict(name=name,flat_faces=int(flat.sum()),flat_faces_above1degree=len(ids),worst=[dict(face=int(i),angle=float(angle[i]),area=float(area[i]),polygon_normal=pn[i].tolist(),corner_normals=cn[i].tolist(),geometric_normal=gn[i].tolist(),points=v[f[i]].tolist()) for i in worst]))
    r=dict(result='SAVED_FLAT_NORMAL_DIAGNOSTIC',records=rows);(H/'normal-diagnostic.json').write_text(json.dumps(r,indent=2)+'\n');return r
