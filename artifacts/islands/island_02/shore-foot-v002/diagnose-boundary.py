"""Read-only investigation of the newly protected shoreline boundary."""
from pathlib import Path
import bpy,numpy as np,json,runpy
from mathutils.kdtree import KDTree
H=Path(__file__).parent
def run():
    S=H.with_name('cliff-cage-v070')/'DriftwoodCove_AngularStudy.blend';assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve();G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];m=bpy.data.objects['SM_Island02_Continuous69'].data;q=json.loads((H/'attempt1/config.json').read_text());v=arr(m.vertices,'co',3,np.float32);original_faces=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3);roles=arr(m.polygons,'material_index',1,np.int32);uv=arr(m.uv_layers.active.data,'uv',2,np.float32);f,uv,topo=runpy.run_path(str(H/'band-topology.py'))['prepare'](m,v,original_faces,roles,uv,[q['height_support_m'][0],q['height_support_m'][-1]]);lib=runpy.run_path(str(H/'author-source.py'));source=(H/'attempt1/author-source.py').read_text();a=source.index('        p=v.astype(float)');b=source.index('        # Keep every unchanged corner normal',a);code='\n'.join(line[8:] for line in source[a:b].splitlines());scope=dict(np=np,KDTree=KDTree,v=v,f=f,roles=roles,original_faces=original_faces,topology_changed=np.any(f!=original_faces,axis=1),smooth=lib['smooth'],q=q);exec(code,scope);base=scope['new'].copy();protected=scope['protected_vertices'];tree=KDTree(len(protected))
    for i,index in enumerate(protected):tree.insert(v[index],i)
    tree.balance();distance=np.zeros(len(v));ids=np.flatnonzero(scope['eligible'])
    for i in ids:distance[i]=tree.find(v[i])[2]
    rows=[]
    for fade in [0,3]:
        mask=np.ones(len(v)) if fade==0 else lib['smooth'](0,fade,distance);new=(v.astype(float)+(base-v)*mask[:,None]).astype(np.float32);moved=np.any(new!=v,axis=1);affected=moved[f].any(1)|scope['topology_changed'];index=np.flatnonzero(affected);a=v[f[index]].astype(float);b=new[f[index]].astype(float);an=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);bn=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]);aa=np.linalg.norm(an,axis=1);ba=np.linalg.norm(bn,axis=1);cos=(an*bn).sum(1)/np.maximum(aa*ba,1e-25);bad=np.flatnonzero(cos<=0);rows.append(dict(protection_fade_m=fade,bad_faces=len(bad),minimum_cos=float(cos.min()),minimum_area_ratio=float((ba/aa).min()),maximum_projection_m=float(np.linalg.norm(new-v,axis=1).max()),bad_examples=[dict(face=int(index[j]),z=a[j,:,2].tolist(),protect_distance=distance[f[index[j]]].tolist(),cos=float(cos[j])) for j in bad[:12]]))
    r=dict(result='PROTECTED_SHORELINE_BOUNDARY_DIAGNOSED',proposals=rows,source_unchanged=not bpy.data.is_dirty);(H/'boundary-diagnosis.json').write_text(json.dumps(r,indent=2)+'\n');return r
