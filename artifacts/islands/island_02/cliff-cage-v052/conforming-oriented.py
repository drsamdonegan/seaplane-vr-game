"""Conforming edge splits with explicit parent-face barycentric lineage."""
import numpy as np

PATTERNS = {
    0: [[0, 1, 2]],
    1: [[0, 3, 2], [3, 1, 2]],
    2: [[1, 4, 0], [4, 2, 0]],
    4: [[2, 5, 1], [5, 0, 1]],
    3: [[0, 3, 2], [3, 4, 2], [3, 1, 4]],
    6: [[1, 4, 0], [4, 5, 0], [4, 2, 5]],
    5: [[2, 5, 1], [5, 3, 1], [5, 0, 3]],
    7: [[0, 3, 5], [3, 1, 4], [5, 4, 2], [3, 4, 5]],
}
ALTERNATE = {
    3: [[0,3,4],[0,4,2],[3,1,4]],
    6: [[1,4,5],[1,5,0],[4,2,5]],
    5: [[2,5,3],[2,3,1],[5,0,3]],
}
DIAGONALS = {3: ((3,2),(0,4)), 6: ((4,0),(1,5)), 5: ((5,1),(2,3))}

def diagonal_key(points):
    a,b=sorted(tuple(float(c) for c in p) for p in points)
    length=sum((x-y)**2 for x,y in zip(a,b))
    return (length,a,b)

def edge_table(faces):
    edges = np.stack([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]], axis=1)
    unique, inverse = np.unique(np.sort(edges.reshape(-1, 2), axis=1), axis=0, return_inverse=True)
    return unique, inverse.reshape(-1, 3)

def split(row, edges, inverse, marked):
    """Split a globally shared edge once; all incident faces use its midpoint."""
    selected = edges[marked]
    v, f, bary = row['reference'], row['faces'], row['bary']
    midpoint_ids = np.full(len(edges), -1, np.int32)
    midpoint_ids[marked] = np.arange(len(v), len(v) + len(selected))
    mids = midpoint_ids[inverse]
    bits = np.sum((mids >= 0) * np.array([1, 2, 4]), axis=1)
    vertices = np.concatenate([v, v[selected].astype(float).mean(1).astype(np.float32)])
    weights = np.r_[row['weight'], row['weight'][selected].mean(1)]
    pool = np.c_[f, mids]
    bary_pool = np.concatenate([bary, (bary[:, [0, 1, 2]] + bary[:, [1, 2, 0]]) * .5], axis=1)
    nf, nb, parents, previous = [], [], [], []
    for mask, template in PATTERNS.items():
        ids = np.flatnonzero(bits == mask)
        if not len(ids):
            continue
        groups=[(ids,template)]
        if mask in ALTERNATE:
            first,second=DIAGONALS[mask]
            alt=np.array([diagonal_key(vertices[pool[i,list(second)]])<diagonal_key(vertices[pool[i,list(first)]]) for i in ids])
            groups=[(ids[~alt],template),(ids[alt],ALTERNATE[mask])]
        for group,pattern in groups:
            if not len(group):continue
            pattern=np.array(pattern)
            nf.append(pool[group][:, pattern].reshape(-1, 3))
            nb.append(bary_pool[group][:, pattern].reshape(-1, 3, 3))
            parents.append(np.repeat(row['source_faces'][group], len(pattern)))
            previous.append(np.repeat(group,len(pattern)))
    nf, nb, parents = np.concatenate(nf), np.concatenate(nb), np.concatenate(parents)
    is_cap = parents >= row['source_cap_start']
    order = np.r_[np.flatnonzero(~is_cap), np.flatnonzero(is_cap)]
    return dict(row, reference=vertices, weight=weights, faces=nf[order], bary=nb[order],
                source_faces=parents[order], vertex_edges=np.vstack([row['vertex_edges'], selected]),
                split_parent_faces=np.concatenate(previous)[order])

