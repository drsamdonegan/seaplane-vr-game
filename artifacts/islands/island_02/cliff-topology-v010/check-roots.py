"""Compare exact retained base samples with both current parent and candidate."""
from pathlib import Path
import bpy,numpy as np,json,runpy,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def run():
    q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve();assert not (H/'root-review.json').exists()
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));snapshot=runpy.run_path(str(H.with_name('cliff-cage-v067')/'save-study.py'))['plant_snapshot'];now=snapshot(G['signature']);parent=json.loads((S.parent/'source-readback.json').read_text());historical=json.loads((H.with_name('cliff-cage-v067')/'source-readback.json').read_text());assert now==parent['plant_signatures']==historical['plant_signatures']
    samples=np.load(H.with_name('cliff-cage-v068')/'footprint-samples.npz');points=samples['points'];ids=samples['plant_ids'];d=np.load(H/'candidate.npz');started=time.monotonic();trees=[BVHTree.FromObject(bpy.data.objects[q['object']],bpy.context.evaluated_depsgraph_get()),BVHTree.FromPolygons([Vector(p) for p in d['vertices']],d['triangles'].tolist(),all_triangles=True)];gaps=[]
    for label,tree in zip(['parent9','topology10'],trees):
        values=[]
        for i,p in enumerate(points):
            hit=tree.ray_cast(Vector((p[0],p[1],110)),Vector((0,0,-1)),160)[0];values.append(float(p[2]-hit.z) if hit is not None else float('nan'))
            if i%50000==0:(H/'root-progress.json').write_text(json.dumps(dict(stage=label,samples_done=i,elapsed=time.monotonic()-started)))
        gaps.append(np.array(values))
    a,b=gaps;rows=[]
    for i in np.unique(ids):
        mask=ids==i;rows.append(dict(id=int(i),samples=int(mask.sum()),parent_maximum_gap_m=float(np.nanmax(a[mask])),candidate_maximum_gap_m=float(np.nanmax(b[mask])),maximum_change_m=float(np.nanmax(abs(a[mask]-b[mask]))),newly_exposed=bool(np.any(b[mask]>.02) and not np.any(a[mask]>.02))))
    np.savez_compressed(H/'root-comparison.npz',points=points,plant_ids=ids,parent_gap_m=a,candidate_gap_m=b)
    r=dict(result='PANEL_ROOT_COMPARISON',all822_poses_geometry_exact=True,points=len(points),missing_parent=int(np.isnan(a).sum()),missing_candidate=int(np.isnan(b).sum()),maximum_gap_change_m=float(np.nanmax(abs(a-b))),parent_exposed=sum(x['parent_maximum_gap_m']>.02 for x in rows),candidate_exposed=sum(x['candidate_maximum_gap_m']>.02 for x in rows),newly_exposed=[x['id'] for x in rows if x['newly_exposed']],rows=rows,scope='Same actual-base samples as source67/68, with plant signatures verified identical. Vertical support comparison only; inherited exposed roots are not declared solved.',elapsed=time.monotonic()-started)
    (H/'root-review.json').write_text(json.dumps(r,indent=2)+'\n');return {k:v for k,v in r.items() if k!='rows'}
