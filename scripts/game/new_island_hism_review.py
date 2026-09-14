"""Refresh unchanged poses and check native HISM bounds/spatial queries after editor ticks."""
import math

def refresh(component,poses):
    if not component.batch_update_instances_transforms(0,poses,True,True,True):
        raise RuntimeError('Native same-pose HISM refresh failed')

def check(N,component,poses):
    U=N.U
    if component.get_instance_count()!=len(poses):raise RuntimeError('Instance count changed')
    transform=component.get_world_transform()
    if math.dist(N.xyz(transform.translation),[0,0,0])>.0001 or math.dist(N.xyz(transform.scale3d),[1,1,1])>1e-8 or abs(abs(transform.rotation.w)-1)>1e-8:
        raise RuntimeError('Inspected identity HISM component required for world-box controls')
    box=component.static_mesh.get_bounding_box();low=N.xyz(box.min);high=N.xyz(box.max)
    bounds=[];max_pose_error=0.
    for i,expected in enumerate(poses):
        actual=component.get_instance_transform(i,True);a=N.pose(actual);b=N.pose(expected)
        error=max(abs(x-y) for key in a for x,y in zip(a[key],b[key]));max_pose_error=max(max_pose_error,error)
        if error>1e-10:raise RuntimeError('Same-pose refresh moved a retained instance')
        corners=[N.xyz(actual.transform_location(U.Vector(x,y,z))) for x in (low[0],high[0]) for y in (low[1],high[1]) for z in (low[2],high[2])]
        bounds.append([[min(v[k] for v in corners) for k in range(3)],[max(v[k] for v in corners) for k in range(3)]])
    expected=[[min(b[0][k] for b in bounds) for k in range(3)],[max(b[1][k] for b in bounds) for k in range(3)]]
    centre,extent,_=U.SystemLibrary.get_component_bounds(component);actual=[N.xyz(centre-extent),N.xyz(centre+extent)]
    error=max(abs(actual[j][k]-expected[j][k]) for j in range(2) for k in range(3))
    if error>.1:raise RuntimeError('Native component bounds differ from transformed mesh boxes: '+str(error)+' cm')
    queries=[]
    # UE5.8 GetInstancesOverlappingBox tests transformed mesh AABBs after cluster-tree
    # traversal. Compare the exact public predicate to six inset face-centre probes per
    # instance; broad group coverage alone can miss stale bounds after a mesh swap.
    for i,b in enumerate(bounds):
        for axis in range(3):
            for side in (0,1):
                point=[(b[0][k]+b[1][k])*.5 for k in range(3)]
                point[axis]=b[side][axis]+(1 if side==0 else -1)
                lo=[v-.2 for v in point];hi=[v+.2 for v in point]
                wanted=[j for j,c in enumerate(bounds) if all(c[0][k]<=hi[k] and c[1][k]>=lo[k] for k in range(3))]
                query=U.Box();query.min=U.Vector(*lo);query.max=U.Vector(*hi);query.is_valid=True
                found=sorted(component.get_instances_overlapping_box(query,True))
                if found!=wanted:raise RuntimeError('Native spatial query differs at instance '+str(i)+' face '+str((axis,side))+': '+str((wanted,found)))
                queries.append(dict(instance=i,axis=axis,side=side,centre_cm=point,expected=wanted,actual=found))
    return dict(component=component.get_path_name(),mesh=component.static_mesh.get_path_name(),instances=len(poses),
        expected_bounds_cm=expected,actual_bounds_cm=actual,maximum_bounds_error_cm=error,maximum_pose_error=max_pose_error,
        spatial_queries=queries,scope='Public native bounds and independent transformed-box overlap checks after same-pose refresh. Internal build counters are not exposed.')
