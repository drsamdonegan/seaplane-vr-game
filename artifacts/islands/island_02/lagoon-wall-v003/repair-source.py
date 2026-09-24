"""Blender MCP: conform dense seam samples to the neighbouring coarse outline."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy,math
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    q=json.loads((OUT/'config.json').read_text());parent=ROOT/q['parent'];target=OUT/'DriftwoodCove_LagoonWall.blend'
    assert Path(bpy.data.filepath).resolve()==parent.resolve() and not bpy.data.is_dirty and sha(parent)==q['parent_sha256'] and not target.exists()
    G=runpy.run_path(str(ROOT/'artifacts/islands/island_02/massing-v030/author-qualified-source.py'))
    def snapshot():
        cache={};result={}
        for o in bpy.data.objects:
            key=o.data.as_pointer()
            if key not in cache:cache[key]=G['signature'](o)
            result[o.name]=dict(cache[key],matrix=[list(r) for r in o.matrix_world])
        return result
    before=snapshot();assert len(before)==840;records=[]
    old_arrays={o.name:np.array([tuple(v.co) for v in o.data.vertices],np.float32) for o in bpy.data.objects if o.name.startswith('SM_Island02_')}
    for item in q['repairs']:
        name=f"SM_Island02_Sector_{item['sector']:02d}";o=bpy.data.objects[name];v=old_arrays[name];new=v.copy()
        other=bpy.data.objects[f"SM_Island02_Sector_{item['coarse_sector']:02d}"]
        ids=np.arange(item['column']*232+5,item['column']*232+133);coarseids=np.arange(item['coarse_column']*232+5,item['coarse_column']*232+133)
        guides=np.array([tuple(other.data.vertices[int(i)].co) for i in coarseids],np.float32)
        assert np.array_equal(v[ids],guides) and np.all(np.diff(guides[:,2])>0)
        xy=v[:,:2].astype(float)*[1,-1]-q['centre_xy_m'];theta=np.arctan2(xy[:,1],xy[:,0]);radius=np.linalg.norm(xy,axis=1)
        rg=np.linalg.norm(guides[:,:2]*[1,-1]-q['centre_xy_m'],axis=1)
        mask=(np.arange(len(v))>=33640)&(abs(theta-theta[ids[0]])<1e-6)&(v[:,2]>guides[0,2])&(v[:,2]<guides[-1,2])&(abs(radius-np.interp(v[:,2],guides[:,2],rg))<1)
        indices=np.flatnonzero(mask);assert len(indices)>100
        for axis in (0,1):new[mask,axis]=np.interp(v[mask,2],guides[:,2],guides[:,axis]).astype(np.float32)
        assert np.array_equal(new[:,2],v[:,2]) and np.array_equal(new[ids],guides)
        displacement=np.linalg.norm(new-v,axis=1);assert displacement.max()<1
        closure=runpy.run_path(str(OUT/'rebuild-caps.py'))['rebuild'](o,v,new,q['centre_xy_m'])
        records.append(dict(name=name,column=item['column'],sampled_vertices=len(indices),changed_vertices=int(np.any(new!=v,axis=1).sum()),maximum_correction_m=float(displacement.max()),all_z_and_original_guides_exact=True,**closure))
    after=snapshot();allowed=[r['name'] for r in records]
    assert all(after[name]==old for name,old in before.items() if name not in allowed)
    assert all(after[name]['matrix']==old['matrix'] for name,old in before.items())
    # Shared original coordinates must still be shared after the repair.
    unique={};shared=0
    for name,old in old_arrays.items():
        new=np.array([tuple(v.co) for v in bpy.data.objects[name].data.vertices],np.float32)
        for a,b in zip(old,new):
            key=a.tobytes()
            if key in unique:assert unique[key]==b.tobytes();shared+=1
            unique[key]=b.tobytes()
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and snapshot()==after and sha(parent)==q['parent_sha256']
    report=dict(result='DENSE_SEAM_CORRECTION_SAVED_REOPENED',source_sha256=sha(target),parent_sha256=q['parent_sha256'],records=records,unchanged_objects=838,all840_poses_exact=True,shared_comparisons=shared,author_sha256=sha(Path(__file__)),config_sha256=sha(OUT/'config.json'),retained=False)
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    (OUT/'source-readback.json').write_text(json.dumps(dict(source_sha256=sha(target),signatures=after),indent=2)+'\n')
    return report
