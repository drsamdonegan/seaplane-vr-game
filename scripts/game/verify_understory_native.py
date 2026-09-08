"""Compare every prepared plant LOD's native render positions, topology, UVs and normals."""
from pathlib import Path
import gzip, hashlib, importlib.util, json, sys
import numpy as np
import canopy_fbx as F
import verify_pine_material_native as V

ROOT = Path(__file__).resolve().parents[2]


def main():
    p = json.loads((ROOT / 'scripts/game/understory.json').read_text())
    source = ROOT / p['export_directory']
    manifest = json.loads((source / 'manifest.json').read_text())
    receipt = json.loads((ROOT / 'gates/mcp/understory-readback-1/result.json').read_text())
    assert receipt['result'] == 'UNDERSTORY_READBACK_PASS'
    file = ROOT / receipt['readback']['file']
    assert hashlib.sha256(file.read_bytes()).hexdigest() == receipt['readback']['sha256']
    native = {r['name']:r for r in json.loads(gzip.decompress(file.read_bytes()))}
    rows = []
    for variant in manifest['variants']:
        for lod in variant['lods']:
            path = source / (lod['name'] + '.fbx')
            assert hashlib.sha256(path.read_bytes()).hexdigest() == manifest['files'][path.name]
            parsed = F.parse(path)
            tree, _ = sys.modules['_canopy_binary_fbx.parse_fbx'].parse(str(path))
            geometry = next(o for o in F.child(tree, 'Objects').elems if o.id == b'Geometry')
            layer = F.child(geometry, 'LayerElementUV')
            assert F.child(layer, 'MappingInformationType').props[0] == b'ByPolygonVertex'
            uv = np.asarray(F.child(layer, 'UV').props[0]).reshape(-1, 2)
            reference = F.child(layer, 'ReferenceInformationType').props[0]
            if reference == b'IndexToDirect':
                uv = uv[np.asarray(F.child(layer, 'UVIndex').props[0])]
            else:
                assert reference == b'Direct'
            data = dict(xyz=parsed['vertices_cm'] / 100, faces=parsed['faces'],
                        loops=np.arange(len(uv)), uv0=uv, normals=parsed['corner_normals'], roles=parsed['material_indices'])
            row = native[lod['name']]
            actual = np.asarray(row['vertices'])[np.asarray(row['indices'])].reshape(-1, 3, 8)
            rows.append(dict(name=lod['name'], **V.compare(data, actual, np.zeros(len(actual), dtype=int), 'render')))
    out = ROOT / 'gates/understory-native/render-verification.json'
    assert not out.exists()
    result = dict(result='PASS', lods=rows, tangents_verified=False, material_appearance_accepted=False)
    out.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(dict(result='PASS', lods=len(rows), position_cm=max(r['position_error_cm_max'] for r in rows),
                         uv=max(r['uv_error_max'] for r in rows), normal=max(r['normal_component_error_max'] for r in rows))))


if __name__ == '__main__':
    main()
