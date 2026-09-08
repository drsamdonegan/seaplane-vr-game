"""Plan common spatial cells from verified source arrays without editing geometry."""
from pathlib import Path
import hashlib
import json
import math
import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def main():
    files = [ROOT/'artifacts/environment/cliff-lightmap-uv-v4/comparison.npz'] + [
        ROOT/f'artifacts/environment/cliff-lightmap-lods-v2/SM_NAV_InteriorCliff_02_A_LOD{i}.npz'
        for i in range(1, 4)]
    meshes = []
    for path in files:
        d = np.load(path)
        tri = d['vertices'][d['loops'].ravel()].astype(float).reshape(-1, 3, 3)
        area = np.linalg.norm(np.cross(tri[:,1]-tri[:,0], tri[:,2]-tri[:,0]), axis=1)*.5
        meshes.append((tri.mean(axis=1), area))
    proposals = []
    for base in [512, 1024, 2048]:
        # Half the usable UV square reserved for chart/packing losses. This is
        # a planning assumption, not proof that an actual unwrap can reach it.
        limits = np.array([.5*(max(32, base//2**i)-8)**2/16 for i in range(4)])
        cells = []
        def split(ids, planes):
            areas = np.array([m[1][ix].sum() for m, ix in zip(meshes, ids)])
            if np.all(areas <= limits):
                cells.append({'planes': planes, 'area_m2': areas.tolist(),
                              'triangles': [len(x) for x in ids]})
                return
            assert len(planes) < 20, 'Unresolved cell; no silent partial result'
            worst = int(np.argmax(areas/limits))
            centers, weights = meshes[worst][0][ids[worst]], meshes[worst][1][ids[worst]]
            if len(centers) < 2 or np.ptp(centers, axis=0).max() == 0:
                cells.append({'planes': planes, 'area_m2': areas.tolist(),
                              'triangles': [len(x) for x in ids],
                              'unresolved': 'Indivisible triangle/centroid exceeds assumed UV area capacity'})
                return
            axis = int(np.argmax(np.ptp(centers, axis=0)))
            order = np.argsort(centers[:,axis], kind='stable')
            middle = min(len(order)-2, int(np.searchsorted(np.cumsum(weights[order]), weights.sum()*.5)))
            assert middle >= 0
            threshold = float((centers[order[middle],axis]+centers[order[middle+1],axis])*.5)
            masks = [m[0][ix,axis] <= threshold for m, ix in zip(meshes, ids)]
            assert any(mask.any() and not mask.all() for mask in masks)
            split([ix[mask] for ix, mask in zip(ids, masks)], planes+[dict(axis=axis, threshold_m=threshold, side='le')])
            split([ix[~mask] for ix, mask in zip(ids, masks)], planes+[dict(axis=axis, threshold_m=threshold, side='gt')])
        split([np.arange(len(x[1])) for x in meshes], [])
        assert [sum(c['triangles'][i] for c in cells) for i in range(4)] == [len(x[1]) for x in meshes]
        assert np.allclose([sum(c['area_m2'][i] for c in cells) for i in range(4)], [x[1].sum() for x in meshes])
        proposals.append(dict(base_resolution=base, recorded_exception_required=base>1024,
                              cells=len(cells), unresolved_cells=sum('unresolved' in c for c in cells),
                              lod_area_limits_m2=limits.tolist(), assignments=cells))
    out = ROOT/'gates/lightmap-allocation/section-feasibility.json'
    assert not out.exists()
    r = dict(status='AREA_PARTITION_FEASIBILITY_ONLY',
             assumptions='Source coordinates in metres at unit instance scale. Common centroid planes preserve every original triangle in exactly one cell; no geometry is cut or saved. Assumed 50% chart occupancy, four-pixel border each side, minimum area density4 at every authored LOD. Actual UV packing, seam-safe LOD transitions, added draw calls, collision and visuals are unverified.',
             inputs=[dict(path=str(p.relative_to(ROOT)), sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in files],
             measured_lod_area_m2=[float(x[1].sum()) for x in meshes], proposals=proposals)
    out.write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(dict(area_m2=r['measured_lod_area_m2'], proposals=[{k:v for k,v in p.items() if k!='assignments'} for p in proposals])))


if __name__ == '__main__':
    main()
