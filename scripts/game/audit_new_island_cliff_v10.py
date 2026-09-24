"""Read-only audit of the V10 inner-cliff candidate and retained V8 gameplay geometry."""
from pathlib import Path
import hashlib
import importlib.util
import json
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[2]

def main():
    p=json.loads((ROOT/'scripts/game/new_island_massing_v10.json').read_text());out=ROOT/p['source_directory']
    report=json.loads((out/'manifest.json').read_text());old=ROOT/p['cliff_revision']['source_blend']
    assert Path(bpy.data.filepath).resolve()==Path(report['source']).resolve() and not bpy.data.is_dirty
    assert hashlib.sha256(Path(report['source']).read_bytes()).hexdigest()==report['source_sha256']
    spec=importlib.util.spec_from_file_location('cliff_geometry_audit',ROOT/'scripts/game/new_island_massing_geometry_v10.py')
    G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
    trees={};changes=[];arrays={}
    for row in report['meshes']:
        name=row['name'];mesh=bpy.data.objects[name].data
        v=np.array([(q.co.x,-q.co.y,q.co.z) for q in mesh.vertices]);arrays[name]=v
        previous=np.load(old.parent/(name+'.npz'))['blender_vertices_m'].astype(float)*np.array([1,-1,1])
        assert v.shape==previous.shape
        protected=np.ones(len(v),dtype=bool)
        if 'Sector' in name:
            expected=G.reshape(p,int(name[-2:]),previous)
            for i in range(145):protected[i*232+4:i*232+132]=False
        else:expected=previous
        assert np.max(np.abs(v-expected))<.00002,'Declared rock deformation differs'
        assert np.array_equal(v[protected],previous[protected]),'Shore, bed, arch or outer/ridge support changed'
        changed=np.linalg.norm(v-previous,axis=1)
        changes.append(dict(name=name,protected_vertices=int(protected.sum()),changed_vertices=int(np.count_nonzero(changed)),maximum_change_m=float(changed.max())))
        trees[name]=BVHTree.FromPolygons(v.tolist(),[f.vertices[:] for f in mesh.polygons],all_triangles=True)
    assert sum(r['changed_vertices'] for r in changes)>50000,'A substantial inner-wall candidate is required'
    def ray(start,end):
        a=Vector(start);d=Vector(end)-a;hits=[]
        for name,tree in trees.items():
            q,n,i,t=tree.ray_cast(a,d.normalized(),d.length)
            if q is not None:hits.append(dict(mesh=name,point=list(q),normal=list(n),distance=t))
        return min(hits,key=lambda h:h['distance']) if hits else None
    passage=[]
    for x in (-8,-5.25,0,5.25,8):
        for z in (.2,4,8):
            a=[x,-90,z];b=[x,135,z];hit=ray(a,b);assert hit is None
            passage.append(dict(start=a,end=b,hit=hit))
    contacts=[]
    for y in (55,65,75):
        for label,end in [('roof',[0,y,80]),('left',[-50,y,8]),('right',[50,y,8])]:
            hit=ray([0,y,8],end);assert hit and hit['mesh']==p['arch']['name']
            contacts.append(dict(label=label,y=y,**hit))
    depths=[]
    for x,y in p['depth_control_points_local_m']:
        hit=ray([x,y,1],[x,y,-60]);depth=-hit['point'][2] if hit else 60
        assert depth>=p['route_local_m']['depth_required'];depths.append(dict(x=x,y=y,depth_or_clear_to_m=depth))
    hinge=ray([0,237,3],[0,237,-10]);assert hinge and abs(hinge['point'][2]-.910503)<.003
    roots=[];canopy=json.loads((ROOT/'artifacts/islands/island_02/canopy-v003/manifest.json').read_text())
    for row in canopy['placements']:
        x,y,_=row['location_m'];hit=ray([x,y,row['ground_z_m']+1],[x,y,row['ground_z_m']-1])
        assert hit and abs(hit['point'][2]-row['ground_z_m'])<.0001
        roots.append(dict(id=row['id'],mesh=hit['mesh'],error_m=abs(hit['point'][2]-row['ground_z_m'])))
    seams=[]
    for i in range(15):
        left=arrays[f'SM_Island02_Sector_{i:02d}'][144*232:145*232];right=arrays[f'SM_Island02_Sector_{i+1:02d}'][:232]
        assert np.max(np.abs(left-right))<.00004
        seams.append(dict(sector=i,controls=232,maximum_error_m=float(np.max(np.abs(left-right)))))
    result=dict(result='CLIFF_SOURCE_AUDIT_PASS',source_sha256=report['source_sha256'],changes=changes,
                passage_rays=passage,arch_contacts=contacts,depths=depths,shore_hinge=hinge,canopy_root_reprojection=roots,seams=seams,
                scope='Actual geometry and support evidence; native rendering, complete-volume contacts, motion and performance remain')
    (out/'compact-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    return dict(result=result['result'],changed_vertices=sum(r['changed_vertices'] for r in changes),maximum_change_m=max(r['maximum_change_m'] for r in changes),
                arch_contacts=len(contacts),depths=len(depths),canopy_roots=len(roots),hinge_z=hinge['point'][2])
