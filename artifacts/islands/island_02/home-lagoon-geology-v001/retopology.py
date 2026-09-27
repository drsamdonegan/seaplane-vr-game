"""Blender MCP: regular limestone surface with an exact original boundary."""
from pathlib import Path
import bpy,numpy as np,json,math,runpy,importlib.util
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.kdtree import KDTree
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def run():
    assert not bpy.data.is_dirty and not (H/'HomeLagoonRetopology.blend').exists()
    D=runpy.run_path(str(H/'author.py'));ramp=D['ramp'];sample=D['sample']
    J=runpy.run_path(str(H.with_name('home-geology-v003')/'join.py'));inside=J['inside'];rings=J['rings']
    original=np.load(H/'SM_ContinuousCliff_02B-source.npz');ov=original['vertices'];of=original['triangles'];om=original['materials'];selected=np.load(H/'retopology-selection.npz')['selected'].copy()
    for iteration in range(20):
        sf=of[selected];ee=np.sort(np.concatenate([sf[:,[0,1]],sf[:,[1,2]],sf[:,[2,0]]]),axis=1);ee,count=np.unique(ee,axis=0,return_counts=True);edge=ee[count==1];degree=np.bincount(edge.ravel());bad=np.flatnonzero((degree>0)&(degree!=2))
        if not len(bad):break
        selected[np.isin(of,bad).any(1)]=False
    else:raise RuntimeError('Patch boundary did not settle')
    loops=sorted(rings(edge),key=len,reverse=True);loop=np.concatenate(loops)
    def chart(v):return np.c_[np.arctan2(v[:,1]-52.5,v[:,0])*110,v[:,2]]
    outer=ov[loop];oq=chart(outer);q=oq.copy();polys=[];offset=0
    for k,part in enumerate(loops):
        ids=np.arange(offset,offset+len(part));polys.append(ids.tolist());offset+=len(part)
        # This only regularizes a parameter chart. Original 3D positions remain exact.
        for _ in range(64):q[ids]=.25*np.roll(q[ids],1,axis=0)+.5*q[ids]+.25*np.roll(q[ids],-1,axis=0)
        # The old overhangs leave tiny reversals even after fairing. Enforce a
        # simple star-shaped chart by monotone polar order, without moving 3D edges.
        center=(q[ids].min(0)+q[ids].max(0))*.5;qq=q[ids]-center
        sign=np.sign(np.sum(qq[:,0]*np.roll(qq[:,1],-1)-qq[:,1]*np.roll(qq[:,0],-1)))
        phi=np.unwrap(np.arctan2(qq[:,1],qq[:,0]))*sign;epsilon=1e-6
        ordered=np.maximum.accumulate(phi-epsilon*np.arange(len(ids)))+epsilon*np.arange(len(ids))
        if ordered[-1]>=ordered[0]+2*math.pi-epsilon:
            ordered=ordered[0]+(ordered-ordered[0])/(ordered[-1]-ordered[0])*(2*math.pi-epsilon)
        radius=np.linalg.norm(qq,axis=1);q[ids]=center+radius[:,None]*np.c_[np.cos(ordered*sign),np.sin(ordered*sign)]
    sx=np.arange(q[:,0].min(),q[:,0].max()+.16,.16);zs=np.arange(q[:,1].min(),q[:,1].max()+.16,.16);ss,zz=np.meshgrid(sx,zs,indexing='ij');grid=np.c_[ss.ravel(),zz.ravel()];domain=np.zeros(len(grid),bool)
    for poly in polys:domain^=inside(grid,q[poly])
    kd=KDTree(len(q))
    for i,p in enumerate(q):kd.insert(Vector((p[0],p[1],0)),i)
    kd.balance();dist=np.array([kd.find(Vector((p[0],p[1],0)))[2] for p in grid]);use=domain&(dist>.4)
    nv=len(zs);idx=np.arange(len(sx)-1)[:,None]*nv+np.arange(nv-1)[None,:]
    cf=np.stack((np.stack((idx,idx+1,idx+nv),-1),np.stack((idx+1,idx+nv+1,idx+nv),-1)),-2).reshape(-1,3);cf=cf[use[cf].all(1)]
    core_ids=np.unique(cf);remap=np.full(len(grid),-1,int);remap[core_ids]=np.arange(len(core_ids));cf=remap[cf];cq=grid[core_ids];distance=dist[core_ids];a=cq[:,0]/110;z=cq[:,1]
    envelope=np.load(H/'candidate.npz');angles=envelope['angles'];heights=envelope['heights'];base=envelope['base'];raw=envelope['raw'];filled=raw.copy()
    for i in range(len(raw)):
        good=np.isfinite(raw[i]);filled[i]=np.interp(heights,heights[good],raw[i,good]) if good.any() else base[i]
    oldr=sample(filled,angles,heights,a,z);calm=sample(base,angles,heights,a,z)
    config=json.loads((H.with_name('cliff-topology-v011')/'config.json').read_text())['scan'];spec=importlib.util.spec_from_file_location('_retop201scan',R/'scripts/game/new_island_massing_geometry_v4.py');scan=importlib.util.module_from_spec(spec);spec.loader.exec_module(scan);scan.initialize({'geology':config});tex=scan.FIELD
    mid=base[:,int(np.argmin(abs(heights-24)))];xy=mid[:,None]*np.c_[np.cos(angles),np.sin(angles)];arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))];s=np.interp(a,angles,arc);su=s+.45*np.sin(s*.05)+.18*np.sin(z*.12);sz=z+.24*np.sin(s*.047+.8)
    tx=(su/18.3%1)*tex.shape[1];tz=(sz/18.3%1)*tex.shape[0];ix=np.floor(tx).astype(int)%tex.shape[1];iz=np.floor(tz).astype(int)%tex.shape[0];fx=tx-np.floor(tx);fz=tz-np.floor(tz);jx=(ix+1)%tex.shape[1];jz=(iz+1)%tex.shape[0]
    detail=((1-fx)*((1-fz)*tex[iz,ix]+fz*tex[jz,ix])+fx*((1-fz)*tex[iz,jx]+fz*tex[jz,jx]))*4
    delta=calm-detail-oldr;radius=oldr+ramp(distance/(3+.6*abs(delta)))*delta
    cv=np.c_[radius*np.cos(a),52.5+radius*np.sin(a),z]
    ce=np.sort(np.concatenate([cf[:,[0,1]],cf[:,[1,2]],cf[:,[2,0]]]),axis=1);ce,count=np.unique(ce,axis=0,return_counts=True);cloops=rings(ce[count==1]);inner=np.concatenate(cloops)
    coords=np.r_[q,cq[inner]];offset=len(q);cps=[]
    for part in cloops:cps.append(list(range(offset,offset+len(part))));offset+=len(part)
    vertices,_,faces,orig,_,_=delaunay_2d_cdt([Vector(p) for p in coords],[],polys+cps,0,1e-8,True)
    cdt=dict(input_vertices=len(coords),output_vertices=len(vertices),merged=sum(len(p)>1 for p in orig),new_crossings=sum(not p for p in orig),old_rings=[len(r) for r in loops],core_rings=[len(r) for r in cloops])
    (H/'retopology-cdt.json').write_text(json.dumps(cdt,indent=2));assert len(vertices)==len(coords) and all(len(p)==1 for p in orig),cdt
    ff=np.array([p[0] for p in orig],int)[np.array(faces,int)];center=coords[ff].mean(1);domain=np.zeros(len(center),bool);interior=domain.copy()
    for poly in polys:domain^=inside(center,coords[poly])
    for poly in cps:interior^=inside(center,coords[poly])
    band=ff[domain&~interior][:,[0,2,1]];mapping=np.r_[loop,len(ov)+inner];band=mapping[band]
    allv=np.r_[ov,cv];allf=np.r_[of[~selected],cf+len(ov),band];used=np.unique(allf);remap=np.full(len(allv),-1,int);remap[used]=np.arange(len(used));v=allv[used];f=remap[allf];materials=np.r_[om[~selected],np.zeros(len(cf)+len(band),int)]
    e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);e,count=np.unique(e,axis=0,return_counts=True);assert count.max()==2
    assert set(map(tuple,e[count==1]))==set(map(tuple,np.sort(remap[original['boundary']],axis=1)))
    oriented=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);assert len(np.unique(oriented,axis=0))==len(oriented)
    assert np.array_equal(v[remap[of[~selected]]],ov[of[~selected]])
    t=v[f];normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);area=np.linalg.norm(normal,axis=1)*.5;assert area.min()>1e-10
    mesh=bpy.data.meshes.new('HomeLagoonRetopology');mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update();ob=bpy.data.objects['SM_HomeLagoonLimestone01'];ob.data=mesh
    for name in ['HomeDryLimestone','HomeSubmergedLimestone']:mesh.materials.append(bpy.data.materials[name])
    mesh.polygons.foreach_set('use_smooth',np.ones(len(f),bool));mesh.polygons.foreach_set('material_index',materials);uv=mesh.uv_layers.new(name='UV0World');uvs=np.c_[np.arctan2(v[:,1]-52.5,v[:,0])*110,v[:,2]]/4
    for l in mesh.loops:uv.data[l.index].uv=uvs[l.vertex_index]
    np.savez_compressed(H/'retopology-candidate.npz',vertices=v,triangles=f,materials=materials,original_selected=selected,retained_count=int((~selected).sum()),core_count=len(cf),band_count=len(band))
    report=dict(result='RETOPOLOGIZED_HOME_WALL_REVIEW_PENDING',vertices=len(v),triangles=len(f),removed_original_faces=int(selected.sum()),retained_original_faces=int((~selected).sum()),core_faces=len(cf),band_faces=len(band),original_outside_faces_exact=True,all_original_boundary_edges_exact=True,consistent_internal_winding=True,minimum_area_m2=float(area.min()),maximum_parameter_chart_shift_m=float(np.linalg.norm(q-oq,axis=1).max()),cdt=cdt,production_ready=False)
    (H/'retopology-review.json').write_text(json.dumps(report,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(H/'HomeLagoonRetopology.blend'),compress=True);return report
