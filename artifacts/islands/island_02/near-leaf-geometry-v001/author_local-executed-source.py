"""Bounded near-leaf authoring through official Blender MCP."""
from pathlib import Path
import bpy, numpy as np, json, hashlib, os, runpy
H=Path(__file__).parent
R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,data):(H/name).write_text(json.dumps(data,indent=2)+'\n')
def arrays(mesh):return runpy.run_path(str(R/'scripts/game/export_new_island_crown_prototype.py'))['arrays'](mesh)
def inspect():
    cfg=read(H/'config.json');src=Path(cfg['source']);assert sha(src)==cfg['source_sha256']
    assert os.getpid()==read(Path(cfg['source_gate'])/'blender-mcp-process.json')['pid']
    assert not bpy.data.is_dirty
    bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty
    obj=bpy.data.objects[cfg['source_name']];current=arrays(obj.data)
    assert len(current['faces'])==258427
    parent=H.with_name('crown-prototype-v002')/'DriftwoodCove_DenseCrown.blend'
    assert sha(parent)=='a93791d8b7a27574cb23a03e37a370948981e4ad23c1decf8d72640b1a210c71'
    with bpy.data.libraries.load(str(parent),link=False) as (available,loaded):
        assert 'SM_Island02_Crown_A' in available.objects
        loaded.objects=['SM_Island02_Crown_A']
    ref=loaded.objects[0];ref.name='REFERENCE_LEAF_POLYGONS';bpy.context.collection.objects.link(ref)
    source=arrays(ref.data);a=current['material_indices']==1;b=source['material_indices']==1
    assert np.array_equal(current['vertices_cm'][current['faces'][a]],source['vertices_cm'][source['faces'][b]])
    assert np.array_equal(current['corner_uvs'][a],source['corner_uvs'][b])
    assert np.max(np.abs(current['corner_normals'][a]-source['corner_normals'][b]))<1e-6
    lengths=[len(p.vertices) for p in ref.data.polygons if p.material_index==1]
    unique,counts=np.unique(lengths,return_counts=True)
    result=dict(result='NEAR_LEAF_SOURCE_INSPECTED',pid=os.getpid(),source=str(src),source_sha256=sha(src),parent=str(parent),parent_sha256=sha(parent),source_object=obj.name,reference_object=ref.name,vertices=len(current['vertices_cm']),triangles=len(current['faces']),leaf_triangles=int(a.sum()),leaf_polygons=len(lengths),leaf_polygon_vertex_counts={str(int(n)):int(c) for n,c in zip(unique,counts)},reference_leaf_positions_uv_normals_match=True)
    np.savez_compressed(H/'source-near.npz',**current)
    write('source-inspection.json',result);return result

