"""Read-only source scope, shared-edge and all-plant support audit for V26."""
from pathlib import Path
import hashlib,json,math
import bpy,bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[2]


def main(config='new_island_massing_v26.json'):
    p=json.loads((ROOT/'scripts/game'/config).read_text());out=ROOT/p['source_directory']
    manifest=json.loads((out/'manifest.json').read_text());source=Path(manifest['source'])
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve()
    assert hashlib.sha256(source.read_bytes()).hexdigest()==manifest['source_sha256']
    assert len(bpy.data.objects)==18
    records=[];seen={};shared=0;max_join=0.;trees=[]
    for o in sorted(bpy.data.objects,key=lambda a:a.name):
        previous=np.load(ROOT/'artifacts/islands/island_02/massing-v025'/(o.name+'.npz'))['blender_vertices_m']
        current=np.array([tuple(v.co) for v in o.data.vertices],dtype=np.float32)
        assert previous.shape==current.shape
        assert np.array_equal(previous[:,2],current[:,2])
        wet=previous[:,2]<=3.5;assert np.array_equal(previous[wet],current[wet])
        nonrock=np.zeros(len(current),dtype=bool)
        for f in o.data.polygons:
            if not o.data.materials[f.material_index].name.endswith('_rock'):nonrock[list(f.vertices)]=True
        assert np.array_equal(previous[nonrock],current[nonrock])
        if o.name in p['extra_meshes']+['SM_Island02_LagoonFloor','SM_Island02_Sector_00','SM_Island02_Sector_15']:
            assert np.array_equal(previous,current)
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        min_area=min(f.calc_area() for f in bm.faces);assert min_area>1e-10;bm.free()
        # Original exact boundary coordinates identify cross-mesh duplicates.
        for old,new in zip(previous,current):
            key=tuple(old)
            if key in seen:
                gap=float(np.linalg.norm(new-seen[key]));max_join=max(max_join,gap);shared+=1
                assert gap<1e-5,('New shared boundary gap',o.name,key,gap)
            else:seen[key]=new
        trees.append((o.name,BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())))
        delta=np.linalg.norm(current-previous,axis=1)
        records.append(dict(mesh=o.name,vertices=len(current),triangles=len(o.data.polygons),
            changed_vertices=int((delta>0).sum()),max_change_m=float(delta.max()),minimum_area_m2=min_area,
            manifold=True,z_exact=True,shore_and_ground_vertices_exact=True))
    def ground(x,y):
        hits=[]
        for name,tree in trees:
            point,normal,face,distance=tree.ray_cast(Vector((x,-y,110)),Vector((0,0,-1)),120)
            if point is not None:hits.append((point.z,normal.z,name))
        return max(hits) if hits else None
    canopy=json.loads((ROOT/'scripts/game/new_island_canopy_v18.json').read_text())
    old=json.loads((ROOT/p['cliff_form_revision']['canopy_manifest']).read_text());controls=[];d=canopy['distribution']
    for row in old['placements']:
        x,y,z=row['location_m'];hit=ground(x,y);assert hit
        feet=[ground(x+a,y+b) for a,b in ((.3,0),(-.3,0),(0,.3),(0,-.3))];assert all(feet)
        relief=max(v[0] for v in feet)-min(v[0] for v in feet)
        assert hit[0]>=d['minimum_height_m'] and hit[1]>=d['minimum_normal_z'],dict(id=row['id'],location=row['location_m'],hit=hit,previous_ground=row['ground_z_m'],distribution=d)
        assert abs(hit[0]-row['ground_z_m'])<.0001 and relief<=d['maximum_root_relief_m'],row['id']
        controls.append(dict(id=row['id'],height_error_m=hit[0]-row['ground_z_m'],normal_z=hit[1],root_relief_m=relief))
    report=dict(result='CLIFF_FORM_SOURCE_AUDIT_PASS',source_sha256=manifest['source_sha256'],records=records,
        shared_coordinates=shared,maximum_shared_gap_m=max_join,plant_supports=controls,plant_count=len(controls),
        complete_arch_floor_and_seam_sectors_exact=True,dirty=bpy.data.is_dirty)
    assert not report['dirty'] and len(controls)==822
    target=out/'cliff-form-audit.json';assert not target.exists();target.write_text(json.dumps(report,indent=2)+'\n')
    return dict(result=report['result'],plants=len(controls),shared_coordinates=shared,maximum_shared_gap_m=max_join,
                changed_vertices=sum(r['changed_vertices'] for r in records),maximum_change_m=max(r['max_change_m'] for r in records))
