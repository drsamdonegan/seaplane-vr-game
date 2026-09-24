"""Historical rejected projection pilot; retained source uses author-source.py."""
from pathlib import Path
import bpy,numpy as np,json,runpy,os,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('cliff-topology-v011');S=P/'DriftwoodCove_CliffTopology.blend'

def run():
    assert Path(bpy.data.filepath).resolve()==S.resolve() and not bpy.data.is_dirty
    q=json.loads((H/'config.json').read_text());G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];F=runpy.run_path(str(H/'root-fit.py'));tree=BVHTree.FromObject(bpy.data.objects[q['terrain_object']],bpy.context.evaluated_depsgraph_get());records=[];started=time.monotonic()
    for i in q['pilot_ids']:
        o=bpy.data.objects[f'Island02_Tree_{i:04}'];old=o.data;before=arr(old.vertices,'co',3,np.float32);after,stats=F['fit'](before,o.matrix_world,tree,q)
        if stats['vertices_affected']:
            m=old.copy();m.name=f'RootContactPilot_{i:04}';stats.update(F['update_normals'](m,before,after,arr));o.data=m
        else:stats.update(changed_faces=0,new_degenerate_faces=0)
        M=np.asarray(o.matrix_world);ids=np.flatnonzero(before[:,2]<=q['full_contact_local_z_m']);world=after[ids]@M[:3,:3].T+M[:3,3];signed=[]
        for p in world:
            near,n,_,d=tree.find_nearest(Vector(p));signed.append((Vector(p)-near).dot(n))
        stats.update(id=i,source_mesh=old.name,base_vertices=len(ids),base_outside_2cm=sum(x>.02 for x in signed),max_signed_distance_m=max(signed),upper_vertices_exact=bool(np.array_equal(before[before[:,2]>=q['preserve_above_local_z_m']],after[before[:,2]>=q['preserve_above_local_z_m']])));records.append(stats)
        np.savez_compressed(H/f'pilot-{i:04}.npz',before=before[ids],after=after[ids])
    report=dict(result='ROOT_CONTACT_PILOT_APPLIED_UNSAVED',pid=os.getpid(),plants=records,elapsed=time.monotonic()-started,whole_goal_accepted=False);(H/'pilot-review.json').write_text(json.dumps(report,indent=2)+'\n');return report
