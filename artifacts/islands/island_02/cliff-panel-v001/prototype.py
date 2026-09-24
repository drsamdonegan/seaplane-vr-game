"""Build a temporary connected-panel candidate through Blender MCP, restore parent."""
from pathlib import Path
import bpy,numpy as np,json,runpy,time,traceback
H=Path(__file__).parent
def run():
    q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve();assert not (H/'candidate.npz').exists()
    assert json.loads((H/'source-inspection.json').read_text())['terrain_exact']
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];m=bpy.data.objects[q['object']].data;v=arr(m.vertices,'co',3,np.float32);f=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3);roles=arr(m.polygons,'material_index',1,np.int32);normals=arr(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3)
    new,affected,report=runpy.run_path(str(H/'fracture-field.py'))['prepare'](v,f,roles,normals,np.load(H/'parent-envelope.npz'),np.load(H/'plant-roots.npz')['positions'],q)
    np.savez_compressed(H/'candidate.npz',vertices=new,triangles=f,material_indices=roles,affected_faces=affected)
    report.update(result='PANEL_TEMPORARY_CANDIDATE',source_saved=False,native_accepted=False)
    (H/'geometry-review.json').write_text(json.dumps(report,indent=2)+'\n');return report
