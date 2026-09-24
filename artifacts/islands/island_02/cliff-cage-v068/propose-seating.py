from pathlib import Path
import bpy,numpy as np,json,math,time,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('cliff-cage-v067')
def run():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==(P/'DriftwoodCove_ContinuousStudy.blend').resolve();assert not (H/'seating-proposal-review.json').exists();start=time.monotonic()
    cfg=json.loads((H/'seating-config.json').read_text());canopy=json.loads((H.with_name('canopy-v026')/'authoring-config.json').read_text());criteria=canopy['distribution'];old=json.loads((H.with_name('canopy-v026')/'manifest.json').read_text())['placements'];diagnosis=json.loads((H/'footprint-review.json').read_text());data=np.load(H/'footprint-samples.npz');samples=data['points'];gaps=data['gap_m'];sampleids=data['plant_ids']
    plants=[bpy.data.objects[f'Island02_Tree_{i:04d}'] for i in range(822)];origin=np.array([list(o.location) for o in plants]);poses=origin.copy();radii=np.array([p['radius_m'] for p in old]);required=criteria['spacing_factor']*(radii[:,None]+radii[None,:]);distance=np.linalg.norm(origin[:,None,:2]-origin[None,:,:2],axis=2);allowed=distance+1e-6<required;np.fill_diagonal(allowed,True)
    bvh=BVHTree.FromObject(bpy.data.objects['SM_Island02_Continuous67'],bpy.context.evaluated_depsgraph_get());controls=[];failed=[];attempts=0
    bounds=np.array([[list(o.matrix_world@Vector(c)) for c in o.bound_box] for o in plants]);local_bounds=[(x.min(0),x.max(0)) for x in bounds]
    def hit(x,y):
        p,n,face,d=bvh.ray_cast(Vector((x,y,110)),Vector((0,0,-1)),160);return (float(p.z),float(n.z)) if p is not None else None
    for row in sorted(diagnosis['rows'],key=lambda x:-x['maximum_gap_m']):
        i=row['id']
        if row['maximum_gap_m']<=cfg['maximum_footprint_gap_m']:continue
        indices=np.flatnonzero(sampleids==i);indices=indices[np.argsort(-gaps[indices])];offset=samples[indices].astype(float)-origin[i]
        found=None
        for radius in cfg['radii_m']:
            options=[]
            for step in range(cfg['angles_per_ring']):
                attempts+=1;angle=step*2*math.pi/cfg['angles_per_ring'];x,y=(origin[i,:2]+radius*np.array([math.cos(angle),math.sin(angle)])).astype(np.float32).astype(float)
                if np.any((np.linalg.norm(poses[:,:2]-[x,y],axis=1)+1e-6<required[i])&~allowed[i]):continue
                g=hit(x,y)
                if not g or g[0]<criteria['minimum_height_m'] or g[1]<criteria['minimum_normal_z']:continue
                z=float(np.float32(g[0]-criteria['root_sink_m']))
                if abs(z-origin[i,2])>cfg['maximum_vertical_change_m']:continue
                feet=[hit(x+a,y+b) for a,b in [(0.3,0),(-.3,0),(0,.3),(0,-.3)]]
                if not all(feet):continue
                relief=max(t[0] for t in feet)-min(t[0] for t in feet)
                if relief>criteria['maximum_root_relief_m']:continue
                pos=np.array([x,y,z]);delta=pos-origin[i];bb=(np.array(local_bounds[i])+delta)*[1,-1,1];lo=bb.min(0);hi=bb.max(0)
                if any(np.all(lo<=p['high']) and np.all(hi>=p['low']) for p in canopy['protected_prisms_m']):continue
                maximum=-float('inf');valid=True
                for pt in offset+pos:
                    base=hit(pt[0],pt[1])
                    if not base:valid=False;break
                    gap=float(pt[2]-base[0]);maximum=max(maximum,gap)
                    if gap>cfg['maximum_footprint_gap_m']:valid=False;break
                if valid:options.append((float(np.linalg.norm(delta[:2])+.7*abs(delta[2])),dict(id=i,location_blender_m=pos.tolist(),delta_m=delta.tolist(),normal_z=g[1],ground_z_m=g[0],root_relief_m=relief,maximum_footprint_gap_m=maximum)))
            if options:found=min(options,key=lambda x:x[0])[1];break
        if found:poses[i]=found['location_blender_m'];controls.append(found)
        else:failed.append(i)
        (H/'seating-proposal-progress.json').write_text(json.dumps(dict(processed=len(controls)+len(failed),adjusted=len(controls),failed=failed,attempts=attempts,elapsed=time.monotonic()-start),indent=2))
    newbad=(np.linalg.norm(poses[:,None,:2]-poses[None,:,:2],axis=2)+1e-6<required)&~allowed;assert not newbad.any()
    result=dict(result='SOURCE68_SEATING_PROPOSAL_COMPLETE' if not failed else 'SOURCE68_SEATING_PROPOSAL_INCOMPLETE',pid=os.getpid(),affected=233,supported=822-len(failed),adjusted=len(controls),failed_ids=failed,maximum_xy_change_m=max(np.linalg.norm(c['delta_m'][:2]) for c in controls),maximum_z_change_m=max(abs(c['delta_m'][2]) for c in controls),new_spacing_exceptions=0,attempts=attempts,source_plants_moved=False,source_clean=not bpy.data.is_dirty,elapsed=time.monotonic()-start)
    (H/'seating-proposal-review.json').write_text(json.dumps(result,indent=2)+'\n');(H/'seating-proposal.json').write_text(json.dumps(dict(poses=poses.tolist(),controls=controls),indent=2)+'\n');return result
