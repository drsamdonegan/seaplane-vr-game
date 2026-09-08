"""Independent FBX byte readback for the UV-only cliff derivative."""
from pathlib import Path
import sys,hashlib,json,numpy as np
import canopy_fbx as F

ROOT=Path(__file__).resolve().parents[2]
def main():
    out=ROOT/'artifacts/environment/cliff-lightmap-uv-v4';file=out/'export-v2/SM_NAV_InteriorCliff_02_A.fbx'
    d=np.load(out/'comparison.npz');e=F.parse(file)
    root,_=sys.modules['_canopy_binary_fbx.parse_fbx'].parse(str(file));g=next(x for x in F.child(root,'Objects').elems if x.id==b'Geometry')
    baseline=F.parse(ROOT/'artifacts/environment/lagoon-reshape-v1/SM_NAV_InteriorCliff_02_A.fbx')
    assert e['uv_count']==3 and abs(e['unit_scale']-1)<1e-7
    assert e['unit_scale']==baseline['unit_scale'] and e['axes']==baseline['axes']
    assert np.array_equal(e['faces'],d['loops'].reshape(-1,3))
    position=float(np.abs(e['vertices_cm']-(d['vertices']*np.float32(100))).max())
    normal=float(np.abs(e['corner_normals']-d['normals']).max())
    baseline_normal=float(np.abs(e['corner_normals']-baseline['corner_normals']).max())
    uv_errors=[]
    for i,l in enumerate(x for x in g.elems if x.id==b'LayerElementUV'):
        assert F.child(l,'MappingInformationType').props[0]==b'ByPolygonVertex'
        a=np.array(F.child(l,'UV').props[0]).reshape(-1,2)
        if F.child(l,'ReferenceInformationType').props[0]==b'IndexToDirect':a=a[np.array(F.child(l,'UVIndex').props[0])]
        uv_errors.append(float(np.abs(a-d['uv'+str(i)]).max()))
    # A UV-only derivative must retain the production FBX basis, including its pre-existing
    # difference from Blender's metre-space normal decode after centimetre unit conversion.
    assert position==0 and baseline_normal==0 and max(uv_errors)<1e-7
    assert np.array_equal(e['material_indices'],d['materials'].ravel())
    report=dict(status='FBX_SOURCE_PASS',fbx_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),triangles=len(e['faces']),
                position_error_cm=position,production_fbx_normal_error=baseline_normal,
                blender_metre_space_normal_error=normal,uv_channel_errors=uv_errors,
                topology_and_material_indices_exact=True,native_verified=False)
    (out/'fbx-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