def close():
    cfg=read(H/'config.json');assert sha(Path(cfg['source']))==cfg['source_sha256']
    # Reopen the last declared saved checkpoint to discard only this owned scratch scene.
    checkpoint=H/'NearLeafGeometry01.blend'
    if not checkpoint.exists():checkpoint=Path(cfg['source'])
    bpy.ops.wm.open_mainfile(filepath=str(checkpoint),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty
    result=dict(result='NEAR_LEAF_SOURCE_CLOSED',pid=os.getpid(),checkpoint=str(checkpoint),sha256=sha(checkpoint))
    write('source-closed.json',result)
    from bl_ext.user_default.mcp import mcp_to_blender_server
    mcp_to_blender_server.stop();return result

def author():
    import time
    cfg=read(H/'config.json');src=Path(cfg['source'])
    assert Path(bpy.data.filepath).resolve()==src.resolve() and sha(src)==cfg['source_sha256']
    assert read(H/'source-inspection.json')['reference_leaf_positions_uv_normals_match']
    obj=bpy.data.objects[cfg['source_name']];ref=bpy.data.objects['REFERENCE_LEAF_POLYGONS']
    before=arrays(obj.data);original=dict(np.load(H/'source-near.npz'))
    assert all(np.array_equal(before[k],original[k]) for k in before)
    ref_vertices=np.array([tuple(v.co) for v in ref.data.vertices],dtype=np.float32)
    assert np.array_equal(ref_vertices,before['vertices_cm'])
    m=ref.data;normal=np.array([tuple(n.vector) for n in m.corner_normals],dtype=np.float32)
    uv=np.array([tuple(t.uv) for t in m.uv_layers.active.data],dtype=np.float32)
    wood=np.flatnonzero(before['material_indices']!=1)
    faces=before['faces'][wood].tolist();normals=list(before['corner_normals'][wood]);uvs=list(before['corner_uvs'][wood]);roles=before['material_indices'][wood].tolist()
    plans=[];started=time.perf_counter();limit=cfg['maximum_outline_error_m']
    def error(points,keep):
        worst=0.
        for a,b in zip(keep,keep[1:]+keep[:1]):
            skipped=list(range(a+1,b if b>a else b+len(points)))
            if not skipped:continue
            q=points[np.array(skipped)%len(points)];v=points[b]-points[a];length=v@v
            assert length>1e-18
            t=np.clip((q-points[a])@v/length,0,1)
            worst=max(worst,float(np.max(np.linalg.norm(q-points[a]-t[:,None]*v,axis=1))))
        return worst
    leaf_polys=[p for p in m.polygons if p.material_index==1]
    for ordinal,poly in enumerate(leaf_polys):
        ids=list(poly.vertices);loops=list(poly.loop_indices);p=ref_vertices[ids].astype(np.float64);tex=uv[loops].astype(np.float64)
        keep=list(range(len(ids)))
        protected=set(np.argmin(p,axis=0).tolist()+np.argmax(p,axis=0).tolist()+np.argmin(tex,axis=0).tolist()+np.argmax(tex,axis=0).tolist())
        uv_limit=max(float(np.ptp(tex,axis=0).max())*.04,1e-8)
        while len(keep)>cfg['minimum_leaf_vertices']:
            candidates=[]
            for j in keep:
                if j in protected:continue
                candidate=[k for k in keep if k!=j]
                geometric=error(p,candidate)
                if geometric>limit:continue
                texture=error(tex,candidate)
                if texture>uv_limit:continue
                candidates.append((geometric,j,candidate,texture))
            if not candidates:break
            _,_,keep,_=min(candidates,key=lambda x:(x[0],x[1]))
        faces.append([ids[i] for i in keep]);normals.append(normal[np.array(loops)[keep]]);uvs.append(uv[np.array(loops)[keep]]);roles.append(1)
        plans.append(dict(source_polygon=poly.index,original_vertices=len(ids),kept=keep,outline_error_m=error(p,keep),uv_error=error(tex,keep),protected_vertices=sorted(protected)))
        if ordinal%2500==0:write('author-progress.json',dict(result='AUTHORING',completed=ordinal,total=len(leaf_polys),seconds=time.perf_counter()-started))
    name='SM_Island02_NearLeafGeometry01';assert not bpy.data.objects.get(name)
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(before['vertices_cm'].tolist(),[],faces)
    for mat in obj.data.materials:mesh.materials.append(mat)
    mesh.polygons.foreach_set('material_index',roles);mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',np.concatenate(uvs).ravel())
    mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',np.concatenate(normals).ravel());mesh.update()
    candidate=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(candidate)
    actual=arrays(mesh);w=actual['material_indices']!=1
    assert np.array_equal(actual['vertices_cm'],before['vertices_cm'])
    for k in ('faces','corner_uvs'):assert np.array_equal(actual[k][w],before[k][wood]),k
    assert np.max(np.abs(actual['corner_normals'][w]-before['corner_normals'][wood]))<1e-6
    assert sum(p.material_index==1 for p in mesh.polygons)==len(leaf_polys)
    old_coords=before['vertices_cm'][np.unique(before['faces'])];new_coords=actual['vertices_cm'][np.unique(actual['faces'])]
    assert np.array_equal(old_coords.min(0),new_coords.min(0)) and np.array_equal(old_coords.max(0),new_coords.max(0))
    assert len(actual['faces'])<len(before['faces'])
    np.savez_compressed(H/'candidate-near.npz',**actual)
    write('leaf-plan.json',dict(leaf_polygons=len(plans),rows=plans))
    for o in bpy.context.scene.objects:o.hide_render=o!=candidate
    for image in bpy.data.images:
        if image.source=='FILE':image.filepath=bpy.path.abspath(image.filepath)
    dest=H/'NearLeafGeometry01.blend';assert not dest.exists()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False,relative_remap=False)
    bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False,load_ui=False)
    reopened=arrays(bpy.data.objects[name].data);assert all(np.array_equal(actual[k],reopened[k]) for k in actual)
    coords=new_coords*[100,-100,100]
    row=dict(name=name,replaces=cfg['source_name'],lod=0,triangles=len(actual['faces']),materials=[m.name for m in bpy.data.objects[name].data.materials],bounds_unreal_cm=[coords.min(0).tolist(),coords.max(0).tolist()])
    result=dict(result='NEAR_LEAF_PROTOTYPE_SAVED_REOPENED',pid=os.getpid(),source_sha256=sha(src),blend_sha256=sha(dest),source_leaf_polygons=len(plans),candidate_leaf_polygons=len(plans),before_triangles=len(before['faces']),after_triangles=len(actual['faces']),before_leaf_triangles=int((before['material_indices']==1).sum()),after_leaf_triangles=int((actual['material_indices']==1).sum()),maximum_outline_error_m=max(p['outline_error_m'] for p in plans),modified_leaf_polygons=sum(len(p['kept'])<p['original_vertices'] for p in plans),retained_vertex_positions_exact=True,wood_uv_topology_exact=True,bounds_exact=True,seconds=time.perf_counter()-started,lods=[row],production_accepted=False,scope='Per-leaf outline simplification with original XYZ/UV extrema protected, retained positions/UV/normals and all polygons. Maximum original boundary-to-chord distance <=4mm local. Interior surface and interpolated shading deviation still require verification; no native visual/performance acceptance yet.')
    write('manifest.json',result)
    write('authoring-config.json',dict(source_directory=H.relative_to(R).as_posix(),blend_name=dest.name,variants=[dict(name=name,replaces=cfg['source_name'])],export_material_roles=['ClusterBark','IndividualLeaves','ClusterBranches','LeafClusters']))
    write('author-progress.json',dict(result='COMPLETE',completed=len(plans),seconds=time.perf_counter()-started));return result

