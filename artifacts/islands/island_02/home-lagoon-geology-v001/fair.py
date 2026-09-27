"""Blender MCP: refine only the joining band; retain all reviewed faces exactly."""
from pathlib import Path
import bpy,numpy as np,json,runpy
H=Path(__file__).parent

def run():
    assert not bpy.data.is_dirty
    assert Path(bpy.data.filepath).name=='HomeLagoonRetopology.blend'
    d=np.load(H/'retopology-candidate.npz');v=d['vertices'];f=d['triangles'];mat=d['materials']
    fixed_count=int(d['retained_count'])+int(d['core_count']);fixed=f[:fixed_count].copy();fixed_positions=v[np.unique(fixed)].copy()
    edges=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);edges,ct=np.unique(edges,axis=0,return_counts=True);boundary=edges[ct==1]
    fe=np.sort(np.concatenate([fixed[:,[0,1]],fixed[:,[1,2]],fixed[:,[2,0]]]),axis=1);fe,ct=np.unique(fe,axis=0,return_counts=True)
    lockedges=np.r_[boundary,fe[ct==1]];locked_edges=set(map(tuple,lockedges));lock=np.unique(lockedges)
    active=np.arange(len(f))>=fixed_count;subdivide=runpy.run_path(str(H.with_name('home-geology-v003')/'fair_collar.py'))['subdivide'];steps=[]
    for _ in range(4):
        v,f,active,n=subdivide(v,f,active,locked_edges);steps.append(n)
        if not n:break
    assert np.array_equal(f[~active],fixed)
    band=f[active];e=np.unique(np.sort(np.concatenate([band[:,[0,1]],band[:,[1,2]],band[:,[2,0]]]),axis=1),axis=0);ii=np.r_[e[:,0],e[:,1]];jj=np.r_[e[:,1],e[:,0]]
    free=np.setdiff1d(np.unique(band),lock);degree=np.bincount(ii,minlength=len(v));before=v.copy();limited=0
    for _ in range(36):
        avg=np.column_stack([np.bincount(ii,weights=v[jj,k],minlength=len(v)) for k in range(3)])/np.maximum(degree,1)[:,None]
        proposed=v.copy();proposed[free]=.38*v[free]+.62*avg[free]
        normal=np.cross(v[band[:,1]]-v[band[:,0]],v[band[:,2]]-v[band[:,0]])
        for backtrack in range(100):
            pn=np.cross(proposed[band[:,1]]-proposed[band[:,0]],proposed[band[:,2]]-proposed[band[:,0]])
            bad=(np.linalg.norm(pn,axis=1)<np.maximum(2.01e-10,.1*np.linalg.norm(normal,axis=1)))|((pn*normal).sum(1)<0)
            if not bad.any():break
            ids=np.unique(band[bad]);proposed[ids]=v[ids];limited+=len(ids)
        assert not bad.any()
        v=proposed
    assert np.array_equal(v[np.unique(fixed)],fixed_positions)
    normals=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);area=np.linalg.norm(normals,axis=1)*.5;assert area.min()>1e-10
    edges=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);edges,ct=np.unique(edges,axis=0,return_counts=True);assert ct.max()==2
    assert set(map(tuple,edges[ct==1]))==set(map(tuple,boundary))
    directed=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);assert len(np.unique(directed,axis=0))==len(directed)
    materials=np.r_[mat[:fixed_count],np.zeros(active.sum(),int)]
    mesh=bpy.data.meshes.new('HomeLagoonFaired');mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update();bpy.data.objects['SM_HomeLagoonLimestone01'].data=mesh
    for name in ['HomeDryLimestone','HomeSubmergedLimestone']:mesh.materials.append(bpy.data.materials[name])
    mesh.polygons.foreach_set('use_smooth',np.ones(len(f),bool));mesh.polygons.foreach_set('material_index',materials)
    uv=mesh.uv_layers.new(name='UV0World');uvs=np.c_[np.arctan2(v[:,1]-52.5,v[:,0])*110,v[:,2]]/4
    for l in mesh.loops:uv.data[l.index].uv=uvs[l.vertex_index]
    np.savez_compressed(H/'faired-geometry.npz',vertices=v,triangles=f,materials=materials,band=active,perimeter=boundary)
    report=dict(result='FAIRED_LAGOON_SOURCE_REVIEW_PENDING',vertices=len(v),triangles=len(f),band_triangles=int(active.sum()),subdivision_new_vertices=steps,limited_vertex_steps=limited,max_band_movement_m=float(np.linalg.norm(v-before,axis=1).max()),minimum_area_m2=float(area.min()),boundary_edges=len(boundary),original_outside_faces_exact=True,reviewed_core_exact=True,original_boundary_edges_exact=True,production_ready=False)
    (H/'faired-review.json').write_text(json.dumps(report,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(H/'HomeLagoonFaired.blend'),compress=True)
    return report
