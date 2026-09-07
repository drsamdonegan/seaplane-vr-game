"""Inspect source UV-to-position correspondence for bounded twig simplification."""
import bmesh
import numpy as np


def inspect(mesh, material_index=2, maximum_error_m=0.04):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    uv = bm.loops.layers.uv.active
    assert uv is not None, 'Source UVMap required'
    seen = set()
    cards = []
    preserved_faces = []
    errors = []
    reasons = {}
    source_triangles = 0
    for vertex in bm.verts:
        if vertex in seen:
            continue
        todo = [vertex]
        seen.add(vertex)
        faces = set()
        while todo:
            current = todo.pop()
            faces.update(current.link_faces)
            for edge in current.link_edges:
                other = edge.other_vert(current)
                if other not in seen:
                    seen.add(other)
                    todo.append(other)
        if not faces or {f.material_index for f in faces} != {material_index}:
            continue
        faces = sorted(faces, key=lambda f: f.index)
        triangles = sum(len(f.verts) - 2 for f in faces)
        source_triangles += triangles
        loops = [loop for face in faces for loop in face.loops]
        coords = np.asarray([tuple(loop.vert.co) for loop in loops])
        uvs = np.asarray([tuple(loop[uv].uv) for loop in loops])
        basis = np.column_stack([uvs, np.ones(len(uvs))])
        fit, residuals, rank, singular = np.linalg.lstsq(basis, coords, rcond=None)
        error = float(np.max(np.linalg.norm(basis @ fit - coords, axis=1)))
        errors.append(error)
        low, high = uvs.min(0), uvs.max(0)
        tex = np.array([[low[0], low[1]], [high[0], low[1]], [high[0], high[1]], [low[0], high[1]]])
        xyz = np.column_stack([tex, np.ones(4)]) @ fit
        normal = sum((np.array(tuple(f.normal)) * f.calc_area() for f in faces), np.zeros(3))
        cross = np.cross(xyz[1] - xyz[0], xyz[2] - xyz[0])
        reason = None
        if rank != 3:
            reason = 'degenerate_uv_basis'
        elif error > maximum_error_m:
            reason = 'nonplanar_uv_correspondence'
        elif np.linalg.norm(cross) < 1e-8 or abs(np.dot(cross, normal)) < 1e-10:
            reason = 'ambiguous_surface_orientation'
        if reason:
            preserved_faces.extend(f.index for f in faces)
            reasons[reason] = reasons.get(reason, 0) + 1
            continue
        if np.dot(cross, normal) < 0:
            xyz, tex = xyz[::-1], tex[::-1]
        cards.append({'vertices': xyz.tolist(), 'uvs': tex.tolist(), 'source_faces': [f.index for f in faces],
                      'source_triangles': triangles, 'maximum_error_m': error})
    bm.free()
    summary = {'source_foliage_triangles': source_triangles, 'source_parts': len(errors),
               'cards': len(cards), 'preserved_faces': len(preserved_faces), 'preserve_reasons': reasons,
               'source_error_m_quantiles': dict(zip(['min', 'median', 'p90', 'p99', 'max'], np.quantile(errors, [0, .5, .9, .99, 1]).tolist())),
               'replaced_source_triangles': sum(r['source_triangles'] for r in cards),
               'candidate_foliage_triangles': source_triangles - sum(r['source_triangles'] for r in cards) + 2 * len(cards),
               'maximum_allowed_error_m': maximum_error_m}
    return {'summary': summary, 'cards': cards, 'preserved_faces': preserved_faces}


