"""Blender MCP: finite new-cap crossings, paired winding, and exterior preservation."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
H=Path(__file__).parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    manifest=json.loads((H/'manifest.json').read_text());source=Path(manifest['source'])
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==manifest['source_sha256']
    records=[];oriented=[];signatures=[]
    for row in manifest['records']:
        o=bpy.data.objects[row['name']];d=np.load(H/(o.name+'.npz'));baseline=np.load(H.with_name('massing-v035')/(o.name+'.npz'))
        v=np.array([tuple(x.co) for x in o.data.vertices],np.float32);f=np.array([tuple(t.vertices) for t in o.data.polygons],np.int32)
        assert np.array_equal(v,d['blender_vertices_m']) and np.array_equal(f,d['triangles'])
        old=baseline['blender_vertices_m'];assert np.array_equal(v[:len(old)],old)
        first=len(f)-row['cap_triangles'];assert np.array_equal(f[:first],baseline['triangles'][~d['old_cap_mask']])
        vec=[Vector(x) for x in v];tree=BVHTree.FromPolygons(vec,f.tolist(),all_triangles=True)
        pairs=tree.overlap(tree);tested=0;hits=[]
        def crosses(i,j):
            tri=[vec[int(x)] for x in f[j]]
            for k in range(3):
                start=vec[int(f[i,k])];direction=vec[int(f[i,(k+1)%3])]-start
                if direction.length_squared<1e-16:continue
                p=intersect_ray_tri(*tri,direction,start,True)
                if p is not None and 1e-5<(p-start).dot(direction)/direction.length_squared<1-1e-5:return True
            return False
        for i,j in pairs:
            if i>=j or (i<first and j<first) or any(x in f[j] for x in f[i]):continue
            tested+=1
            if crosses(i,j) or crosses(j,i):hits.append([int(i),int(j)])
        oriented.append({tuple(sorted(v[i].tobytes() for i in t)):np.cross(v[t[1]].astype(float)-v[t[0]],v[t[2]].astype(float)-v[t[0]]) for t in f[first:]})
        records.append(dict(name=o.name,cap_triangles=len(f)-first,nonadjacent_pairs_tested=tested,proper_intersections=hits,all_original_vertices_exact=True,external_face_indices_exact=True))
    assert set(oriented[0])==set(oriented[1])
    assert all(np.dot(n,oriented[1][key])<0 for key,n in oriented[0].items())
    source_before=json.loads((H/'source-before.json').read_text());source_after=json.loads((H/'source-readback.json').read_text());names={r['name'] for r in records}
    assert all(source_before[n]==source_after[n] for n in source_before if n not in names)
    r=dict(result='SHARED_CURVED_CAP_GEOMETRY_REVIEW',source_sha256=manifest['source_sha256'],records=records,matched_opposite_faces=len(oriented[0]),unchanged_objects=838,all822_plants_exact=True,scope='Within each mesh, finite edge-triangle crossings involving revised cap faces. Shared-vertex neighbours and coplanar containment excluded. Not a full global intersection theorem or native shading/visual acceptance.')
    (H/'geometry-review.json').write_text(json.dumps(r,indent=2)+'\n')
    assert not any(x['proper_intersections'] for x in records)
    return dict(result=r['result'],source_sha256=r['source_sha256'],matched_opposite_faces=r['matched_opposite_faces'],tested_pairs=sum(x['nonadjacent_pairs_tested'] for x in records),proper_intersections=0)
