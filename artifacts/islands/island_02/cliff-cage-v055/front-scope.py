"""Keep the deformation on its disjoint front surface, preserving adjoining sectors."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
H=Path(__file__).parent;S=H.with_name('cliff-cage-v053')
def run():
    source=S/'DriftwoodCove_CliffCage.blend';q=json.loads((H/'config.json').read_text());assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and hashlib.sha256(source.read_bytes()).hexdigest()==q['source_sha256'];assert not (H/'front-scope.json').exists()
    data=np.load(H/'scan-union.npz');d={k:data[k] for k in data.files};v=d['vertices'];ref=d['reference_vertices'];f=d['triangles'];moving=np.any(v!=ref,axis=1);front=ref[:,0]<65;low=moving&front;back=moving&~front;mixed=np.any(low[f],axis=1)&np.any(back[f],axis=1)
    assert not mixed.any(),'A hard front-surface selection would cross an actively deformed face'
    assert low.any() and back.any();separation=float(ref[back,0].min()-ref[low,0].max());assert separation>5
    v=v.copy();v[~front]=ref[~front];assert np.array_equal(v[~front],ref[~front]);d['vertices']=v
    np.savez_compressed(H/'front-union.npz',**d)
    result=dict(result='FRONT_SURFACE_SUPPORT_SEPARATION_PASS',front_changed_vertices=int(low.sum()),back_vertices_restored=int(back.sum()),mixed_deformed_triangles=int(mixed.sum()),front_max_x_m=float(ref[low,0].max()),back_min_x_m=float(ref[back,0].min()),surface_separation_m=separation,hard_boundary_x_m=65,source53_clean=not bpy.data.is_dirty,scope='No triangle joins moving front and back supports. Zero-displacement perimeter separates their surface patches. Front field remains the same conforming PL warp; back and adjoining external caps are restored before conditioning. Full saved external-join verification remains mandatory.')
    (H/'front-scope.json').write_text(json.dumps(result,indent=2)+'\n');return result
