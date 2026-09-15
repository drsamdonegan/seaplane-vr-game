"""Measure custom-normal round-trip precision on unmodified retained meshes."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent
def run():
    p=ROOT/'artifacts/islands/island_02/canopy-v021/DriftwoodCove_Canopy.blend'
    assert Path(bpy.data.filepath).resolve()==p.resolve() and not bpy.data.is_dirty
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='b2d43575d3e058c6a36f4003a7db7dcce4ce3b780ddd43e1842a4cfd8d2f7b37'
    rows=[]
    for sector in range(16):
        old=bpy.data.objects[f'SM_Island02_Sector_{sector:02d}'].data
        normals=np.array([tuple(n.vector) for n in old.corner_normals],np.float32)
        clone=old.copy()
        try:
            clone.normals_split_custom_set(normals.tolist());clone.update()
            read=np.array([tuple(n.vector) for n in clone.corner_normals],np.float32)
            difference=np.linalg.norm((read-normals).astype(float),axis=1)
            a=normals.astype(float);b=read.astype(float)
            a/=np.linalg.norm(a,axis=1)[:,None];b/=np.linalg.norm(b,axis=1)[:,None]
            angle=np.degrees(2*np.arcsin(np.clip(np.linalg.norm(a-b,axis=1)*.5,0,1)))
            rows.append(dict(sector=sector,has_custom_normals=old.has_custom_normals,corners=len(normals),maximum_component_error=float(np.max(abs(read-normals))),maximum_vector_error=float(difference.max()),maximum_angle_degrees=float(angle.max())))
        finally:bpy.data.meshes.remove(clone)
    assert len(bpy.data.objects)==840 and not bpy.data.is_dirty
    r=dict(result='UNCHANGED_MESH_NORMAL_ROUNDTRIP_CONTROL',rows=rows,maximum_angle_degrees=max(x['maximum_angle_degrees'] for x in rows),maximum_component_error=max(x['maximum_component_error'] for x in rows),source_unmodified=True)
    (OUT/'normal-control.json').write_text(json.dumps(r,indent=2)+'\n');return r
