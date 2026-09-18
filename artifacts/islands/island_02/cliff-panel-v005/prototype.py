"""Re-evaluate the refined parent with continuous multiple-face blending."""
from pathlib import Path
import bpy,numpy as np,json,runpy
H=Path(__file__).parent
def run():
    q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve();assert not (H/'candidate.npz').exists()
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));parent=G['array'](bpy.data.objects[q['object']].data.vertices,'co',3,np.float32)
    O=H.with_name('cliff-panel-v002');d=dict(np.load(O/'candidate.npz'));base=np.concatenate([parent,((parent[d['split_edges'][:,0]].astype(float)+parent[d['split_edges'][:,1]])*.5).astype(np.float32)])
    new,changed,report=runpy.run_path(str(H/'fracture-field.py'))['prepare'](base,d['triangles'],d['material_indices'],d['normals'],np.load(O/'parent-envelope.npz'),np.load(O/'plant-roots.npz')['positions'],q)
    d['reference_vertices']=base;d['vertices']=new;d['affected_faces']|=changed;np.savez_compressed(H/'candidate.npz',**d)
    report.update(result='PANEL_CONTINUOUS_TEMPORARY_CANDIDATE',source_saved=False,native_accepted=False,parent_variant='cliff-panel-v002',vertices=len(new),triangles=len(d['triangles']),change='Replace discontinuous nearest-two plane blending by a normalized sum over every seed plane. Preserve the refined parent mesh and all other field parameters.')
    (H/'geometry-review.json').write_text(json.dumps(report,indent=2)+'\n');return report
