"""Read-only source audit of V8 shore, arch, exact dry support and navigable depth."""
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
    p=json.loads((ROOT/'scripts/game/new_island_massing_v8.json').read_text());out=ROOT/p['source_directory']
    r=json.loads((out/'manifest.json').read_text());old=ROOT/p['shore_revision']['source_blend']
    assert Path(bpy.data.filepath).resolve()==Path(r['source']).resolve() and not bpy.data.is_dirty
    assert hashlib.sha256(Path(r['source']).read_bytes()).hexdigest()==r['source_sha256']
    spec=importlib.util.spec_from_file_location('shore_geometry_audit',ROOT/'scripts/game/new_island_massing_geometry_v8.py')
    G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
    trees={};changes=[];arrays={}
    for row in r['meshes']:
        name=row['name'];m=bpy.data.objects[name].data
        v=np.array([(q.co.x,-q.co.y,q.co.z) for q in m.vertices]);arrays[name]=v
        previous=np.load(old.parent/(name+'.npz'))['blender_vertices_m'].astype(float)*np.array([1,-1,1])
        assert v.shape==previous.shape
        expected=G.reshape(p,previous)
        assert np.max(np.abs(v-expected))<.00002
        dry=previous[:,2]>=2.4
        assert np.array_equal(v[dry],previous[dry]),'Dry cliff/rim changed'
        changes.append(dict(name=name,unchanged_dry_vertices=int(dry.sum()),maximum_change_m=float(np.max(np.abs(v-previous)))))
        trees[name]=BVHTree.FromPolygons(v.tolist(),[f.vertices[:] for f in m.polygons],all_triangles=True)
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
            h=ray([0,y,8],end);assert h and h['mesh']==p['arch']['name']
            contacts.append(dict(label=label,y=y,**h))
    depths=[]
    for x,y in p['depth_control_points_local_m']:
        h=ray([x,y,1],[x,y,-60]);d=-h['point'][2] if h else 60
        assert d>=p['route_local_m']['depth_required']
        depths.append(dict(x=x,y=y,depth_or_clear_to_m=d))
    hinge=ray([0,237,3],[0,237,-10]);assert hinge and abs(hinge['point'][2]-.910503)<.003
    roots=[];canopy=json.loads((ROOT/'artifacts/islands/island_02/canopy-v002/manifest.json').read_text())
    for row in canopy['placements']:
        x,y,_=row['location_m'];h=ray([x,y,row['ground_z_m']+1],[x,y,row['ground_z_m']-1])
        assert h and abs(h['point'][2]-row['ground_z_m'])<.0001
        roots.append(dict(id=row['id'],mesh=h['mesh'],error_m=abs(h['point'][2]-row['ground_z_m'])))
    # Every previously shared seam remains shared under the same point deformation.
    seams=[]
    for i in range(16):
        a=arrays[f'SM_Island02_Sector_{i:02d}']
        b=arrays[f'SM_Island02_Sector_{(i+1)%16:02d}']
        if i==15:continue  # the arch joins the remaining two boundaries, tested by exact map.
        left=a[144*232:145*232];right=b[:232]
        assert np.max(np.abs(left-right))<.00004
        seams.append(dict(sector=i,controls=232,maximum_error_m=float(np.max(np.abs(left-right)))))
    result=dict(result='SHORE_SOURCE_AUDIT_PASS',source_sha256=r['source_sha256'],changes=changes,
                passage_rays=passage,arch_contacts=contacts,depths=depths,shore_hinge=hinge,
                canopy_root_reprojection=roots,seams=seams,
                scope='Source shore and exact dry-cliff support proof; native pixels, contacts and full volume checks remain')
    (out/'compact-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    return dict(result=result['result'],clear_rays=len(passage),arch_contacts=len(contacts),depths=len(depths),
                minimum_depth_m=min(q['depth_or_clear_to_m'] for q in depths),canopy_roots=len(roots),hinge_z=hinge['point'][2])
