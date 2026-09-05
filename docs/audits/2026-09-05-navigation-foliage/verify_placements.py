"""Independent host source verification, including projected-bin highest-surface queries."""
from pathlib import Path
from collections import defaultdict, Counter
import csv, hashlib, json, math, sys
import numpy as np
from scipy.spatial import cKDTree

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'scripts/aircraft'))
import verify_secondary_fbx as FBX
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def require(value,message):
    if not value:raise AssertionError(message)

class VerticalSurface:
    """Full projected triangle bins; no Blender BVH or nearest-centre approximation."""
    def __init__(self,plan):
        self.names=sorted(plan['terrain_sources']);tri=[];green=[];sector=[];face=[];self.starts={};self.counts={}
        for j,name in enumerate(self.names):
            r=plan['terrain_sources'][name];require(sha(r['file'])==r['sha256'],'Terrain source '+name);d=np.load(r['file'])
            self.starts[name]=sum(len(a) for a in tri);self.counts[name]=len(d['faces'])
            tri.append(d['verts'][d['faces']].astype(np.float64));green.append(d['masks'][d['faces'],1]);sector.extend([j]*len(d['faces']));face.extend(range(len(d['faces'])))
        self.tri=np.concatenate(tri);self.green=np.concatenate(green);self.sector=np.array(sector);self.face=np.array(face)
        self.a=self.tri[:,0];self.u=self.tri[:,1]-self.a;self.v=self.tri[:,2]-self.a
        self.det=self.u[:,0]*self.v[:,1]-self.u[:,1]*self.v[:,0]
        self.normal=np.cross(self.u,self.v);self.normal/=np.maximum(np.linalg.norm(self.normal,axis=1)[:,None],1e-12)
        self.size=32.;self.bins=defaultdict(list);lo=np.floor(self.tri[:,:,:2].min(1)/self.size).astype(int);hi=np.floor(self.tri[:,:,:2].max(1)/self.size).astype(int)
        for i in np.flatnonzero(abs(self.det)>1e-12):
            for x in range(lo[i,0],hi[i,0]+1):
                for y in range(lo[i,1],hi[i,1]+1):self.bins[(x,y)].append(int(i))
        self.bins={k:np.array(v,dtype=int) for k,v in self.bins.items()}
    def sample(self,points):
        points=np.array(points);groups=defaultdict(list)
        for i,key in enumerate(np.floor(points/self.size).astype(int)):groups[tuple(key)].append(i)
        height=np.full(len(points),-np.inf);face=np.full(len(points),-1,int);bary=np.zeros((len(points),3))
        for key,indices in groups.items():
            ids=self.bins.get(key)
            if ids is None:continue
            a=self.a[ids];u=self.u[ids];v=self.v[ids];det=self.det[ids]
            for start in range(0,len(indices),64):
                ii=np.array(indices[start:start+64]);p=points[ii,None,:]-a[None,:,:2]
                b=(p[:,:,0]*v[None,:,1]-p[:,:,1]*v[None,:,0])/det
                d=(u[None,:,0]*p[:,:,1]-u[None,:,1]*p[:,:,0])/det
                valid=(b>=-1e-8)&(d>=-1e-8)&(b+d<=1+1e-8)
                z=a[None,:,2]+b*u[None,:,2]+d*v[None,:,2];z[~valid]=-np.inf
                pick=z.argmax(1);maximum=z[np.arange(len(ii)),pick];height[ii]=maximum;face[ii]=ids[pick]
                bary[ii]=np.stack((1-b[np.arange(len(ii)),pick]-d[np.arange(len(ii)),pick],b[np.arange(len(ii)),pick],d[np.arange(len(ii)),pick]),axis=1)
        require(np.isfinite(height).all(),'Every queried root has a terrain surface')
        return height,face,bary

