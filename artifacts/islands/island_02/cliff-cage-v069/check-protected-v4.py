"""Read-only finite geometry screen and all retained full-base samples on candidate69v3."""
from pathlib import Path
import bpy,numpy as np,json,runpy,time,os,gc,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;O=H/'protected-v4';S=H.with_name('cliff-cage-v067')/'DriftwoodCove_ContinuousStudy.blend'
def write(n,r):(O/n).write_text(json.dumps(r,indent=2)+'\n')
def run():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve()
    assert not (O/'geometry-review.json').exists();start=time.monotonic()
    q=json.loads((O/'config.json').read_text());d=np.load(O/'candidate.npz');v=d['vertices'];f=d['triangles']
    with S.open('rb') as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==q['source_sha256']
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'))
    snap=runpy.run_path(str(S.parent/'save-study.py'))['plant_snapshot'](G['signature'])
    assert snap==json.loads((S.parent/'source-readback.json').read_text())['plant_signatures']
    topo=runpy.run_path(str(H.with_name('cliff-cage-v055')/'grid-study-v2.py'))['topology'](f)
    areas=[]
    for coords in [v,v*np.array([100,-100,100],np.float32)]:
        p=coords[f].astype(float);areas.append(.5*np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1))
    del p;gc.collect();write('check-progress.json',dict(stage='proper_triangle_crossing_screen',pid=os.getpid(),topology=topo,elapsed=time.monotonic()-start))
    hits,tested=runpy.run_path(str(H.with_name('cliff-cage-v052')/'collision-refine.py'))['screen'](v,f)
    write('check-progress.json',dict(stage='full_retained_root_footprints',pid=os.getpid(),crossings=len(hits),elapsed=time.monotonic()-start))
    # These are the exact actual-base cross sections and lower vertices on saved67.
    # Plants are unchanged, so all338601 world sample coordinates transfer exactly.
    prior=np.load(H.with_name('cliff-cage-v068')/'footprint-samples.npz');points=prior['points'];ids=prior['plant_ids'];old=prior['gap_m']
    tree=BVHTree.FromPolygons([Vector(p) for p in v],f.tolist(),all_triangles=True);gaps=[];missing=[]
    for i,p in enumerate(points):
        hit=tree.ray_cast(Vector((p[0],p[1],110)),Vector((0,0,-1)),160)[0]
        if hit is None:missing.append(i);gaps.append(float('nan'))
        else:gaps.append(float(p[2]-hit.z))
    gaps=np.asarray(gaps);rows=[]
    for id in np.unique(ids):
        mask=ids==id;now=gaps[mask];previous=old[mask]
        rows.append(dict(id=int(id),sample_count=int(mask.sum()),maximum_gap_m=float(np.nanmax(now)),previous_maximum_gap_m=float(previous.max()),maximum_absolute_gap_change_m=float(np.nanmax(abs(now-previous))),exposed=bool(np.any(now>.02)),previous_exposed=bool(np.any(previous>.02))))
    np.savez_compressed(O/'footprint-comparison.npz',points=points,plant_ids=ids,gap_m=gaps,previous_gap_m=old)
    write('footprint-review.json',dict(result='PROTECTED69V4_FULL_RETAINED_BASE_COMPARISON',rows=rows,missing_sample_indices=missing,all822_poses_exact=True,sample_count=len(points),previous_exposed=sum(r['previous_exposed'] for r in rows),now_exposed=sum(r['exposed'] for r in rows),newly_exposed=[r['id'] for r in rows if r['exposed'] and not r['previous_exposed']],now_embedded=[r['id'] for r in rows if not r['exposed'] and r['previous_exposed']],maximum_gap_m=float(np.nanmax(gaps)),maximum_absolute_gap_change_m=float(np.nanmax(abs(gaps-old))),scope='Full original actual-base sample set; 2cm diagnostic threshold unchanged. No relocation applied; this does not replace route, collision or original five-probe criteria.'))
    good=not hits and not topo['not_two'] and not topo['bad_winding'] and areas[0].min()>1e-10 and areas[1].min()>0
    r=dict(result='PROTECTED69V4_FINITE_GEOMETRY_PASS' if good else 'PROTECTED69V4_GEOMETRY_REJECTED',vertices=len(v),triangles=len(f),topology=topo,minimum_source_area_m2=float(areas[0].min()),minimum_native_area_cm2=float(areas[1].min()),source_precision_failures=np.flatnonzero(areas[0]<=1e-10).tolist(),native_collapsed_faces=np.flatnonzero(areas[1]<=0).tolist(),proper_intersections=hits,nonadjacent_pairs_tested=tested,root_sample_count=len(points),root_missing=len(missing),root_now_exposed=sum(r['exposed'] for r in rows),all822_poses_exact=True,source67_clean=not bpy.data.is_dirty,source_saved=False,native_accepted=False,elapsed=time.monotonic()-start,scope='Finite nonadjacent proper edge/triangle crossings excluding shared-vertex/coplanar containment; not an exhaustive global guarantee. Materials/UVs/normals/routes/native collision/motion/performance unqualified.')
    write('geometry-review.json',r)
    return {k:x for k,x in r.items() if k not in ['proper_intersections','source_precision_failures','native_collapsed_faces']}|dict(crossings=len(hits),precision_failures=len(r['source_precision_failures']),native_collapses=len(r['native_collapsed_faces']))
