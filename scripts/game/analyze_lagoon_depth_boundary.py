"""Intersect inspected native seabed triangles along the held pier camera rays."""
from pathlib import Path
import gzip,json
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
def main():
    source=Path('D:/SeaplaneVR-Authoring/environment-gates/native/lagoon-depth-boundary-inspect-1/seabed.json.gz')
    rows=json.loads(gzip.decompress(source.read_bytes()));tri=[];owners=[]
    for row in rows:
        for s in row['sections']:
            t=np.asarray(s['vertices_cm'])[np.asarray(s['indices']).reshape(-1,3)]
            tri.extend(t);owners.extend([row['actor'].split('_')[-1]]*len(t))
    tri=np.asarray(tri);owners=np.asarray(owners);a=tri[:,0];e1=tri[:,1]-a;e2=tri[:,2]-a
    eye=np.array([6000.,-15500.,290.]);pitch,yaw=np.deg2rad([-25,155])
    forward=np.array([np.cos(pitch)*np.cos(yaw),np.cos(pitch)*np.sin(yaw),np.sin(pitch)])
    right=np.array([-np.sin(yaw),np.cos(yaw),0]);up=np.cross(forward,right)
    answers=[]
    for px,py in [(x,y) for y in [100,200,350,400,420,440,460,480] for x in [30,100,180,1400,1500,1600,1700,1800,1900,2000]]:
        d=forward+(px+.5-1019)/1019*right+(394-py-.5)/1019*up
        q=np.cross(d,e2);det=np.einsum('ij,ij->i',e1,q);valid=np.abs(det)>1e-9
        inv=np.divide(1.,det,out=np.zeros_like(det),where=valid);s=eye-a
        u=np.einsum('ij,ij->i',s,q)*inv;v=np.einsum('j,ij->i',d,np.cross(s,e1))*inv
        t=np.einsum('ij,ij->i',e2,np.cross(s,e1))*inv
        good=valid&(u>=0)&(v>=0)&(u+v<=1)&(t>0);t=np.where(good,t,np.inf);i=np.argmin(t)
        water=eye+d*(-eye[2]/d[2]);hit=eye+t[i]*d
        answers.append(dict(pixel=[px,py],owner=str(owners[i]),hit_cm=hit.tolist(),water_cm=water.tolist(),vertical_optical_depth_cm=float(-hit[2]),view_distance_cm=float(t[i]*np.linalg.norm(d))))
    out=ROOT/'gates/environment-art-next/lagoon-depth-boundary-rays.json';out.write_text(json.dumps(answers,indent=2)+'\n',encoding='utf-8')
    for row in answers:print(row['pixel'],row['owner'],np.round(row['hit_cm'],1).tolist())
if __name__=='__main__':main()
