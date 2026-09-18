from pathlib import Path
import bpy,numpy as np,json,os,runpy,hashlib,math,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent; R=Path('C:/Users/User/Desktop/seaplane-vr-game'); C=R/'gates/mcp/aaa03-cliff-panel-source-1'
def run():
    q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source']
    assert os.getpid()==json.loads((C/'blender-mcp-process.json').read_text(encoding='utf-8-sig'))['pid']
    assert not bpy.data.is_dirty and (not bpy.data.filepath or Path(bpy.data.filepath).resolve()==S.resolve())
    with S.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==q['parent_sha256']
    bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False)
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];sig=G['signature'];obj=bpy.data.objects[q['object']];m=obj.data
    expected=json.loads((S.parent/'source-readback.json').read_text())
    assert json.loads(json.dumps(sig(obj)))==expected['terrain_signature']
    assert runpy.run_path(str(H.with_name('cliff-cage-v067')/'save-study.py'))['plant_snapshot'](sig)==expected['plant_signatures']
    v=arr(m.vertices,'co',3,np.float32);f=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3)
    candidate=np.load(S.parent/'candidate.npz');assert np.array_equal(v,candidate['vertices']) and np.array_equal(f,candidate['triangles'])
    xy=v[:,:2]*[1,-1]-q['center_native_m'];a=np.degrees(np.arctan2(xy[:,1],xy[:,0]));z=v[:,2]
    lo,_,_,hi=q['angle_limits_degrees'];zl,_,_,zh=q['height_limits_m'];potential=(a>lo)&(a<hi)&(z>zl)&(z<zh)
    angles=np.arange(lo-3,hi+3.01,q['envelope_angle_step_degrees']);heights=np.arange(zl-1,zh+1.01,q['envelope_height_step_m'])
    tree=BVHTree.FromObject(obj,bpy.context.evaluated_depsgraph_get());raw=np.full((len(angles),len(heights)),np.nan);roles=np.full(raw.shape,-1,np.int32);started=time.monotonic()
    for i,angle in enumerate(angles):
        t=math.radians(angle);ray=Vector((math.cos(t),-math.sin(t),0))
        for j,height in enumerate(heights):
            p,n,index,dist=tree.ray_cast(Vector((q['center_native_m'][0],-q['center_native_m'][1],height)),ray,190)
            if p is not None and dist>8:raw[i,j]=dist;roles[i,j]=m.polygons[index].material_index
        if i%30==0:(H/'inspection-progress.json').write_text(json.dumps(dict(angles_done=i,elapsed=time.monotonic()-started)))
    filled=raw.copy()
    missing=np.argwhere(~np.isfinite(raw))
    np.savez_compressed(H/'parent-envelope.npz',angles=angles,heights=heights,raw=raw,filled=filled,roles=roles)
    np.savez_compressed(H/'plant-roots.npz',positions=np.array([o.location[:] for o in bpy.data.objects if o.name.startswith('Island02_Tree_')]))
    selected=f[np.any(potential[f],axis=1)];edges=np.concatenate([selected[:,[0,1]],selected[:,[1,2]],selected[:,[2,0]]]);length=np.linalg.norm(v[edges[:,0]]-v[edges[:,1]],axis=1)
    result=dict(result='PANEL_PARENT4_INSPECTED',pid=os.getpid(),objects=len(bpy.data.objects),plants_exact=822,parent_sha256=q['parent_sha256'],terrain_exact=True,potential_vertices=int(potential.sum()),envelope_shape=list(raw.shape),radius_range_m=[float(np.nanmin(raw)),float(np.nanmax(raw))],missing_samples=len(missing),complete_to_height_by_angle=[[float(a),float(heights[np.flatnonzero(~np.isfinite(raw[i]))[0]]) if not np.isfinite(raw[i]).all() else None] for i,a in enumerate(angles)],roles={int(k):int((roles==k).sum()) for k in np.unique(roles)},edge_length_quantiles_m=np.quantile(length,[0,.5,.9,.99,1]).tolist(),elapsed=time.monotonic()-started)
    (H/'source-inspection.json').write_text(json.dumps(result,indent=2)+'\n');return result
