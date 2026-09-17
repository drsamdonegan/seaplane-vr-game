"""Whole proposed exterior geometry and measured tree-support changes, no scene save."""
from pathlib import Path
import bpy,numpy as np,json,runpy,time,os,gc
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def write(n,d):(H/n).write_text(json.dumps(d,indent=2)+'\n')
def run(variant):
    assert variant in ['continuous','scanned','fine','fine-scanned','unprojected','unprojected-scanned'] and not bpy.data.is_dirty
    assert not (H/(variant+'-geometry-review.json')).exists();started=time.monotonic();d=np.load(H/(variant+'-exterior.npz'));v=d['vertices'];f=d['triangles']
    topology=runpy.run_path(str(H.with_name('cliff-cage-v055')/'grid-study-v2.py'))['topology'](f);areas=[]
    for coords in [v,v*np.array([100,-100,100],np.float32)]:
        p=coords[f].astype(float);areas.append(.5*np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1))
    tree=BVHTree.FromPolygons([Vector(p) for p in v],f.tolist(),all_triangles=True);plants=json.loads((H.with_name('canopy-v026')/'manifest.json').read_text())['placements'];criteria=json.loads((H.with_name('canopy-v026')/'authoring-config.json').read_text())['distribution'];roots=[]
    def ground(x,y):
        p,n,face,dist=tree.ray_cast(Vector((x,-y,110)),Vector((0,0,-1)),150)
        return (p.z,n.z) if p is not None else None
    for plant in plants:
        x,y,z=plant['location_m'];hit=ground(x,y);feet=[ground(x+a,y+b) for a,b in [(0.3,0),(-0.3,0),(0,.3),(0,-.3)]];relief=max(p[0] for p in feet)-min(p[0] for p in feet) if all(feet) else None
        supported=bool(hit and all(feet) and hit[0]>=criteria['minimum_height_m'] and hit[1]>=criteria['minimum_normal_z'] and relief<=criteria['maximum_root_relief_m'])
        roots.append(dict(id=plant['id'],hit=hit,relief_m=relief,supports_same_xy=supported,ground_change_m=hit[0]-plant['ground_z_m'] if hit else None,proposed_z_m=hit[0]-criteria['root_sink_m'] if hit else None))
    write(variant+'-root-diagnosis.json',dict(result='CONTINUOUS66_SUPPORT_CHANGE_DIAGNOSIS',roots=roots,scope='Measured proposed terrain only. Existing plants have NOT been moved; a proposed supporting height does not qualify current root placement.'))
    del tree;gc.collect();write(variant+'-check-progress.json',dict(pid=os.getpid(),stage='finite_intersection_screen',topology=topology,elapsed=time.monotonic()-started))
    hits,tested=runpy.run_path(str(H.with_name('cliff-cage-v052')/'collision-refine.py'))['screen'](v,f)
    geometric=not hits and not topology['not_two'] and not topology['bad_winding'] and areas[0].min()>1e-10 and areas[1].min()>0
    result=dict(result='CONTINUOUS66_GEOMETRY_PASS_PENDING_SUPPORT_AND_SCOPE' if geometric else 'CONTINUOUS66_GEOMETRY_REJECTED',variant=variant,pid=os.getpid(),vertices=len(v),triangles=len(f),topology=topology,minimum_source_area_m2=float(areas[0].min()),minimum_native_area_cm2=float(areas[1].min()),source_precision_failures=np.flatnonzero(areas[0]<=1e-10).tolist(),native_collapsed_faces=np.flatnonzero(areas[1]<=0).tolist(),proper_intersections=hits,nonadjacent_pairs_tested=tested,root_count=len(roots),same_xy_supported=sum(r['supports_same_xy'] for r in roots),roots_needing_z_change=sum(r['ground_change_m'] is not None and abs(r['ground_change_m'])>=.0001 for r in roots),maximum_absolute_ground_change_m=max(abs(r['ground_change_m']) for r in roots if r['ground_change_m'] is not None),source63_clean=not bpy.data.is_dirty,source_saved=False,native_accepted=False,elapsed=time.monotonic()-started,scope='Whole continuous source exterior finite proper-crossing screen, precision, topology and measured support changes. Current roots, arch/routes/shore, source/native contacts, materials/UVs/normals/performance remain unqualified.')
    write(variant+'-geometry-review.json',result);return {k:value for k,value in result.items() if k not in ['proper_intersections','source_precision_failures','native_collapsed_faces']}|dict(crossing_count=len(hits),precision_failures=len(result['source_precision_failures']),native_collapses=len(result['native_collapsed_faces']))
