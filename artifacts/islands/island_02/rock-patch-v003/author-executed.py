"""Blender MCP: repair a small scanned face and join it into the actual terrain shell."""
from pathlib import Path
import hashlib,heapq,json,math,re
import bpy,bmesh
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
ROOT=Path(__file__).resolve().parents[2]


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def settings(config):
    assert re.fullmatch(r'new_island_rock_patch_v\d+\.json',config)
    p=json.loads((ROOT/'scripts/game'/config).read_text());out=ROOT/p['source_directory']
    assert out.is_dir() and out.resolve()==Path(p['storage_directory']).resolve() and out.resolve().drive.upper()=='D:'
    return p,out


def rings(edges):
    adj={}
    for a,b in edges:adj.setdefault(a,[]).append(b);adj.setdefault(b,[]).append(a)
    assert all(len(ns)==2 for ns in adj.values()),'Boundary must be a collection of simple rings'
    remaining=set(adj);result=[]
    while remaining:
        start=min(remaining);ring=[start];previous=None
        while True:
            nxt=next(i for i in adj[ring[-1]] if i!=previous)
            if nxt==start:break
            assert nxt not in ring
            previous=ring[-1];ring.append(nxt)
        remaining.difference_update(ring);result.append(ring)
    return result


def prepare(config='new_island_rock_patch_v1.json'):
    p,out=settings(config);assert not any(out.iterdir()) and not bpy.data.is_dirty
    donor=ROOT/p['donor_scene'];assert sha(donor)==p['donor_sha256']
    assert Path(bpy.data.filepath).resolve()==donor.resolve()
    obj=bpy.data.objects[p['donor_object']];bm=bmesh.new();bm.from_mesh(obj.data)
    original_area=sum(f.calc_area() for f in bm.faces);original_faces=len(bm.faces)
    zero=[f for f in bm.faces if f.calc_area()<p['zero_area_epsilon']]
    zero_count=len(zero);bmesh.ops.delete(bm,geom=zero,context='FACES')
    bad={f for e in bm.edges if len(e.link_faces)>2 for f in e.link_faces}
    affected={v for f in bad for v in f.verts}
    bad.update(f for v in affected for f in v.link_faces)
    removed_area=sum(f.calc_area() for f in bad);bad_count=len(bad)
    assert removed_area/original_area<p['maximum_repair_area_fraction']
    bmesh.ops.delete(bm,geom=list(bad),context='FACES')
    for _ in range(8):
        forked=[v for v in bm.verts if sum(len(e.link_faces)==1 for e in v.link_edges) not in (0,2)]
        if not forked:break
        more={f for v in forked for f in v.link_faces};assert more
        removed_area+=sum(f.calc_area() for f in more);bad_count+=len(more)
        assert removed_area/original_area<p['maximum_repair_area_fraction']
        bmesh.ops.delete(bm,geom=list(more),context='FACES')
    bm.verts.ensure_lookup_table();bm.verts.index_update();bm.edges.ensure_lookup_table()
    assert all(len(e.link_faces)<=2 for e in bm.edges)
    loops=rings([(e.verts[0].index,e.verts[1].index) for e in bm.edges if len(e.link_faces)==1])
    outer=max(loops,key=len);filled=[];filled_hole_count=len(loops)-1
    for loop in loops:
        if loop is outer:continue
        ids=set(loop);edges=[e for e in bm.edges if len(e.link_faces)==1 and all(v.index in ids for v in e.verts)]
        filled.extend(bmesh.ops.holes_fill(bm,edges=edges,sides=0)['faces'])
    if filled:
        uv=bm.loops.layers.uv.active
        for face in filled:
            for loop in face.loops:
                adjacent=[l for f in loop.vert.link_faces if f not in filled for l in f.loops if l.vert==loop.vert]
                if adjacent:loop[uv].uv=adjacent[0][uv].uv
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    loose_edges=[e for e in bm.edges if not e.link_faces]
    if loose_edges:bmesh.ops.delete(bm,geom=loose_edges,context='EDGES')
    loose=[v for v in bm.verts if not v.link_faces]
    if loose:bmesh.ops.delete(bm,geom=loose,context='VERTS')
    bm.verts.ensure_lookup_table();bm.verts.index_update();bm.faces.ensure_lookup_table()
    boundary=[(e.verts[0].index,e.verts[1].index) for e in bm.edges if len(e.link_faces)==1]
    loops=rings(boundary);outer=max(loops,key=len);manual_caps=0
    # A tiny nonplanar repair perimeter can survive Blender's ngon tessellation.
    # Cap that residual perimeter directly, preserving the surrounding edge winding.
    for loop in loops:
        if loop is outer:continue
        verts=[bm.verts[i] for i in loop];ids=set(verts)
        edge_loops=[next(l for l in e.link_faces[0].loops if l.edge==e) for e in bm.edges if len(e.link_faces)==1 and all(v in ids for v in e.verts)]
        centre=bm.verts.new(sum((v.co for v in verts),Vector())/len(verts));manual_caps+=1
        for l in edge_loops:
            face=bm.faces.new((l.link_loop_next.vert,l.vert,centre))
            uv=bm.loops.layers.uv.active
            values={l.vert:tuple(l[uv].uv),l.link_loop_next.vert:tuple(l.link_loop_next[uv].uv)}
            for k in face.loops:k[uv].uv=values.get(k.vert,tuple((l[uv].uv+l.link_loop_next[uv].uv)/2))
    bm.verts.ensure_lookup_table();bm.verts.index_update()
    boundary=[(e.verts[0].index,e.verts[1].index) for e in bm.edges if len(e.link_faces)==1]
    loops=rings(boundary);assert len(loops)==1 and all(len(e.link_faces) in (1,2) for e in bm.edges)
    v=np.array([tuple(x.co) for x in bm.verts]);faces=np.array([[x.index for x in f.verts] for f in bm.faces],np.int32)
    uv=np.array([[tuple(l[bm.loops.layers.uv.active].uv) for l in f.loops] for f in bm.faces],np.float32)
    plane=np.linalg.lstsq(np.c_[np.ones(len(v)),v[:,0],v[:,2]],v[:,1],rcond=None)[0]
    axis_y=np.array([-plane[1],1,-plane[2]]);axis_y/=np.linalg.norm(axis_y)
    axis_x=np.cross(axis_y,[0,0,1]);axis_x/=np.linalg.norm(axis_x);axis_z=np.cross(axis_x,axis_y)
    rotation=np.array([axis_x,axis_y,axis_z]);assert np.allclose(rotation@rotation.T,np.eye(3)) and np.linalg.det(rotation)>.999999
    rotated=v@rotation.T;ring=np.array(loops[0],np.int32)
    np.savez_compressed(out/'donor-repaired.npz',vertices=v,triangles=faces,corner_uv=uv,boundary=ring,rotation=rotation)
    report=dict(result='ROCK_PATCH_DONOR_PREPARED',donor_sha256=sha(donor),original_faces=original_faces,zero_area_faces_removed=zero_count,
        nonmanifold_adjacent_faces_removed=bad_count,repair_area_fraction=removed_area/original_area,filled_holes=filled_hole_count,
        vertices=len(v),triangles=len(faces),boundary_vertices=len(ring),remaining_nonmanifold_edges=0,manual_nonplanar_caps=manual_caps,
        rotated_bounds=[rotated.min(0).tolist(),rotated.max(0).tolist()],uniform_scale=p['uniform_scale'],
        array_sha256=sha(out/'donor-repaired.npz'),rotation=rotation.tolist(),source_unchanged=sha(donor)==p['donor_sha256'])
    (out/'repair.json').write_text(json.dumps(report,indent=2)+'\n');(out/'authoring-config.json').write_text(json.dumps(p,indent=2)+'\n')
    bm.free();assert not bpy.data.is_dirty
    return report


