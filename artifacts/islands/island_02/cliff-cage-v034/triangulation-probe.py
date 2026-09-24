"""Read-only Blender MCP feasibility probe; source datablocks remain unchanged."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib
H=Path(__file__).parent;P=H.with_name('cliff-cage-v029');S=H.with_name('cliff-cage-v033')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    q=json.loads((H/'config.json').read_text());source=P/q['candidate'];assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and sha(source)==q['immediate_parent_sha256']
    with np.load(P/'SM_Island02_Sector_04.npz') as p:d={k:p[k] for k in p.files}
    with np.load(S/'SM_Island02_Sector_04.npz') as p:v=p['blender_vertices_m'];assert np.array_equal(p['triangles'],d['triangles'])
    assert sha(H/'surface-field.py')==sha(S/'surface-field.py')
    field=runpy.run_path(str(H/'surface-field.py'));_,weight=field['field'](q,np.c_[-v[:,1],v[:,2]].astype(float))
    # Only vertices actually changed by33 are eligible. Exterior/cap faces remain fixed.
    weight[~np.any(v!=d['blender_vertices_m'],axis=1)]=0
    f,uv,r=runpy.run_path(str(H/'triangulate-field.py'))['retessellate'](d,v,weight)
    out=H/'triangulation-probe.npz';assert not out.exists();np.savez_compressed(out,triangles=f,uv=uv)
    r.update(result='READ_ONLY_TRIANGULATION_PROBED',source_sha256=sha(source),field_sha256=sha(H/'surface-field.py'),positions_sha256=sha(S/'SM_Island02_Sector_04.npz'),script_sha256=sha(H/'triangulate-field.py'),cache_sha256=sha(out),source_unchanged=not bpy.data.is_dirty)
    (H/'triangulation-probe.json').write_text(json.dumps(r,indent=2)+'\n')
    return {k:v for k,v in r.items() if k not in ('records','skipped','changed_face_ids')}|dict(skipped_count=len(r['skipped']),skip_examples=r['skipped'][:5])
