"""Locate rejected face rotations on the unsaved first shoreline proposal."""
from pathlib import Path
import bpy,numpy as np,json,runpy
from mathutils.kdtree import KDTree
H=Path(__file__).parent
def run():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==(H.with_name('cliff-cage-v070')/'DriftwoodCove_AngularStudy.blend').resolve()
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];m=bpy.data.objects['SM_Island02_Continuous69'].data;v=arr(m.vertices,'co',3,np.float32);f=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3);roles=arr(m.polygons,'material_index',1,np.int32)
    original_faces=f.copy();uv=arr(m.uv_layers.active.data,'uv',2,np.float32);f,uv,topo=runpy.run_path(str(H/'band-topology.py'))['prepare'](m,v,f,roles,uv,[-12,1.4]);(H/'topology-diagnosis.json').write_text(json.dumps(topo,indent=2))
    lib=runpy.run_path(str(H/'author-source.py'));code=(H/'author-source.py').read_text();a=code.index('        p=v.astype(float)');b=code.index('        # Keep every unchanged corner normal',a);code='\n'.join(line[8:] for line in code[a:b].splitlines());scope=dict(np=np,KDTree=KDTree,v=v,f=f,roles=roles,topology_changed=np.any(f!=original_faces,axis=1),smooth=lib['smooth']);reports=[]
    for fade in [3]:
        q=json.loads((H/'config.json').read_text());q['material_boundary_fade_m']=[0,fade];scope['q']=q;exec(code,scope);new=scope['new'];ids=np.flatnonzero(scope['affected']);a=v[f[ids]].astype(float);b=new[f[ids]].astype(float);an=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);bn=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]);aa=np.linalg.norm(an,axis=1);ba=np.linalg.norm(bn,axis=1);cos=(an*bn).sum(1)/np.maximum(aa*ba,1e-25);bad=np.flatnonzero(cos<=0);order=bad[np.argsort(cos[bad])];report=dict(fade_m=fade,moved_vertices=int(scope['moved'].sum()),affected_triangles=len(ids),bad_faces=len(bad),min_cos=float(cos.min()),minimum_area_ratio=float((ba/aa).min()),bad_examples=[dict(face=int(ids[i]),cos=float(cos[i]),old_xyz=a[i].tolist(),new_xyz=b[i].tolist(),old_area=float(aa[i]/2),new_area=float(ba[i]/2),rho=scope['rho'][f[ids[i]]].tolist(),material_distance=scope['distance'][f[ids[i]]].tolist()) for i in order[:12]])
        reports.append(report)
    out=dict(result='UNSAVED_FOOT_ROTATION_DIAGNOSIS',proposals=reports,source_unchanged=not bpy.data.is_dirty);(H/'rotation-after-topology.json').write_text(json.dumps(out,indent=2)+'\n');return {**out,'proposals':[{k:v for k,v in r.items() if k!='bad_examples'} for r in reports]}