def precision_veto(row, value, evaluate):
    """Reject edge sets producing collapsed children in source or centimetre float32."""
    vetoed=0
    for iteration in range(12):
        candidate=split(row,value[0],value[1],value[2])
        bad=np.zeros(len(candidate['faces']),bool)
        child=candidate['reference'][candidate['faces']].astype(float)
        parent=row['reference'][row['faces'][candidate['split_parent_faces']]].astype(float)
        cn=np.cross(child[:,1]-child[:,0],child[:,2]-child[:,0])
        pn=np.cross(parent[:,1]-parent[:,0],parent[:,2]-parent[:,0])
        bad|=np.einsum('ij,ij->i',cn,pn)<=0
        # Each source triangle has a local projection, even though the whole wall
        # has no globally valid YZ chart. Quantized child corners must preserve it.
        projected=abs(pn[:,0])>1e-12
        bad|=projected&(cn[:,0]*pn[:,0]<=0)
        mapped=evaluate(candidate['reference'],candidate['weight'])
        for vertices,minimum in [(candidate['reference'],1e-10),(mapped,1e-10),((mapped*np.array([100,-100,100],np.float32)),0)]:
            xyz=vertices[candidate['faces']].astype(float)
            area=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)*.5
            bad|=area<=minimum
        if not bad.any():return vetoed
        parent=np.unique(candidate['split_parent_faces'][bad])
        edges=np.unique(value[1][parent]);marked=edges[value[2][edges]]
        assert len(marked),'An unchanged face fails precision'
        value[2][marked]=False;value[3][marked]=False;vetoed+=len(marked)
    raise AssertionError('Precision veto did not converge')

def selection(row, evaluate, settings):
    v, f = row['reference'], row['faces']
    mapped = evaluate(v, row['weight'])
    edges, inverse = edge_table(f)
    mid = v[edges].astype(float).mean(1).astype(np.float32)
    mid_map = evaluate(mid, row['weight'][edges].mean(1))
    edge_error = np.linalg.norm(mid_map - mapped[edges].astype(float).mean(1), axis=1)
    changed = np.any(mapped != v, axis=1)
    active = np.any(changed[edges], axis=1) | np.any(mid_map != mid, axis=1)
    length = np.linalg.norm(v[edges[:, 0]].astype(float) - v[edges[:, 1]], axis=1)
    xyz = v[f].astype(float)
    area = np.linalg.norm(np.cross(xyz[:, 1]-xyz[:, 0], xyz[:, 2]-xyz[:, 0]), axis=1) * .5
    min_area = np.full(len(edges), np.inf)
    np.minimum.at(min_area, inverse.ravel(), np.repeat(area, 3))
    end_face = row['external_faces'][row['source_faces']]
    protected = np.zeros(len(edges), bool)
    protected[inverse[end_face].ravel()] = True
    safe = (min_area > settings['minimum_incident_area_m2']) & (length > settings['minimum_split_edge_m']) & ~protected
    centres = xyz.mean(1).astype(np.float32)
    centre_map = evaluate(centres, row['weight'][f].mean(1))
    face_error = np.linalg.norm(centre_map - mapped[f].astype(float).mean(1), axis=1)
    wanted = active & ((edge_error > settings['edge_error_m']) | (length > settings['maximum_changed_edge_m']))
    wanted[inverse[face_error > settings['face_error_m']].ravel()] = True
    marked = wanted & safe
    info = dict(vertices=len(v), triangles=len(f), changed_vertices=int(changed.sum()),
                requested_edges=int(wanted.sum()), safe_split_edges=int(marked.sum()),
                protected_or_thin_edges=int((wanted & ~safe).sum()),
                maximum_edge_error_m=float(edge_error.max()), maximum_face_error_m=float(face_error.max()))
    return edges, inverse, marked, safe, mapped, info

def cap_edges(row, edges, inverse):
    ids = np.unique(inverse[row['source_faces'] >= row['source_cap_start']])
    v = row['reference']
    return {tuple(sorted((v[a].tobytes(), v[b].tobytes()))): int(i) for i in ids for a, b in [edges[i]]}

def synchronize(rows, selections):
    maps = [cap_edges(row, value[0], value[1]) for row, value in zip(rows, selections)]
    assert set(maps[0]) == set(maps[1]), 'Shared reference-cap edge topology differs'
    wanted, vetoed = 0, 0
    for key in maps[0]:
        a, b = maps[0][key], maps[1][key]
        request = selections[0][2][a] or selections[1][2][b]
        safe = selections[0][3][a] and selections[1][3][b]
        selections[0][2][a] = selections[1][2][b] = request and safe
        wanted += int(request and safe)
        vetoed += int(request and not safe)
    return dict(paired_edges=len(maps[0]),paired_split_edges=wanted,paired_vetoed_edges=vetoed)