def export():
    return runpy.run_path(str(R/'scripts/game/export_new_island_crown_prototype.py'))['main'](H/'authoring-config.json','export-1')

def measure(manifest_file='manifest.json'):
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from collections import defaultdict
    import time
    folder=Path(manifest_file).parent
    manifest=read(H/manifest_file);dest=H/folder/manifest.get('blend_name','NearLeafGeometry01.blend')
    assert Path(bpy.data.filepath).resolve()==dest.resolve() and sha(dest)==manifest['blend_sha256'] and not bpy.data.is_dirty
    source=bpy.data.objects['REFERENCE_LEAF_POLYGONS'].data
    candidate=bpy.data.objects[manifest['lods'][0]['name']].data
    source.calc_loop_triangles();candidate.calc_loop_triangles()
    source_groups=defaultdict(list);candidate_groups=defaultdict(list)
    for t in source.loop_triangles:source_groups[t.polygon_index].append(t)
    for t in candidate.loop_triangles:candidate_groups[t.polygon_index].append(t)
    sn=np.array([tuple(n.vector) for n in source.corner_normals]);cn=np.array([tuple(n.vector) for n in candidate.corner_normals])
    su=np.array([tuple(u.uv) for u in source.uv_layers.active.data]);cu=np.array([tuple(u.uv) for u in candidate.uv_layers.active.data])
    plans=read(H/folder/'leaf-plan.json')['rows']
    leafs=[p.index for p in candidate.polygons if p.material_index==1] if folder==Path('.') else [p['candidate_polygons'] for p in plans]
    assert len(plans)==len(leafs)
    weights=np.array([[1,0,0],[0,1,0],[0,0,1],[.5,.5,0],[0,.5,.5],[.5,0,.5],[1/3,1/3,1/3]],dtype=float)
    rows=[];started=time.perf_counter()
    def data(mesh,triangles,normals,uv):
        xyz=np.array([[tuple(mesh.vertices[i].co) for i in t.vertices] for t in triangles]);ix=np.arange(3*len(xyz)).reshape(-1,3)
        return xyz,normals[np.array([list(t.loops) for t in triangles])],uv[np.array([list(t.loops) for t in triangles])],BVHTree.FromPolygons(xyz.reshape(-1,3).tolist(),ix.tolist(),all_triangles=True)
    def direction(a,b):
        xyz,normals,uv,_=a;other,on,ou,bvh=b;distance=0.;angle=0.;uv_error=0.
        for t,ns,tex in zip(xyz,normals,uv):
            for w in weights:
                point=w@t;hit=bvh.find_nearest(Vector(point));assert hit
                q=np.array(hit[0]);j=hit[2];distance=max(distance,float(hit[3]))
                v0=other[j,1]-other[j,0];v1=other[j,2]-other[j,0];v2=q-other[j,0]
                d00=v0@v0;d01=v0@v1;d11=v1@v1;denom=d00*d11-d01*d01
                assert abs(denom)>1e-20
                b1=(d11*(v2@v0)-d01*(v2@v1))/denom;b2=(d00*(v2@v1)-d01*(v2@v0))/denom;bary=np.array([1-b1-b2,b1,b2])
                n0=w@ns;n1=bary@on[j];n0/=np.linalg.norm(n0);n1/=np.linalg.norm(n1)
                angle=max(angle,float(np.degrees(np.arccos(np.clip(n0@n1,-1,1)))))
                uv_error=max(uv_error,float(np.linalg.norm(w@tex-bary@ou[j])))
        return distance,angle,uv_error
    for index,(plan,pid) in enumerate(zip(plans,leafs)):
        if len(plan['kept'])==plan['original_vertices']:continue
        triangles=candidate_groups[pid] if isinstance(pid,int) else [t for poly in pid for t in candidate_groups[poly]]
        a=data(source,source_groups[plan['source_polygon']],sn,su);b=data(candidate,triangles,cn,cu)
        ab=direction(a,b);ba=direction(b,a)
        rows.append(dict(source_polygon=plan['source_polygon'],candidate_polygon=pid,sampled_surface_distance_m=max(ab[0],ba[0]),sampled_normal_angle_deg=max(ab[1],ba[1]),sampled_uv_error=max(ab[2],ba[2]),source_samples=7*len(a[0]),candidate_samples=7*len(b[0])))
        if index%2500==0:write('measure-progress.json',dict(result='MEASURING',leaf_index=index,total=len(plans),seconds=time.perf_counter()-started))
    summary={k:{str(q):float(np.percentile([r[k] for r in rows],q)) for q in (50,90,99,100)} for k in ('sampled_surface_distance_m','sampled_normal_angle_deg','sampled_uv_error')}
    result=dict(result='NEAR_LEAF_SURFACE_SAMPLES_MEASURED',changed_polygons=len(rows),samples=sum(r['source_samples']+r['candidate_samples'] for r in rows),metrics=summary,seconds=time.perf_counter()-started,scope='Per-corresponding-leaf symmetric nearest-surface samples at vertices, edge midpoints and centroids. This is sampled deviation, not a continuous Hausdorff bound. Normals/UVs compared by barycentric interpolation at nearest points. Native visual review still required.',production_accepted=False)
    write(folder/'surface-measurement.json',dict(result,rows=rows));write(folder/'surface-summary.json',result);return result

