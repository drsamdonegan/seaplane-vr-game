"""Read-only native geometry conversion, matching the reviewed H201 convention."""
from pathlib import Path
import json,gzip,numpy as np
H=Path(__file__).parent;report=[]
for row in json.loads((H/'geometry-manifest.json').read_text()):
    d=json.loads(gzip.decompress((H/row['file']).read_bytes()));vertices=[];faces=[];materials=[];offset=0
    for section,s in enumerate(d['sections']):
        v=np.array(s['vertices'],float)*np.array([.00525,-.00525,.01]);f=np.array(s['triangles'],int).reshape(-1,3)+offset
        vertices.append(v);faces.append(f);materials.extend([section]*len(f));offset+=len(v)
    v=np.concatenate(vertices);f=np.concatenate(faces);_,first,inv=np.unique(np.round(v,6),axis=0,return_index=True,return_inverse=True);v=v[first];f=inv[f]
    e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);e,count=np.unique(e,axis=0,return_counts=True);assert count.max()==2
    old=np.load(H.with_name('home-lagoon-geology-v001')/(d['metadata']['label']+'-source.npz'))
    assert np.array_equal(v,old['vertices']) and np.array_equal(f,old['triangles'])
    np.savez_compressed(H/(d['metadata']['label']+'-source.npz'),vertices=v,triangles=f,materials=np.array(materials),boundary=e[count==1])
    report.append(dict(label=d['metadata']['label'],vertices=len(v),triangles=len(f),boundary_edges=int((count==1).sum()),matches_previous_snapshot=True,native_winding_retained=True))
(H/'source-inspection.json').write_text(json.dumps(report,indent=2));print('Four fresh wall arrays match the archived source exactly.')
