from pathlib import Path
import bpy,numpy as np,json,runpy,os,time
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('cliff-topology-v011');S=P/'DriftwoodCove_CliffTopology.blend'

def run():
    assert Path(bpy.data.filepath).resolve()==S.resolve()
    q=json.loads((H/'config.json').read_text());G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];F=runpy.run_path(str(H/'smooth-fit.py'));tree=BVHTree.FromObject(bpy.data.objects[q['terrain_object']],bpy.context.evaluated_depsgraph_get());records=[];started=time.monotonic();samples=np.load(H.with_name('cliff-cage-v068')/'footprint-samples.npz')
    for i in q['pilot_ids']:
        o=bpy.data.objects[f'Island02_Tree_{i:04}'];old=o.data;assert not old.name.startswith('RootContact');v=arr(old.vertices,'co',3,np.float32);M=np.asarray(o.matrix_world);world=samples['points'][samples['plant_ids']==i];local=(world-M[:3,3])@np.linalg.inv(M[:3,:3]).T
        stats=F['choose'](v,local,M,tree);assert not stats.get('rejected'),(i,stats)
        after=F['deform'](v,stats['shrink'],stats['depth_local_m']);changed=np.linalg.norm(after-v,axis=1)>1e-7
        if changed.any():
            m=old.copy();m.name=f'RootContactSmooth_{i:04}';loops=arr(m.loops,'vertex_index',1,np.int32);normal=F['normals'](v,loops,arr(m.corner_normals,'vector',3,np.float32),stats['shrink'],stats['depth_local_m']);m.vertices.foreach_set('co',after.ravel());m.update();m.normals_split_custom_set(normal.tolist());o.data=m
        old.calc_loop_triangles();f=arr(old.loop_triangles,'vertices',3,np.int32);area=lambda x:np.linalg.norm(np.cross(x[f[:,1]]-x[f[:,0]],x[f[:,2]]-x[f[:,0]]),axis=1);a=area(v);b=area(after)
        stats.update(id=i,source_mesh=old.name,base_samples=len(local),changed_vertices=int(changed.sum()),new_degenerate_faces=int(((a>1e-10)&(b<=1e-10)).sum()),upper_vertices_exact=bool(np.array_equal(v[v[:,2]>=.65],after[v[:,2]>=.65])));records.append(stats)
    report=dict(result='SMOOTH_ROOT_PILOT_APPLIED_UNSAVED',pid=os.getpid(),plants=records,elapsed=time.monotonic()-started);(H/'pilot-review.json').write_text(json.dumps(report,indent=2)+'\n');(H/'smooth-pilot-review.json').write_text(json.dumps(report,indent=2)+'\n');return report
