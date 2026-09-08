"""Sample current native beach geometry and trace the inspected wetness graph."""
from pathlib import Path
import gzip,json
import numpy as np
ROOT=Path(__file__).resolve().parents[2];SOURCE=ROOT/'gates/mcp/beach-contact-inspect-1';OUT=ROOT/'gates/beach-contact'
r=json.loads((SOURCE/'result.json').read_text());rows=json.loads(gzip.decompress((SOURCE/'meshes.json.gz').read_bytes()))
beach=next(v for v in rows if v['part']=='NavRuntime_SM_NAV_Beach')
transform=r['surfaces']['NavRuntime_SM_NAV_Beach']['world_transform']
assert transform==dict(translation_cm=[0,0,0],rotation_xyzw=[0,0,0,1],scale=[1,1,1])
t=np.array(beach['source_triangles'],dtype=float)[:,:,:3]
xs=np.arange(6000,12001,1000,dtype=float);ys=np.arange(-22000,-9999,10,dtype=float)
height=np.full((len(ys),len(xs)),-np.inf)
for tri in t:
    xi=np.flatnonzero((xs>=tri[:,0].min()-1e-6)&(xs<=tri[:,0].max()+1e-6));yi=np.flatnonzero((ys>=tri[:,1].min()-1e-6)&(ys<=tri[:,1].max()+1e-6))
    if not len(xi) or not len(yi):continue
    x,y=np.meshgrid(xs[xi],ys[yi]);a,b,c=tri;den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
    if abs(den)<1e-8:continue
    u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den;v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den;w=1-u-v
    inside=(u>=-1e-8)&(v>=-1e-8)&(w>=-1e-8);idx=np.ix_(yi,xi)
    height[idx]=np.maximum(height[idx],np.where(inside,u*a[2]+v*b[2]+w*c[2],-np.inf))
profiles=[]
for i,x in enumerate(xs):
    z=height[:,i];segments=[];start=None
    mask=(z>=0)&(z<=70)
    for j,wet in enumerate(mask):
        if wet and start is None:start=j
        if start is not None and (not wet or j==len(mask)-1):
            end=j if wet else j-1;segments.append(dict(y_range_cm=[float(ys[start]),float(ys[end])],sampled_width_cm=float(ys[end]-ys[start]),height_range_cm=[float(z[start]),float(z[end])]))
            start=None
    profiles.append(dict(x_cm=float(x),wet_band_segments=segments))
mat=r['materials'][r['surfaces']['NavRuntime_SM_NAV_Beach']['materials'][0]];graph=r['graphs'][mat['parent_chain'][-1]]
nodes={n['node']:n for n in graph['nodes']}
def upstream(output):
    todo=[graph['outputs'][output]['node']];seen=set()
    while todo:
        path=todo.pop()
        if path is None or path in seen:continue
        seen.add(path);todo+=nodes[path]['input_nodes_in_native_order']
    return sorted(n['properties']['parameter_name'] for key,n in nodes.items() if key in seen and n['class']=='MaterialExpressionScalarParameter')
proof=dict(result='CONTACT_MEASURED',native_observation_errors=r['observation_errors'],water_transform=r['surfaces']['GEN_Sea']['world_transform'],wet_parameters={k:v for k,v in mat['parameters']['scalar'].items() if 'Wet' in k},reachable_base_parameters=upstream('MP_BASE_COLOR'),reachable_roughness_parameters=upstream('MP_ROUGHNESS'),profiles=profiles,scope='10cm samples along seven world-Y profiles; not perpendicular shoreline width or complete collision proof. Reachability establishes connected nodes, not exact whole-graph semantic parity.')
np.savez_compressed(OUT/'height-profiles.npz',xs=xs,ys=ys,height=height)
(OUT/'contact-measurements.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof))
