from pathlib import Path
import bpy,numpy as np,json,runpy,os,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('cliff-topology-v011');S=P/'DriftwoodCove_CliffTopology.blend'

def parity(tree,p,direction):
    p=Vector(p);d=Vector(direction).normalized();count=0
    for _ in range(100):
        hit,n,face,dist=tree.ray_cast(p,d,1000)
        if hit is None:return count%2
        count+=1;p=hit+d*.0003
    raise AssertionError('Unexpected terrain ray complexity')

def run():
    assert Path(bpy.data.filepath).resolve()==S.resolve() and not bpy.data.is_dirty
    assert all(not o.data.name.startswith('RootContact') for o in bpy.data.objects if o.name.startswith('Island02_Tree_'))
    started=time.monotonic();q=json.loads((H/'config.json').read_text());F=runpy.run_path(str(H/'smooth-fit.py'));tree=BVHTree.FromObject(bpy.data.objects[q['terrain_object']],bpy.context.evaluated_depsgraph_get());s=np.load(H.with_name('cliff-cage-v068')/'footprint-samples.npz');records=[];miss=[];ambiguities=[]
    for i in range(822):
        o=bpy.data.objects[f'Island02_Tree_{i:04}'];M=np.asarray(o.matrix_world);world=s['points'][s['plant_ids']==i];local=(world-M[:3,3])@np.linalg.inv(M[:3,:3]).T;r=F['choose'](None,local,M,tree);r.update(id=i,name=o.name,prototype=o.data.name,native_prototype=o.get('native_prototype'),matrix=M.tolist(),samples=len(local))
        if r.get('rejected'):miss.append(i)
        else:
            target=F['deform'](local,r['shrink'],r['depth_local_m'])@M[:3,:3].T+M[:3,3];r['parity_samples']=[]
            # Check six spread points with independent oblique directions. This detects
            # local nearest-normal classification errors around corners and overhangs.
            for j in np.linspace(0,len(target)-1,min(6,len(target))).astype(int):
                votes=[parity(tree,target[j],d) for d in [(1,.371,.237),(-.263,1,.149),(.191,-.311,1)]];r['parity_samples'].append(dict(index=int(j),votes=votes))
                if sum(votes)<2:ambiguities.append(dict(id=i,index=int(j),votes=votes))
        records.append(r)
        if i%50==0:(H/'proposal-progress.json').write_text(json.dumps(dict(processed=i+1,pid=os.getpid(),elapsed=time.monotonic()-started)))
    result=dict(result='ALL822_SMOOTH_ROOT_PROPOSAL',pid=os.getpid(),plants=822,samples=len(s['points']),changed=sum(r.get('depth_world_m',0)>0 or r.get('shrink',1)<1 for r in records),unresolved=miss,parity_failures=ambiguities,rows=records,source_unchanged=True,elapsed=time.monotonic()-started)
    (H/'proposal.json').write_text(json.dumps(result,indent=2)+'\n');return {k:v for k,v in result.items() if k!='rows'}
