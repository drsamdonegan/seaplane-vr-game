"""Finite control-domain coverage before source authoring, including blend margins."""
from pathlib import Path
import bpy,numpy as np,runpy,json,math
H=Path(__file__).parent
def run():
    assert not bpy.data.is_dirty and len(bpy.data.objects)==840
    q=json.loads((H/'fit-config.json').read_text());E=runpy.run_path(str(H/'fit-evaluator.py'));smooth=E['smooth'];cage=E['compiled'](q);rows=[]
    for sector in (4,5):
        name=f'SM_Island02_Sector_{sector:02d}';m=bpy.data.objects[name].data;v=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',v.ravel());f=np.empty((len(m.polygons),3),np.int32);m.loops.foreach_get('vertex_index',f.ravel())
        chart=runpy.run_path(str(H/'stable-chart.py'))['make'](name,q);top=np.zeros(len(v));ids=np.arange(33640);top[:33640]=v[(ids//232)*232+131,2]
        inner=np.zeros(len(v),bool);inner[np.arange(33640).reshape(145,232)[:,3:132].ravel()]=True;ff=f[np.all(inner[f],axis=1)];used=np.unique(ff)
        edges=np.unique(np.sort(np.concatenate((ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]])),axis=1),axis=0)
        samples=np.concatenate((v[used],v[ff].mean(1),v[edges].mean(1))).astype(float);charts=np.concatenate((chart[used],chart[ff].mean(1),chart[edges].mean(1)));tops=np.r_[top[used],top[ff].mean(1),top[edges].mean(1)]
        xy=charts[:,:2]*[1,-1]-q['centre_xy_m'];u=(np.arctan2(xy[:,1],xy[:,0])-math.radians(q['chart_angle_deg']))*q['chart_radius_m'];z=samples[:,2]
        weight=smooth(*q['lower_fade_m'],z)*(1-smooth(tops-q['top_fade_below_m'][0],tops-q['top_fade_below_m'][1],z));distance=np.min([abs(u-np.interp(z,cage['z_m'],b)) for b in cage['boundaries']],axis=0);weight*=smooth(0,q['boundary_fade_m'],distance)
        status=E['diagnostic'](q,samples,tops,charts);missing=(weight>0)&(status['owner']<0);active=weight>0
        delta=np.linalg.norm((status['target']-samples)[:,:2]*(weight[:,None]**np.asarray(q['axis_fade_powers'])),axis=1)
        rows.append(dict(name=name,samples=len(samples),active_samples=int(active.sum()),missing_control_samples=int(missing.sum()),missing_coordinates=np.c_[u,z][missing][:20].tolist(),active_u_range_m=[float(u[active].min()),float(u[active].max())],active_z_range_m=[float(z[active].min()),float(z[active].max())],maximum_displacement_m=float(delta[active].max()),below_shore_weight_zero=bool(np.all(weight[z<=3]==0))))
    report=dict(result='FINITE_CONTROL_COVERAGE_PHASED_BLEND',scope='All inner source vertices, face centres and edge midpoints; not a continuous coverage theorem or fitted geometry acceptance.',records=rows)
    (H/'coverage.json').write_text(json.dumps(report,indent=2)+'\n')
    assert all(r['missing_control_samples']==0 and r['maximum_displacement_m']<q['maximum_displacement_m'] for r in rows),report
    return report
