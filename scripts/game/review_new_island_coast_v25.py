"""Independent source scope, joined boundaries and passage/depth review for the offshore revision."""
from pathlib import Path
import hashlib,json,runpy
import bpy,bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2]

def audit():
    p=json.loads((ROOT/'scripts/game/new_island_massing_v25.json').read_text());source=ROOT/p['source_directory']
    m=json.loads((source/'manifest.json').read_text());prior=ROOT/'artifacts/islands/island_02/massing-v024'
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==Path(m['source']).resolve()
    assert hashlib.sha256(Path(m['source']).read_bytes()).hexdigest()==m['source_sha256']
    box=runpy.run_path(str(ROOT/'scripts/game/review_new_island_arch_v21.py'))['box_contacts']
    trees={};records=[];joined={};join_count=0;join_error=0
    for row in m['meshes']:
        name=row['name'];mesh=bpy.data.objects[name].data;v=np.array([(q.co.x,-q.co.y,q.co.z) for q in mesh.vertices])
        faces=np.array([f.vertices[:] for f in mesh.polygons]);old=np.load(prior/(name+'.npz'))
        a=old['blender_vertices_m'].astype(float)*[1,-1,1]
        assert v.shape==a.shape and np.array_equal(faces,old['triangles']),'Topology changed'
        assert np.array_equal(v[:,:2],a[:,:2]),'Horizontal positions changed'
        assert np.array_equal(v[a[:,2]>=-6.4],a[a[:,2]>=-6.4]),'Dry/shallow geometry changed'
        inner=np.linalg.norm(a[:,:2]-[0,161.16],axis=1)<=85
        assert np.array_equal(v[inner],a[inner]) and np.all(v[:,2]<=a[:,2]+1e-5)
        if name=='SM_Island02_LagoonFloor':assert np.array_equal(v,a),'Lagoon floor changed'
        bm=bmesh.new();bm.from_mesh(mesh);manifold=all(e.is_manifold for e in bm.edges);volume=bm.calc_volume(signed=True);bm.free()
        assert manifold and volume>0 and not box(v,faces,[-8,-90,0],[8,135,8])
        for i,key in enumerate(map(tuple,np.round(a,5))):
            if key in joined and joined[key][0]!=name:
                error=float(np.linalg.norm(v[i]-joined[key][1]));assert error<.00005,('Shared source boundary separated',name,key,error)
                join_count+=1;join_error=max(join_error,error)
            else:joined[key]=(name,v[i])
        trees[name]=BVHTree.FromPolygons(v.tolist(),faces.tolist(),all_triangles=True)
        records.append(dict(mesh=name,triangles=len(faces),manifold=manifold,positive_volume_m3=volume,
            changed_vertices=int(np.any(v!=a,axis=1).sum()),maximum_deepening_m=float((a[:,2]-v[:,2]).max())))
    def ray(start,end):
        s=Vector(start);d=Vector(end)-s;hits=[]
        for name,t in trees.items():
            point,normal,face,distance=t.ray_cast(s,d.normalized(),d.length)
            if point is not None:hits.append(dict(mesh=name,point=list(point),distance=distance))
        return min(hits,key=lambda h:h['distance']) if hits else None
    depths=[]
    for x,y in p['depth_control_points_local_m']:
        hit=ray([x,y,1],[x,y,-60]);depth=-hit['point'][2] if hit else 60
        assert depth>=p['route_local_m']['depth_required'];depths.append(dict(x=x,y=y,depth_m=depth))
    hinge=ray([0,237,3],[0,237,-10]);assert hinge and abs(hinge['point'][2]-.910503)<.003
    result=dict(result='COAST_V25_SOURCE_AUDIT_PASS',source_sha256=m['source_sha256'],meshes=records,
        joined_controls=join_count,maximum_join_error_m=join_error,depths=depths,hinge=hinge,
        clear_full_passage_box=[[-8,-90,0],[8,135,8]],lagoon_floor_exact=True,dry_and_shallow_exact=True,
        scope='Independent saved source readback: topology, scope, shared boundaries, manifold volume, full passage box and depth/hinge. Native pixels and final delivery remain.')
    (source/'coast-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    return dict(result=result['result'],source_sha256=m['source_sha256'],meshes=len(records),triangles=sum(r['triangles'] for r in records),
        changed_vertices=sum(r['changed_vertices'] for r in records),joined_controls=join_count,maximum_join_error_m=join_error,depths=len(depths))
