"""Read-only Blender MCP comparison of the visible hull and Unreal berth box."""
from pathlib import Path
import json,hashlib,os
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).absolute().parents[2]
OUT=ROOT/'gates/p3-berth-clearance/blender-survey-1'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    cfg=json.loads((ROOT/'scripts/game/mass_properties/profile.json').read_text(encoding='utf-8'))
    source=ROOT/cfg['source_blend']
    assert Path(bpy.data.filepath)==source and not bpy.data.is_dirty and len(bpy.data.objects)==86
    assert sha(source)==cfg['source_sha256']
    out=OUT/'result.json'; assert not out.exists()
    datum=np.array(json.loads((ROOT/cfg['datum_profile']).read_text(encoding='utf-8'))['traversal']['physics_reference']['origin_source_root_cm'])
    obj=bpy.data.objects['Hull'];assert not obj.modifiers and not obj.constraints
    obj.data.calc_loop_triangles()
    local=np.array([list(obj.matrix_world@v.co) for v in obj.data.vertices])-datum
    local[:,1]*=-1
    indices=np.array([list(t.vertices) for t in obj.data.loop_triangles])[:,[0,2,1]]
    old=ROOT/'docs/audits/2026-09-07-mass-flight/raw/gates/p3-mass-flight/blender-measure-1/Hull.json'
    old_mesh=json.loads(old.read_text(encoding='utf-8'))
    assert np.allclose(local*.01,old_mesh['vertices_body_m'],atol=1e-12,rtol=0)
    assert np.array_equal(indices,old_mesh['triangles'])
    observation=ROOT/'gates/mcp/p3-berth-clearance-step-null-3/result.json'
    raw=json.loads(observation.read_text(encoding='utf-8'))
    assert raw['result']=='OBSERVED' and raw['diagnostic_mode']=='step-null'
    pose=raw['final']['body'];x,y,z,w=pose['rotation_xyzw']
    rotation=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
        [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
        [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    world=local@rotation.T+np.array(pose['position_cm'])
    tree=BVHTree.FromPolygons(world.tolist(),indices.tolist(),all_triangles=True)
    step=raw['geometry_before']['boarding_step_vehicle']
    assert step['world']['rotation_xyzw']==[0,0,0,1] and step['world']['scale']==[1,1,1]
    bounds=np.array(step['local_bounds_cm'])+np.array(step['world']['position_cm'])
    rays=[]
    for py in np.linspace(bounds[0,1]+.1,bounds[1,1]-.1,15):
        for pz in np.linspace(bounds[0,2]+.1,bounds[1,2]-.1,9):
            point,normal,index,distance=tree.ray_cast(Vector((bounds[0,0]-100,py,pz)),Vector((1,0,0)),400)
            rays.append(dict(y_cm=float(py),z_cm=float(pz),hit_cm=list(point) if point else None,
                gap_beyond_step_end_cm=float(point.x-bounds[1,0]) if point else None))
    hits=[r['gap_beyond_step_end_cm'] for r in rays if r['hit_cm'] is not None]
    assert not bpy.data.is_dirty and sha(source)==cfg['source_sha256']
    report=dict(schema='berth-visible-hull-survey-v1',result='MEASURED',pid=os.getpid(),source_preserved=True,
        objects=86,source=cfg['source_blend'],source_sha256=sha(source),script_sha256=sha(__file__),
        observation_sha256=sha(observation),archived_hull_sha256=sha(old),archived_geometry_exact=True,
        step_world_bounds_cm=bounds.tolist(),rays=rays,ray_count=len(rays),hit_count=len(hits),
        min_sampled_hull_gap_cm=min(hits) if hits else None,max_sampled_hull_gap_cm=max(hits) if hits else None,
        note='Visible Hull only at the observed sleeping null pose. Rays sample the step side strip. This does not prove all-aircraft, swept, rocking or player-capsule clearance; it is not permission to disable production collision.',
        saved_mutation=False,acceptance_eligible=False)
    out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    return {k:v for k,v in report.items() if k!='rays'}
