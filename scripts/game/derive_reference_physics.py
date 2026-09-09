"""Host-only derivation and hydrostatic verification of the authored twin floats.

The fictional mass allocation is explicit in reference_aircraft.json. Aerodynamic
curves, engine tuning, input response and controller bindings are not redefined here.
"""
from pathlib import Path
from collections import Counter
import json, importlib.util
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

ROOT=Path(__file__).resolve().parents[2]
P=json.loads((ROOT/'scripts/game/reference_aircraft.json').read_text());OUT=ROOT/P['output']

def clip_volume(tri):
    below=tri[:,:,2]<=0;count=below.sum(axis=1);pieces=[tri[count==3]]
    for i in range(3):
        for number in [1,2]:
            selected=(count==number)&(below[:,i] if number==1 else ~below[:,i]);a,b,c=[tri[selected,j,:] for j in (i,(i+1)%3,(i+2)%3)]
            if not len(a):continue
            ab=a+(b-a)*(-a[:,2]/(b[:,2]-a[:,2]))[:,None];ac=a+(c-a)*(-a[:,2]/(c[:,2]-a[:,2]))[:,None]
            if number==1:pieces.append(np.stack((a,ab,ac),axis=1))
            else:pieces.extend([np.stack((ab,b,c),axis=1),np.stack((ab,c,ac),axis=1)])
    clipped=np.concatenate(pieces);volume=np.einsum('ij,ij->i',clipped[:,0],np.cross(clipped[:,1],clipped[:,2]))/6
    return float(volume.sum()),(volume[:,None]*clipped.sum(axis=1)/4).sum(axis=0)

def main():
    source=json.loads((OUT/'buoyancy.json').read_text());vertices=[];triangles=[]
    for part in source:
        v=np.array(part['vertices_cm'])*[.01,-.01,.01];t=np.array(part['triangles'])[:,::-1]
        edges=Counter(tuple(sorted((int(a),int(b)))) for face in t for a,b in zip(face,np.roll(face,-1)));assert set(edges.values())=={2},'Closed two-manifold float required'
        vol,first=clip_volume(v[t]-[0,0,10]);assert vol>1.5
        triangles.extend((t+len(vertices)).tolist());vertices.extend(v.tolist())
    v=np.array(vertices);t=np.array(triangles);assert len(v)<=512 and len(t)<=1024
    mass=sum(c['kg'] for c in P['mass_components']);assert mass==1400
    com=sum(c['kg']*np.array(c['centre_m']) for c in P['mass_components'])/mass;inertia=np.zeros((3,3))
    for c in P['mass_components']:
        size=np.array(c['size_m']);local=np.diag((sum(size*size)-size*size)*c['kg']/12);r=np.array(c['centre_m'])-com;inertia+=local+c['kg']*(np.dot(r,r)*np.eye(3)-np.outer(r,r))
    moments,axes=np.linalg.eigh(inertia)
    if np.linalg.det(axes)<0:axes[:,0]*=-1
    quaternion=Rotation.from_matrix(axes).as_quat()
    def evaluate(z,pitch,roll):
        rot=Rotation.from_euler('YX',[-pitch,-roll],degrees=True).as_matrix();volume,first=clip_volume(v[t]@rot.T+[0,0,z]);centre=rot@com+[0,0,z];torque=rot.T@np.cross(first-volume*centre,[0,0,9810]);return np.array([volume*9810-mass*9.8,-torque[1],-torque[0],volume])
    rows=[]
    # The equilibrium search is relative to the float datum, not an old absolute
    # height. Translating intact floats must translate the bracket by the same amount.
    datum_offset=P.get('float_support_lowering_cm',0)*.01
    for roll in [-20,-10,-5,-1,0,1,5,10,20]:
        fit=least_squares(lambda x:evaluate(*x,roll)[:2]/(mass*9.8),[.93+datum_offset,0],bounds=([.5+datum_offset,-15],[1.4+datum_offset,15]),xtol=1e-11,ftol=1e-11,gtol=1e-11);force=evaluate(*fit.x,roll)
        assert np.max(abs(force[:2]))<.05 and (roll==0 or force[2]*roll<0),'Stable hydrostatic equilibrium required'
        rows.append(dict(roll_degrees=roll,height_m=float(fit.x[0]),pitch_degrees=float(fit.x[1]),roll_moment_nm=float(force[2]),displaced_m3=float(force[3]),residual=max(abs(force[:2]))))
    upright=next(r for r in rows if r['roll_degrees']==0)
    # One keel pressure strip per longitudinal section on each float. The vertical
    # step is excluded from planing lift; the closed volume still includes it.
    panels=[]
    for cy in P['float_centres_y']:
        for a,b in zip(P['float_stations'],P['float_stations'][1:]):
            length=(b[0]-a[0])*.01
            if length<.25:continue
            width=(a[1]+b[1])*.01;keel=(a[3]+b[3])*.005;top=(a[2]+b[2])*.005;gradient=(b[3]-a[3])/(b[0]-a[0]);normal=np.array([-gradient,0,1]);normal/=np.linalg.norm(normal)
            panels.append(dict(offset_m=[(a[0]+b[0])*.005,-cy*.01,keel],volume_m3=width*length*(top-keel)*.65,height_m=top-keel,area_m2=width*length,planing=(a[0]>=-34),planing_normal_body=normal.tolist()))
    assert len(panels)<=16, 'Production kernel panel budget'
    result=dict(result='PASS',vertices_m=vertices,triangles=triangles,water_panels=panels,mass_kg=mass,center_of_mass_body_m=com.tolist(),principal_inertia_kgm2=moments.tolist(),principal_axes_body=quaternion.tolist(),inertia_body_kgm2=inertia.tolist(),propeller_station_m=(np.array(P['propeller_centre'])*[.01,-.01,.01]).tolist(),initial_height_cm=upright['height_m']*100,initial_pitch_degrees=upright['pitch_degrees'],hydrostatic_samples=rows,limitations='Fictional component mass estimates. Static submerged-volume verification is not a motion or headset test.')
    (OUT/'physics.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:result[k] for k in ['result','mass_kg','center_of_mass_body_m','principal_inertia_kgm2','initial_height_cm','initial_pitch_degrees']}))

if __name__=='__main__':main()
