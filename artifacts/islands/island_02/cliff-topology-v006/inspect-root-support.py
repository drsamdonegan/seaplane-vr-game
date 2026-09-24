from pathlib import Path
import bpy,numpy as np,json,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def run():
    q=json.loads((H/'config.json').read_text());assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==(H.parent/q['parent_source']).resolve();start=time.monotonic()
    samples=np.load(H.with_name('cliff-cage-v068')/'footprint-samples.npz');points=samples['points'];ids=samples['plant_ids'];d=np.load(H/'inspection.npz');f=d['triangles'];selected=np.load(H/'selected-patch.npz')['selected'];tree=BVHTree.FromObject(bpy.data.objects[q['object']],bpy.context.evaluated_depsgraph_get());hit_ids=[]
    for p in points:
        hit,normal,index,distance=tree.ray_cast(Vector((p[0],p[1],110)),Vector((0,0,-1)),160);assert hit is not None;hit_ids.append(index)
    hit_ids=np.array(hit_ids,np.int32);support=np.unique(hit_ids);changed=selected[hit_ids];protect=np.unique(f[support]);np.savez_compressed(H/'root-support-faces.npz',hit_face_ids=hit_ids,protected_vertices=protect)
    r=dict(result='ACTUAL_BASE_SUPPORT_FACES_INSPECTED',samples=len(points),support_faces=len(support),protected_vertices=len(protect),samples_on_selected_faces=int(changed.sum()),plants_on_selected_faces=np.unique(ids[changed]).tolist(),selected_support_faces=int(selected[support].sum()),elapsed=time.monotonic()-start,source_mutated=False);(H/'root-support-inspection.json').write_text(json.dumps(r,indent=2)+'\n');return r
