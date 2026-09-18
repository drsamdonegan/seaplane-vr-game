from pathlib import Path
import bpy,numpy as np,json,runpy,os,time
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def run():
    start=time.monotonic();r=json.loads((H/'proposal.json').read_text());assert not r['unresolved'];F=runpy.run_path(str(H/'smooth-fit.py'));parity=runpy.run_path(str(H/'propose-all.py'))['parity'];G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];tree=BVHTree.FromObject(bpy.data.objects['SM_Island02_Continuous69'],bpy.context.evaluated_depsgraph_get());s=np.load(H.with_name('cliff-cage-v068')/'footprint-samples.npz');types={};records=[];fail=[]
    for row in r['rows']:
        if not row['trials']:continue
        i=row['id'];o=bpy.data.objects[row['name']];M=np.asarray(o.matrix_world);world=s['points'][s['plant_ids']==i];local=(world-M[:3,3])@np.linalg.inv(M[:3,:3]).T;target=F['deform'](local,row['shrink'],row['depth_local_m'])@M[:3,:3].T+M[:3,3];bad=[]
        for j,p in enumerate(target):
            if not parity(tree,p,(.191,-.311,1)):
                votes=[parity(tree,p,d) for d in [(1,.371,.237),(-.263,1,.149)]]
                if not all(votes):bad.append(int(j))
        if bad:fail.append(dict(id=i,indices=bad))
        key=o.data.name
        if key not in types:
            m=o.data;v=arr(m.vertices,'co',3,np.float32);m.calc_loop_triangles();f=arr(m.loop_triangles,'vertices',3,np.int32);f=f[(v[f,2]<.65).any(1)];ids,inv=np.unique(f,return_inverse=True);types[key]=(v[ids],inv.reshape(-1,3))
        v,f=types[key];a=F['deform'](v,row['shrink'],row['depth_local_m']);area=lambda x:np.linalg.norm(np.cross(x[f[:,1]]-x[f[:,0]],x[f[:,2]]-x[f[:,0]]),axis=1);new=int(((area(v)>1e-10)&(area(a)<=1e-10)).sum());assert not new,(i,new)
        records.append(dict(id=i,samples=len(target),outside_votes=len(bad),new_degenerate_faces=new))
        if len(records)%25==0:(H/'verify-progress.json').write_text(json.dumps(dict(checked=len(records),elapsed=time.monotonic()-start,pid=os.getpid())))
    report=dict(result='ALL_CHANGED_ROOT_CONTACTS_CHECKED',plants=len(records),samples=sum(x['samples'] for x in records),parity_failures=fail,maximum_signed_distance_m=max(x['maximum_base_signed_m'] for x in r['rows'] if x['trials']),new_degenerate_faces=0,unchanged_plants=822-len(records),unchanged_maximum_base_signed_m=max(x['maximum_base_signed_m'] for x in r['rows'] if not x['trials']),scope='Every changed base footprint sample receives a volume parity check. Three-direction majority resolves the exceptional primary-ray cases. Unchanged roots retain the existing 2 cm exposure tolerance. Does not prove native shader output, LODs or cost.',rows=records,elapsed=time.monotonic()-start)
    (H/'contact-verification.json').write_text(json.dumps(report,indent=2)+'\n');return {k:v for k,v in report.items() if k!='rows'}
