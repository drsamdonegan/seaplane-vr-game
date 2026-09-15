"""Blender MCP: save exact qualified natural plants with complete V34 terrain."""
from pathlib import Path
import hashlib,importlib.util,json,math
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=ROOT/'artifacts/islands/island_02/canopy-v025'
TERRAIN=ROOT/'artifacts/islands/island_02/massing-v034'
spec=importlib.util.spec_from_file_location('qualified_source_signature',TERRAIN/'author-qualified-source.py')
G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
sha=G.sha

def snapshot():
    meshes={};objects={}
    for o in bpy.data.objects:
        if o.data.name not in meshes:
            s=G.signature(o);s.pop('matrix');meshes[o.data.name]=s
        objects[o.name]=dict(geometry=meshes[o.data.name],matrix=[list(r) for r in o.matrix_world],
                            placement_id=o.get('island02_placement_id'),native_prototype=o.get('native_prototype'))
    return json.loads(json.dumps(objects))

def run():
    p=json.loads((OUT/'authoring-config.json').read_text());q=p['reprojection'];source=ROOT/q['qualified_source'];target=OUT/p['blend_name']
    terrain_manifest=json.loads((TERRAIN/'manifest.json').read_text())
    assert not target.exists() and not (OUT/'manifest.json').exists()
    assert Path(bpy.data.filepath).resolve()==Path(terrain_manifest['source']).resolve() and not bpy.data.is_dirty
    assert sha(Path(bpy.data.filepath))==p['terrain_sha256']==terrain_manifest['source_sha256']
    assert sha(source)==q['qualified_source_sha256'] and sha(ROOT/q['placements_manifest'])==q['placements_sha256']
    plants=json.loads((ROOT/q['placements_manifest']).read_text())
    assert plants['count']==822
    assert len(q['changed_placement_ids'])==703
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and len(bpy.data.objects)==840
    before=snapshot()
    for name in G.NAMES:bpy.data.objects[name].data.name=name
    expected=json.loads((TERRAIN/'source-readback.json').read_text())['signatures']
    assert {name:json.loads(json.dumps(G.signature(bpy.data.objects[name]))) for name in G.NAMES}==expected
    assert snapshot()==before
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and snapshot()==before and len(bpy.data.objects)==840
    terrain=[(name,BVHTree.FromObject(bpy.data.objects[name],bpy.context.evaluated_depsgraph_get())) for name in G.NAMES]
    def ground(x,y):
        hits=[]
        for name,bvh in terrain:
            hit,normal,face,d=bvh.ray_cast(Vector((x,-y,110)),Vector((0,0,-1)),120)
            if hit is not None:hits.append((hit.z,normal.z,name))
        return max(hits) if hits else None
    controls=[];d=p['distribution']
    for row in plants['placements']:
        obj=bpy.data.objects[f"Island02_Tree_{row['id']:04d}"];x,y,z=row['location_m']
        assert max(abs(obj.location[a]-[x,-y,z][a]) for a in range(3))<.0001
        assert abs(obj.rotation_euler.z+math.radians(row['yaw_deg']))<1e-6
        assert max(abs(obj.scale[a]-row['scale'][a]) for a in range(3))<1e-6
        hit=ground(x,y);feet=[ground(x+dx,y+dy) for dx,dy in ((.3,0),(-.3,0),(0,.3),(0,-.3))]
        assert hit and all(feet)
        relief=max(a[0] for a in feet)-min(a[0] for a in feet)
        assert hit[0]>=d['minimum_height_m'] and hit[1]>=d['minimum_normal_z']
        assert abs(hit[0]-row['ground_z_m'])<.0001 and abs(hit[0]-z-d['root_sink_m'])<.0001
        assert relief<=d['maximum_root_relief_m'] and hit[2]==row['ground_mesh']
        assert not any(all(row['bounds_m'][0][a]<=r['high'][a] and row['bounds_m'][1][a]>=r['low'][a] for a in range(3)) for r in p['protected_prisms_m'])
        controls.append(dict(id=row['id'],height_error_m=hit[0]-row['ground_z_m'],normal_z=hit[1],root_relief_m=relief,mesh=hit[2]))
    rows=plants['placements']
    # Crown overlap is qualified deliberately in V2; keep the original scatter
    # metric as a reported diagnostic, while root support and protected prisms remain gates.
    spacing=[]
    for i,a in enumerate(rows):
        for b in rows[i+1:]:
            required=d['spacing_factor']*(a['radius_m']+b['radius_m'])
            distance=math.dist(a['location_m'][:2],b['location_m'][:2])
            if distance+1e-6<required:spacing.append(dict(ids=[a['id'],b['id']],distance_m=distance,scatter_required_m=required))
    assert len(spacing)==p['qualified_crown_overlap']['pairs_below_original_scatter_metric']
    prior=json.loads((ROOT/'artifacts/islands/island_02/canopy-v024/manifest.json').read_text())
    moves=set(q['changed_placement_ids'])
    for old,new in zip(prior['placements'],rows):
        assert old['id']==new['id']
        if old['id'] not in moves:assert old==new
        else:assert all(old[k]==new[k] for k in old if k not in ('location_m','ground_z_m','ground_mesh','root_relief_m','bounds_m','scale','radius_m'))
    report=dict(prior)
    report.update(source=str(target),source_sha256=sha(target),config_sha256=sha(OUT/'authoring-config.json'),terrain_sha256=p['terrain_sha256'],
                  author_sha256=sha(Path(__file__)),placements=rows,scope=p['intent'],previous_source_sha256=q['previous_source_sha256'],
                  reprojection_source_sha256=q['qualified_source_sha256'],qualified_plant_manifest_sha256=q['placements_sha256'],changed_placement_ids=q['changed_placement_ids'])
    assert report['counts']==plants['counts'] and report['count']==len(rows)==822
    G.write(OUT/'source-readback.json',dict(result='FULL_CANOPY_SAVE_REOPEN_EXACT',source_sha256=sha(target),
        qualified_source_sha256=q['qualified_source_sha256'],terrain_sha256=p['terrain_sha256'],object_count=840,
        exact_qualified_object_signatures=before,ground_controls=controls,declared_moves=len(moves),
        geometry_uv_sharp_corner_normals_and_poses_exact=True,all_roots_pass=True,protected_prisms_pass=True,original_scatter_metric_exceptions=spacing,qualified_crown_overlap=p['qualified_crown_overlap']))
    G.write(OUT/'manifest.json',report)
    assert not bpy.data.is_dirty and sha(source)==q['qualified_source_sha256']
    return dict(result=report['result'],source_sha256=report['source_sha256'],objects=840,plants=822,declared_moves=len(moves),
                exact_qualified_geometry_and_poses=True,all822_roots_pass=True)
