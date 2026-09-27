"""Repair only free joining-band vertices that collapse at FBX float precision."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
H=Path(__file__).parent
SOURCE=H/'HomeLagoonFourWalls.blend'

def run():
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    reports=[]
    for key in ['East01','West04']:
        stage=H/key;d=np.load(stage/'geometry.npz');v=d['vertices'];f=d['triangles'];original=v.copy();r=json.loads((stage/'source.json').read_text())
        fixed=np.zeros(len(v),bool);fixed[np.unique(f[:r['retained_original_faces']+r['core_triangles']])]=True
        before_hash=hashlib.sha256((stage/'geometry.npz').read_bytes()).hexdigest()
        def areas(v):
            q=(v.astype(np.float32)*100).astype(float);return np.linalg.norm(np.cross(q[f[:,1]]-q[f[:,0]],q[f[:,2]]-q[f[:,0]]),axis=1)*.5
        bad0=np.flatnonzero(areas(v)==0);moves=[]
        for iteration in range(30):
            bad=np.flatnonzero(areas(v)==0)
            if not len(bad):break
            index=int(bad[0]);tri=f[index];success=False
            for j in sorted(range(3),key=lambda j:np.linalg.norm(v[tri[(j+1)%3]]-v[tri[(j+2)%3]]),reverse=True):
                vi=tri[j]
                if fixed[vi]:continue
                a,b=v[tri[(j+1)%3]],v[tri[(j+2)%3]];edge=b-a;delta=v[vi]-a;perp=delta-edge*np.dot(delta,edge)/np.dot(edge,edge)
                if np.linalg.norm(perp)<1e-14:continue
                perp/=np.linalg.norm(perp);incident=np.flatnonzero((f==vi).any(1));ff=f[incident];oldn=np.cross(v[ff[:,1]]-v[ff[:,0]],v[ff[:,2]]-v[ff[:,0]])
                for distance in [.0001,.0003,.001,.003]:
                    candidate=v.copy();candidate[vi]+=perp*distance;newn=np.cross(candidate[ff[:,1]]-candidate[ff[:,0]],candidate[ff[:,2]]-candidate[ff[:,0]])
                    if ((newn*oldn).sum(1)<=0).any():continue
                    after=areas(candidate)
                    if after[index]<=0 or (after==0).sum()>len(bad)-1:continue
                    v=candidate;success=True;moves.append(dict(vertex=int(vi),distance_m=distance,face=index));break
                if success:break
            assert success,('No bounded precision repair',key,index)
        assert not (areas(v)==0).any() and np.array_equal(v[fixed],original[fixed]) and np.linalg.norm(v-original,axis=1).max()<=.01
        # Keep the reviewed source and original geometry as rollback.
        preserved=stage/'geometry-before-precision.npz';assert not preserved.exists();preserved.write_bytes((stage/'geometry.npz').read_bytes())
        arrays={k:d[k] for k in d.files};arrays['vertices']=v;np.savez_compressed(stage/'geometry.npz',**arrays)
        ob=bpy.data.objects['HomeLagoon_'+key+'_02'];ob.data.vertices.foreach_set('co',v.ravel());ob.data.update()
        reports.append(dict(key=key,original_collapsed_faces=bad0.tolist(),moves=moves,fixed_vertices_exact=int(fixed.sum()),source_before_sha256=before_hash,source_after_sha256=hashlib.sha256((stage/'geometry.npz').read_bytes()).hexdigest()))
    backup=H/'HomeLagoonFourWalls-before-precision.blend';assert not backup.exists();backup.write_bytes(SOURCE.read_bytes())
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE),compress=True);bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False)
    result=dict(result='FREE_BAND_PRECISION_REPAIR_SAVED',walls=reports,source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),outside_and_boundaries_exact=True)
    (H/'precision-repair.json').write_text(json.dumps(result,indent=2));return result