def boxes_from_sources(nav,boarding,c):
    lane=nav['lane'];start=np.array(lane['start_source_m']);end=np.array(lane['end_source_m']);width=lane['width_m']/2
    require(start[0]==end[0]==0 and lane['length_m']==900 and lane['width_m']==30,'Pinned straight takeoff lane')
    boxes=[('takeoff_lane',[[-width,end[1]],[width,start[1]]])]
    bundle=(HERE/c['navigation_bundle']).resolve();moving=[]
    for row in nav['assets']:
        if row['role']!='render' or len(row['lods'])!=1:continue
        d=np.load(bundle/'persisted'/(row['mesh_name']+'.npz'));v=d['verts'].astype(float)
        if row['moving_with_gangway']:moving.extend(v.tolist())
        world=v+row['placement_source_m'];pad=c['dock_padding_m'];boxes.append((row['mesh_name'],[world[:,:2].min(0)-pad,world[:,:2].max(0)+pad]))
    moving=np.array(moving);pivot=np.array(nav['gangway']['pivot_source_m']);radius=np.linalg.norm(moving[:,[0,2]],axis=1).max();pad=c['dock_padding_m']
    boxes.append(('gangway_entire_rotation',[[pivot[0]-radius-pad,pivot[1]+moving[:,1].min()-pad],[pivot[0]+radius+pad,pivot[1]+moving[:,1].max()+pad]]))
    folder=HERE.parent/'2026-09-05-aircraft-boarding-source/candidate-v2';source=json.loads((folder/'source-profile.json').read_text());aircraft=[]
    for name in sorted(FBX.RENDER):
        r=source['records'][name];require(sha(folder/r['path'])==r['sha256'],'Frozen aircraft part '+name)
        d=np.load(folder/r['path']);aircraft.append(d['vertices_source_cm']*.01)
    v=np.concatenate(aircraft);a=math.radians(boarding['aircraft_pose']['heading_source_deg']);rotation=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])
    world=v@rotation.T+boarding['aircraft_pose']['source_root_world_m'];forward=rotation@np.array([10,0,0]);swept=np.concatenate((world,world+forward));pad=c['aircraft_padding_m']
    boxes.append(('full_aircraft_berth_and_10m', [swept[:,:2].min(0)-pad,swept[:,:2].max(0)+pad]))
    return [(name,np.array(b)) for name,b in boxes]

def geometry_clearance(rows,prototypes,boxes,route,radius):
    n=len(rows);position=np.array([r['position_source_m'] for r in rows]);q=np.array([r['quaternion_source_xyzw'] for r in rows]);lo=np.zeros((n,2));hi=np.zeros((n,2));radii=np.zeros(n)
    require(np.max(abs(q[:,:2]))==0,'Vertical source tree growth')
    angle=2*np.arctan2(q[:,2],q[:,3]);co=np.cos(angle);si=np.sin(angle)
    for name,p in prototypes.items():
        ids=np.array([i for i,r in enumerate(rows) if r['prototype_id']==name],dtype=int)
        if not len(ids):continue
        lower,upper=np.array(p['bounds_local_m'])[:,:2];middle=(lower+upper)/2;half=(upper-lower)/2
        centre=position[ids,:2]+np.stack((co[ids]*middle[0]-si[ids]*middle[1],si[ids]*middle[0]+co[ids]*middle[1]),axis=1)
        extent=np.stack((abs(co[ids])*half[0]+abs(si[ids])*half[1],abs(si[ids])*half[0]+abs(co[ids])*half[1]),axis=1)
        lo[ids]=centre-extent;hi[ids]=centre+extent;radii[ids]=max(math.hypot(x,y) for x in (lower[0],upper[0]) for y in (lower[1],upper[1]))
    clearances={}
    for name,(a,b) in boxes:
        delta=np.maximum(np.maximum(a-hi,lo-b),0);distance=np.linalg.norm(delta,axis=1)
        require((distance>0).all(),'Tree envelope intersects '+name);clearances[name]=float(distance.min())
    route_distance=np.full(n,np.inf)
    for a,b in zip(route,route[1:]):
        a=np.array(a);v=np.array(b)-a;t=np.clip(((position[:,:2]-a)@v)/(v@v),0,1)
        route_distance=np.minimum(route_distance,np.linalg.norm(position[:,:2]-(a+t[:,None]*v),axis=1))
    lower=route_distance-radii-radius;require((lower>0).all(),'Tree envelope intersects shore route')
    return {'reserved_box_minimum_separation_m':clearances,'shore_route_minimum_clearance_lower_bound_m':float(lower.min())}

