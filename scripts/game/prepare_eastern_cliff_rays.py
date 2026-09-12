"""Independent host intersections from the exact exported FBX, in compact world space."""
from pathlib import Path
import hashlib,json,math
import numpy as np
from verify_pier_lightmap_exports import geometry
ROOT=Path(__file__).resolve().parents[2]

def main(part=None,output=None,profile_override=None):
    p=profile_override if profile_override is not None else json.loads((ROOT/'scripts/game/continuous_cliff_native.json').read_text())
    if part:
        selected=next(row for row in p['parts'] if row['name']==part)
        p=dict(p,**selected)
    source=ROOT/p['source_directory'];fbx=source/(p['name']+'.fbx')
    f,g=geometry(fbx,allow_unmaterialed=p.get('collision_geometry_only',False));vertices=f['vertices_cm'].astype(float)*[.7,-.7,1]+[0,-5700,0]
    triangles=vertices[f['faces']];a=triangles[:,0];e1=triangles[:,1]-a;e2=triangles[:,2]-a;rays=[]
    length=p.get('collision_length_cm',17000)
    assert 0<length<=50000
    for angle in p.get('collision_angles',np.linspace(*p.get('collision_angle_range',[-75,0]),26)):
        direction=np.array([math.cos(math.radians(angle)),-math.sin(math.radians(angle)),0]);h=np.cross(direction,e2);det=np.einsum('ij,ij->i',e1,h)
        inv=np.divide(1,det,out=np.zeros_like(det),where=np.abs(det)>1e-10)
        for z in p.get('collision_heights_m',[-2,.5,1,2,3,6,12,20,30,42]):
            start=np.array([0,-12700,z*100])+3000*direction;end=start+length*direction;s=start-a;u=np.einsum('ij,ij->i',s,h)*inv;q=np.cross(s,e1)
            v=q@direction*inv;t=np.einsum('ij,ij->i',e2,q)*inv;valid=(abs(det)>1e-10)&(u>=0)&(v>=0)&(u+v<=1)&(t>=0)&(t<=length)
            point=start+direction*t[valid].min() if valid.any() else None
            rays.append(dict(angle=float(angle),height_m=z,start=start.tolist(),end=end.tolist(),blocking_hit=bool(valid.any()),point_cm=point.tolist() if point is not None else None))
    if p.get('collision_seaward'):
        cfg=p['collision_seaward'];direction=np.array([0.,-1.,0.]);h=np.cross(direction,e2);det=np.einsum('ij,ij->i',e1,h)
        inv=np.divide(1,det,out=np.zeros_like(det),where=np.abs(det)>1e-10);length=cfg['length_cm'];assert 0<length<=50000
        for x in np.linspace(*cfg['x_stations_cm']):
            for z in cfg['heights_m']:
                start=np.array([x,cfg['start_y_cm'],z*100]);end=start+length*direction;s=start-a;u=np.einsum('ij,ij->i',s,h)*inv;q=np.cross(s,e1)
                v=q@direction*inv;t=np.einsum('ij,ij->i',e2,q)*inv;valid=(abs(det)>1e-10)&(u>=0)&(v>=0)&(u+v<=1)&(t>=0)&(t<=length)
                point=start+direction*t[valid].min() if valid.any() else None
                rays.append(dict(kind='seaward',angle=90.,station_x_cm=float(x),height_m=z,start=start.tolist(),end=end.tolist(),blocking_hit=bool(valid.any()),point_cm=point.tolist() if point is not None else None))
    out=ROOT/(output or f"gates/cliff-continuous/eastern-collision-rays{p['revision']}.json");assert not out.exists()
    result=dict(fbx_sha256=hashlib.sha256(fbx.read_bytes()).hexdigest(),scope='Independent double-sided FBX triangle intersections in current compact placement, including outside-domain misses and low cliff-foot samples.',rays=rays)
    out.write_text(json.dumps(result,indent=2)+'\n');print(dict(rays=len(rays),hits=sum(r['blocking_hit'] for r in rays),output=str(out.relative_to(ROOT))))

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--part');parser.add_argument('--output');args=parser.parse_args();main(args.part,args.output)
