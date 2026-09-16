"""Measure whether finite V10 cuts actually interrupt V7's bed transitions.

This is a radial-field diagnostic before composition/fades, not rendered coverage.
Evaluate identical positions immediately outside each bed's transition bevel.
"""
from pathlib import Path
import hashlib,json,runpy,numpy as np
H=Path(__file__).parent
q=json.loads((H/'config.json').read_text());p=q['erosional_strata'];seed=p['seed']
prior=H.with_name('cliff-relief-v007')
before,layout=runpy.run_path(str(prior/'strata-field.py'))['make'](json.loads((prior/'config.json').read_text()))
after,_=runpy.run_path(str(H/'strata-field.py'))['make'](q)
step=.05;u=np.arange(-30,35+step*.5,step)
def noise(x,j):
    i=np.floor(x);t=x-i;t=t*t*(3-2*t)
    a=np.sin((i+seed)*127.1+j*311.7)*43758.5453123
    b=np.sin((i+seed+1)*127.1+j*311.7)*43758.5453123
    return (a-np.floor(a))*(1-t)+(b-np.floor(b))*t
warp=sum(a*(noise(u/s,80+k)*2-1) for k,(s,a) in enumerate(zip(p['bed_warp_scales_m'],p['bed_warp_amplitudes_m'])))
def longest(mask):
    padded=np.r_[False,mask,False];edges=np.flatnonzero(padded[1:]!=padded[:-1])
    return float(max([0]+list(np.maximum(0,edges[1::2]-edges[::2]-1)*step)))
rows=[];strong_before=[];strong_after=[];unchanged=[]
for i,b in enumerate(layout['beds'][:-1]):
    end=b['z']+b['thickness']
    if not 8<end<38:continue
    z0=np.full_like(u,end-b['transition']-.05)+p['bed_dip']*u+warp
    z1=np.full_like(u,end+.05)+p['bed_dip']*u+warp
    a=before(u,z1)-before(u,z0);c=after(u,z1)-after(u,z0)
    old=np.abs(a)>.3;new=np.abs(c)>.3;same=np.abs(c-a)<.02
    strong_before.append(old);strong_after.append(new);unchanged.append(same)
    rows.append(dict(bed=i,chart_boundary_z_m=end,V7_strong_fraction=float(old.mean()),V10_strong_fraction=float(new.mean()),V7_longest_strong_run_m=longest(old),V10_longest_strong_run_m=longest(new),strong_V7_unchanged_fraction=float(same[old].mean()) if old.any() else None))
a=np.stack(strong_before);b=np.stack(strong_after);same=np.stack(unchanged)
out=dict(result='BED_TRANSITION_PERSISTENCE_MEASURED',sampling=dict(u_range_m=[-30,35],u_step_m=step,bed_boundary_z_range_m=[8,38],samples_per_bed=len(u),beds=len(rows),strong_jump_m=.3,unchanged_tolerance_m=.02),V7_strong_fraction=float(a.mean()),V10_strong_fraction=float(b.mean()),strong_V7_unchanged_fraction=float(same[a].mean()),V7_longest_strong_run_m=max(x['V7_longest_strong_run_m'] for x in rows),V10_longest_strong_run_m=max(x['V10_longest_strong_run_m'] for x in rows),rows=rows,scope='Paired field values outside bed transition bevels, before source fades, radial composition or renderer. A run is a sampled relief jump, not a measured visible ledge. No art or collision acceptance implied.',inputs={name:hashlib.sha256((H/name).read_bytes()).hexdigest() for name in ('config.json','strata-field.py')})
(H/'ledge-diagnosis.json').write_text(json.dumps(out,indent=2)+'\n')
out['comparison_parent']='cliff-relief-v007: same shared bed heights/warp and amplitude; shorter irregular front support plus small bed-correlated erosion'
(H/'ledge-diagnosis.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in ('rows','inputs')}))
