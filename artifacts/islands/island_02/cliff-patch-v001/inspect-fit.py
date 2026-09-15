from pathlib import Path
import bpy,json,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
OUT=Path(__file__).parent
def run():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==(OUT/'DriftwoodCove_CliffPatchContext.blend').resolve()
    wall=bpy.data.objects['SM_Island02_Sector_08'];patch=bpy.data.objects['SM_Island02_CliffFootPatch_A']
    tree=BVHTree.FromObject(wall,bpy.context.evaluated_depsgraph_get())
    vertices=np.array([tuple(v.co) for v in patch.data.vertices]);records=[]
    for f in patch.data.polygons:
        if not f.use_smooth:
            centre=np.mean(vertices[list(f.vertices)],axis=0)
            hit,normal,index,dist=tree.ray_cast(Vector((centre[0],-200,centre[2])),Vector((0,-1,0)),80)
            records.append(dict(face=f.index,centre=centre.tolist(),wall_y=float(hit.y) if hit else None,exposure_m=float(centre[1]-hit.y) if hit else None))
    exposed=[r for r in records if r['exposure_m'] is None or r['exposure_m']>0.005]
    cap_ids=sorted({v for f in patch.data.polygons if not f.use_smooth for v in f.vertices});vertex_records=[]
    for index in cap_ids:
        point=vertices[index];hit,normal,face,dist=tree.ray_cast(Vector((point[0],-200,point[2])),Vector((0,-1,0)),80)
        vertex_records.append(dict(vertex=index,exposure_m=float(point[1]-hit.y) if hit else None))
    exposed_vertices=[r for r in vertex_records if r['exposure_m'] is None or r['exposure_m']>0.005]
    report=dict(result='PATCH_CAP_FIT_INSPECTION',caps=len(records),exposed_caps=len(exposed),maximum_exposure_m=max(r['exposure_m'] for r in records if r['exposure_m'] is not None),cap_vertices=len(cap_ids),exposed_cap_vertices=len(exposed_vertices),maximum_vertex_exposure_m=max(r['exposure_m'] for r in vertex_records if r['exposure_m'] is not None),examples=sorted(exposed,key=lambda r:r['exposure_m'] or 0,reverse=True)[:12])
    target=OUT/'cap-fit-full.json';assert not target.exists()
    target.write_text(json.dumps(dict(summary=report,records=records,vertices=vertex_records),indent=2)+'\n')
    return report
