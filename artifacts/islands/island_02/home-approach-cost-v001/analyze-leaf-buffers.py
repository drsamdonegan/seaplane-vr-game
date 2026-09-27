"""Read native render buffers; quantify topology before choosing a leaf simplification."""
from pathlib import Path
import hashlib, json, zipfile
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
H=Path(__file__).parent
proof=json.loads((H/'geometry-inventory.json').read_text())
section=next(s for lods in proof['representative_sections'].values() for lod in lods for s in lod['sections'] if 'buffers' in s)
data={}
for key,row in section['buffers'].items():
    p=H/row['path']
    if p.exists():raw=p.read_bytes()
    else:
        with zipfile.ZipFile(H/'native-leaf-buffers.zip') as archive:raw=archive.read(row['path'])
    assert hashlib.sha256(raw).hexdigest()==row['sha256']
    data[key]=np.frombuffer(raw,dtype='<u4' if row['typecode']=='I' else '<f4')
p=data['positions'].reshape(-1,3);tri=data['indices'].reshape(-1,3)
n=data['normals'].reshape(-1,3);uv=data['uv0'].reshape(-1,2);tangent=data['tangents'].reshape(-1,4)
assert len(p)==section['vertices'] and len(tri)==section['triangles']
def topology(vertices,indices):
    a=np.concatenate([indices[:,0],indices[:,1],indices[:,2]])
    b=np.concatenate([indices[:,1],indices[:,2],indices[:,0]])
    graph=coo_matrix((np.ones(len(a),dtype=np.uint8),(a,b)),shape=(len(vertices),len(vertices))).tocsr()
    count,labels=connected_components(graph,directed=False)
    vertex_counts=np.bincount(labels);triangle_counts=np.bincount(labels[indices[:,0]],minlength=count)
    vals,counts=np.unique(triangle_counts,return_counts=True)
    return labels,dict(components=int(count),maximum_vertices=int(vertex_counts.max()),maximum_triangles=int(triangle_counts.max()),triangles_per_component={str(int(v)):int(c) for v,c in zip(vals,counts)})
index_labels,index_stats=topology(p,tri)
welded,inv=np.unique(np.round(p.astype(np.float64)*10000).astype(np.int64),axis=0,return_inverse=True)
wp=welded.astype(np.float64)/10000;wt=inv[tri]
labels,welded_stats=topology(wp,wt)
attributes=np.concatenate([p,n,uv,tangent],axis=1)
exact_attribute_vertices=len(np.unique(attributes,axis=0))
component_triangles=np.bincount(labels[wt[:,0]])
order=np.argsort(labels);splits=np.flatnonzero(np.diff(labels[order]))+1
components=np.split(order,splits)
planarity=[];extent=[]
for ids in components:
    v=wp[ids];center=v.mean(axis=0)
    _,_,axes=np.linalg.svd(v-center,full_matrices=False)
    planarity.append(float(np.max(np.abs((v-center)@axes[-1]))))
    extent.append(float(np.linalg.norm(v.max(axis=0)-v.min(axis=0))))
planarity=np.array(planarity);extent=np.array(extent)
report=dict(result='NATIVE_LEAF_TOPOLOGY_ANALYZED',mesh=next(k for k,v in proof['representative_sections'].items() if any('buffers' in s for lod in v for s in lod['sections'])),lod=0,material_slot=section['slot'],vertices=len(p),triangles=len(tri),exact_position_normal_uv_tangent_unique_vertices=exact_attribute_vertices,exact_duplicate_vertex_fraction=1-exact_attribute_vertices/len(p),index_connected=index_stats,position_welded_0_0001cm=welded_stats,components_planar_to_0_001cm=int(np.sum(planarity<.001)),components_total=len(components),planarity_cm_percentiles={str(q):float(np.percentile(planarity,q)) for q in (0,50,90,99,100)},component_extent_cm_percentiles={str(q):float(np.percentile(extent,q)) for q in (0,50,90,99,100)},scope='Read-only one mature tree LOD0 native leaf section. Position weld is analysis only and not an asset edit. Attribute deduplication ignores any unexported attributes and does not prove a safe optimization.',production_changed=False)
(H/'leaf-topology.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
