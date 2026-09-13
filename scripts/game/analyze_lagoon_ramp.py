"""Read-only convex/box clearance analysis from the live production MCP receipt."""
from pathlib import Path
import json,re,itertools,argparse
import numpy as np
from scipy.spatial import ConvexHull
from scipy.optimize import linprog
from analyze_gangway_clearance import matrix

ROOT=Path(__file__).resolve().parents[2]
SOURCE=Path('D:/SeaplaneVR-Authoring/environment-gates/native/lagoonplayer1-clearance-2/result.json')

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--berth-dx-cm',type=float,default=0);args=parser.parse_args()
    r=json.loads(SOURCE.read_text(encoding='utf-8'));p=r['parts'];a=p['aircraft_traversal'];hinge=np.array(r['hinge']['location_cm'])
    author=json.loads((ROOT/'artifacts/aircraft/reference-v1/collision.json').read_text(encoding='utf-8'))
    hulls=[]
    for i,serialized in enumerate(a['simple_collision']['convex_elems']):
        block=re.search(r'VertexData=\((.*?)\),IndexData=',serialized).group(1)
        v=np.array([[float(n) for n in row] for row in re.findall(r'\(X=([-+0-9.eE]+),Y=([-+0-9.eE]+),Z=([-+0-9.eE]+)\)',block)])
        matches=[h for h in author['hulls'] if len(h['vertices_unreal_cm'])==len(v) and max(min(np.linalg.norm(v-w,axis=1)) for w in h['vertices_unreal_cm'])<.005]
        assert len(matches)==1
        world=v@matrix(a['world']['quaternion_xyzw']).T+np.array(a['world']['location_cm'])-hinge
        world[:,0]+=args.berth_dx_cm;hulls.append((i,matches[0]['role'],world))
    hits=[]
    angles=list(np.arange(.25,90,.5))+[0.,90.] if args.berth_dx_cm else [0,2.137443,2.387443,5,10,20,40,60,90]
    for angle in angles:
        rad=np.deg2rad(angle);c,s=np.cos(rad),np.sin(rad);rot=np.array([[c,0,-s],[0,1,0],[s,0,c]])
        for part in ['crossarm_render','boarding_step_render']:
            bounds=np.array(p[part]['local_bounds_cm']);radius=np.linalg.norm(np.max(np.abs(bounds),axis=0))
            for padded in [False,True]:
                pad=radius*np.deg2rad(.5)/2+.002 if padded else 0
                low,high=bounds[0]-pad,bounds[1]+pad
                for index,role,vertices in hulls:
                    v=vertices@rot
                    if np.any(v.min(0)>high) or np.any(v.max(0)<low):continue
                    eq=ConvexHull(v).equations
                    # Maximize common interior slack against normalized hull planes and box faces.
                    A=np.vstack([np.c_[eq[:,:3],np.ones(len(eq))],np.c_[np.eye(3),np.ones(3)],np.c_[-np.eye(3),np.ones(3)]])
                    b=np.r_[-eq[:,3],high,-low]
                    sol=linprog([0,0,0,-1],A_ub=A,b_ub=b,bounds=[(None,None)]*4,method='highs')
                    if sol.success and sol.x[3]>=0:
                        hits.append(dict(angle=angle,part=part,padded=padded,hull=index,role=role,interior_margin_cm=sol.x[3],witness_hinge_cm=(rot@sol.x[:3]).tolist(),hull_bounds_hinge_cm=[vertices.min(0).tolist(),vertices.max(0).tolist()]))
    output=ROOT/('gates/environment-art-next/lagoon-player1-ramp-analysis'+('-shift'+str(args.berth_dx_cm) if args.berth_dx_cm else '')+'.json')
    result=dict(scope='Offline geometry evidence; native motion still required',source=str(SOURCE),berth_dx_cm=args.berth_dx_cm,angles=angles,hits=hits)
    output.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(dict(receipt=str(output),sample_angles=len(angles),hits=hits),indent=2))

if __name__=='__main__':main()
