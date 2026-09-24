"""Actual finite triangle crossings and shared positions after global composition."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
H=Path(__file__).parent
def run():
    source=H/'DriftwoodCove_CliffCage.blend';assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    records=[];shared={};count=0;unused=[]
    for o in sorted(bpy.data.objects,key=lambda x:x.name):
        if not o.name.startswith('SM_Island02_'):continue
        path=H/(o.name+'.npz');d=np.load(path if path.exists() else H.with_name('massing-v035')/(o.name+'.npz'));old=d['before_vertices'] if 'before_vertices' in d else d['blender_vertices_m'];v=np.array([tuple(x.co) for x in o.data.vertices],np.float32);f=np.array([tuple(x.vertices) for x in o.data.polygons],np.int32)
        assert np.array_equal(v,d['blender_vertices_m']) and np.array_equal(f,d['triangles'])
        changed=np.any(v!=old,axis=1)
        # Retriangulation leaves old interior bookkeeping vertices unreferenced.
        # They are absent from both rendered/collision triangles and the export.
        # Compare all vertices actually used by faces, including every boundary.
        used=np.unique(f);unused.append(dict(name=o.name,unreferenced_vertices=len(v)-len(used)))
        for p,n in zip(old[used],v[used]):
            key=p.astype(np.float64).tobytes()
            if key in shared:assert shared[key]==n.tobytes();count+=1
            else:shared[key]=n.tobytes()
        if not changed.any():continue
        area=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)*.5
        assert (area>1e-10).all();outside=~np.any(changed[f],axis=1)
        if 'common_cap_face_count' in d:outside[-int(d['common_cap_face_count']):]=False
        vec=[Vector(x) for x in v];tree=BVHTree.FromPolygons(vec,f.tolist(),all_triangles=True);pairs=tree.overlap(tree);hits=[];tested=0
        def crosses(i,j):
            tri=[vec[int(x)] for x in f[j]]
            for k in range(3):
                start=vec[int(f[i,k])];end=vec[int(f[i,(k+1)%3])];direction=end-start
                if direction.length_squared<1e-16:continue
                p=intersect_ray_tri(*tri,direction,start,True)
                if p is not None and 1e-5<(p-start).dot(direction)/direction.length_squared<1-1e-5:return True
            return False
        for i,j in pairs:
            if i>=j or (outside[i] and outside[j]) or any(x in f[j] for x in f[i]):continue
            tested+=1
            if crosses(i,j) or crosses(j,i):hits.append([int(i),int(j)])
        records.append(dict(name=o.name,vertices=len(v),triangles=len(f),changed_vertices=int(changed.sum()),zero_area_triangles=int((area<=1e-10).sum()),nonadjacent_pairs_tested=tested,proper_intersections=hits))
    r=dict(result='CLIFF_RELIEF_GEOMETRY_REVIEW',source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),records=records,shared_position_comparisons=count,shared_positions_exact=True,unreferenced_bookkeeping=unused,scope='Exact duplicate reference positions for every vertex used by actual faces, including boundaries; unused bookkeeping omitted. Within each changed mesh, finite edge/triangle crossings; shared-vertex neighbours and coplanar containment excluded. Not a complete global intersection theorem.')
    (H/'geometry-review.json').write_text(json.dumps(r,indent=2)+'\n');assert not any(x['proper_intersections'] for x in records)
    return dict(result=r['result'],source_sha256=r['source_sha256'],changed_meshes=len(records),shared_position_comparisons=count,proper_intersections=0)
