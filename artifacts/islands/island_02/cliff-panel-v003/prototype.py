"""Clean spiky inherited folds in the authored panel with bounded geometric relaxation."""
from pathlib import Path
import bpy,numpy as np,json,runpy
H=Path(__file__).parent
def run():
    q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve();assert not (H/'candidate.npz').exists()
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];m=bpy.data.objects[q['object']].data;parent=arr(m.vertices,'co',3,np.float32)
    d=dict(np.load(H.with_name('cliff-panel-v002')/'candidate.npz'));old=d['vertices'];f=d['triangles'];affected=d['affected_faces'];base=np.concatenate([parent,((parent[d['split_edges'][:,0]].astype(float)+parent[d['split_edges'][:,1]])*.5).astype(np.float32)])
    moved=np.any(old!=base,axis=1);sf=f[affected];local=np.bincount(sf.ravel(),minlength=len(old));full=np.bincount(f.ravel(),minlength=len(old));allowed=moved&(local==full)&(old[:,2]>3.5)&(old[:,2]<34.5)
    roots=np.load(H.with_name('cliff-panel-v001')/'plant-roots.npz')['positions'];xy=base[:,:2]*[1,-1]-q['center_native_m'];angle=np.arctan2(xy[:,1],xy[:,0]);weight=allowed.astype(float)
    for x,y,z in roots:
        if z<0 or z>40:continue
        rx=x;ry=-y-q['center_native_m'][1];ra=np.arctan2(ry,rx);rr=np.hypot(rx,ry);dist=np.hypot(((angle-ra+np.pi)%(2*np.pi)-np.pi)*rr,base[:,2]-z)
        t=np.clip((dist-2.7)/3,0,1);weight*=t*t*(3-2*t)
    edges=np.sort(np.concatenate([sf[:,[0,1]],sf[:,[1,2]],sf[:,[2,0]]]),axis=1);keys=edges[:,0].astype(np.int64)*len(old)+edges[:,1];keys=np.unique(keys);e=np.stack([keys//len(old),keys%len(old)],axis=1);count=np.bincount(e.ravel(),minlength=len(old));ids=np.flatnonzero(weight>0);v=old.astype(float)
    history=[]
    for iteration in range(8):
        sums=np.zeros_like(v);np.add.at(sums,e[:,0],v[e[:,1]]);np.add.at(sums,e[:,1],v[e[:,0]])
        shift=np.zeros_like(v);shift[ids]=.42*weight[ids,None]*(sums[ids]/count[ids,None]-v[ids]);step=v+shift;delta=step-old;length=np.linalg.norm(delta,axis=1);step=old+delta*np.minimum(1,.32/np.maximum(length,1e-15))[:,None];v=step
        history.append(float(np.linalg.norm(v-old,axis=1).max()))
    new=v.astype(np.float32);assert np.array_equal(new[~allowed],old[~allowed]);assert np.array_equal(new[base[:,2]<=3],base[base[:,2]<=3])
    t=new[f[affected]].astype(float);cross=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);area=np.linalg.norm(cross,axis=1)/2;assert area.min()>1e-10
    d['vertices']=new;np.savez_compressed(H/'candidate.npz',**d)
    r=dict(result='PANEL_RELAXED_TEMPORARY_CANDIDATE',parent_variant='cliff-panel-v002',source_saved=False,native_accepted=False,vertices=len(new),triangles=len(f),relaxed_vertices=int(np.any(new!=old,axis=1).sum()),maximum_relaxation_m=float(np.linalg.norm(new-old,axis=1).max()),maximum_parent_vertex_shift_m=float(np.linalg.norm(new[:len(parent)]-parent,axis=1).max()),minimum_changed_area_m2=float(area.min()),below3m_exact=True,roots_exclusion_preserved=True,iterations=8,coefficient=.42,limit_m=.32,normal_clamp_degrees=8,history_maximum_m=history)
    (H/'geometry-review.json').write_text(json.dumps(r,indent=2)+'\n');return r
