"""Read retained Blender sector closures and low-bank adjacency without changing source."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent

def run(candidate=False):
    source=OUT/'DriftwoodCove_ShoreContact.blend' if candidate else ROOT/'artifacts/islands/island_02/canopy-v021/DriftwoodCove_Canopy.blend'
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    digest=hashlib.sha256(source.read_bytes()).hexdigest()
    expected=json.loads((OUT/'manifest.json').read_text())['source_sha256'] if candidate else 'b2d43575d3e058c6a36f4003a7db7dcce4ce3b780ddd43e1842a4cfd8d2f7b37'
    assert digest==expected
    rows=[];grids={};height_samples=[0,.35,.7,1,1.5,2,2.4,3,4,6,8,12]
    for sector in range(16):
        name=f'SM_Island02_Sector_{sector:02d}';o=bpy.data.objects[name];m=o.data
        v=np.array([tuple(x.co) for x in m.vertices],np.float32);f=np.array([tuple(x.vertices) for x in m.polygons],np.int32)
        canonical=np.load(ROOT/'artifacts/islands/island_02/massing-v030'/(name+'.npz'))
        assert np.array_equal(v,canonical['blender_vertices_m'])
        if not candidate:assert np.array_equal(f,canonical['triangles'])
        g=v[:33640].reshape(145,232,3);grids[sector]=g
        xy=v[:,:2].astype(float)*[1,-1]-[0,161.16];theta=np.arctan2(xy[:,1],xy[:,0]);radius=np.linalg.norm(xy,axis=1)
        for col in (0,144):
            a=theta[col*232];at=abs(np.arctan2(np.sin(theta-a),np.cos(theta-a)))<1e-6
            cap=np.all(at[f],axis=1);cf=f[cap];t=np.stack([radius[cf],v[cf,2]],axis=-1)
            ids=np.arange(col*232,col*232+133);profile=np.stack([radius[ids],v[ids,2]],axis=-1)
            samples=[]
            for z in height_samples:
                hits=[]
                for k,j in ((0,1),(1,2),(2,0)):
                    az=t[:,k,1];bz=t[:,j,1];cross=((az<=z)&(bz>z))|((bz<=z)&(az>z))
                    hits.extend((t[cross,k,0]+(z-az[cross])/(bz[cross]-az[cross])*(t[cross,j,0]-t[cross,k,0])).tolist())
                expected=float(np.interp(z,profile[:,1],profile[:,0]));minimum=min(hits) if hits else None
                samples.append(dict(z_m=z,expected_radius_m=expected,cap_min_radius_m=minimum,intrusion_m=expected-minimum if hits else None))
            values=[s['intrusion_m'] for s in samples if s['intrusion_m'] is not None]
            rows.append(dict(sector=sector,column=col,cap_triangles=int(cap.sum()),max_intrusion_m=max(values) if values else None,samples=samples,bank_guide_unreal_m=(g[col,:8]*[1,-1,1]).tolist()))
    joins=[]
    for sector in range(15):
        a=grids[sector][-1,:133];b=grids[sector+1][0,:133]
        joins.append(dict(sectors=[sector,sector+1],max_low_guide_gap_m=float(np.linalg.norm(a[:8]-b[:8],axis=1).max()),maximum_inner_guide_gap_m=float(np.linalg.norm(a-b,axis=1).max()),low_guide_deltas_m=(a[:8]-b[:8]).tolist(),bank_location_unreal_m=(a[3]*[1,-1,1]).tolist()))
    assert len(bpy.data.objects)==840 and not bpy.data.is_dirty
    tested=[r for r in rows if (r['sector'],r['column']) not in ((0,0),(15,144))]
    low=[s for r in tested for s in r['samples'] if s['z_m']<=2.4]
    assert all(s['intrusion_m'] is not None for s in low)
    maximum_low=max(s['intrusion_m'] for s in low)
    result=dict(result='SHORE_JOIN_INSPECTION_PASS',pid=os.getpid(),source_sha256=digest,rows=rows,joins=joins,maximum_internal_low_bank_cap_intrusion_m=maximum_low,candidate=candidate)
    (OUT/('candidate-join-inspection.json' if candidate else 'join-inspection.json')).write_text(json.dumps(result,indent=2)+'\n')
    if candidate:assert maximum_low<1e-4,maximum_low
    return dict(result=result['result'],largest_cap_intrusions=sorted([dict(sector=x['sector'],column=x['column'],intrusion_m=x['max_intrusion_m']) for x in rows if x['max_intrusion_m'] is not None],key=lambda r:-r['intrusion_m'])[:12],unclassified=[dict(sector=x['sector'],column=x['column']) for x in rows if x['max_intrusion_m'] is None],max_low_join_gap_m=max(x['max_low_guide_gap_m'] for x in joins),plants=822)