def mask_coverage(mesh, cards, alpha_image, clip=.33, resolution=64):
    """Reject card envelopes exposing opaque atlas pixels outside source UV triangles."""
    import hashlib
    pixels = np.empty(len(alpha_image.pixels), dtype=np.float32)
    alpha_image.pixels.foreach_get(pixels)
    width, height = alpha_image.size
    alpha = pixels.reshape(height, width, 4)[:, :, 0]
    mesh.calc_loop_triangles()
    layer = mesh.uv_layers.active.data
    by_face = {}
    for tri in mesh.loop_triangles:
        by_face.setdefault(tri.polygon_index, []).append([tuple(layer[i].uv) for i in tri.loops])
    cache, rows = {}, []
    for card in cards:
        tris = np.asarray([tri for face in card['source_faces'] for tri in by_face[face]])
        key = hashlib.sha256(np.round(tris, 6).tobytes()).hexdigest()
        if key not in cache:
            low, high = tris.min((0, 1)), tris.max((0, 1))
            u, v = np.meshgrid((np.arange(resolution)+.5)/resolution, (np.arange(resolution)+.5)/resolution)
            coords = np.column_stack([u.ravel(), v.ravel()]) * (high-low) + low
            covered = np.zeros(len(coords), dtype=bool)
            for tri in tris:
                a, b, c = tri
                ab, ac = b-a, c-a
                den = ab[0]*ac[1]-ab[1]*ac[0]
                if abs(den) < 1e-12:
                    continue
                d = coords-a
                x = (d[:, 0]*ac[1]-d[:, 1]*ac[0])/den
                y = (ab[0]*d[:, 1]-ab[1]*d[:, 0])/den
                covered |= (x >= -1e-5) & (y >= -1e-5) & (x+y <= 1.00001)
            opaque = alpha[(coords[:, 1]*height).astype(int).clip(0, height-1), (coords[:, 0]*width).astype(int).clip(0, width-1)] >= clip
            extra = int(np.sum(opaque & ~covered))
            cache[key] = {'extra_opaque_pixels': extra, 'samples': len(coords), 'extra_opaque_fraction': extra/len(coords),
                          'opaque_pixels': int(opaque.sum()), 'source_triangles': card['source_triangles']}
        rows.append(cache[key])
    return {'rows': rows, 'unique_uv_footprints': len(cache), 'footprints': cache}


def preserve_uv_outline(mesh, card):
    """Remove interior tessellation while retaining the original concave UV boundary."""
    layer = mesh.uv_layers.active.data
    edges, positions, area = {}, {}, 0.0
    for index in card['source_faces']:
        face = mesh.polygons[index]
        points = [tuple(layer[i].uv) for i in face.loop_indices]
        keys = [tuple(round(v, 7) for v in p) for p in points]
        for key, point in zip(keys, points):
            positions[key] = point
        area += abs(sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(points, points[1:]+points[:1]))) * .5
        for a, b in zip(keys, keys[1:]+keys[:1]):
            edge = tuple(sorted((a, b)))
            edges[edge] = edges.get(edge, 0)+1
    boundary = [edge for edge, count in edges.items() if count == 1]
    adjacent = {}
    for a, b in boundary:
        adjacent.setdefault(a, []).append(b)
        adjacent.setdefault(b, []).append(a)
    assert adjacent and all(len(v) == 2 for v in adjacent.values()), 'UV boundary is not a simple loop'
    first = min(adjacent)
    outline, previous, current = [first], first, adjacent[first][0]
    while current != first:
        assert current not in outline, 'UV boundary has multiple loops'
        outline.append(current)
        previous, current = current, next(v for v in adjacent[current] if v != previous)
    assert len(outline) == len(adjacent), 'UV boundary contains holes or disconnected regions'
    tex = np.asarray([positions[key] for key in outline])
    polygon_area = abs(np.sum(tex[:, 0]*np.roll(tex[:, 1], -1)-np.roll(tex[:, 0], -1)*tex[:, 1])) * .5
    assert abs(polygon_area-area) < 1e-6, 'UV union area changed'
    fit = np.linalg.lstsq(np.column_stack([card['uvs'], np.ones(4)]), np.asarray(card['vertices']), rcond=None)[0]
    xyz = np.column_stack([tex, np.ones(len(tex))]) @ fit
    original = np.asarray(card['vertices'])
    normal = np.cross(original[1]-original[0], original[2]-original[0])
    newell = np.sum(np.cross(xyz, np.roll(xyz, -1, axis=0)), axis=0)
    if np.dot(normal, newell) < 0:
        tex, xyz = tex[::-1], xyz[::-1]
    return {'vertices': xyz.tolist(), 'uvs': tex.tolist(), 'source_faces': card['source_faces'],
            'source_triangles': card['source_triangles'], 'maximum_error_m': card['maximum_error_m'],
            'uv_area_before': area, 'uv_area_after': polygon_area}
