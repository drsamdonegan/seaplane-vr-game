"""Source-visible contact rays for the new rock instances, accounting for terrain occlusion."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;S=H.with_name('shore-foot-v002')/'DriftwoodCove_ShoreFoot.blend'
def run():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve()
    m=json.loads((H/'source-manifest.json').read_text());p=Path(m['source'])
    with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==m['source_sha256']
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];rows=json.loads((H/'placements.json').read_text())['instances'];rays=[];occluded=[]
    try:
        bpy.ops.wm.open_mainfile(filepath=str(p),use_scripts=False,load_ui=False);trees={};geometry={}
        for name in ['SM_Island02_Continuous69']+[x['object'] for x in rows]:
            o=bpy.data.objects[name];xyz=arr(o.data.vertices,'co',3,np.float32);v=xyz@np.asarray(o.matrix_world)[:3,:3].T+np.asarray(o.matrix_world)[:3,3];f=arr(o.data.loops,'vertex_index',1,np.int32).reshape(-1,3);trees[name]=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
            if name!='SM_Island02_Continuous69':geometry[name]=(v,f)
        for row in rows:
            name=row['object'];v,f=geometry[name];t=v[f];c=t.mean(axis=1);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);area=np.linalg.norm(n,axis=1);n/=np.maximum(area[:,None],1e-20);camera=np.array([20,-170,7] if row['zone']=='inner' else [151,-155,8]);toward=camera-c;toward/=np.maximum(np.linalg.norm(toward,axis=1)[:,None],1e-20);score=area*(np.maximum(n[:,2],0)+np.maximum((n*toward).sum(1),0));chosen=[]
            for idx in np.argsort(score)[::-1][:700]:
                if score[idx]<=0:break
                point=c[idx];normal=n[idx]
                if any(np.linalg.norm(point-other)<.45 for other in chosen):continue
                start=Vector(point+normal*.32);direction=Vector(-normal);hits=[]
                for other,tree in trees.items():
                    hit,hn,fi,d=tree.ray_cast(start,direction,.64)
                    if hit is not None:hits.append((d,other,hit))
                if not hits:continue
                d,hitname,hit=min(hits,key=lambda x:x[0])
                if hitname!=name or np.linalg.norm(np.array(hit)-point)>.002:continue
                chosen.append(point);rays.append(dict(label=name+'_'+str(len(chosen)),object=name,start_local_m=(np.array(start)*[1,-1,1]).tolist(),end_local_m=((point-normal*.32)*[1,-1,1]).tolist(),hit_local_m=(np.array(hit)*[1,-1,1]).tolist(),normal_local=(normal*[1,-1,1]).tolist()))
                if len(chosen)==2:break
            if not chosen:occluded.append(name)
        assert len(rays)>=40,(len(rays),occluded)
        result=dict(result='BLOCKS2_SOURCE_VISIBLE_CONTACT_RAYS',source_sha256=m['source_sha256'],rays=rays,occluded_instances=occluded,scope='Two sampled visible surface contacts per exposed instance; not an exhaustive geometry or route proof.')
        (H/'contact-rays.json').write_text(json.dumps(result,indent=2)+'\n')
        return dict(result=result['result'],rays=len(rays),occluded_instances=occluded)
    finally:bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty
