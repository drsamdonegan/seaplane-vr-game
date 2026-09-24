"""Offline source/export/native correspondence for the current island tree pilot."""
from pathlib import Path
import argparse
import gzip
import hashlib
import json
import numpy as np
import canopy_fbx

ROOT = Path(__file__).resolve().parents[2]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(native_directory=None, config_path=None, export_folder='export-1', oriented_triangles=False):
    cfg = json.loads((Path(config_path) if config_path else ROOT / 'scripts/game/new_island_tree_prototypes_v3.json').read_text(encoding='utf-8-sig'))
    directory = ROOT / cfg['source_directory'] / export_folder
    manifest = json.loads((directory / 'manifest.json').read_text())
    rows = []
    for row in manifest['rows']:
        fbx, npz = ROOT / row['fbx'], ROOT / row['arrays']
        assert sha(fbx) == row['fbx_sha256'] and sha(npz) == row['arrays_sha256']
        source = dict(np.load(npz))
        actual = canopy_fbx.parse(fbx)
        assert actual['model'] == actual['geometry'] == row['name']
        assert abs(actual['unit_scale'] - 1) < 1e-7 and actual['uv_count'] == 1 and actual['color_count'] == 0
        assert actual['axes'] == {'UpAxis': 2, 'UpAxisSign': 1, 'FrontAxis': 0,
                                  'FrontAxisSign': -1, 'CoordAxis': 1, 'CoordAxisSign': -1}
        assert actual['material_slots'] == row['materials']
        for key in ('vertices_cm', 'faces', 'material_indices'):
            assert np.array_equal(actual[key], source[key]), (row['name'], row['lod'], key)
        normal_error = float(np.max(np.abs(actual['corner_normals'].reshape(-1, 3, 3) - source['corner_normals'])))
        assert normal_error < 0.0001
        record = dict(name=row['name'], lod=row['lod'], triangles=len(actual['faces']),
                      fbx_normal_error=normal_error, fbx_sha256=row['fbx_sha256'])
        if native_directory:
            path = Path(native_directory) / f'{row["name"]}-lod{row["lod"]}.json.gz'
            native = json.loads(gzip.decompress(path.read_bytes()))
            count = 0
            max_error = 0
            zero_source_normals = 0
            zero_native_normals = 0
            max_normal_error = 0
            triangle_proofs = []
            assert sorted(s['material_slot'] for s in native['sections']) == sorted(row['materials'])
            for section in native['sections']:
                role = row['materials'].index(section['material_slot'])
                mask = source['material_indices'] == role
                vertices = source['vertices_cm'][source['faces'][mask]].reshape(-1, 3) * [1, -1, 1]
                uvs = source['corner_uvs'][mask].reshape(-1, 2) * [1, -1] + [0, 1]
                normals = source['corner_normals'][mask].reshape(-1, 3) * [1, -1, 1]
                expected = np.concatenate([vertices, uvs, normals], axis=1)
                indices = np.asarray(section['triangles'])
                observed = np.concatenate([np.asarray(section['vertices'])[indices], np.asarray(section['uvs'])[indices],
                                           np.asarray(section['normals'])[indices]], axis=1)
                assert expected.shape == observed.shape
                if oriented_triangles:
                    from tree_triangle_correspondence import match_triangles
                    proof = match_triangles(expected, observed)
                    assert proof['result'] == 'ORIENTED_TRIANGLE_BIJECTION_PASS', (row['name'], row['lod'], role, proof)
                    triangle_proofs.append(dict(material_slot=section['material_slot'], **proof))
                    max_error = max(max_error, proof['maximum_position_error_cm'])
                    max_normal_error = max(max_normal_error, proof['maximum_normal_angle_deg'])
                    zero_source_normals += proof['zero_source_normal_corners']
                    zero_native_normals += proof['zero_native_normal_corners']
                    count += proof['triangles']
                    continue
                # Retain duplicate corners. Quantize positions only: rounding UVs
                # creates false ties between distinct close seam coordinates.
                # All errors still use the original unrounded readback values.
                def ordered(value):
                    key = np.concatenate([np.round(value[:, :3], 3), value[:, 3:5]], axis=1)
                    return value[np.lexsort(key.T[::-1])]
                delta = np.abs(ordered(expected) - ordered(observed))
                assert delta[:, :3].max() < 0.002 and delta[:, 3:5].max() < 0.0001, (row['name'], row['lod'], role, delta.max(0))
                # Standard packed tangent basis is quantized by the renderer.
                a, b = ordered(expected)[:, 5:], ordered(observed)[:, 5:]
                al, bl = np.linalg.norm(a, axis=1), np.linalg.norm(b, axis=1)
                zero_source_normals += int(np.count_nonzero(al < 1e-6))
                zero_native_normals += int(np.count_nonzero(bl < 1e-6))
                valid = (al >= 1e-6) & (bl >= 1e-6)
                dots = np.sum(a[valid]*b[valid], axis=1) / (al[valid]*bl[valid])
                angular_error = float(np.degrees(np.arccos(np.clip(dots, -1, 1))).max())
                max_normal_error = max(max_normal_error, angular_error)
                max_error = max(max_error, float(delta[:, :3].max()))
                count += len(indices) // 3
            assert count == row['triangles']
            record.update(native_triangles=count, native_corner_position_error_cm=max_error, native_readback_sha256=sha(path))
            record.update(zero_source_normal_corners=zero_source_normals, zero_native_normal_corners=zero_native_normals,
                          maximum_native_normal_angle_deg=max_normal_error,
                          normals_pass=zero_source_normals == zero_native_normals == 0 and max_normal_error < 1.0)
            if oriented_triangles:
                assert len({p['winding'] for p in triangle_proofs}) == 1
                record['oriented_triangle_proofs'] = triangle_proofs
        rows.append(record)
    result = dict(result='TREE_SOURCE_NATIVE_PASS' if native_directory else 'TREE_FBX_PASS', rows=rows)
    if native_directory and not all(row['normals_pass'] for row in rows):
        result.update(result='TREE_SOURCE_NATIVE_NORMALS_FAIL', geometry_and_uv_correspondence='PASS',
                      rollout_allowed=False, note='Diagnose zero source normals or correspondence/packing error before any deployment.')
    dest = Path(native_directory) / 'host-verification.json' if native_directory else directory / 'fbx-verification.json'
    dest.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(dict(result=result['result'], lods=len(rows), report=str(dest))))
    if result['result'].endswith('_FAIL'):
        raise SystemExit(1)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--native-directory')
    parser.add_argument('--config')
    parser.add_argument('--export-folder', default='export-1')
    parser.add_argument('--oriented-triangles', action='store_true',
                        help='Prove a triangle bijection including winding, UVs and normals; resolves coincident corner ties.')
    args = parser.parse_args()
    main(args.native_directory, args.config, args.export_folder, args.oriented_triangles)
