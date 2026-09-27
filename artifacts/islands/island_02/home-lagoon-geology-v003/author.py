"""Blender MCP: coherent limestone remeshing across the remaining home lagoon."""
from pathlib import Path
import bpy,numpy as np,json,math,runpy,importlib.util,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.geometry import delaunay_2d_cdt
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
C=json.loads((H/'config.json').read_text());SOURCE=H/'HomeLagoonBeach.blend'
D=runpy.run_path(str(H.with_name('home-lagoon-geology-v001')/'author.py'));ramp=D['ramp'];sample=D['sample'];blur=D['blur']
J=runpy.run_path(str(H.with_name('home-geology-v003')/'join.py'));rings=J['rings'];inside=J['inside']

def parameter(v,mid):
    a=np.arctan2(v[:,1]-C['center_m'][1],v[:,0]-C['center_m'][0]);a=mid+(a-mid+math.pi)%(2*math.pi)-math.pi
    return np.c_[a*110,v[:,2]]

def largest_component(f,selected,nv):
    parent=list(range(nv))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]];i=parent[i]
        return i
    ids=np.flatnonzero(selected)
    for a,b,c in f[ids]:
        ra,rb,rc=root(a),root(b),root(c);parent[rb]=ra;parent[rc]=ra
    roots=np.array([root(i) for i in f[ids,0]]);keep=np.argmax(np.bincount(roots));selected[ids[roots!=keep]]=False
    return selected

def envelope(v,f,wall,stage):
    step=C['sample_step_degrees'];dz=C['sample_step_height_m'];lo,hi=wall['angle_cut_degrees'];angles=np.radians(np.arange(lo-6,hi+6,step));heights=np.arange(.1,v[:,2].max()+.5,dz)
    tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True);raw=np.full((len(angles),len(heights)),np.nan)
    for i,a in enumerate(angles):
        direction=Vector((math.cos(a),math.sin(a),0))
        for j,z in enumerate(heights):
            p,normal,face,dist=tree.ray_cast(Vector((*C['center_m'],float(z))),direction,240)
            if p is not None:raw[i,j]=dist
    filled=raw.copy();validcols=np.any(np.isfinite(raw),axis=1);assert validcols.any()
    for i in np.flatnonzero(validcols):
        ok=np.isfinite(raw[i]);filled[i]=np.interp(heights,heights[ok],raw[i,ok])
    for j in range(len(heights)):filled[:,j]=np.interp(angles,angles[validcols],filled[validcols,j])
    base=blur(blur(filled,C['smooth_vertical_m']/dz,1),C['smooth_horizontal_m']/(step*math.pi/180*110),0)
    np.savez_compressed(stage/'envelope.npz',angles=angles,heights=heights,raw=raw,filled=filled,base=base)
    return angles,heights,filled,base

def fair(v,f,fixed_count,boundary):
    fixed=f[:fixed_count].copy();fixed_positions=v[np.unique(fixed)].copy();e=np.sort(np.concatenate([fixed[:,[0,1]],fixed[:,[1,2]],fixed[:,[2,0]]]),axis=1);e,count=np.unique(e,axis=0,return_counts=True)
    lock_edges=np.r_[boundary,e[count==1]];locked=set(map(tuple,lock_edges));lock=np.unique(lock_edges);active=np.arange(len(f))>=fixed_count
    subdivide=runpy.run_path(str(H.with_name('home-geology-v003')/'fair_collar.py'))['subdivide'];steps=[]
    for _ in range(4):
        v,f,active,n=subdivide(v,f,active,locked);steps.append(n)
        if not n:break
    assert np.array_equal(f[~active],fixed)
    band=f[active];e=np.unique(np.sort(np.concatenate([band[:,[0,1]],band[:,[1,2]],band[:,[2,0]]]),axis=1),axis=0);ii=np.r_[e[:,0],e[:,1]];jj=np.r_[e[:,1],e[:,0]]
    free=np.setdiff1d(np.unique(band),lock);degree=np.bincount(ii,minlength=len(v));before=v.copy();limited=0
    for _ in range(36):
        avg=np.column_stack([np.bincount(ii,weights=v[jj,k],minlength=len(v)) for k in range(3)])/np.maximum(degree,1)[:,None]
        proposed=v.copy();proposed[free]=.38*v[free]+.62*avg[free];normal=np.cross(v[band[:,1]]-v[band[:,0]],v[band[:,2]]-v[band[:,0]])
        for backtrack in range(100):
            pn=np.cross(proposed[band[:,1]]-proposed[band[:,0]],proposed[band[:,2]]-proposed[band[:,0]])
            bad=(np.linalg.norm(pn,axis=1)<np.maximum(2.01e-12,.1*np.linalg.norm(normal,axis=1)))|((pn*normal).sum(1)<0)
            if not bad.any():break
            ids=np.unique(band[bad]);proposed[ids]=v[ids];limited+=len(ids)
        assert not bad.any();v=proposed
    assert np.array_equal(v[np.unique(fixed)],fixed_positions)
    return v,f,active,dict(subdivision_vertices=steps,limited_vertex_steps=limited,max_band_movement_m=float(np.linalg.norm(v-before,axis=1).max()))