def measure_local():return measure('local/manifest.json')

def author_local():
    """Collapse only original triangle edges; reject excessive interior shape error."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from collections import defaultdict
    import time
    cfg=read(H/'config.json');original_manifest=read(H/'manifest.json');source_file=H/'NearLeafGeometry01.blend'
    assert Path(bpy.data.filepath).resolve()==source_file.resolve() and sha(source_file)==original_manifest['blend_sha256'] and not bpy.data.is_dirty
    folder=H/'local';assert not folder.exists();folder.mkdir()
    source=bpy.data.objects['REFERENCE_LEAF_POLYGONS'].data;source.calc_loop_triangles()
    src=arrays(bpy.data.objects[cfg['source_name']].data);wood=np.flatnonzero(src['material_indices']!=1)
    faces=src['faces'][wood].tolist();normals=list(src['corner_normals'][wood]);uvs=list(src['corner_uvs'][wood]);roles=src['material_indices'][wood].tolist()
    xyz=src['vertices_cm'];sn=np.array([tuple(n.vector) for n in source.corner_normals]);su=np.array([tuple(u.uv) for u in source.uv_layers.active.data])
    groups=defaultdict(list)
    for t in source.loop_triangles:groups[t.polygon_index].append(t)
    plans=read(H/'leaf-plan.json')['rows'];kept_plans=[];started=time.perf_counter();limit=cfg['maximum_outline_error_m']
    weights=np.array([[1,0,0],[0,1,0],[0,0,1],[.5,.5,0],[0,.5,.5],[.5,0,.5],[1/3,1/3,1/3]])
    def bvh(p,f):return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
    def samples(p,f):return np.einsum('sk,tkd->tsd',weights,p[f]).reshape(-1,3)
    for index,plan in enumerate(plans):
        polygon=source.polygons[plan['source_polygon']];ids=list(polygon.vertices);loops=list(polygon.loop_indices)
        points=xyz[ids].astype(float);tex=su[loops];ns=sn[loops];lookup={v:i for i,v in enumerate(ids)}
        source_triangles=groups[polygon.index];tris=np.array([[lookup[v] for v in t.vertices] for t in source_triangles],dtype=int);current=tris.copy();keep=list(range(len(ids)));distance=0.
        # Keep seams or split shading exactly; most whole outlines have one corner value per vertex.
        compatible=all(np.max(np.abs(sn[t.loops[j]]-ns[lookup[v]]))<1e-6 and np.array_equal(su[t.loops[j]],tex[lookup[v]]) for t in source_triangles for j,v in enumerate(t.vertices))
        wanted=[i for i in keep if i not in plan['kept']]
        if wanted and compatible:
            tree=bvh(points,tris);source_samples=samples(points,tris)
            uv_winding=np.cross(tex[tris[:,1]]-tex[tris[:,0]],tex[tris[:,2]]-tex[tris[:,0]])
            sign=np.sign(uv_winding.sum())
            for removed in wanted:
                place=keep.index(removed);candidates=[]
                for target in [keep[place-1],keep[(place+1)%len(keep)]]:
                    proposal=current.copy();proposal[proposal==removed]=target
                    proposal=proposal[(proposal[:,0]!=proposal[:,1])&(proposal[:,1]!=proposal[:,2])&(proposal[:,2]!=proposal[:,0])]
                    if not len(proposal):continue
                    area=np.cross(tex[proposal[:,1]]-tex[proposal[:,0]],tex[proposal[:,2]]-tex[proposal[:,0]])
                    if np.any(area*sign<=1e-12):continue
                    trial=bvh(points,proposal)
                    maximum=max((trial.find_nearest(Vector(p))[3] for p in source_samples),default=0.)
                    if maximum>limit:continue
                    maximum=max(maximum,max((tree.find_nearest(Vector(p))[3] for p in samples(points,proposal)),default=0.))
                    if maximum<=limit:candidates.append((maximum,target,proposal))
                if candidates:
                    distance,_,current=min(candidates,key=lambda x:(x[0],x[1]));keep.remove(removed)
        start=len(faces)
        if len(keep)==len(ids):
            for t in source_triangles:
                faces.append(list(t.vertices));normals.append(sn[list(t.loops)]);uvs.append(su[list(t.loops)]);roles.append(1)
        else:
            for tri in current:
                faces.append([ids[i] for i in tri]);normals.append(ns[tri]);uvs.append(tex[tri]);roles.append(1)
        kept_plans.append(dict(source_polygon=polygon.index,original_vertices=len(ids),kept=keep,candidate_polygons=list(range(start,len(faces))),sampled_surface_error_m=distance))
        if index%2500==0:write('local/author-progress.json',dict(result='AUTHORING',completed=index,total=len(plans),seconds=time.perf_counter()-started))
    name='SM_Island02_NearLeafGeometry02';mesh=bpy.data.meshes.new(name);mesh.from_pydata(xyz.tolist(),[],faces)
    for mat in bpy.data.objects[cfg['source_name']].data.materials:mesh.materials.append(mat)
    mesh.polygons.foreach_set('material_index',roles);mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool));mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',np.concatenate(uvs).ravel());mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',np.concatenate(normals).ravel());mesh.update()
    obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj);actual=arrays(mesh)
    assert len(actual['faces'])<len(src['faces'])
    for k in ('faces','corner_uvs'):assert np.array_equal(actual[k][:len(wood)],src[k][wood])
    assert np.max(np.abs(actual['corner_normals'][:len(wood)]-src['corner_normals'][wood]))<1e-6
    old=xyz[np.unique(src['faces'])];new=actual['vertices_cm'][np.unique(actual['faces'])]
    assert np.array_equal(old.min(0),new.min(0)) and np.array_equal(old.max(0),new.max(0))
    np.savez_compressed(folder/'candidate-near.npz',**actual);write('local/leaf-plan.json',dict(rows=kept_plans,leaf_polygons=len(plans)))
    for o in bpy.context.scene.objects:o.hide_render=o!=obj
    dest=folder/'NearLeafGeometry02.blend';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False,relative_remap=False);bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False,load_ui=False)
    reopened=arrays(bpy.data.objects[name].data);assert all(np.array_equal(actual[k],reopened[k]) for k in actual)
    coords=new*[100,-100,100];row=dict(name=name,replaces=cfg['source_name'],lod=0,triangles=len(actual['faces']),materials=[m.name for m in bpy.data.objects[name].data.materials],bounds_unreal_cm=[coords.min(0).tolist(),coords.max(0).tolist()])
    report=dict(result='NEAR_LEAF_LOCAL_COLLAPSE_SAVED_REOPENED',pid=os.getpid(),blend_name=dest.name,blend_sha256=sha(dest),source_sha256=sha(Path(cfg['source'])),before_triangles=len(src['faces']),after_triangles=len(actual['faces']),source_leaf_polygons=len(plans),retained_leaf_components=len(kept_plans),modified_leaf_components=sum(len(p['kept'])<p['original_vertices'] for p in kept_plans),maximum_sampled_surface_error_m=max(p['sampled_surface_error_m'] for p in kept_plans),seconds=time.perf_counter()-started,bounds_exact=True,wood_uv_topology_exact=True,lods=[row],production_accepted=False)
    write('local/manifest.json',report);write('local/author-progress.json',dict(result='COMPLETE',seconds=time.perf_counter()-started))
    write('local/authoring-config.json',dict(source_directory=folder.relative_to(R).as_posix(),blend_name=dest.name,variants=[dict(name=name,replaces=cfg['source_name'])],export_material_roles=['ClusterBark','IndividualLeaves','ClusterBranches','LeafClusters']))
    return report

def export_local():
    return runpy.run_path(str(R/'scripts/game/export_new_island_crown_prototype.py'))['main'](H/'local/authoring-config.json','export-1')
