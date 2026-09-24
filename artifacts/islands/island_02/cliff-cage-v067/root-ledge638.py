"""Local bedrock footholds, using bounded monotone vertical compression fields."""
from pathlib import Path
import numpy as np,bpy,json,time,os
H=Path(__file__).parent
def ramp(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
def run():
    assert not bpy.data.is_dirty and not (H/'rooted2-exterior.npz').exists();t=time.monotonic();q=json.loads((H/'root-ledge638-config.json').read_text());d=np.load(H/'rooted-exterior.npz');ref=d['vertices'];f=d['triangles'];v=ref.copy()
    diagnosis=json.loads((H/'rooted-root-diagnosis.json').read_text())['roots'];plants=json.loads((H.with_name('canopy-v026')/'manifest.json').read_text())['placements'];criteria=json.loads((H.with_name('canopy-v026')/'authoring-config.json').read_text())['distribution'];rows=[]
    for row in diagnosis:
        if row['supports_same_xy']:continue
        p=plants[row['id']];assert p['id']==row['id'] and row['hit'];x,y,z=p['location_m'];height=max(row['hit'][0],criteria['minimum_height_m']+q['minimum_ground_height_margin_m']);delta=v[:,:2].astype(float)-[x,-y];radius=np.linalg.norm(delta,axis=1)
        ids=np.flatnonzero((radius<q['outer_radius_m'])&(abs(v[:,2]-height)<q['vertical_outer_m']));offset=v[ids,2].astype(float)-height
        weight=ramp((q['outer_radius_m']-radius[ids])/(q['outer_radius_m']-q['core_radius_m']))*ramp((q['vertical_outer_m']-abs(offset))/(q['vertical_outer_m']-q['vertical_core_m']))
        v[ids,2]=(height+offset*(1-q['vertical_compression']*weight)).astype(np.float32);rows.append(dict(id=row['id'],center_blender_m=[x,-y,height],affected_vertices=len(ids),reason=row))
    assert np.array_equal(ref[:,:2],v[:,:2]);maximum=float(abs(v[:,2].astype(float)-ref[:,2]).max());assert maximum<=q['maximum_vertex_change_m']
    np.savez_compressed(H/'rooted2-exterior.npz',vertices=v,triangles=f,reference_vertices=ref)
    report=dict(result='ROOT67_LEDGE_CONSTRUCTION_PENDING_CHECKS',pid=os.getpid(),affected_roots=len(rows),changed_vertices=int(np.any(v!=ref,axis=1).sum()),maximum_vertical_change_m=maximum,xy_exact=True,triangles=len(f),controls=rows,source_plants_moved=False,source63_clean=not bpy.data.is_dirty,source_saved=False,scope='Bounded local terrain construction, not a relaxation of slope/relief criteria. Strict geometry and all822originalXY first-hit root checks still required.',elapsed=time.monotonic()-t)
    (H/'root-ledge638-review.json').write_text(json.dumps(report,indent=2)+'\n');return {k:v for k,v in report.items() if k!='controls'}
