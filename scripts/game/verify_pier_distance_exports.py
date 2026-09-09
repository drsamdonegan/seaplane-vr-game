"""CPU comparison of serialized FBX with the retained Blender corner payloads."""
from pathlib import Path
import hashlib,json
import numpy as np
from verify_pier_lightmap_exports import geometry,uv_layers
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/pier-distance-v1'

def main():
    manifest=json.loads((SOURCE/'manifest.json').read_text());rows=[]
    for row in manifest['assets']:
        for lod,n in enumerate(row['lods']):
            name=row['name']+('_LOD1' if lod else '');e=np.load(SOURCE/(name+'.npz'));file=SOURCE/'export-normal'/(name+'.fbx');f,g=geometry(file);uv=uv_layers(g)
            exact={'positions':bool(np.array_equal(f['vertices_cm'],np.float32(e['vertices']*100))),'topology':bool(np.array_equal(f['faces'].ravel(),e['loops'])),'roles':bool(np.array_equal(f['material_indices'],e['materials'])),'uvs':len(uv)==3 and all(np.array_equal(uv[i],e['uv'+str(i)]) for i in range(3))}
            error=float(np.abs(f['corner_normals']-e['normals']).max());exact['normals']=error<1e-6
            rows.append(dict(name=name,lod=lod,triangles=n,checks=exact,normal_error=error,sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
    r=dict(status='PASS' if all(all(x['checks'].values()) for x in rows) else 'FAIL',lods=rows)
    out=SOURCE/'fbx-normal-verification.json';assert not out.exists();out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'status':r['status'],'lods':len(rows),'max_normal_error':max(x['normal_error'] for x in rows)}));assert r['status']=='PASS'

if __name__=='__main__':main()
