from pathlib import Path
import bpy,numpy as np,json,os,runpy,hashlib
from mathutils import geometry,Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game');C=R/'gates/mcp/aaa03-cliff-support-source-1'
def run():
    q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source'];assert os.getpid()==json.loads((C/'blender-mcp-process.json').read_text(encoding='utf-8-sig'))['pid'];assert not bpy.data.is_dirty
    with S.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==q['parent_sha256']
    initial=dict(filepath=bpy.data.filepath,objects=len(bpy.data.objects),dirty=bpy.data.is_dirty)
    bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False)
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];sig=G['signature'];obj=bpy.data.objects[q['object']];m=obj.data;expected=json.loads((S.parent/'source-readback.json').read_text())
    assert json.loads(json.dumps(sig(obj)))==expected['terrain_signature'];assert runpy.run_path(str(H.with_name('cliff-cage-v067')/'save-study.py'))['plant_snapshot'](sig)==expected['plant_signatures']
    v=arr(m.vertices,'co',3,np.float32);f=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3);roles=arr(m.polygons,'material_index',1,np.int32);uv=arr(m.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2);nn=arr(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3)
    xy=v[:,:2].astype(float)*[1,-1]-q['center_native_m'];angle=np.degrees(np.arctan2(xy[:,1],xy[:,0]))%360;radius=np.linalg.norm(xy,axis=1);chart=np.c_[np.radians(angle)*66,v[:,2]];mid=chart[f].mean(1);rc=radius[f].mean(1)
    u=mid[:,0];z=mid[:,1];a=np.degrees(u/66)
    left=q['angle_degrees'][0]+2.5*np.sin(z*.35)+1.2*np.sin(z*.73)
    right=q['angle_degrees'][1]+3*np.sin(z*.27+1)+1.5*np.sin(z*.65)
    lower=q['height_m'][0]+.35*np.sin(u*.24)+.2*np.sin(u*.51)
    upper=q['height_m'][1]+1.2*np.sin(u*.12)+.55*np.sin(u*.31)
    env=np.load(H/'parent-envelope.npz');rz=env['heights'];raw=env['raw'];crest=np.array([rz[np.flatnonzero(np.isfinite(row))[-1]] for row in raw])-q['rim_guard_m']
    # Preserve the rolled crest; rebuilding stops below its last radial contact.
    upper=np.minimum(upper,np.interp(a,env['angles'],crest))
    selected=(a>left)&(a<right)&(z>lower)&(z<upper)&(rc<125)&(roles==0)&(np.ptp(chart[f,0],axis=1)<100)&(v[f,2].min(axis=1)>=q["preserve_below_m"])
    # Select the visible inner sheet by first radial contact instead of an arbitrary
    # radius threshold, which cut holes through the receding upper/back wall.
    bvh=BVHTree.FromObject(obj,bpy.context.evaluated_depsgraph_get());radial_gap=np.full(len(f),np.nan)
    for index in np.flatnonzero(selected):
        theta=np.radians(a[index]);hit,normal,face,distance=bvh.ray_cast(Vector((q['center_native_m'][0],-q['center_native_m'][1],z[index])),Vector((np.cos(theta),-np.sin(theta),0)),150)
        if hit is not None:radial_gap[index]=rc[index]-distance
    selected &= np.isfinite(radial_gap)&(abs(radial_gap)<5)
    np.savez_compressed(H/'selection-first-contact.npz',radial_gap=radial_gap)

    support_data=np.load(H/'root-support-faces.npz');support_faces=np.unique(support_data['hit_face_ids']);support_faces=support_faces[selected[support_faces]]
    eligible=np.flatnonzero(selected);eu=u[eligible];ez=z[eligible];keep=np.ones(len(eligible),bool)
    # Keep the ledge tree's support as a finite protected island. Other rim
    # supports retain the previously justified columns to avoid folded crests.
    plant_ids=np.load(H.with_name('cliff-cage-v068')/'footprint-samples.npz')['plant_ids']
    local_faces=np.unique(support_data['hit_face_ids'][plant_ids==q['local_support_plant']])
    local_faces=np.intersect1d(local_faces,support_faces)
    assert len(local_faces)>0
    local_bounds=chart[np.unique(f[local_faces])];margin=q['local_support_margin_m']
    lo=local_bounds.min(0)-margin;hi=local_bounds.max(0)+margin
    keep &= ~((eu>=lo[0])&(eu<=hi[0])&(ez>=lo[1])&(ez<=hi[1]))
    for tri in f[np.setdiff1d(support_faces,local_faces)]:
        bounds=chart[tri];keep &= ~((eu>=bounds[:,0].min()-1.5)&(eu<=bounds[:,0].max()+1.5)&(ez>=bounds[:,1].min()-1.5))
    (H/'local-support-domain.json').write_text(json.dumps(dict(plant=q['local_support_plant'],faces=len(local_faces),bounds=[lo.tolist(),hi.tolist()],height_extent_finite=True),indent=2)+'\n')
    selected[eligible[~keep]]=False
    protected_vertices=np.union1d(np.unique(f[roles!=0]),support_data['protected_vertices']);protected_faces=np.any(np.isin(f,protected_vertices),axis=1)
    selected[protected_faces]=False
    initial_selected=int(selected.sum());boundary_repairs=[]
    for attempt in range(12):
        sf=f[selected];edges=np.concatenate([sf[:,[0,1]],sf[:,[1,2]],sf[:,[2,0]]]);es=np.sort(edges,axis=1);un,ix,count=np.unique(es,axis=0,return_index=True,return_counts=True);border=edges[ix[count==1]]
        ids,degree=np.unique(border,return_counts=True);bad=ids[degree!=2]
        if not len(bad):break
        extra=np.any(np.isin(f,bad),axis=1)&~selected
        unsafe=[]
        for vertex in bad:
            fan=np.any(f==vertex,axis=1)
            if np.any(protected_faces[fan]):unsafe.append(vertex)
        demote=np.any(np.isin(f,unsafe),axis=1)&selected
        extra&=~protected_faces&~np.any(np.isin(f,unsafe),axis=1)
        boundary_repairs.append(dict(forked_vertices=len(bad),extra_faces=int(extra.sum()),removed_protected_fan_faces=int(demote.sum())));selected|=extra;selected[demote]=False
    assert not len(bad),'Boundary selection requires a different region'
    rings=runpy.run_path(str(R/'scripts/game/author_new_island_rock_patch.py'))['rings'];loops=rings(border.tolist());area=np.cross(chart[sf[:,1]]-chart[sf[:,0]],chart[sf[:,2]]-chart[sf[:,0]]);t=v[sf].astype(float);actual=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2
    roots=np.array([o.location[:] for o in bpy.data.objects if o.name.startswith('Island02_Tree_')]);rx=roots[:,:2]*[1,-1]-q['center_native_m'];ra=np.degrees(np.arctan2(rx[:,1],rx[:,0]))%360;near=(ra>q['angle_degrees'][0]-6)&(ra<q['angle_degrees'][1]+6)&(roots[:,2]>q['height_m'][0]-3)&(roots[:,2]<q['height_m'][1]+3)
    np.savez_compressed(H/'inspection.npz',vertices=v,triangles=f,material_indices=roles,corner_uv=uv,normals=nn,chart=chart,radius=radius,selected=selected,boundary=border,roots=roots)
    report=dict(result='TOPOLOGY_INTEGRATION_PARENT_INSPECTED',pid=os.getpid(),initial=initial,objects=len(bpy.data.objects),all822plants_exact=True,initial_selected_faces=initial_selected,selection_boundary_repairs=boundary_repairs,selected_faces=int(selected.sum()),boundary_loops=[dict(vertices=len(l),chart_bounds=[chart[l].min(0).tolist(),chart[l].max(0).tolist()],radial_bounds=[float(radius[l].min()),float(radius[l].max())]) for l in loops],projection_signs=dict(positive=int((area>0).sum()),negative=int((area<0).sum()),degenerate=int((area==0).sum())),projection_area_quantiles=np.quantile(abs(area)/2,[0,.01,.5,.99,1]).tolist(),actual_area_quantiles=np.quantile(actual,[0,.01,.5,.99,1]).tolist(),near_roots=roots[near].tolist(),cdt_doc=geometry.delaunay_2d_cdt.__doc__)
    (H/'inspection.json').write_text(json.dumps(report,indent=2)+'\n');return report
