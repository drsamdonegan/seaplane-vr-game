"""Read-only sampling error against the existing continuous V3/V4 radial field.

No Blender source or field is regenerated. Large midpoint deviations indicate that
linear mesh edges under-resolve the authored relief; this does not judge art quality.
"""
from pathlib import Path
import numpy as np,json,math,runpy,hashlib
H=Path(__file__).parent

def run():
    q=json.loads((H/'config.json').read_text());field=np.load(H/'wall-field.npz')
    us,zs=field['u_m'],field['z_m'];step=q['field_spacing_m'];bounds=field['boundaries_u_m']
    compose=runpy.run_path(str(H.with_name('lagoon-shape-v002')/'shape-field.py'))['deform']
    config=json.loads((H.with_name('lagoon-shape-v002')/'config.json').read_text())
    def smooth(a,b,x):
        t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
    def sample(table,u,z):
        i=np.clip(np.floor((u-us[0])/step).astype(int),0,len(us)-2);s=np.clip((u-us[i])/step,0,1)
        j=np.clip(np.floor((z-zs[0])/step).astype(int),0,len(zs)-2);t=np.clip((z-zs[j])/step,0,1)
        return (1-s)*((1-t)*table[i,j]+t*table[i,j+1])+s*((1-t)*table[i+1,j]+t*table[i+1,j+1])
    def evaluate(chart,current,top):
        xy=chart[:,:2]*[1,-1]-q['centre_xy_m'];z=current[:,2];r=np.linalg.norm(xy,axis=1)
        u=(np.arctan2(xy[:,1],xy[:,0])-math.radians(q['chart_angle_deg']))*q['chart_radius_m']
        weight=smooth(*q['lower_fade_m'],z)*(1-smooth(top-q['top_fade_below_m'][0],top-q['top_fade_below_m'][1],z))
        distance=np.min(np.array([abs(u-np.interp(z,zs,b)) for b in bounds]),axis=0)
        weight*=smooth(0,q['boundary_fade_m'],distance)
        delta=((1-q['old_relief_fraction'])*(sample(field['filtered_radius_m'],u,z)-r)+sample(field['relief_m'],u,z))*weight
        revised=chart.copy();revised[:,:2]=(xy*(1+delta[:,None]/r[:,None])+q['centre_xy_m'])*[1,-1]
        expected=current.copy();expected[:,:2]+=compose(revised*[1,-1,1],config)[:,:2]*[1,-1]-compose(chart*[1,-1,1],config)[:,:2]*[1,-1]
        return expected
    rows=[]
    for name in ('SM_Island02_Sector_04','SM_Island02_Sector_05'):
        data=np.load(H/(name+'.npz'));v=data['before_vertices'];n=data['blender_vertices_m'];f=data['triangles']
        raw=np.load(H.with_name('massing-v033')/(name+'.npz'))['blender_vertices_m']
        changed=np.any(v!=n,axis=1)
        edges=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0)
        edges=edges[np.all(changed[edges],axis=1)&np.all(edges<33640,axis=1)]
        e=edges[np.all((edges%232>=3)&(edges%232<=131),axis=1)]
        chart=raw[e].astype(float).mean(1);current=v[e].astype(float).mean(1);actual=n[e].astype(float).mean(1)
        top=v[(e//232)*232+131,2].mean(1)
        expected=evaluate(chart,current,top)
        control=np.unique(e);control_expected=evaluate(raw[control].astype(float),v[control].astype(float),v[(control//232)*232+131,2])
        control_error=np.linalg.norm(control_expected-n[control],axis=1)
        assert control_error.max()<0.00003, 'Evaluator does not reproduce the authored vertices'
        error=np.linalg.norm(expected-actual,axis=1);length=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1)
        order=np.argsort(error)[-12:][::-1]
        rows.append(dict(name=name,edges=len(e),control_vertices=len(control),maximum_control_error_m=float(control_error.max()),midpoint_error_m_percentiles=np.percentile(error,[0,50,90,95,99,100]).tolist(),
            edges_above_10cm=int((error>.1).sum()),edges_above_25cm=int((error>.25).sum()),
            original_edge_length_m_percentiles=np.percentile(length,[0,50,90,99,100]).tolist(),
            worst=[dict(vertices=e[i].tolist(),midpoint_m=actual[i].tolist(),error_m=float(error[i]),edge_length_m=float(length[i])) for i in order]))
    result=dict(result='RELIEF_LINEAR_SAMPLING_DIAGNOSIS',source_sha256=json.loads((H/'manifest.json').read_text())['source_sha256'],
        field_sha256=hashlib.sha256((H/'wall-field.npz').read_bytes()).hexdigest(),records=rows,
        scope='Midpoints of revised inner edges compared with the same analytic deformation, using interpolated retained coordinates/top heights. This is numerical sampling evidence, not a global error bound, a visual approval, or a source mutation.')
    (H/'sampling-diagnosis.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='records'}));print(json.dumps([{k:v for k,v in r.items() if k!='worst'} for r in rows]))
if __name__=='__main__':run()
