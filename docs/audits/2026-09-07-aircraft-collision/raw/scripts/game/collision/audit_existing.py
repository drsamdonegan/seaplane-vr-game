"""Read-only Blender MCP audit of existing traversal UCX as a physics candidate."""
from pathlib import Path
import hashlib, json, os
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).absolute().parents[3]

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    cfg = json.loads((Path(__file__).parent/'profile.json').read_text(encoding='utf-8'))
    source = ROOT/cfg['source_blend']
    assert Path(bpy.data.filepath) == source and not bpy.data.is_dirty
    assert sha(source) == cfg['source_sha256'] and len(bpy.data.objects) == 86
    expected_path = ROOT/'scripts/game/aircraft_profiles/s21_boarding_traversal_v1.json'
    expected = json.loads(expected_path.read_text(encoding='utf-8'))
    datum = np.array(json.loads((ROOT/cfg['datum_profile']).read_text(encoding='utf-8'))['traversal']['physics_reference']['origin_source_root_cm'])
    def mesh(obj):
        obj.data.calc_loop_triangles()
        pts = np.array([list(obj.matrix_world@v.co) for v in obj.data.vertices])-datum
        pts[:,1] *= -1
        tris = np.array([list(t.vertices) for t in obj.data.loop_triangles])[:,[0,2,1]]
        return pts, tris
    parts = {}
    for name in cfg['parts'] + ['Windscreen', 'Propeller']:
        obj = bpy.data.objects.get(name)
        if obj and obj.type == 'MESH':
            pts, tris = mesh(obj)
            parts[name] = BVHTree.FromPolygons(pts.tolist(), tris.tolist(), all_triangles=True)
    observation_path = ROOT/'gates/mcp/p3-berth-clearance-step-null-3/result.json'
    observation = json.loads(observation_path.read_text(encoding='utf-8'))
    pose = observation['final']['body']; x,y,z,w = pose['rotation_xyzw']
    rotation = np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
        [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
        [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    step = observation['geometry_before']['boarding_step_vehicle']
    bounds = np.array(step['local_bounds_cm'])+np.array(step['world']['position_cm'])
    rows, trees = [], []
    for target in expected['ucx']:
        obj = bpy.data.objects[target['name']]; pts,tris = mesh(obj)
        reference = np.array(target['vertices_cm'])
        distances = np.linalg.norm(pts[:,None,:]-reference[None,:,:],axis=2)
        pin_error = float(max(distances.min(axis=0).max(),distances.min(axis=1).max()))
        assert len(pts) == len(reference) and pin_error <= .005
        samples = np.concatenate([pts, pts[tris].mean(axis=1)],axis=0)
        fit = {}
        for name,tree in parts.items():
            values = [float(tree.find_nearest(Vector(p))[3]) for p in samples]
            fit[name] = {'max_sample_distance_cm': max(values), 'mean_sample_distance_cm': float(np.mean(values))}
        best = min(fit,key=lambda name:fit[name]['mean_sample_distance_cm'])
        world = pts@rotation.T+np.array(pose['position_cm'])
        trees.append((target['name'], BVHTree.FromPolygons(world.tolist(),tris.tolist(),all_triangles=True)))
        rows.append({'name':target['name'],'vertices':len(pts),'triangles':len(tris),
            'pin_max_error_cm':pin_error,'bounds_cm':[pts.min(axis=0).tolist(),pts.max(axis=0).tolist()],
            'nearest_visible_part':best,'sampled_fit':fit[best], 'all_parts_fit':fit})
    rays = []
    for py in np.linspace(bounds[0,1]+.1,bounds[1,1]-.1,15):
        for pz in np.linspace(bounds[0,2]+.1,bounds[1,2]-.1,9):
            hits = []
            for name,tree in trees:
                point,normal,index,distance = tree.ray_cast(Vector((bounds[0,0]-100,py,pz)),Vector((1,0,0)),400)
                if point is not None: hits.append({'piece':name,'x_cm':float(point.x),'gap_cm':float(point.x-bounds[1,0])})
            hits.sort(key=lambda h:h['x_cm'])
            rays.append({'y_cm':float(py),'z_cm':float(pz),'hits':hits})
    hits = [row['hits'][0]['gap_cm'] for row in rays if row['hits']]
    assert not bpy.data.is_dirty and sha(source) == cfg['source_sha256']
    report = {'schema':'existing-aircraft-ucx-survey-v1','result':'MEASURED','pid':os.getpid(),
        'source_sha256':sha(source),'script_sha256':sha(__file__),'expectations_sha256':sha(expected_path),
        'observation_sha256':sha(observation_path),'source_preserved':True,'objects':86,
        'ucx_count':len(rows),'pieces':rows,'step_bounds_cm':bounds.tolist(),'rays':rays,
        'sampled_step_min_gap_cm':min(hits) if hits else None,'sampled_step_max_gap_cm':max(hits) if hits else None,
        'ray_count':len(rays),'hit_count':len(hits),'acceptance_eligible':False,
        'limitations':'Source-only sampled distances include internal decomposition cut faces. Not exterior Hausdorff error, closed-volume overlap, swept clearance, native physics suitability or product acceptance.'}
    out = ROOT/'gates/p3-aircraft-collision/existing-audit-1.json'
    assert not out.exists()
    out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    return {k:v for k,v in report.items() if k not in ('pieces','rays')}
