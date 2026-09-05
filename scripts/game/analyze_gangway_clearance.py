"""Geometry analysis of actual MCP readbacks; does not author assets or pass the client."""
import itertools
import json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[2]


def matrix(q):
    x,y,z,w=q
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                     [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                     [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])


def rotate(v,degrees):
    a=np.deg2rad(degrees);c,s=np.cos(a),np.sin(a)
    return np.array([c*v[0]-s*v[2],v[1],s*v[0]+c*v[2]])


def main():
    data=json.loads((ROOT/'gates/mcp/p2-gangway-runtime-geometry-1/result.json').read_text(encoding='utf-8'))
    body=data['body'];step=data['parts']['boarding_step_render']
    origin=np.array(step['world']['location_cm']);body_origin=np.array(body['world']['location_cm'])
    basis=matrix(body['world']['quaternion_xyzw']);extent=np.array(body['unscaled_half_extent_cm'])
    assert np.max(np.abs(matrix(step['world']['quaternion_xyzw'])-np.eye(3)))<1e-10
    assert np.linalg.norm(body['velocity_cm_s'])<1e-8
    bounds=np.array(step['local_bounds_cm'])
    body_corners=np.array([basis@(extent*np.array(s))+body_origin-origin for s in itertools.product((-1,1),repeat=3)])
    body_bounds=np.array([body_corners.min(axis=0),body_corners.max(axis=0)])
    # A point from the real rectangular step moves strictly inside the real hull box.
    point=np.array([bounds[1,0],bounds[:,1].mean(),bounds[0,2]])
    witness_local=basis.T@(rotate(point,.1)+origin-body_origin)
    margins=extent-np.abs(witness_local)
    assert np.all(margins>0), 'No real 0.1-degree intersection witness'
    proposed=bounds.copy();proposed[0,2]+=4
    assert proposed[0,2]<proposed[1,2]
    # Same existing native conservative arc-box construction, in 0.5-degree segments.
    # Positive X and nonpositive Z mean the true underside rises throughout 0..90.
    gaps=[]
    for start in np.arange(0,90,.5):
        radius=np.linalg.norm(np.max(np.abs(proposed),axis=0))
        padding=radius*np.deg2rad(.5)/2+.002
        low,high=proposed[0]-padding,proposed[1]+padding
        corners=[rotate(np.array([low[i] if s[i]<0 else high[i] for i in range(3)]),start+.25)
                 for s in itertools.product((-1,1),repeat=3)]
        gaps.append(min(c[2] for c in corners)-body_bounds[1,2])
    assert min(gaps)>0
    result={'result':'CURRENT_STEP_HULL_INTERSECTION_CONFIRMED','whole_game_acceptance':False,
            'native_geometry_probe':'gates/mcp/p2-gangway-runtime-geometry-1/result.json',
            'body_bounds_in_hinge_frame_cm':body_bounds.tolist(),'step_bounds_cm':bounds.tolist(),
            'witness':{'raise_degrees':.1,'step_point_cm':point.tolist(),
                       'body_local_point_cm':witness_local.tolist(),'strict_interior_margins_cm':margins.tolist()},
            'proposed_unapplied_derivative':{'change':'Raise only underside by4cm; preserve step top and XY footprint',
                        'bounds_cm':proposed.tolist(),'underside_hull_top_gap_cm':float(proposed[0,2]-body_bounds[1,2]),
                        'min_native_conservative_arc_box_vertical_gap_cm':float(min(gaps)),
                        'authored_or_imported':False,'full_world_motion_or_headset_verified':False},
            'limits':['Actual collider dimensions and poses; source rectangular step interpretation',
                      'Proposal requires Blender MCP source derivative and matching Unreal render/query/vehicle assets',
                      'World/hand/head clearance, full motion, stow/unmoor and return remain unproved']}
    out=ROOT/'gates/p2-gangway/clearance-analysis.json'
    out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
