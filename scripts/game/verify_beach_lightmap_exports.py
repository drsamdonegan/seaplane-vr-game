"""Verify all four beach UV-only FBX exports against authored and production sources."""
from pathlib import Path
import sys,json,hashlib,numpy as np
import canopy_fbx as F
ROOT=Path(__file__).resolve().parents[2]

def main():
    out=ROOT/'artifacts/environment/beach-lightmap-uv-v1';rows=[]
    for lod in range(4):
        name='SM_NAV_Beach'+('_LOD'+str(lod) if lod else '');file=out/'export'/(name+'.fbx');d=np.load(out/(name+'.npz'))
        e=F.parse(file);baseline=F.parse(ROOT/'artifacts/navigation/island-nav-900x30-runtime-v1/geometry'/('LOD'+str(lod))/'SM_NAV_Beach.fbx')
        assert e['uv_count']==3 and e['unit_scale']==baseline['unit_scale'] and e['axes']==baseline['axes']
        assert np.array_equal(e['faces'],d['loops'].reshape(-1,3))
        assert np.array_equal(e['vertices_cm'],d['vertices']*np.float32(100))
        assert np.array_equal(e['corner_normals'],baseline['corner_normals'])
        assert np.array_equal(e['material_indices'],d['materials'].ravel())
        root,_=sys.modules['_canopy_binary_fbx.parse_fbx'].parse(str(file));g=next(x for x in F.child(root,'Objects').elems if x.id==b'Geometry');errors=[]
        for channel,layer in enumerate(x for x in g.elems if x.id==b'LayerElementUV'):
            assert F.child(layer,'MappingInformationType').props[0]==b'ByPolygonVertex'
            uv=np.array(F.child(layer,'UV').props[0]).reshape(-1,2)
            if F.child(layer,'ReferenceInformationType').props[0]==b'IndexToDirect':uv=uv[np.array(F.child(layer,'UVIndex').props[0])]
            errors.append(float(np.abs(uv-d['uv'+str(channel)]).max()))
        assert max(errors)==0
        rows.append(dict(lod=lod,name=name,triangles=len(e['faces']),position_topology_materials_exact=True,production_fbx_normals_exact=True,uv_errors=errors,fbx_sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
    report=dict(status='PASS',lods=rows,native_verified=False);(out/'fbx-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