def make_mesh(name,v,f,materials,mid):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update();ob=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(ob)
    for name in ['HomeDryLimestone','HomeSubmergedLimestone']:mesh.materials.append(bpy.data.materials.get(name) or bpy.data.materials.new(name))
    mesh.polygons.foreach_set('use_smooth',np.ones(len(f),bool));mesh.polygons.foreach_set('material_index',materials)
    uv=mesh.uv_layers.new(name='UV0World');uvs=parameter(v,mid)/4;indices=np.empty(len(mesh.loops),int);mesh.loops.foreach_get('vertex_index',indices);uv.data.foreach_set('uv',uvs[indices].ravel())
    return ob

def run(key):
    assert not bpy.data.is_dirty
    assert not bpy.data.filepath or Path(bpy.data.filepath).resolve()==SOURCE.resolve()
    wall=next(w for w in C['walls'] if w['key']==key);stage=H/key;stage.mkdir(exist_ok=True);assert not (stage/'source.json').exists()
    started=time.monotonic()
    def phase(name):(H/'author-progress.json').write_text(json.dumps(dict(key=key,phase=name,elapsed_seconds=time.monotonic()-started)))
    phase('READING_INSPECTED_SOURCE');original=np.load(H/(wall['label']+'-source.npz'));ov=original['vertices'];of=original['triangles'];om=original['materials'];oboundary=original['boundary']
    angles,heights,filled,base=envelope(ov,of,wall,stage);phase('ENVELOPE_SAMPLED');mid=math.radians(sum(wall['angle_cut_degrees'])/2);chart=parameter(ov,mid)
    cut=np.radians(wall['angle_cut_degrees'])*110;selected=((chart[:,0]>=cut[0])&(chart[:,0]<=cut[1])&(chart[:,1]>=C['lower_cut_m'])&(chart[:,1]<=C['upper_limit_m']))[of].all(1)
    for iteration in range(30):
        selected=largest_component(of,selected,len(ov))
        sf=of[selected];ee=np.sort(np.concatenate([sf[:,[0,1]],sf[:,[1,2]],sf[:,[2,0]]]),axis=1);ee,count=np.unique(ee,axis=0,return_counts=True);edge=ee[count==1];degree=np.bincount(edge.ravel());bad=np.flatnonzero((degree>0)&(degree!=2))
        if not len(bad):break
        selected[np.isin(of,bad).any(1)]=False
    else:raise RuntimeError('Patch boundary did not settle')
    loops=sorted(rings(edge),key=len,reverse=True);loop=np.concatenate(loops);q=chart[loop].copy();oq=q.copy();polys=[];offset=0
    for part in loops:
        ids=np.arange(offset,offset+len(part));polys.append(ids.tolist());offset+=len(part)
        for _ in range(min(64,len(part)//8)):q[ids]=.25*np.roll(q[ids],1,axis=0)+.5*q[ids]+.25*np.roll(q[ids],-1,axis=0)
        center=(q[ids].min(0)+q[ids].max(0))*.5;qq=q[ids]-center;sign=np.sign(np.sum(qq[:,0]*np.roll(qq[:,1],-1)-qq[:,1]*np.roll(qq[:,0],-1)));assert sign!=0
        phi=np.unwrap(np.arctan2(qq[:,1],qq[:,0]))*sign;epsilon=1e-6;ordered=np.maximum.accumulate(phi-epsilon*np.arange(len(ids)))+epsilon*np.arange(len(ids))
        if ordered[-1]>=ordered[0]+2*math.pi-epsilon:ordered=ordered[0]+(ordered-ordered[0])/(ordered[-1]-ordered[0])*(2*math.pi-epsilon)
        radius=np.linalg.norm(qq,axis=1);q[ids]=center+radius[:,None]*np.c_[np.cos(ordered*sign),np.sin(ordered*sign)]
    step=C['spacing_m'];xs=np.arange(q[:,0].min(),q[:,0].max()+step,step);zs=np.arange(q[:,1].min(),q[:,1].max()+step,step);xx,zz=np.meshgrid(xs,zs,indexing='ij');grid=np.c_[xx.ravel(),zz.ravel()];domain=np.zeros(len(grid),bool)
    for poly in polys:domain^=inside(grid,q[poly])
    kd=KDTree(len(q))
    for i,p in enumerate(q):kd.insert(Vector((*p,0)),i)
    kd.balance();dist=np.array([kd.find(Vector((*p,0)))[2] for p in grid]);use=domain&(dist>.4);nv=len(zs);idx=np.arange(len(xs)-1)[:,None]*nv+np.arange(nv-1)[None,:]
    cf=np.stack((np.stack((idx,idx+1,idx+nv),-1),np.stack((idx+1,idx+nv+1,idx+nv),-1)),-2).reshape(-1,3);cf=cf[use[cf].all(1)]
    for iteration in range(30):
        keep=largest_component(cf,np.ones(len(cf),bool),len(grid));cf=cf[keep]
        ee=np.sort(np.concatenate([cf[:,[0,1]],cf[:,[1,2]],cf[:,[2,0]]]),axis=1);ee,nn=np.unique(ee,axis=0,return_counts=True);dd=np.bincount(ee[nn==1].ravel());bad=np.flatnonzero((dd>0)&(dd!=2))
        if not len(bad):break
        cf=cf[~np.isin(cf,bad).any(1)]
    else:raise RuntimeError('Inset boundary did not settle')
    core_ids=np.unique(cf);remap=np.full(len(grid),-1,int);remap[core_ids]=np.arange(len(core_ids));cf=remap[cf];cq=grid[core_ids];distance=dist[core_ids];a=cq[:,0]/110;z=cq[:,1]
    oldr=sample(filled,angles,heights,a,z);calm=sample(base,angles,heights,a,z)
    config=json.loads((H.with_name('cliff-topology-v011')/'config.json').read_text())['scan'];spec=importlib.util.spec_from_file_location('_home202scan',R/'scripts/game/new_island_massing_geometry_v4.py');scan=importlib.util.module_from_spec(spec);spec.loader.exec_module(scan);scan.initialize({'geology':config});tex=scan.FIELD
    middle=base[:,np.argmin(abs(heights-24))];xy=middle[:,None]*np.c_[np.cos(angles),np.sin(angles)];arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))];s=np.interp(a,angles,arc)+wall['scan_offset_m'];su=s+.45*np.sin(s*.05)+.18*np.sin(z*.12);sz=z+.24*np.sin(s*.047+.8)+wall['scan_height_offset_m']
    tx=(su/C['scan_scale_m']%1)*tex.shape[1];tz=(sz/C['scan_scale_m']%1)*tex.shape[0];ix=np.floor(tx).astype(int)%tex.shape[1];iz=np.floor(tz).astype(int)%tex.shape[0];fx=tx-np.floor(tx);fz=tz-np.floor(tz);jx=(ix+1)%tex.shape[1];jz=(iz+1)%tex.shape[0]
    detail=((1-fx)*((1-fz)*tex[iz,ix]+fz*tex[jz,ix])+fx*((1-fz)*tex[iz,jx]+fz*tex[jz,jx]))*C['scan_relief_m'];delta=calm-detail-oldr;radius=oldr+ramp(distance/(3+.6*abs(delta)))*delta
    cv=np.c_[C['center_m'][0]+radius*np.cos(a),C['center_m'][1]+radius*np.sin(a),z]
    ce=np.sort(np.concatenate([cf[:,[0,1]],cf[:,[1,2]],cf[:,[2,0]]]),axis=1);ce,count=np.unique(ce,axis=0,return_counts=True);cloops=rings(ce[count==1]);inner=np.concatenate(cloops);coords=np.r_[q,cq[inner]];offset=len(q);cps=[]
    for part in cloops:cps.append(list(range(offset,offset+len(part))));offset+=len(part)
    phase('TRIANGULATING_JOIN');vertices,_,faces,orig,_,_=delaunay_2d_cdt([Vector(p) for p in coords],[],polys+cps,0,1e-8,True)
    cdt=dict(input_vertices=len(coords),output_vertices=len(vertices),merged=sum(len(p)>1 for p in orig),crossings=sum(not p for p in orig),old_rings=[len(p) for p in loops],core_rings=[len(p) for p in cloops]);(stage/'cdt.json').write_text(json.dumps(cdt,indent=2));assert len(vertices)==len(coords) and all(len(p)==1 for p in orig),cdt
    ff=np.array([p[0] for p in orig],int)[np.array(faces,int)];center=coords[ff].mean(1);domain=np.zeros(len(center),bool);interior=domain.copy()
    for poly in polys:domain^=inside(center,coords[poly])
    for poly in cps:interior^=inside(center,coords[poly])
    band=ff[domain&~interior][:,[0,2,1]];mapping=np.r_[loop,len(ov)+inner];band=mapping[band];allv=np.r_[ov,cv];allf=np.r_[of[~selected],cf+len(ov),band];used=np.unique(allf);remap=np.full(len(allv),-1,int);remap[used]=np.arange(len(used));v=allv[used];f=remap[allf];boundary=np.sort(remap[oboundary],axis=1)
    assert np.array_equal(v[remap[of[~selected]]],ov[of[~selected]])
    np.savez_compressed(stage/'unfaired.npz',vertices=v,triangles=f,boundary=boundary,retained_count=int((~selected).sum()),core_count=len(cf),original_selected=selected)
    phase('FAIRING_FIXED_BOUNDARY_BAND');fixed_count=int((~selected).sum())+len(cf);v,f,active,fairproof=fair(v,f,fixed_count,boundary);materials=np.r_[om[~selected],np.zeros(len(f)-int((~selected).sum()),int)]
    e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);e,count=np.unique(e,axis=0,return_counts=True);assert count.max()==2 and set(map(tuple,e[count==1]))==set(map(tuple,boundary))
    directed=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);assert len(np.unique(directed,axis=0))==len(directed)
    normals=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);area=np.linalg.norm(normals,axis=1)*.5;assert area[int((~selected).sum()):].min()>1e-12
    if not bpy.data.filepath:
        for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
    make_mesh('Previous_'+key,ov,of,om,mid);make_mesh('HomeLagoon_'+key+'_03',v,f,materials,mid)
    np.savez_compressed(stage/'geometry.npz',vertices=v,triangles=f,materials=materials,perimeter=boundary,band=active)
    report=dict(result='HOME_LAGOON_WALL_REVIEW_PENDING',key=key,label=wall['label'],vertices=len(v),triangles=len(f),removed_original_faces=int(selected.sum()),retained_original_faces=int((~selected).sum()),core_triangles=len(cf),band_triangles=int(active.sum()),original_boundary_edges_exact=len(boundary),outside_faces_exact=True,minimum_area_m2=float(area.min()),maximum_chart_shift_m=float(np.linalg.norm(q-oq,axis=1).max()),fairing=fairproof,cdt=cdt,production_ready=False)
    (stage/'source.json').write_text(json.dumps(report,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE),compress=True);phase('SOURCE_SAVED');return report
