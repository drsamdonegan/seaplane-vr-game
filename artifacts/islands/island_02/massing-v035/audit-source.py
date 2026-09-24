"""Blender MCP: measure the complete retained arch, channel and shared terrain boundaries."""
from pathlib import Path
import hashlib,json
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=ROOT/'artifacts/islands/island_02/massing-v035'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def run():
    p=json.loads((OUT/'runtime-config.json').read_text());m=json.loads((OUT/'manifest.json').read_text());source=Path(m['source'])
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==m['source_sha256']
    assert len(bpy.data.objects)==18
    trees={};arrays={};old_seen={};old_shared=0
    for row in m['meshes']:
        name=row['name'];obj=bpy.data.objects[name];v=np.array([tuple(x.co) for x in obj.data.vertices],np.float32)
        d=np.load(OUT/(name+'.npz'));assert np.array_equal(v,d['blender_vertices_m'])
        arrays[name]=v*np.array([1,-1,1],np.float32)
        trees[name]=BVHTree.FromPolygons(arrays[name].tolist(),d['triangles'].tolist(),all_triangles=True)
        prior=np.load(ROOT/'artifacts/islands/island_02/massing-v034'/(name+'.npz'))['blender_vertices_m']
        for before,after in zip(prior,v):
            key=before.tobytes()
            if key in old_seen:
                assert old_seen[key]==after.tobytes();old_shared+=1
            old_seen[key]=after.tobytes()
    assert old_shared==9269
    def ray(start,end):
        start=Vector(start);delta=Vector(end)-start;hits=[]
        for name,tree in trees.items():
            point,normal,face,distance=tree.ray_cast(start,delta.normalized(),delta.length)
            if point is not None:hits.append(dict(mesh=name,point=list(point),normal=list(normal),face=face,distance=distance))
        return min(hits,key=lambda h:h['distance']) if hits else None
    passage=[]
    for x in (-8,-5.25,0,5.25,8):
        for z in (.2,4,8):
            a=[x,-90,z];b=[x,135,z];hit=ray(a,b);assert hit is None;passage.append(dict(start=a,end=b,hit=hit))
    contacts=[]
    for y in (55,65,75):
        for label,end in [('roof',[0,y,80]),('left',[-50,y,8]),('right',[50,y,8])]:
            hit=ray([0,y,8],end);assert hit and hit['mesh']==p['arch']['name'];contacts.append(dict(label=label,y=y,**hit))
    depths=[]
    for x,y in p['depth_control_points_local_m']:
        hit=ray([x,y,1],[x,y,-60]);depth=-hit['point'][2] if hit else 60
        assert depth>=p['route_local_m']['depth_required'];depths.append(dict(x=x,y=y,depth_or_clear_to_m=depth))
    hinge=ray([0,237,3],[0,237,-10]);assert hinge and abs(hinge['point'][2]-.910503)<.003
    all_v=np.concatenate(list(arrays.values()));dry=all_v[all_v[:,2]>=0]
    result=dict(result='CLIFF_SOURCE_AUDIT_PASS',source_sha256=m['source_sha256'],passage_rays=passage,arch_contacts=contacts,
                depths=depths,shore_hinge=hinge,shared_original_positions=old_shared,maximum_shared_error_m=0,
                dimensions_dry_m=np.ptp(dry,axis=0).tolist(),
                qualification_geometry_exact=True,qualified_geometry_review_sha256=sha(ROOT/'artifacts/islands/island_02/shoreline-cove-v001/visual-review.json'),
                scope='Fresh source passage, arch contacts,19 depths and shore hinge. All18 closed solids and exact qualified closure signatures are proven by manifest/source-readback; original shared positions compared here. Full-volume native sweeps remain separate.')
    target=OUT/'compact-audit.json';assert not target.exists();target.write_text(json.dumps(result,indent=2)+'\n')
    return {k:result[k] for k in ['result','source_sha256','dimensions_dry_m','shared_original_positions']} | dict(clear_passage_rays=len(passage),arch_contacts=len(contacts),depths=len(depths))
