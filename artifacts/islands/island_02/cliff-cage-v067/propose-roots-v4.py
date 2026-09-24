"""Measure explicit re-grounding proposals; do not move or save source plants."""
from pathlib import Path
import bpy,numpy as np,json,math,copy,time,os,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def run():
    assert not bpy.data.is_dirty and not (H/'root-proposal-v4-review.json').exists();start=time.monotonic()
    q=json.loads((H.with_name('canopy-v026')/'authoring-config.json').read_text());criteria=q['distribution'];original=json.loads((H.with_name('canopy-v026')/'manifest.json').read_text())['placements'];rows=copy.deepcopy(original)
    d=np.load(H/'finished-exterior.npz');v=d['vertices'];f=d['triangles'];tree=BVHTree.FromPolygons([Vector(p) for p in v],f.tolist(),all_triangles=True)
    oldxy=np.array([p['location_m'][:2] for p in original]);radii=np.array([p['radius_m'] for p in rows]);required=criteria['spacing_factor']*(radii[:,None]+radii[None,:]);old_dist=np.linalg.norm(oldxy[:,None]-oldxy[None,:],axis=2);old_exceptions=(old_dist+1e-6<required);np.fill_diagonal(old_exceptions,True)
    xy=oldxy.copy();controls=[];failed=[]
    def ground(x,y):
        hit,n,face,dist=tree.ray_cast(Vector((x,-y,110)),Vector((0,0,-1)),150)
        return (float(hit.z),float(n.z),int(face)) if hit is not None else None
    def candidate(i,x,y):
        hit=ground(x,y);feet=[ground(x+a,y+b) for a,b in [(0.3,0),(-.3,0),(0,.3),(0,-.3)]]
        if not hit or not all(feet):return None
        relief=max(p[0] for p in feet)-min(p[0] for p in feet)
        if hit[0]<criteria['minimum_height_m'] or hit[1]<criteria['minimum_normal_z'] or relief>criteria['maximum_root_relief_m']:return None
        pos=np.array([x,y,hit[0]-criteria['root_sink_m']],np.float32).astype(float)
        # Repeat at the actual float32 authored XY, not just the search coordinate.
        exact=ground(pos[0],pos[1]);feet=[ground(pos[0]+a,pos[1]+b) for a,b in [(0.3,0),(-.3,0),(0,.3),(0,-.3)]]
        if not exact or not all(feet):return None
        relief=max(p[0] for p in feet)-min(p[0] for p in feet)
        if exact[0]<criteria['minimum_height_m'] or exact[1]<criteria['minimum_normal_z'] or relief>criteria['maximum_root_relief_m']:return None
        pos[2]=float(np.float32(exact[0]-criteria['root_sink_m']))
        delta=pos-np.array(original[i]['location_m']);bounds=np.array(original[i]['bounds_m'])+delta
        if any(np.all(bounds[0]<=p['high']) and np.all(bounds[1]>=p['low']) for p in q['protected_prisms_m']):return None
        distances=np.linalg.norm(xy-pos[:2],axis=1)
        if np.any((distances+1e-6<required[i])&~old_exceptions[i]):return None
        return dict(location_m=pos.tolist(),ground_z_m=exact[0],ground_mesh='SM_Island02_Continuous67',root_relief_m=relief,bounds_m=bounds.tolist()),dict(normal_z=exact[1],face=exact[2],root_relief_m=relief,delta_m=delta.tolist())
    for i,row in enumerate(rows):
        x,y=oldxy[i];found=candidate(i,x,y)
        if not found:
            options=[]
            for radius in [.005,.01,.02,.04,.06,.08,.10,.15,.20,.30,.45,.60,.90,1.20,1.50,2.0,2.5,3.0,4.0,5.0,6.0,8.0]:
                for step in range(64):
                    a=2*math.pi*step/64;found=candidate(i,x+radius*math.cos(a),y+radius*math.sin(a))
                    if found:
                        delta=np.array(found[1]['delta_m']);options.append((float(np.linalg.norm(delta[:2])+.7*abs(delta[2])),found))
            found=min(options,key=lambda p:p[0])[1] if options else None
        if not found:failed.append(row['id']);continue
        row.update(found[0]);xy[i]=row['location_m'][:2];controls.append(dict(id=row['id'],**found[1]))
    new_dist=np.linalg.norm(xy[:,None]-xy[None,:],axis=2);new_exceptions=(new_dist+1e-6<required)&~old_exceptions
    assert not new_exceptions.any()
    result=dict(result='ROOT67_PROPOSAL_PASS_PENDING_AUTHORED_SOURCE' if not failed else 'ROOT67_PROPOSAL_INCOMPLETE',pid=os.getpid(),plants=len(rows),supported=len(controls),failed_ids=failed,xy_adjusted=sum(np.linalg.norm(r['delta_m'][:2])>.0001 for r in controls),maximum_horizontal_shift_m=max(np.linalg.norm(r['delta_m'][:2]) for r in controls),maximum_vertical_shift_m=max(abs(r['delta_m'][2]) for r in controls),new_scatter_metric_exceptions=0,protected_prisms_pass=True,source_plants_moved=False,source63_clean=not bpy.data.is_dirty,source_saved=False,elapsed=time.monotonic()-start,scope='Explicit float32 placement proposals and actual final mesh first-hit root controls; source poses have not been authored and native roots remain unqualified.')
    result=json.loads(json.dumps(result,default=lambda x:x.item() if isinstance(x,np.generic) else x))
    for name,data in [('root-proposal-v4-review.json',result),('root-proposals-v4.json',dict(placements=rows,controls=controls))]:(H/name).write_text(json.dumps(data,indent=2)+'\n')
    return result