def main():
    c=json.loads((HERE/'placement-config.json').read_text());profile=json.loads((HERE/'runtime-profile.json').read_text());plan=json.loads((HERE/'planned-placements.json').read_text());inventory=json.loads((HERE/'prototype-inventory.json').read_text())
    require(sha(HERE/profile['source_blend'])==profile['source_blend_sha256'],'Source blend binding')
    require(sha(HERE/'planned-placements.json')==profile['planned_placements_sha256'],'Plan binding');require(sha(HERE/'placement-config.json')==profile['config_sha256']==plan['config_sha256'],'Config binding')
    require(sha(HERE/'prototype-inventory.json')==profile['prototype_inventory_sha256'],'Prototype binding');require(sha(HERE/profile['persisted_instances'])==profile['persisted_instances_sha256'],'Persisted instance binding')
    folder=(HERE/c['navigation_bundle']).resolve();nav=json.loads((folder/'runtime-profile.json').read_text());require(sha(folder/'runtime-profile.json')==c['navigation_profile_sha256'],'Frozen navigation profile');require(sha(folder/'Island_Navigable_Runtime.blend')==c['navigation_blend_sha256'],'Frozen navigation source')
    fbx=Path(c['foliage_bundle'])/'foliage_meshes/Foliage_Sources.fbx';require(sha(fbx)==c['foliage_fbx_sha256'],'Frozen foliage FBX');source=FBX._read_fbx(fbx,FBX._parser());prototypes={r['id']:r for r in inventory['prototypes']};prototype_errors={}
    for name,r in prototypes.items():
        require(sha(HERE/r['array_file'])==r['array_sha256'],'Prototype arrays');a=np.load(HERE/r['array_file']);g=source['geometry'][name]
        # Specific pinned file: source-metre vertex rows, ModelScale100 plus axis conversion.
        expected=np.array(g['raw_vertices_cm']).reshape(-1,3);require(a['verts'].shape==expected.shape,'Prototype vertex count')
        error=float(np.max(abs(a['verts']-expected)));require(error<1e-5,'Preserved prototype physical geometry '+name);prototype_errors[name]=error
        require(len(a['faces'])==sum(len(f)-2 for f in g['faces'])==r['triangles'],'Prototype triangle budget')
        require(sha(r['uasset_file'])==r['uasset_sha256'],'Current mapped Unreal package changed')
    rows=json.loads((HERE/profile['persisted_instances']).read_text())['instances'];require(len(rows)==profile['instance_count']==len(plan['instances']),'Exact instance count')
    require(len({r['id'] for r in rows})==len(rows),'Unique stable instance IDs')
    for r,wanted in zip(rows,plan['instances']):
        require(r['id']==wanted['id'] and r['prototype_id']==wanted['prototype_id'] and r['batch_id']==wanted['batch_id'],'Stable identity/prototype binding')
        require(r['scale']==[1,1,1],'Unchanged physical scale');require(np.max(abs(np.array(r['position_source_m'])-wanted['position_source_m']))<.0001,'Saved placement precision')
        q=np.array(r['quaternion_source_xyzw']);require(abs(np.linalg.norm(q)-1)<1e-6 and q[3]>=0,'Unit canonical orientation')
        require(np.allclose(r['position_unreal_cm'],np.array(r['position_source_m'])*[100,-100,100],rtol=0,atol=1e-9),'Exactly one source-to-Unreal position conversion')
        require(np.allclose(r['quaternion_unreal_xyzw'],q*[-1,1,-1,1],rtol=0,atol=1e-9),'Quaternion reflection')
    byid={r['id']:r for r in rows};csv_ids=[]
    for b in profile['batches']:
        path=HERE/b['csv'];require(sha(path)==b['csv_sha256'],'Batch CSV binding')
        with path.open(newline='') as stream:items=list(csv.DictReader(stream))
        require(len(items)==b['count'],'Batch count')
        for item in items:
            row=byid[item['instance_id']];require(row['prototype_id']==b['prototype_id'],'Batch prototype');actual=[float(item[k]) for k in ('x_m','y_m','z_m','qx','qy','qz','qw','sx','sy','sz')]
            require(actual==row['position_source_m']+row['quaternion_source_xyzw']+row['scale'],'CSV exact saved transform');csv_ids.append(row['id'])
    require(set(csv_ids)==set(byid) and len(csv_ids)==len(rows),'One batch membership per instance')
    positions=np.array([r['position_source_m'] for r in rows]);nearest=cKDTree(positions[:,:2]).query(positions[:,:2],k=2)[0][:,1]
    require(nearest.min()>=c['minimum_tree_spacing_m']-.0001,'Source trunk spacing')
    surface=VerticalSurface(plan);foot=c['root_footprint_radius_m'];points=np.concatenate([positions[:,:2]+offset for offset in ((0,0),(foot,0),(-foot,0),(0,foot),(0,-foot))])
    heights,faces,bary=surface.sample(points);allowed={surface.names.index(n) for n in c['eligible_sectors']}
    require(set(surface.sector[faces]).issubset(allowed),'Highest surfaces are the eligible plateau/ridge')
    require(surface.normal[faces,2].min()>=math.cos(math.radians(c['max_ground_slope_deg']))-1e-6,'Actual support slope')
    green=np.sum(surface.green[faces]*bary,axis=1);require(green.min()>=c['minimum_moss_mask']-1e-5,'Actual support moss mask')
    offsets=np.array([r['terrain']['root_offset_m'] for r in rows]);ground_error=abs(positions[:,2]-offsets-heights[:len(rows)])
    require(ground_error.max()<.0003,'Saved origins on actual highest surfaces')
    spans=np.ptp(heights.reshape(5,len(rows)),axis=0);require(spans.max()<=c['maximum_root_height_span_m']+.0003,'Five-point root support span')
    binding_error=0.
    for r in rows:
        # The persisted barycentric binding reconstructs the originally sampled source point.
        name=r['terrain']['sector'];index=r['terrain']['triangle_index'];require(0<=index<surface.counts[name],'Unique source triangle binding')
        t=surface.tri[surface.starts[name]+index];point=np.array(r['terrain']['barycentric'])@t
        binding_error=max(binding_error,float(np.max(abs(point[:2]-np.array(r['position_source_m'][:2])))))
    require(binding_error<.0001,'Persisted triangle-coordinate binding')
    boarding_file=HERE.parent/'2026-09-05-aircraft-boarding-source/candidate-v2/runtime-profile.json';require(sha(boarding_file)==plan['exclusions']['boarding_profile_sha256'],'Frozen boarding profile')
    boarding=json.loads(boarding_file.read_text());boxes=boxes_from_sources(nav,boarding,c);clearance=geometry_clearance(rows,prototypes,boxes,nav['shore_route']['waypoints_source_m'],c['route_clearance_radius_m'])
    controls=[]
    for label,point in (('lane_occupied',[0,-300,30]),('berth_occupied',[86.65,155.7,30]),('route_occupied',[79.65,180,30])):
        bad={**rows[0],'position_source_m':point}
        try:geometry_clearance([bad],prototypes,boxes,nav['shore_route']['waypoints_source_m'],c['route_clearance_radius_m'])
        except AssertionError:controls.append(label)
        else:raise AssertionError('Accepted occupied protected volume')
    report={'schema':1,'status':'PASS_SAVED_SOURCE_PLACEMENT_ONLY','acceptance_eligible':False,'runtime_profile_sha256':sha(HERE/'runtime-profile.json'),'collector_sha256':sha(__file__),
        'instances':len(rows),'prototype_max_coordinate_errors_m':prototype_errors,'highest_surface_points_checked':len(points),'terrain_triangles':len(surface.tri),
        'minimum_trunk_spacing_m':float(nearest.min()),'maximum_actual_root_ground_error_m':float(ground_error.max()),'maximum_root_support_span_m':float(spans.max()),
        'maximum_source_triangle_binding_error_m':binding_error,'maximum_support_slope_deg':float(np.degrees(np.arccos(surface.normal[faces,2])).max()),
        'minimum_support_moss_mask':float(green.min()),'clearance':clearance,'negative_controls_rejected':controls,
        'limits':['Five support points per trunk, not continuous root/terrain collision','Conservative full-tree XY bounds protect fixed source route, berth and gangway; actual runtime motion untested','Single-LOD source cost and native shader/culling/stereo performance remain unaccepted']}
    out=HERE/'placement-verification.json';require(not out.exists(),'Preserve prior verification');out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:report[k] for k in ('status','instances','highest_surface_points_checked','minimum_trunk_spacing_m','maximum_actual_root_ground_error_m','maximum_root_support_span_m','clearance','negative_controls_rejected')},indent=2))
if __name__=='__main__':main()
