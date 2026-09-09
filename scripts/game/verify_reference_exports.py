"""Independent binary FBX readback before Unreal import; no authoring API."""
from pathlib import Path
from collections import Counter
import hashlib,json,sys
import numpy as np
import canopy_fbx as F

ROOT=Path(__file__).resolve().parents[2]
P=json.loads((ROOT/'scripts/game/reference_aircraft.json').read_text());SOURCE=ROOT/P['output']

def seal():
    """Pin only the distributable source set after contact/physics derivation."""
    manifest=json.loads((SOURCE/'manifest.json').read_text())
    names=[row['name']+suffix for row in manifest['parts'] for suffix in ['.fbx','.npz']]
    names += ['T_Reference_'+kind+'.png' for kind in ['Base','ORM','Normal']]
    names += ['SM_Reference_Traversal.fbx','collision.json','physics.json','buoyancy.json','uv.json','protected-cockpit-preview.json']
    if (SOURCE/'cockpit-fit.json').exists():names.append('cockpit-fit.json')
    manifest['files']={name:hashlib.sha256((SOURCE/name).read_bytes()).hexdigest() for name in sorted(names)}
    manifest['source_sha256']=hashlib.sha256((SOURCE/'ReferenceFloatplane-finished.blend').read_bytes()).hexdigest()
    manifest['contact_source_sha256']=hashlib.sha256((SOURCE/'ReferenceFloatplane-contact.blend').read_bytes()).hexdigest()
    (SOURCE/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')

def main():
    manifest=json.loads((SOURCE/'manifest.json').read_text());rows=[]
    assert all(hashlib.sha256((SOURCE/name).read_bytes()).hexdigest()==sha for name,sha in manifest['files'].items())
    if (SOURCE/'cockpit-fit.json').exists():
        fit=json.loads((SOURCE/'cockpit-fit.json').read_text());hull=np.load(SOURCE/'SM_Reference_Hull.npz')
        # One boundary follows the actual padded cockpit rim. Every old opening
        # edge now has two incident faces, rather than a floating overlay.
        xyz=hull['xyz'];counts=Counter(tuple(sorted(e)) for f in hull['faces'] for e in [(f[0],f[1]),(f[1],f[2]),(f[2],f[0])])
        boundary={v for e,n in counts.items() if n==1 for v in e}
        inner=np.array(fit['coaming_ring_body_cm']);outer=np.array(fit['outer_ring_body_cm'])
        assert len(boundary)==len(inner)==37 and max(counts.values())==2
        for point in inner:assert np.linalg.norm(xyz[list(boundary)]-point,axis=1).min()<.001,'Coaming join gap'
        indices=[int(np.argmin(np.linalg.norm(xyz-p,axis=1))) for p in outer]
        assert all(np.linalg.norm(xyz[i]-p)<.001 for i,p in zip(indices,outer))
        assert all(counts[tuple(sorted((a,b)))]==2 for a,b in zip(indices,indices[1:]+indices[:1])),'Exterior join is open'
    if 'nose_centre_z_cm' in P:
        centre=P['nose_centre_z_cm']
        assert all(abs(s[3]-centre)<.001 for s in P['hull_stations'] if s[0]>=165), 'Forebody must remain straight'
        for part in ['Nacelle','PropHub']:
            row=next(r for r in manifest['parts'] if r['part']==part)
            assert abs(row['pivot_unreal_cm'][2]-centre)<.001, 'Nose and propeller axes must align'
        physics=json.loads((SOURCE/'physics.json').read_text());pitch=np.radians(physics['initial_pitch_degrees'])
        prop=P['propeller_centre'];clearance=physics['initial_height_cm']+prop[0]*np.sin(pitch)+(prop[2]-P['propeller_radius'])*np.cos(pitch)
        assert clearance>=15, 'The complete rotating propeller must clear the water'
    for row in manifest['parts']:
        file=SOURCE/(row['name']+'.fbx');fbx=F.parse(file);a=np.load(SOURCE/(row['name']+'.npz'))
        assert np.array_equal(fbx['vertices_cm'],a['xyz']) and np.array_equal(fbx['faces'],a['faces'])
        assert np.array_equal(fbx['corner_normals'],a['normals']) and fbx['uv_count']==1
        assert fbx['unit_scale']==float(np.float32(.01))*100
        root,_=sys.modules['_canopy_binary_fbx.parse_fbx'].parse(str(file));geometry=next(x for x in F.child(root,'Objects').elems if x.id==b'Geometry');layer=F.child(geometry,'LayerElementUV');uv=np.array(F.child(layer,'UV').props[0]).reshape(-1,2)[np.array(F.child(layer,'UVIndex').props[0])];assert np.array_equal(uv,a['uv'])
        assert fbx['material_slots']==['Glass' if row['material']=='Glass' else 'ReferenceSurface']
        assert np.isfinite(a['xyz']).all() and np.isfinite(a['normals']).all() and np.isfinite(a['uv']).all()
        rows.append(dict(part=row['part'],triangles=len(a['faces']),positions_indices_normals_uv_exact=True,identity_transform=True,centimetres=True))
    collision=json.loads((SOURCE/'collision.json').read_text());assert collision['convex_count']==38 and max(len(h['vertices_unreal_cm']) for h in collision['hulls'])<=64
    result=dict(result='PASS',parts=rows,triangles=sum(r['triangles'] for r in rows),convex_count=collision['convex_count'],unreal_verified=False)
    output=ROOT/'gates/reference-exports.json';output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:result[k] for k in ['result','triangles','convex_count']}))

if __name__=='__main__':
    if '--seal' in sys.argv:seal()
    main()
