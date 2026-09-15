"""Bounded Blender MCP shoulder trial; saved baseline remains untouched."""
from pathlib import Path
import hashlib
import importlib.util
import json
import bpy
import bmesh
import numpy as np

ROOT = Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT = ROOT / 'artifacts/islands/island_02/rim-v001'
P = json.loads((OUT / 'config.json').read_text())


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def smooth(a, b, value):
    t = np.clip((value-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def run():
    source = ROOT / P['baseline']
    dest = OUT / 'DriftwoodCove_Rim.blend'
    assert Path(bpy.data.filepath).resolve() == source.resolve() and not bpy.data.is_dirty
    assert sha(source) == P['baseline_sha256'] and len(bpy.data.objects) == 840
    assert not dest.exists()
    spec = importlib.util.spec_from_file_location('rim_signature', ROOT/'artifacts/islands/island_02/massing-v028/author-qualified-source.py')
    signatures = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(signatures)
    def snapshot():
        cache = {}
        values = {}
        for obj in bpy.data.objects:
            key = obj.data.as_pointer()
            if key not in cache:
                cache[key] = signatures.signature(obj)
            values[obj.name] = dict(cache[key], matrix=[list(r) for r in obj.matrix_world])
        return values
    before = snapshot()
    records = []
    try:
        for name in P['targets']:
            o = bpy.data.objects[name]
            m = o.data
            old_v = signatures.array(m.vertices, 'co', 3, np.float32)
            old_f = signatures.array(m.loops, 'vertex_index', 1, np.int32).reshape(-1, 3)
            old_n = signatures.array(m.corner_normals, 'vector', 3, np.float32).reshape(-1, 3, 3)
            old_smooth = signatures.array(m.polygons, 'use_smooth', 1, np.bool_)
            old_face_n = signatures.array(m.polygons, 'normal', 3, np.float32)
            count = P['grid_columns'] * P['grid_rows']
            col = old_f // P['grid_rows']
            row = old_f % P['grid_rows']
            eligible = ((old_f.max(axis=1) < count) & (col.min(axis=1) >= P['first_column'])
                        & (col.max(axis=1) <= P['last_column']) & (row.min(axis=1) >= P['first_row'])
                        & (row.max(axis=1) <= P['last_row']) & (col.max(axis=1)-col.min(axis=1) == 1))
            chosen = set(np.flatnonzero(eligible).tolist())
            assert len(chosen) == 648, (name, len(chosen))
            bm = bmesh.new()
            bm.from_mesh(m)
            bm.verts.ensure_lookup_table()
            bm.faces.ensure_lookup_table()
            column_layer = bm.verts.layers.float.new('rim_column')
            row_layer = bm.verts.layers.float.new('rim_row')
            face_layer = bm.faces.layers.int.new('rim_original_face')
            for v in bm.verts:
                v[column_layer] = v.index // P['grid_rows'] if v.index < count else -1
                v[row_layer] = v.index % P['grid_rows'] if v.index < count else -1
            for f in bm.faces:
                f[face_layer] = f.index
            edges = [e for e in bm.edges if len(e.link_faces) == 2
                     and all(f.index in chosen for f in e.link_faces)
                     and e.calc_length() > P['edge_minimum_m']]
            assert edges
            bmesh.ops.subdivide_edges(bm, edges=edges, cuts=P['subdivision_cuts'], use_grid_fill=True)
            bm.verts.ensure_lookup_table()
            coords = np.array([tuple(v.co) for v in bm.verts])
            # Subdivision invalidates Python BMVert wrappers. Check original controls
            # through fresh coordinates instead of holding wrappers across the operation.
            assert np.array_equal(coords[:len(old_v)].astype(np.float32), old_v)
            c = np.array([v[column_layer] for v in bm.verts])
            r = np.array([v[row_layer] for v in bm.verts])
            weight = (smooth(P['first_column'], P['first_column']+P['column_feather'], c)
                      * (1-smooth(P['last_column']-P['column_feather'], P['last_column'], c))
                      * smooth(P['first_row'], P['first_row']+P['row_feather'], r)
                      * (1-smooth(P['last_row']-P['row_feather'], P['last_row'], r)))
            # Old cliff vertices can have grid row attributes but lie outside the selected faces.
            active_verts = {v for f in bm.faces if f[face_layer] in chosen for v in f.verts}
            weight *= np.array([v in active_verts for v in bm.verts])
            tilt = (coords[:, :2]-P['bedding_origin_blender_m']) @ np.array(P['bedding_tilt'])
            height = coords[:, 2]-tilt
            levels = np.array(P['bedding_levels_m'])
            idx = np.clip(np.searchsorted(levels, height, side='right')-1, 0, len(levels)-2)
            lo = levels[idx]
            width = levels[idx+1]-lo
            fraction = np.clip((height-lo)/width, 0, 1)
            terraces = lo + width*np.interp(fraction, P['profile_fraction'], P['profile_height'])
            offset = P['bedding_gain']*(terraces-height)
            for fault in P['fractures']:
                distance = abs(coords[:, 0]-fault['x_m'] + fault['lean']*(coords[:, 1]-P['bedding_origin_blender_m'][1]))
                offset -= fault['depth_m']*np.maximum(0, 1-distance/fault['width_m'])
            delta = weight*offset
            for v, dz in zip(bm.verts, delta):
                if dz:
                    v.co.z += float(dz)
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) != 3])
            bm.normal_update()
            bm.verts.index_update()
            bm.faces.index_update()
            origins = np.array([f[face_layer] for f in bm.faces], np.int32)
            closed = all(e.is_manifold and e.is_contiguous for e in bm.edges)
            volume = bm.calc_volume(signed=True)
            area = min(f.calc_area() for f in bm.faces)
            assert closed and volume > 0 and area > 1e-10
            # Temporary coordinate/provenance layers do not enter the mesh asset.
            bm.verts.layers.float.remove(column_layer)
            bm.verts.layers.float.remove(row_layer)
            bm.faces.layers.int.remove(face_layer)
            bm.to_mesh(m)
            bm.free()
            m.update()
            f = signatures.array(m.loops, 'vertex_index', 1, np.int32).reshape(-1, 3)
            outside = ~np.isin(origins, list(chosen))
            assert int(outside.sum()) == len(old_f)-len(chosen)
            expected = old_f[origins[outside]]
            assert np.array_equal(np.sort(f[outside], axis=1), np.sort(expected, axis=1))
            # Keep the original first corner as well as the winding. Rotating the
            # subtraction origin on very narrow old triangles changes flat normals.
            order = np.arange(len(m.loops)).reshape(-1, 3)
            permutation = np.argmax(f[outside, None, :] == expected[:, :, None], axis=2)
            order[outside] = np.take_along_axis(order[outside], permutation, axis=1)
            order = order.ravel()
            edge_ids = signatures.array(m.loops, 'edge_index', 1, np.int32)
            uv = {layer.name: signatures.array(layer.data, 'uv', 2, np.float32) for layer in m.uv_layers}
            m.loops.foreach_set('vertex_index', f.ravel()[order])
            m.loops.foreach_set('edge_index', edge_ids[order])
            for layer in m.uv_layers:
                layer.data.foreach_set('uv', uv[layer.name][order].ravel())
            m.update()
            f = signatures.array(m.loops, 'vertex_index', 1, np.int32).reshape(-1, 3)
            assert np.array_equal(f[outside], expected)
            n = signatures.array(m.corner_normals, 'vector', 3, np.float32).reshape(-1, 3, 3)
            n[outside] = old_n[origins[outside]]
            # A smooth fan straddles the edit boundary. Supply its original normal
            # on the new-side corners too, or Blender averages it with new auto normals.
            outside_ids = np.unique(old_f[~eligible])
            boundary_corners = (~outside[:, None]) & np.isin(f, outside_ids)
            for i, j in np.argwhere(boundary_corners):
                matches = np.flatnonzero(old_f[origins[i]] == f[i, j])
                if len(matches) == 1:
                    n[i, j] = old_n[origins[i], matches[0]]
                else:
                    candidates = old_n[old_f == f[i, j]]
                    assert len(candidates) and np.max(np.abs(candidates-candidates[0])) < 0.00001
                    n[i, j] = candidates[0]
            inputs = n.copy()
            constrained = outside[:, None] | boundary_corners
            # Isolate only boundary fans for independent corner-normal encoding.
            # Geometry stays welded; matching custom vectors retain smooth appearance.
            # This avoids the near-auto angular singularity measured in the shared fan.
            boundary_ids = np.unique(f[boundary_corners])
            edge_vertices = signatures.array(m.edges, 'vertices', 2, np.int32)
            sharp = m.attributes.get('sharp_edge') or m.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE')
            sharp_values = signatures.array(sharp.data, 'value', 1, np.bool_)
            fan_edges = np.any(np.isin(edge_vertices, boundary_ids), axis=1)
            extra_sharp_edges = int(np.count_nonzero(fan_edges & ~sharp_values))
            sharp_values[fan_edges] = True
            sharp.data.foreach_set('value', sharp_values)
            m.update()
            encoding_errors = []
            for attempt in range(6):
                m.normals_split_custom_set(inputs.reshape(-1, 3))
                m.update()
                observed = signatures.array(m.corner_normals, 'vector', 3, np.float32).reshape(-1, 3, 3)
                encoding_errors.append(float(np.max(np.abs(observed[outside]-n[outside]))))
                if encoding_errors[-1] < 0.0002:
                    break
                # Compensate measured normal encoding/averaging error while retaining
                # the same target and verification bound for the protected corners.
                inputs[constrained] += n[constrained]-observed[constrained]
                inputs[constrained] /= np.linalg.norm(inputs[constrained], axis=1)[:, None]
            v = signatures.array(m.vertices, 'co', 3, np.float32)
            assert np.array_equal(v[outside_ids], old_v[outside_ids])
            # Blender encodes custom normals; quantify its precision rather than claiming exact floats.
            final_n = signatures.array(m.corner_normals, 'vector', 3, np.float32).reshape(-1, 3, 3)
            error = float(np.max(np.abs(final_n[outside]-n[outside])))
            errors = np.max(np.abs(final_n-n), axis=(1, 2))
            worst = sorted(np.flatnonzero(outside), key=lambda i: errors[i], reverse=True)[:12]
            diagnostic = dict(maximum_error=error, threshold=0.0002, encoding_errors=encoding_errors, faces=[dict(
                face=int(i), original_face=int(origins[i]), error=float(errors[i]),
                vertices=v[f[i]].tolist(), old_smooth=bool(old_smooth[origins[i]]),
                current_smooth=m.polygons[int(i)].use_smooth,
                old_face_normal=old_face_n[origins[i]].tolist(),
                current_face_normal=list(m.polygons[int(i)].normal),
                expected=n[i].tolist(), actual=final_n[i].tolist()) for i in worst])
            (OUT/(name+'-normal-check.json')).write_text(json.dumps(diagnostic, indent=2)+'\n')
            assert error < 0.0002, error
            records.append(dict(name=name, old_triangles=len(old_f), triangles=len(f), selected_faces=len(chosen),
                                split_edges=len(edges), changed_vertices=int(np.count_nonzero(delta)),
                                displacement_range_m=[float(delta.min()), float(delta.max())],
                                exact_outside_vertices=True, outside_corner_normal_error=error,
                                boundary_fan_sharp_edges_added=extra_sharp_edges,
                                closed=closed, volume_m3=volume, minimum_area_m2=area))
        authored = snapshot()
        for name, signature in before.items():
            if name not in P['targets']:
                assert authored[name] == signature, name
        bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=True)
        bpy.ops.wm.open_mainfile(filepath=str(dest), use_scripts=False, load_ui=False)
        assert not bpy.data.is_dirty
        assert snapshot() == authored
        assert sha(source) == P['baseline_sha256']
        report = dict(result='RIM_SOURCE_TRIAL_SAVED_REOPENED', source=str(dest), source_sha256=sha(dest),
                      baseline_sha256=P['baseline_sha256'], config_sha256=sha(OUT/'config.json'),
                      author_sha256=sha(Path(__file__)), records=records, object_count=840,
                      unchanged_plants=822, unchanged_other_terrain=16, root_support_pending=True,
                      native_qualification_pending=True, retention_ready=False)
        (OUT/'manifest.json').write_text(json.dumps(report, indent=2)+'\n')
        return report
    except Exception:
        bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
        raise
