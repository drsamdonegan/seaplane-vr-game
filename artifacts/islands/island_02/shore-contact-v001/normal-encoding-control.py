"""Measure INT16_2D custom-normal encoding against known requested directions."""
from pathlib import Path
import bpy,numpy as np,json
OUT=Path(__file__).parent
def run():
    old=bpy.data.objects['SM_Island02_Sector_03'].data
    source=np.array([tuple(n.vector) for n in old.corner_normals],np.float32)
    rows=[]
    for name,target in [('permute_yzx',source[:,[1,2,0]].copy()),('negate',-source),('permute_zxy',source[:,[2,0,1]].copy())]:
        m=old.copy()
        try:
            m.normals_split_custom_set(target.tolist());m.update()
            assert m.attributes['custom_normal'].data_type=='INT16_2D'
            actual=np.array([tuple(n.vector) for n in m.corner_normals],np.float64)
            expected=target.astype(float);expected/=np.linalg.norm(expected,axis=1)[:,None]
            actual/=np.linalg.norm(actual,axis=1)[:,None]
            angle=np.degrees(2*np.arcsin(np.clip(np.linalg.norm(actual-expected,axis=1)*.5,0,1)))
            rows.append(dict(control=name,corners=len(target),maximum_angle_degrees=float(angle.max()),maximum_component_error=float(np.max(abs(actual-expected)))))
        finally:bpy.data.meshes.remove(m)
    assert not bpy.data.is_dirty and len(bpy.data.objects)==840
    r=dict(result='NORMAL_ENCODING_CONTROL',storage='INT16_2D',rows=rows,maximum_angle_degrees=max(x['maximum_angle_degrees'] for x in rows),maximum_component_error=max(x['maximum_component_error'] for x in rows),source_unmodified=True)
    (OUT/'normal-encoding-control.json').write_text(json.dumps(r,indent=2)+'\n');return r
