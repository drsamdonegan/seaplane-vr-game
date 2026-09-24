"""Adaptive conforming refinement at measured crossing faces, same sharp art field."""
from pathlib import Path
import bpy,numpy as np,json,runpy
H=Path(__file__).parent
def run():
    q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve();assert not (H/'candidate.npz').exists()
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];m=bpy.data.objects[q['object']].data;parent=arr(m.vertices,'co',3,np.float32)
    O=H.with_name('cliff-panel-v002');d=np.load(O/'candidate.npz');f=d['triangles'];base=np.concatenate([parent,((parent[d['split_edges'][:,0]].astype(float)+parent[d['split_edges'][:,1]])*.5).astype(np.float32)])
    check=json.loads((O/'geometry-check.json').read_text());hits=np.unique(check['proper_crossings']);selected=np.zeros(len(f),bool);selected[hits]=True
    locations=[dict(face=int(i),parent_face=int(d['parent_faces'][i]),centroid=d['vertices'][f[i]].mean(0).tolist()) for i in hits]
    for _ in range(2):selected=np.any(np.isin(f,np.unique(f[selected])),axis=1)
    assert np.all(d['material_indices'][selected]==0)
    rq=json.loads((O/'geometry-review.json').read_text())['refinement_config'];refined=runpy.run_path(str(H.with_name('shore-foot-v004')/'refine.py'))['prepare'](base,f,d['material_indices'],d['corner_uv'],d['normals'],selected,rq);info=refined.pop('info');refined['parent_faces']=d['parent_faces'][refined['parent_faces']]
    vv=refined['vertices'];ff=refined['triangles'];new,changed,report=runpy.run_path(str(H/'fracture-field.py'))['prepare'](vv,ff,refined['material_indices'],refined['normals'],np.load(O/'parent-envelope.npz'),np.load(O/'plant-roots.npz')['positions'],q)
    inherited=np.any((np.arange(len(vv))>=len(parent))[ff],axis=1)
    refined['reference_vertices']=vv;refined['vertices']=new;refined['affected_faces']=changed|refined['affected_faces']|inherited;np.savez_compressed(H/'candidate.npz',**refined)
    report.update(result='PANEL_ADAPTIVE_TEMPORARY_CANDIDATE',source_saved=False,native_accepted=False,parent_variant='cliff-panel-v002',measured_crossing_faces=locations,refinement=info,vertices=len(new),triangles=len(ff),affected_faces_including_refinement=int(refined['affected_faces'].sum()))
    (H/'geometry-review.json').write_text(json.dumps(report,indent=2)+'\n');return {k:v for k,v in report.items() if k!='measured_crossing_faces'}
