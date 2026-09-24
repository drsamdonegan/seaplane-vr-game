"""Independent finite point comparison to the original broad panels plus analytic beds."""
from pathlib import Path
import numpy as np,json,runpy,math,hashlib,time
H=Path(__file__).parent
def run():
    start=time.monotonic();q=json.loads((H/'config.json').read_text());d=np.load(H/'base-cage.npz');v=d['control_vertices_m'];f=d['control_triangles'];coords=d['control_coordinates'];layout=json.loads((H/'layer-layout.json').read_text())
    u,z=np.meshgrid(np.arange(-22,28.001,.2),np.arange(1,45.001,.2));points=np.c_[u.ravel(),z.ravel()];base=np.zeros((len(points),3));owners=np.full(len(points),-1,np.int32)
    for i,tri in enumerate(f):
        a,b,c=coords[tri];m=np.c_[b-a,c-a];bary=(points-a)@np.linalg.inv(m).T;ok=(owners<0)&(bary[:,0]>=-1e-9)&(bary[:,1]>=-1e-9)&(bary.sum(1)<=1+1e-9);t=bary[ok];base[ok]=(1-t.sum(1))[:,None]*v[tri[0]]+t[:,0,None]*v[tri[1]]+t[:,1,None]*v[tri[2]];owners[ok]=i
    assert np.all(owners>=0);y=base[:,1];z=base[:,2];eta=z-q['cage']['bed_dip']*(y-layout['reference_y_m']);offset=np.interp(eta,layout['bed_levels_m'],layout['bed_offsets_m'])
    for zone in layout['fractures']:
        dy=y-zone['y'];dz=z-zone['z'];cross=dy-zone['slant']*dz;vertical=dz+.08*dy
        candidate=np.minimum.reduce([zone['peak']+.025*dy+.007*dz,zone['side_slope']*(zone['width']*.5-cross),zone['side_slope']*(zone['width']*.5+cross),.24*(zone['height']*.5-vertical),.24*(zone['height']*.5+vertical)]);offset=np.maximum(offset,candidate)
    expected=base.copy();expected[:,0]+=offset
    angle=points[:,0]/q['chart_radius_m']+math.radians(q['chart_angle_deg']);xy=q['centre_xy_m']+q['chart_radius_m']*np.c_[np.cos(angle),np.sin(angle)];chart=np.c_[xy*[1,-1],points[:,1]]
    actual=runpy.run_path(str(H/'evaluator.py'))['diagnostic'](q,base,np.full(len(base),80.),chart);assert np.all(actual['owner']>=0)
    errors=np.linalg.norm(actual['target']-expected,axis=1);assert errors.max()<1e-6
    result=dict(result='FINITE_EXPLICIT_CAGE_ANALYTIC_CORRESPONDENCE_PASS',samples=len(points),maximum_position_error_m=float(errors.max()),missing_owners=0,elapsed_seconds=time.monotonic()-start,face_cage_sha256=hashlib.sha256((H/'face-cage.npz').read_bytes()).hexdigest(),scope='Regular finite grid compared to separately evaluated analytic bed/fracture profile and the broad-face triangles. Not global topology, finalized wall, collision or visual acceptance.')
    (H/'cage-correspondence.json').write_text(json.dumps(result,indent=2)+'\n');return result
