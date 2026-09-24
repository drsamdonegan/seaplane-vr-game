"""Read-only first-hit expectations for short cliff contact traces on exported geometry.

A selected triangle centroid can be behind another lip on an undercut rock face.
Keep each original trace segment and measure its first intersection with the source.
Never move a probe or increase the native 2 cm comparison tolerance to hide a mismatch.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np

ROOT=Path(__file__).resolve().parents[2]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def first_hit(vertices,triangles,start,end):
    a=vertices[triangles[:,0]];e1=vertices[triangles[:,1]]-a;e2=vertices[triangles[:,2]]-a
    d=np.asarray(end)-start;h=np.cross(d,e2);det=np.einsum('ij,ij->i',e1,h)
    valid=np.abs(det)>1e-9;inv=np.divide(1,det,out=np.zeros_like(det),where=valid)
    s=np.asarray(start)-a;u=inv*np.einsum('ij,ij->i',s,h);q=np.cross(s,e1)
    v=inv*np.einsum('j,ij->i',d,q);t=inv*np.einsum('ij,ij->i',e2,q)
    valid &= (u>=-1e-7)&(v>=-1e-7)&(u+v<=1+1e-7)&(t>=0)&(t<=1)
    hits=np.flatnonzero(valid)
    if not len(hits):raise RuntimeError('Original source contact segment has no geometry hit')
    face=int(hits[np.argmin(t[hits])]);return np.asarray(start)+d*t[face],face,float(t[face])

def main(config):
    p=json.loads((ROOT/'scripts/game'/config).read_text());assert 'cliff_revision' in p
    out=ROOT/p['source_directory'];manifest=json.loads((out/'manifest.json').read_text())
    assert sha(Path(manifest['source']))==manifest['source_sha256']
    expected=json.loads((out/'native-expectations.json').read_text());rows={};occluded=[]
    for name,row in expected.items():
        if 'Sector' not in name:continue
        path=out/(name+'.npz');assert sha(path)==row['source_array_sha256'];data=np.load(path)
        verts=data['unreal_vertices_cm'].astype(float);tri=data['triangles'];controls=[]
        assert len(row['collision_controls'])==6
        for i,c in enumerate(row['collision_controls']):
            point=np.array(c['point_cm']);normal=np.array(c['normal']);start=point+20*normal;end=point-20*normal
            hit,face,time=first_hit(verts,tri,start,end);delta=float(np.linalg.norm(hit-point))
            controls.append(dict(start_cm=start.tolist(),end_cm=end.tolist(),point_cm=hit.tolist(),face=face,time=time,centroid_distance_cm=delta))
            if delta>2:occluded.append(dict(mesh=name,control=i,centroid_distance_cm=delta,first_source_point_cm=hit.tolist()))
        rows[name]=dict(source_array_sha256=sha(path),controls=controls)
    result=dict(result='SOURCE_FIRST_CONTACTS_PASS',source_sha256=manifest['source_sha256'],
                meshes=rows,occluded_centroids=occluded,scope='Same 96 source trace segments; actual first intersections, not selected triangle centres')
    target=out/'native-trace-expectations.json';assert not target.exists()
    target.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    return dict(result=result['result'],file_sha256=sha(target),occluded_centroids=occluded)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--config',required=True)
    print(json.dumps(main(parser.parse_args().config),indent=2))
