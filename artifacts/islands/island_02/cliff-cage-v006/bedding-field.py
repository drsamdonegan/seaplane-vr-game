"""Unequal connected bedding, with sharp erosion planes cutting across several beds."""
from pathlib import Path
import numpy as np,runpy,json,hashlib
H=Path(__file__).parent

def make(arrays,q,graded=False):
    coarse,cells=runpy.run_path(str(H/'field.py'))['make'](arrays,q);p=json.loads((H/'bedding-config.json').read_text());rng=np.random.default_rng(p['seed']);levels=[-8.];offsets=[0.];beds=[];z=-8.
    while z<60:
        t=float(rng.uniform(p['minimum_bed_m'],p['maximum_bed_m']));depth=float(rng.uniform(p['minimum_exposure_m'],p['maximum_exposure_m']))
        if rng.random()<p['missing_bed_chance']:depth*=.08
        toe=float(rng.uniform(.13,.25));lip=float(rng.uniform(.74,.88));tilt=float(rng.uniform(.60,1.07))
        levels.extend([z+toe*t,z+lip*t,z+t]);offsets.extend([-depth,-depth*tilt,float(rng.uniform(-.015,.065))]);beds.append(dict(bottom=z,thickness=t,exposure=depth));z+=t
    profile_model='per_bed_return_to_baseline'
    if graded:
        gp=json.loads((H/'graded-bedding-config.json').read_text());rng=np.random.default_rng(gp['seed']);levels=[-8.];offsets=[0.];beds=[];z=-8.;depth=0.
        while z<60:
            t=float(rng.uniform(gp['minimum_bed_m'],gp['maximum_bed_m']));end=float(np.clip(depth*(1-gp['depth_reversion'])+rng.normal(0,gp['depth_step_sigma_m']),-.46,.42))
            ledge=bool(rng.random()<gp['occasional_ledge_chance']);lip=0.
            if ledge:
                lip=float(rng.uniform(.035,gp['maximum_local_ledge_m']));fraction=float(rng.uniform(.80,.91));levels.append(z+t*fraction);offsets.append(depth+(end-depth)*fraction-lip)
            levels.append(z+t);offsets.append(end);beds.append(dict(bottom=z,thickness=t,start_depth_m=depth,end_depth_m=end,local_ledge_m=lip));z+=t;depth=end
        profile_model='connected_variable_lean_planes_with_occasional_ledges'
    levels=np.array(levels);offsets=np.array(offsets);yc=float(np.mean(np.array(cells['control_vertices'])[:,1]));dip=q['cage']['bed_dip']
    def offset(y,z):
        eta=z-dip*(y-yc);base=np.interp(eta,levels,offsets);out=base.copy();owner=np.full(len(y),-1,np.int32)
        for i,zone in enumerate(p['zones']):
            dy=y-zone['y'];dz=z-zone['z'];cross=dy-zone['slant']*dz;vertical=dz+.08*dy
            value=np.minimum.reduce([zone['peak']+.025*dy+.007*dz,zone['side_slope']*(zone['width']*.5-cross),zone['side_slope']*(zone['width']*.5+cross),.24*(zone['height']*.5-vertical),.24*(zone['height']*.5+vertical)])
            pick=value>out;out[pick]=value[pick];owner[pick]=i
        return out,owner,base
    diagnostic=runpy.run_path(str(H/'evaluator.py'))['diagnostic'];names=list(arrays);records=[]
    def deform(name,v):
        n=coarse(name,v);ids=np.arange(33640).reshape(145,232)[:,3:132].ravel();chart=runpy.run_path(str(H/'stable-chart.py'))['make'](name,q);top=np.repeat(v[:33640].reshape(145,232,3)[:,131,2],129)
        d=diagnostic(q,v[ids].astype(float),top,chart[ids]);value,owner,base=offset(d['target'][:,1],v[ids,2]);n[ids,0]+=value*d['weight']
        if name==names[0]:n[:232]=v[:232]
        if name==names[-1]:n[144*232:145*232]=v[144*232:145*232]
        displacement=float(np.linalg.norm(n-v,axis=1).max());assert displacement<q['maximum_displacement_m']
        records.append(dict(name=name,maximum_displacement_m=displacement,fully_weighted_samples=int((d['weight']>.99999).sum()),fracture_selected_samples=int(((owner>=0)&(d['weight']>.99999)).sum())))
        cells['bedding']['mesh_records']=records;return n
    cells['bedding']=dict(model='maximum_of_bed_profile_and_local_minimum_of_fracture_planes',profile_model=profile_model,config_sha256=hashlib.sha256((H/'bedding-config.json').read_bytes()).hexdigest(),graded_config_sha256=hashlib.sha256((H/'graded-bedding-config.json').read_bytes()).hexdigest() if graded else None,bed_levels_m=levels.tolist(),bed_offsets_m=offsets.tolist(),beds=beds,fractures=p['zones'],reference_y_m=yc,exact_profile_intersections_not_built=True)
    cells['secondary_bedding']=True
    return deform,cells
