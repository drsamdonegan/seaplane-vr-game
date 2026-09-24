"""Extend the source4 macro envelope, using its archived exact mesh arrays."""
from pathlib import Path
import numpy as np,bpy,json,time,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def run():
    q=json.loads((H/'config.json').read_text());assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==(H.parent/q['parent_source']).resolve();start=time.monotonic();p=H.with_name('cliff-topology-v004')/'inspection.npz';d=np.load(p);v=d['vertices'];f=d['triangles'];material_roles=d['material_indices'];tree=BVHTree.FromPolygons([Vector(x) for x in v],f.tolist(),all_triangles=True)
    angles=np.arange(145,256.01,.4);heights=np.arange(2,78.01,.2);raw=np.full((len(angles),len(heights)),np.nan);roles=np.full(raw.shape,-1,np.int32)
    for i,a in enumerate(angles):
        direction=Vector((np.cos(np.radians(a)),-np.sin(np.radians(a)),0))
        for j,z in enumerate(heights):
            hit,normal,index,radius=tree.ray_cast(Vector((q['center_native_m'][0],-q['center_native_m'][1],z)),direction,110)
            if hit is not None:raw[i,j]=radius;roles[i,j]=material_roles[index]
    assert np.all(np.any(np.isfinite(raw),axis=1));np.savez_compressed(H/'parent-envelope.npz',angles=angles,heights=heights,raw=raw,roles=roles)
    r=dict(result='EXTENDED_ORIGINAL_MACRO_ENVELOPE_MEASURED',source_arrays=str(p),source_arrays_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),angles=[float(angles[0]),float(angles[-1])],heights=[float(heights[0]),float(heights[-1])],rays=raw.size,hits=int(np.isfinite(raw).sum()),source_mutated=False,elapsed=time.monotonic()-start);(H/'envelope-review.json').write_text(json.dumps(r,indent=2)+'\n');return r
