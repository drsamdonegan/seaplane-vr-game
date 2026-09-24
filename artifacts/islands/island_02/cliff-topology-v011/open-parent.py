"""Inspect exact source9 and derive actual root-support faces before selection."""
from pathlib import Path
import bpy,numpy as np,json,os,runpy,hashlib,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game');C=R/'gates/mcp/aaa03-cliff-material-source-1'
def run():
    q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source'];assert not bpy.data.is_dirty and os.getpid()==json.loads((C/'blender-mcp-process.json').read_text(encoding='utf-8-sig'))['pid']
    with S.open('rb') as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==q['parent_sha256']
    initial=dict(file=bpy.data.filepath,objects=len(bpy.data.objects));bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False)
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];sig=G['signature'];snapshot=runpy.run_path(str(H.with_name('cliff-cage-v067')/'save-study.py'))['plant_snapshot'];expected=json.loads((S.parent/'source-readback.json').read_text());obj=bpy.data.objects[q['object']]
    assert json.loads(json.dumps(sig(obj)))==expected['terrain_signature'] and snapshot(sig)==expected['plant_signatures'] and len(bpy.data.objects)==823
    m=obj.data;v=arr(m.vertices,'co',3,np.float32);f=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3);roles=arr(m.polygons,'material_index',1,np.int32)
    samples=np.load(H.with_name('cliff-cage-v068')/'footprint-samples.npz');points=samples['points'];tree=BVHTree.FromObject(obj,bpy.context.evaluated_depsgraph_get());hit_ids=[];start=time.monotonic()
    for p in points:
        hit,normal,index,distance=tree.ray_cast(Vector((p[0],p[1],110)),Vector((0,0,-1)),160);assert hit is not None;hit_ids.append(index)
    hit_ids=np.array(hit_ids,np.int32);support=np.unique(hit_ids);protect=np.unique(f[support]);np.savez_compressed(H/'root-support-faces.npz',hit_face_ids=hit_ids,protected_vertices=protect)
    xy=v[:,:2]*[1,-1]-q['center_native_m'];a=np.degrees(np.arctan2(xy[:,1],xy[:,0]))%360;radius=np.linalg.norm(xy,axis=1);fa=a[f].mean(1);z=v[f,2].mean(1);rad=radius[f].mean(1);sectors=[]
    for lo in range(145,256,10):
        selected=(fa>=lo)&(fa<lo+10)&(rad<110)&(roles==0)&(z>3)&(np.ptp(a[f],axis=1)<90)
        sectors.append(dict(angle=[lo,lo+10],faces=int(selected.sum()),height_quantiles=np.quantile(z[selected],[0,.5,.9,.99,1]).tolist()))
    r=dict(result='SOURCE9_EXACT_ROOT_SUPPORT_INSPECTED',pid=os.getpid(),initial=initial,source=str(S),objects=len(bpy.data.objects),all822plants_exact=True,samples=len(points),support_faces=len(support),protected_vertices=len(protect),sectors=sectors,source_mutated=False,elapsed=time.monotonic()-start)
    (H/'root-support-inspection.json').write_text(json.dumps(r,indent=2)+'\n');return r