def inside(points,polygon):
    x,y=points[:,0],points[:,1];hit=np.zeros(len(points),bool)
    for a,b in zip(polygon,np.roll(polygon,-1,axis=0)):
        if abs(b[1]-a[1])<1e-12:continue
        hit ^= ((a[1]>y)!=(b[1]>y)) & (x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])
    return hit


def assemble(config='new_island_rock_patch_v1.json'):
    p,out=settings(config);source=out/'DriftwoodCove_RockPatch.blend';assert not source.exists() and not bpy.data.is_dirty
    parent=ROOT/p['parent_scene'];assert sha(parent)==p['parent_sha256'] and Path(bpy.data.filepath).resolve()==parent.resolve()
    prepared=ROOT/p.get('repaired_donor_source_directory',p['source_directory'])
    donor=dict(np.load(prepared/'donor-repaired.npz'));repair=json.loads((prepared/'repair.json').read_text())
    assert sha(prepared/'donor-repaired.npz')==repair['array_sha256']
    parents=list(range(len(donor['vertices'])))
    def component(i):
        while parents[i]!=i:parents[i]=parents[parents[i]];i=parents[i]
        return i
    for a,b,c in donor['triangles'].tolist():
        for j in (b,c):parents[component(j)]=component(a)
    components=np.array([component(i) for i in range(len(parents))]);counts=np.bincount(components)
    retained=components==np.argmax(counts);keep_faces=retained[donor['triangles'][:,0]]
    donor_original_ids=np.flatnonzero(retained);remap=np.full(len(retained),-1,np.int32);remap[retained]=np.arange(retained.sum())
    discarded_component_vertices=int((~retained).sum());discarded_component_faces=int((~keep_faces).sum())
    donor['vertices']=donor['vertices'][retained];donor['triangles']=remap[donor['triangles'][keep_faces]]
    donor['corner_uv']=donor['corner_uv'][keep_faces];donor['boundary']=remap[donor['boundary']];assert (donor['boundary']>=0).all()
    name=f"SM_Island02_Sector_{p['target_sector']:02d}";obj=bpy.data.objects[name];old=obj.data
    assert len(bpy.data.objects)==840 and all(len(f.vertices)==3 for f in old.polygons)
    ov=np.array([tuple(v.co) for v in old.vertices]);native=ov*[1,-1,1]
    of=np.array([tuple(f.vertices) for f in old.polygons],np.int32)
    old_uv=np.array([tuple(l.uv) for l in old.uv_layers.active.data],np.float32).reshape(-1,3,2)
    om=np.array([f.material_index for f in old.polygons]);os=np.array([f.use_smooth for f in old.polygons])
    rows=p['grid_rows'];cols=p['grid_columns'];j0,j1=p['patch_columns'];k0,k1=p['patch_rows']
    cut_ids=np.array([j*rows+k for j in range(j0,j1+1) for k in range(k0,k1+1)],np.int32)
    remove=np.all(np.isin(of,cut_ids),axis=1);assert remove.sum()==2*(j1-j0)*(k1-k0) and np.all(om[remove]==0)
    patch=native[cut_ids];xy=patch[:,:2]-p['centre_xy_m'];r=np.linalg.norm(xy,axis=1);radius=float(np.median(r));theta0=math.radians(p['patch_angle_deg'])
    theta=np.arctan2(xy[:,1],xy[:,0]);chart=np.c_[(theta-theta0)*radius,patch[:,2]]
    grid=native[:rows*cols].reshape(cols,rows,3);grid_r=np.linalg.norm(grid[:,:,:2]-p['centre_xy_m'],axis=2)
    grid_angles=np.unwrap(np.arctan2(grid[:,3,1]-p['centre_xy_m'][1],grid[:,3,0]-p['centre_xy_m'][0]))
    def existing_radius(us,zs):
        angles=theta0+np.asarray(us)/radius;left=np.clip(np.searchsorted(grid_angles,angles)-1,0,cols-2)
        t=(angles-grid_angles[left])/(grid_angles[left+1]-grid_angles[left]);values=[]
        for i,z,weight in zip(left,zs,t):
            a=np.interp(z,grid[i,3:132,2],grid_r[i,3:132]);b=np.interp(z,grid[i+1,3:132,2],grid_r[i+1,3:132])
            values.append(a*(1-weight)+b*weight)
        return np.array(values)
    # A local plane fits the surrounding wall. Original scan inclination is handled
    # by a rigid rotation, so its rock aspect ratio and relief share one scale.
    fit=np.linalg.lstsq(np.c_[np.ones(len(r)),chart[:,0],chart[:,1]-p['patch_height_m']],r,rcond=None)[0]
    dv=donor['vertices']@donor['rotation'].T
    centre=(dv.min(0)+dv.max(0))/2;dv=(dv-centre)*p['uniform_scale']
    u=dv[:,0];z=dv[:,2]+p['patch_height_m'];radial=fit[0]+fit[1]*u+fit[2]*(z-p['patch_height_m'])+dv[:,1]-p['face_outset_m']
    untouched_donor_radial=radial.copy();edge_distance=None
    if p.get('source_edge_blend_m'):
        adj=[[] for _ in dv]
        edges=np.unique(np.sort(np.concatenate([donor['triangles'][:,[0,1]],donor['triangles'][:,[1,2]],donor['triangles'][:,[2,0]]]),axis=1),axis=0)
        for a,b in edges:
            distance=float(np.linalg.norm(dv[a]-dv[b]));adj[a].append((int(b),distance));adj[b].append((int(a),distance))
        edge_distance=np.full(len(dv),np.inf);queue=[]
        for i in donor['boundary']:edge_distance[i]=0;heapq.heappush(queue,(0,int(i)))
        while queue:
            distance,i=heapq.heappop(queue)
            if distance!=edge_distance[i]:continue
            for j,w in adj[i]:
                if distance+w<edge_distance[j]:edge_distance[j]=distance+w;heapq.heappush(queue,(distance+w,j))
        weight=np.clip(edge_distance/p['source_edge_blend_m'],0,1);weight=weight*weight*(3-2*weight)
        radial=existing_radius(u,z)*(1-weight)+radial*weight
    a=theta0+u/radius
    fitted=np.c_[p['centre_xy_m'][0]+radial*np.cos(a),-(p['centre_xy_m'][1]+radial*np.sin(a)),z]
    inner=donor['boundary'];inner_chart=np.c_[u[inner],z[inner]]
    parameter=inner_chart.copy()
    # The original three-dimensional boundary has small projected folds. Smooth
    # only its triangulation chart; the physical scan vertices remain untouched.
    for _ in range(p['boundary_chart_filter_passes']):parameter=.25*np.roll(parameter,1,axis=0)+.5*parameter+.25*np.roll(parameter,-1,axis=0)
    direction=parameter-parameter.mean(0);direction/=np.linalg.norm(direction,axis=1)[:,None]
    parameter+=direction*p['boundary_relief_blend_m']
    collar_u,collar_z=parameter.T
    collar_r=existing_radius(collar_u,collar_z) if p.get('retain_surrounding_grid') else fit[0]+fit[1]*collar_u+fit[2]*(collar_z-p['patch_height_m'])-p['face_outset_m']*.5
    collar_a=theta0+collar_u/radius
    collar=np.c_[p['centre_xy_m'][0]+collar_r*np.cos(collar_a),-(p['centre_xy_m'][1]+collar_r*np.sin(collar_a)),collar_z]
    kept=of[~remove]
    es=np.sort(np.concatenate([kept[:,[0,1]],kept[:,[1,2]],kept[:,[2,0]]]),axis=1);e,count=np.unique(es,axis=0,return_counts=True)
    border=rings(e[count==1].tolist());assert len(border)==1;outer=np.array(border[0],np.int32)
    outxy=native[outer,:2]-p['centre_xy_m'];outer_chart=np.c_[(np.arctan2(outxy[:,1],outxy[:,0])-theta0)*radius,native[outer,2]]
    assert inside(parameter,outer_chart).all(),'Scan outline must fit wholly inside the terrain opening'
    n=len(outer);m=len(inner);retained_grid_ids=np.array([],np.int32);retained_grid_chart=np.empty((0,2))
    if p.get('retain_surrounding_grid'):
        chosen=~inside(chart,parameter)&~np.isin(cut_ids,outer)
        retained_grid_ids=cut_ids[chosen];retained_grid_chart=chart[chosen]
    coords=np.vstack([outer_chart,parameter,retained_grid_chart])
    polygons=[list(range(n)),list(range(n,n+m))]
    for polygon in polygons:
        q=coords[polygon];signed=np.sum(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1))
        if signed<0:polygon.reverse()
    cverts,cedges,cfaces,orig,_,regions=delaunay_2d_cdt([Vector(x) for x in coords],[],polygons,0,p['cdt_epsilon_m'],True)
    assert len(cverts)==len(coords) and all(len(x)==1 for x in orig),'Unexpected crossing/merged chart constraints'
    cfaces=np.array(cfaces,np.int32);mapped=np.array([x[0] for x in orig],np.int32)[cfaces]
    # Region provenance avoids unstable centroid tests on almost-collinear outer
    # boundary triangles; both constraints still participate in the exact join.
    annulus=mapped[np.array([0 in ids and 1 not in ids for ids in regions])]
    expected=n+m+2*len(retained_grid_ids)
    assert len(annulus)==expected,dict(error='Annulus must use each boundary without holes',expected=expected,observed=len(annulus),cdt_faces=len(cfaces),outer=n,inner=m)
    collar_ids=np.arange(len(inner))+len(ov)+len(fitted)
    physical_ids=np.r_[outer,collar_ids,retained_grid_ids];join=physical_ids[annulus]
    strips=[];strip_uv=[]
    for i in range(m):
        j=(i+1)%m
        strips.extend([(len(ov)+inner[i],len(ov)+inner[j],collar_ids[j]),(len(ov)+inner[i],collar_ids[j],collar_ids[i])])
        strip_uv.extend([[inner_chart[i],inner_chart[j],parameter[j]],[inner_chart[i],parameter[j],parameter[i]]])
    av=np.vstack([ov,fitted,collar]);af=np.vstack([kept,donor['triangles']+len(ov),strips,join])
    uv=np.concatenate([old_uv[~remove],donor['corner_uv'],np.array(strip_uv)/p['uv_tile_m'],coords[annulus]/p['uv_tile_m']])
    material=np.r_[om[~remove],np.zeros(len(donor['triangles'])+len(strips)+len(join),int)]
    smooth=np.r_[os[~remove],np.ones(len(donor['triangles'])+len(strips)+len(join),bool)]
    used=np.unique(af);lookup=np.full(len(av),-1,np.int32);lookup[used]=np.arange(len(used));af=lookup[af];av=av[used]
    mesh=bpy.data.meshes.new(name+'_RockPatch');mesh.from_pydata(av.tolist(),[],af.tolist());mesh.update()
    for mat in old.materials:mesh.materials.append(mat)
    mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.astype(np.float32).ravel())
    mesh.polygons.foreach_set('material_index',material.astype(np.int32));mesh.polygons.foreach_set('use_smooth',smooth)
    restored_sharp=0
    if p.get('preserve_retained_sharp_edges'):
        old_sharp=old.attributes.get('sharp_edge');assert old_sharp
        flags={tuple(sorted(e.vertices)):bool(old_sharp.data[e.index].value) for e in old.edges}
        current_flags=np.array([flags.get(tuple(sorted(used[list(e.vertices)])),False) for e in mesh.edges],bool)
        mesh.attributes.new('sharp_edge','BOOLEAN','EDGE').data.foreach_set('value',current_flags)
        restored_sharp=int(current_flags.sum());assert restored_sharp>0
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges),'Joined terrain must be closed with consistent winding'
    assert bm.calc_volume(signed=True)>0
    bm.to_mesh(mesh);bm.free();mesh.update();obj.data=mesh
    assert len(bpy.data.objects)==840
    final_v=np.array([tuple(v.co) for v in mesh.vertices],np.float32);final_f=np.array([tuple(f.vertices) for f in mesh.polygons],np.int32)
    np.savez_compressed(out/'joined-surface.npz',blender_vertices_m=final_v,triangles=final_f,old_vertices=ov,old_triangles=of,old_faces_kept=~remove,
        fitted_donor_vertices_m=fitted,donor_triangles=donor['triangles'],donor_original_ids=donor_original_ids,annulus_chart=coords,annulus_triangles=annulus,vertex_origin_ids=used)
    (out/'assembly-config.json').write_text(json.dumps(p,indent=2)+'\n')
    bpy.context.scene['NI_AAA_ROCK_PATCH']='Closed joined source pilot. Native, contact, roots and visual qualification remain pending.'
    bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty
    check=bpy.data.objects[name].data;read_v=np.array([tuple(v.co) for v in check.vertices],np.float32);read_f=np.array([tuple(f.vertices) for f in check.polygons],np.int32)
    assert np.array_equal(read_v,final_v) and np.array_equal(read_f,final_f)
    report=dict(result='ROCK_PATCH_CLOSED_SOURCE_PILOT',source_sha256=sha(source),author_sha256=sha(Path(__file__)),config_sha256=sha(out/'assembly-config.json'),
        objects=840,target=name,vertices=len(final_v),triangles=len(final_f),removed_old_faces=int(remove.sum()),donor_triangles=len(donor['triangles']),join_triangles=len(join),collar_triangles=len(strips),
        removed_small_closed_component=dict(vertices=discarded_component_vertices,triangles=discarded_component_faces),
        boundary_vertices=dict(outer=n,donor=m),closed_consistent_winding=True,patch_radius_m=radius,wall_fit=fit.tolist(),uniform_donor_scale=p['uniform_scale'],
        retained_surrounding_grid_vertices=len(retained_grid_ids),source_edge_blend_m=p.get('source_edge_blend_m'),unblended_donor_vertices=int((edge_distance>=p['source_edge_blend_m']).sum()) if edge_distance is not None else len(dv),
        restored_original_sharp_edges=restored_sharp,
        donor_bend_width_m=float(np.ptp(u)),donor_height_m=float(np.ptp(z)),chart_only_max_shift_m=float(np.linalg.norm(parameter-inner_chart,axis=1).max()),
        source_readback_exact=True,retention_ready=False,scope='Closed source pilot only. Scan interior retains rigid alignment/uniform scale/cylindrical fitting; the declared geodesic perimeter blend deforms boundary relief to measured terrain. Smoothed chart controls the collar and join. Root/contact/native qualification remains separate.')
    (out/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');return report


def preview(config='new_island_rock_patch_v1.json'):
    p,out=settings(config);source=out/'DriftwoodCove_RockPatch.blend';q=p['preview']
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve()
    try:
        scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x,scene.render.resolution_y=q['resolution'];scene.render.resolution_percentage=100
        shade=scene.display.shading;shade.light='STUDIO';shade.color_type='SINGLE';shade.single_color=q['colour'];shade.show_shadows=True;shade.show_cavity=True;shade.cavity_type='BOTH'
        data=bpy.data.cameras.new('REVIEW_Camera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.lens=q['lens_mm'];data.clip_end=q['clip_end_m']
        bpy.ops.mesh.primitive_plane_add(size=q['water_size_m'],location=(0,0,q['water_z_m']))
        views=json.loads((ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];images=[]
        for name in q['views']:
            view=views[name];camera.location=(view['position'][0],-view['position'][1],view['position'][2]);target=Vector((view['target'][0],-view['target'][1],view['target'][2]));camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
            scene.render.filepath=str(out/(name+'-source.png'));bpy.ops.render.render(write_still=True);images.append(scene.render.filepath)
    finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty
    return dict(result='ROCK_PATCH_SOURCE_PREVIEWS',images=images,scope='Source geometry review, not native acceptance')
