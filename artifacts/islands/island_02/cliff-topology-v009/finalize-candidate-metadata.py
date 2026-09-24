from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent
def run():
    with np.load(H/'candidate.npz') as d:data={k:d[k] for k in d.files}
    before={k:hashlib.sha256(v.tobytes()).hexdigest() for k,v in data.items() if k!='seam_parent_vertex_ids'}
    d=np.load(H/'clean-chart.npz');data['seam_parent_vertex_ids']=d['parent_vertex_ids'][np.unique(d['edges'][d['edge_count']==1])]
    np.savez_compressed(H/'candidate.npz',**data)
    with np.load(H/'candidate.npz') as check:
        assert all(hashlib.sha256(check[k].tobytes()).hexdigest()==v for k,v in before.items())
    r=dict(result='SEAM_METADATA_SOURCE8_IDS_CORRECTED',all_geometry_uv_normals_and_parameter_arrays_unchanged=True,seam_vertices=len(data['seam_parent_vertex_ids']),reason='Source008 remapped source007 vertex IDs when saving its candidate. Seam metadata must name current parent008 IDs; no geometry or visual change.')
    (H/'candidate-metadata-review.json').write_text(json.dumps(r,indent=2)+'\n');return r
