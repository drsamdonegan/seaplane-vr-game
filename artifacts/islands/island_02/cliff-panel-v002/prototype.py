"""Refine the sampled inner panel before applying its fracture field."""
from pathlib import Path
import bpy,numpy as np,json,runpy,time
H=Path(__file__).parent
def run():
    q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve();assert not (H/'candidate.npz').exists()
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];m=bpy.data.objects[q['object']].data
    v=arr(m.vertices,'co',3,np.float32);f=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3);roles=arr(m.polygons,'material_index',1,np.int32);normals=arr(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3);uv=arr(m.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2)
    p=np.load(H.with_name('cliff-panel-v001')/'candidate.npz');moved=np.any(p['vertices']!=v,axis=1)
    # Refinement only in the close viewed portion, above the protected foot and
    # outside the root-exclusion vertices; no unselected face is split or moved.
    selected=p['affected_faces']&np.all(moved[f],axis=1)&np.all(v[f,0]>36,axis=1)&np.all(v[f,2]>3.2,axis=1)&np.all(v[f,2]<34.8,axis=1)
    refinement=dict(feature_angle_degrees=70,boundary_fade_m=1.5,fairing_strength=0,maximum_fairing_m=.18,normal_clamp_degrees=8,axis_guard_m=35,turn_center_native_m=[0,161],turn_square_guard_m=34)
    refined=runpy.run_path(str(H.with_name('shore-foot-v004')/'refine.py'))['prepare'](v,f,roles,uv,normals,selected,refinement)
    refinement_report=refined.pop('info');vv=refined['vertices'];ff=refined['triangles'];rr=refined['material_indices'];nn=refined['normals']
    new,changed,report=runpy.run_path(str(H/'fracture-field.py'))['prepare'](vv,ff,rr,nn,np.load(H/'parent-envelope.npz'),np.load(H/'plant-roots.npz')['positions'],q)
    affected=refined['affected_faces']|changed
    refined['vertices']=new;refined['affected_faces']=affected;np.savez_compressed(H/'candidate.npz',**refined)
    report.update(result='PANEL_REFINED_TEMPORARY_CANDIDATE',source_saved=False,native_accepted=False,refinement=refinement_report,refinement_config=refinement,vertices=len(new),triangles=len(ff),affected_faces_including_refinement=int(affected.sum()))
    (H/'geometry-review.json').write_text(json.dumps(report,indent=2)+'\n');return report
