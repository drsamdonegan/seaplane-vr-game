"""Blender MCP: small finite donor crop with original UVs and a buried closed backing."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    q=json.loads((OUT/'config.json').read_text());source=ROOT/q['source'];target=OUT/'DriftwoodCove_CliffPatch.blend'
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    assert sha(source)==q['source_sha256'] and not target.exists()
    arrays=Path(q['arrays']);assert sha(arrays)==q['arrays_sha256']
    d=np.load(arrays);v=d['vertices_m'];f=d['triangles'];lo,hi=q['crop_x_m']
    selected=(v[f,0].min(1)<=hi)&(v[f,0].max(1)>=lo)
    indices=np.flatnonzero(selected);unique,inverse=np.unique(f[selected],return_inverse=True)
    mesh=bpy.data.meshes.new(q['name']);mesh.from_pydata(v[unique].tolist(),[],inverse.reshape(-1,3).tolist());mesh.update()
    layer=mesh.uv_layers.new(name='UVMap');layer.data.foreach_set('uv',d['corner_uv'][selected].reshape(-1))
    mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),np.bool_))
    donor_mat=bpy.data.objects['coastal_cliff_04_LOD0'].data.materials[0]
    material=donor_mat.copy();material.name='Island02_ScannedCliffFoot'
    tree=material.node_tree;image=tree.nodes.get('Image Texture');bs=tree.nodes.get('Principled BSDF')
    tint=tree.nodes.new('ShaderNodeHueSaturation');tint.name='LimestoneColour'
    tint.inputs['Saturation'].default_value=q['albedo_saturation'];tint.inputs['Value'].default_value=q['albedo_value']
    tree.links.new(image.outputs['Color'],tint.inputs['Color']);tree.links.new(tint.outputs['Color'],bs.inputs['Base Color'])
    mesh.materials.append(material)
    for image in bpy.data.images:
        image.filepath=bpy.path.abspath(image.filepath)
        assert Path(image.filepath).exists()
    bm=bmesh.new();bm.from_mesh(mesh)
    for x,normal in [(lo,(-1,0,0)),(hi,(1,0,0))]:
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=(x,0,0),plane_no=normal,clear_outer=True,clear_inner=False,dist=1e-7)
    boundary=[e for e in bm.edges if e.is_boundary]
    # Each original open boundary gets a buried triangle fan. A single nonplanar
    # hole-fill polygon can triangulate with inconsistent winding on this scan.
    caps=[];remaining=set(boundary)
    while remaining:
        seed=next(iter(remaining));component=set();pending=[seed];verts=set()
        while pending:
            edge=pending.pop()
            if edge in component:continue
            component.add(edge);verts.update(edge.verts)
            pending.extend(e for vert in edge.verts for e in vert.link_edges if e in remaining and e not in component)
        assert all(sum(e in component for e in vert.link_edges)==2 for vert in verts)
        centre=np.mean([tuple(vert.co) for vert in verts],axis=0);centre[1]=q['backing_plane_y_m']
        anchor=bm.verts.new(centre)
        for edge in component:
            loop=edge.link_loops[0]
            face=bm.faces.new((loop.link_loop_next.vert,loop.vert,anchor));face.smooth=False;face.material_index=0;caps.append(face)
        remaining-=component
    bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    boundary_after=sum(e.is_boundary for e in bm.edges)
    closed=all(e.is_manifold and e.is_contiguous for e in bm.edges)
    volume=bm.calc_volume(signed=True)
    if volume<0:
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces));volume=-volume
    assert closed and volume>0,dict(closed=closed,boundary=boundary_after,volume=volume,caps=len(caps))
    bm.to_mesh(mesh);bm.free();mesh.update()
    before=np.array([tuple(x.co) for x in mesh.vertices],np.float32)
    coords=before.copy();scale=q['uniform_scale'];coords[:,0]=-(before[:,0]-q['centre_donor_x_m'])*scale+q['translation_blender_m'][0]
    coords[:,1]=-before[:,1]*scale+q['translation_blender_m'][1];coords[:,2]=before[:,2]*scale+q['translation_blender_m'][2]
    edge_dist=np.minimum(before[:,0]-lo,hi-before[:,0])*scale
    t=np.clip(edge_dist/q['edge_blend_width_m'],0,1);blend=1-t*t*(3-2*t)
    coords[:,1]-=q['edge_burial_m']*blend
    mesh.vertices.foreach_set('co',coords.reshape(-1));mesh.update()
    final=bmesh.new();final.from_mesh(mesh)
    assert all(e.is_manifold and e.is_contiguous for e in final.edges)
    area=min(p.calc_area() for p in final.faces);volume=final.calc_volume(signed=True);final.free()
    assert area>1e-10 and volume>0
    obj=bpy.data.objects.new(q['name'],mesh);bpy.context.scene.collection.objects.link(obj)
    for other in list(bpy.data.objects):
        if other!=obj:bpy.data.objects.remove(other,do_unlink=True)
    for unused in list(bpy.data.meshes):
        if unused.users==0:bpy.data.meshes.remove(unused)
    for unused in list(bpy.data.materials):
        if unused.users==0:bpy.data.materials.remove(unused)
    signature=dict(vertices=len(mesh.vertices),triangles=len(mesh.polygons),positions_sha256=hashlib.sha256(coords.tobytes()).hexdigest(),bounds=[coords.min(0).tolist(),coords.max(0).tolist()])
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and len(bpy.data.objects)==1
    actual=np.array([tuple(x.co) for x in bpy.data.objects[q['name']].data.vertices],np.float32)
    assert np.array_equal(actual,coords)
    report=dict(result='FINITE_SCAN_CROP_SAVED_REOPENED',source_sha256=sha(target),donor_sha256=q['source_sha256'],config_sha256=sha(OUT/'config.json'),signature=signature,closed=True,volume_m3=volume,minimum_triangle_area_m2=area,original_boundary_edges=len(boundary),filled_faces=len(caps),uniform_scale=scale,retained=False)
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
