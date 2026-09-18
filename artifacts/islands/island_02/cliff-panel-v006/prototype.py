"""Transport two small measured folded features coherently within the sculpted panel."""
from pathlib import Path
import bpy,numpy as np,json
H=Path(__file__).parent
def run():
    q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve();assert not (H/'candidate.npz').exists()
    d=dict(np.load(H.with_name('cliff-panel-v005')/'candidate.npz'));base=d['reference_vertices'];old=d['vertices'];v=old.astype(float);delta=old.astype(float)-base;moved=np.any(delta!=0,axis=1);records=[]
    for center,inner,outer in [([44.4,-217.1,25.78],1.2,3.5),([44.15,-216.85,17.5],.8,3)]:
        center=np.array(center);dist=np.linalg.norm(base-center,axis=1);near=np.argmin(dist);translation=delta[near];t=np.clip((outer-dist)/(outer-inner),0,1);weight=t*t*(3-2*t);weight[~moved]=0
        v+=(base+translation-v)*weight[:,None]
        records.append(dict(center_source_m=center.tolist(),inner_radius_m=inner,outer_radius_m=outer,translation_m=translation.tolist(),core_vertices=int(((dist<=inner)&moved).sum()),intent='Keep the measured small folded feature intact through locally rigid transport, blended into the same continuous panel sculpt.'))
    new=v.astype(np.float32);assert np.array_equal(new[~moved],base[~moved]);assert np.array_equal(new[:,2],base[:,2]);assert np.array_equal(new[base[:,2]<=3],base[base[:,2]<=3]);d['vertices']=new;np.savez_compressed(H/'candidate.npz',**d)
    r=dict(result='PANEL_FEATURE_TRANSPORT_TEMPORARY',source_saved=False,native_accepted=False,parent_variant='cliff-panel-v005',vertices=len(new),triangles=len(d['triangles']),feature_transport=records,modified_vertices=int(np.any(new!=old,axis=1).sum()),maximum_change_from_v005_m=float(np.linalg.norm(new-old,axis=1).max()),z_exact=True,below3m_exact=True,originally_unmoved_vertices_exact=True)
    (H/'geometry-review.json').write_text(json.dumps(r,indent=2)+'\n');return r
