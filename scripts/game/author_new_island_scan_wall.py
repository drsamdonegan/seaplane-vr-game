"""Fit the actual CC0 scan surface to a lagoon-wall study, preserving donor UVs.

This is an explicit visual prototype. Cut reference terrain is not a closed runtime
solid and original planting needs reprojection before any candidate can be retained.
"""
from pathlib import Path
import hashlib,json,math,os,re
import bpy
import numpy as np
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main(config='new_island_scan_wall_v1.json'):
    assert re.fullmatch(r'new_island_scan_wall_v\d+\.json',config)
    p=json.loads((ROOT/'scripts/game'/config).read_text());out=ROOT/p['source_directory']
    assert out.is_dir() and out.resolve()==Path(p['storage_directory']).resolve() and not any(out.iterdir())
    assert out.resolve().drive.upper()=='D:', 'Fresh source payload must stay on D'
    assert not bpy.data.is_dirty
    parent=ROOT/p['parent_scene'];donor=ROOT/p['donor_scene']
    assert sha(parent)==p['parent_sha256'] and sha(donor)==p['donor_sha256']
    bpy.ops.wm.open_mainfile(filepath=str(parent),use_scripts=False,load_ui=False)
    assert len(bpy.data.objects)==840 and not bpy.data.is_dirty
    # Read the accepted terrain's foot, crown and outer ridge as fitting anchors.
    anchors=[]
    for i in range(16):
        o=bpy.data.objects[f'SM_Island02_Sector_{i:02d}']
        v=np.array([tuple(v.co) for v in o.data.vertices])*[1,-1,1];g=v[:145*232].reshape(145,232,3)
        a=-68+19.75*(i+np.arange(145)/144)
        foot=np.linalg.norm(g[:,3,:2]-p['centre_xy_m'],axis=1)
        outer=np.linalg.norm(g[:,135,:2]-p['centre_xy_m'],axis=1)
        anchors.extend(zip(a,foot,g[:,131,2],outer))
    anchors=np.array(anchors);keep=np.r_[True,np.diff(anchors[:,0])>1e-9];anchors=anchors[keep]
    with bpy.data.libraries.load(str(donor),link=False) as (available,loaded):loaded.objects=[p['donor_object']]
    source=loaded.objects[0];assert source.type=='MESH';m=source.data;m.calc_loop_triangles()
    v=np.array([tuple(x.co) for x in m.vertices]);faces=np.array([tuple(t.vertices) for t in m.loop_triangles],np.int32)
    corners=np.array([tuple(t.loops) for t in m.loop_triangles],np.int32)
    uv=np.array([tuple(t.uv) for t in m.uv_layers.active.data],np.float32)[corners]
    principal=np.ones(len(v),dtype=bool);component_report=None
    if p.get('main_component_only'):
        parents=list(range(len(v)));sizes=[1]*len(v)
        def find(i):
            while parents[i]!=i:parents[i]=parents[parents[i]];i=parents[i]
            return i
        for a,b,c in faces.tolist():
            for i,j in ((a,b),(a,c)):
                x,y=find(i),find(j)
                if x!=y:
                    if sizes[x]<sizes[y]:x,y=y,x
                    parents[y]=x;sizes[x]+=sizes[y]
        ids=np.array([find(i) for i in range(len(v))]);counts=np.bincount(ids)
        principal=ids==np.argmax(counts)
        component_report=dict(components=int(np.count_nonzero(counts)),largest_counts=sorted(counts[counts>0].tolist(),reverse=True)[:12],selected_vertices=int(principal.sum()))
    # A slowly varying shoreline datum removes the survey's overall drift without
    # flattening its ledges, undercuts, buttresses, rock islands or surface topology.
    xmin,xmax=v[:,0].min(),v[:,0].max();bins=p['front_profile_bins'];xknots=np.linspace(xmin,xmax,bins)
    base=np.full(bins,np.nan)
    for i,x in enumerate(xknots):
        mask=principal&(abs(v[:,0]-x)<p['profile_sample_halfwidth_m'])&(v[:,2]>=p['profile_height_band_m'][0])&(v[:,2]<=p['profile_height_band_m'][1])
        if mask.sum()>5:base[i]=np.quantile(v[mask,1],p['profile_quantile'])
    valid=np.isfinite(base);assert valid.sum()>.8*bins
    base=np.interp(xknots,xknots[valid],base[valid])
    for _ in range(p['profile_filter_passes']):
        pad=np.pad(base,(1,1),mode='edge');base=(pad[:-2]+2*pad[1:-1]+pad[2:])/4
    angle=p['angle_range_deg'][0]+(v[:,0]-xmin)/(xmax-xmin)*np.ptp(p['angle_range_deg'])
    theta=np.radians(angle)
    foot=np.interp(angle,anchors[:,0],anchors[:,1]);height=np.interp(angle,anchors[:,0],anchors[:,2])
    radius=foot+p['radial_outset_m']+(v[:,1]-np.interp(v[:,0],xknots,base))*p['depth_scale']
    z=p['foot_height_m']+(v[:,2]-p['donor_foot_height_m'])*(height-p['foot_height_m'])/p['donor_crown_height_m']
    fitted=np.column_stack((p['centre_xy_m'][0]+radius*np.cos(theta),-(p['centre_xy_m'][1]+radius*np.sin(theta)),z))
    outer=np.interp(angle,anchors[:,0],anchors[:,3]);valid_faces=np.all(radius[faces]<=outer[faces]-p['outer_ridge_inset_m'],axis=1)
    valid_faces &= np.all(principal[faces],axis=1)
    selected=faces[valid_faces];ids=np.unique(selected);lookup=np.full(len(v),-1,np.int32);lookup[ids]=np.arange(len(ids))
    mesh=bpy.data.meshes.new(p['mesh_name']);mesh.from_pydata(fitted[ids].tolist(),[],lookup[selected].tolist());mesh.update()
    for mat in m.materials:mesh.materials.append(mat)
    uv_layer=mesh.uv_layers.new(name='UVMap');uv_layer.data.foreach_set('uv',uv[valid_faces].ravel())
    for f in mesh.polygons:f.use_smooth=True
    hero=bpy.data.objects.new(p['mesh_name'],mesh);bpy.context.scene.collection.objects.link(hero)
    for image in bpy.data.images:
        if 'coastal_cliff_04' in image.name:
            leaf=Path(image.filepath.replace('\\','/')).name
            actual=donor.parent/'textures'/leaf;assert actual.is_file();image.filepath=str(actual)
    bpy.data.objects.remove(source,do_unlink=True)
    # Remove only the old inner-wall faces in the study. The source authoring map
    # keeps every original plant/outer coast/arch; this cannot be a retained solid.
    removed=[]
    for i in p['reference_cut_sectors']:
        o=bpy.data.objects[f'SM_Island02_Sector_{i:02d}'];old=o.data
        indices={j*232+k for j in range(145) for k in range(4,132)}
        retained=[f for f in old.polygons if not any(v in indices for v in f.vertices)]
        new=bpy.data.meshes.new(old.name+'_REVIEW_CUT');new.from_pydata([tuple(v.co) for v in old.vertices],[],[tuple(f.vertices) for f in retained]);new.update()
        for mat in old.materials:new.materials.append(mat)
        for a,b in zip(new.polygons,retained):a.material_index=b.material_index;a.use_smooth=b.use_smooth
        removed.append(dict(mesh=o.name,old_faces=len(old.polygons),removed_faces=len(old.polygons)-len(retained)))
        o.data=new
    (out/'authoring-config.json').write_text(json.dumps(p,indent=2)+'\n')
    np.savez_compressed(out/'hero-surface.npz',donor_vertex_ids=ids,donor_triangles=selected,donor_vertices_m=v[ids],
        fitted_blender_vertices_m=fitted[ids],triangles=lookup[selected],corner_uv=uv[valid_faces])
    bpy.context.scene['NI_AAA_REVIEW_ONLY']='Open scan-surface study. Integrate closed terrain and reproject roots before runtime retention.'
    source=out/'DriftwoodCove_ScanWall_Study.blend';bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty
    readback=bpy.data.objects[p['mesh_name']].data
    observed_uv=np.empty(len(readback.loops)*2,np.float32);readback.uv_layers.active.data.foreach_get('uv',observed_uv)
    observed_v=np.empty(len(readback.vertices)*3,np.float32);readback.vertices.foreach_get('co',observed_v)
    assert np.array_equal(observed_uv,uv[valid_faces].ravel()) and np.array_equal(observed_v,fitted[ids].astype(np.float32).ravel())
    manifest=dict(result='SCAN_WALL_VISUAL_PROTOTYPE',source=str(source),source_sha256=sha(source),config_sha256=sha(out/'authoring-config.json'),
        author_sha256=sha(Path(__file__)),donor_sha256=p['donor_sha256'],vertices=len(ids),triangles=len(selected),
        discarded_back_faces=int((~valid_faces).sum()),removed_reference_faces=removed,plants=822,
        uv_exact=True,vertex_readback_exact=True,principal_component=component_report,retention_ready=False,scope='Actual geological surface with original UVs. Visual study only; open cuts and unverified roots prevent retention.')
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return manifest


def preview(config='new_island_scan_wall_v1.json'):
    assert re.fullmatch(r'new_island_scan_wall_v\d+\.json',config)
    p=json.loads((ROOT/'scripts/game'/config).read_text());out=ROOT/p['source_directory']
    source=out/'DriftwoodCove_ScanWall_Study.blend'
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve()
    scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=1280;scene.render.resolution_y=900;scene.render.resolution_percentage=100
    shade=scene.display.shading;shade.light='STUDIO';shade.color_type='MATERIAL';shade.show_shadows=True;shade.show_cavity=True;shade.cavity_type='BOTH'
    camera_data=bpy.data.cameras.new('REVIEW_Camera');camera=bpy.data.objects.new('REVIEW_Camera',camera_data);scene.collection.objects.link(camera);scene.camera=camera
    camera_data.lens=35;camera_data.clip_end=10000
    bpy.ops.mesh.primitive_plane_add(size=4000,location=(0,0,-.02));water=bpy.context.object
    mat=bpy.data.materials.new('REVIEW_WATER');mat.diffuse_color=(.025,.28,.34,1);water.data.materials.append(mat)
    views=json.loads((ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];images=[]
    for name in p.get('preview_views',('inner_wall','whole_island','arch_passage')):
        view=views[name];camera.location=(view['position'][0],-view['position'][1],view['position'][2]);target=Vector((view['target'][0],-view['target'][1],view['target'][2]));camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(out/(name+'-source.png'));bpy.ops.render.render(write_still=True);images.append(scene.render.filepath)
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty
    return dict(result='SCAN_WALL_SOURCE_PREVIEWS',images=images,scope='Blender surface study; native appearance and integrated solid remain unverified.')


def preview_material(config='new_island_scan_wall_review_v1.json'):
    """Inspect original scanned colour/normal under daylight; never save review edits."""
    assert re.fullmatch(r'new_island_scan_wall_review_v\d+\.json',config)
    p=json.loads((ROOT/'scripts/game'/config).read_text())
    fit=json.loads((ROOT/'scripts/game'/p['source_config']).read_text())
    source=ROOT/fit['source_directory']/'DriftwoodCove_ScanWall_Study.blend'
    out=Path(p['output_directory']);assert out.resolve().drive.upper()=='D:' and out.is_dir()
    output=out/p['output_name'];assert not output.exists()
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve()
    assert sha(source)==p['source_sha256']
    try:
        scene=bpy.context.scene;scene.render.engine=p['engine'];scene.cycles.device=p['device']
        scene.cycles.samples=p['samples'];scene.cycles.use_denoising=True
        scene.render.resolution_x,scene.render.resolution_y=p['resolution'];scene.render.resolution_percentage=100
        scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform=p['view_transform'];scene.view_settings.exposure=p['exposure']
        world=bpy.data.worlds.new('SCAN_REVIEW_World');world.use_nodes=True
        world.node_tree.nodes['Background'].inputs['Color'].default_value=p['world_colour']
        world.node_tree.nodes['Background'].inputs['Strength'].default_value=p['world_strength'];scene.world=world
        sun_data=bpy.data.lights.new('SCAN_REVIEW_Sun','SUN');sun=bpy.data.objects.new(sun_data.name,sun_data);scene.collection.objects.link(sun)
        sun.rotation_euler=Vector(p['sun_direction_to_surface']).to_track_quat('-Z','Y').to_euler()
        sun_data.energy=p['sun_energy'];sun_data.angle=math.radians(p['sun_angle_deg'])
        data=bpy.data.cameras.new('SCAN_REVIEW_Camera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera
        data.lens=p['lens_mm'];data.clip_end=p['clip_end_m']
        view=json.loads((ROOT/'scripts/game/new_island_art_views.json').read_text())['views'][p['view']]
        camera.location=(view['position'][0],-view['position'][1],view['position'][2])
        target=Vector((view['target'][0],-view['target'][1],view['target'][2]));camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
        bpy.ops.mesh.primitive_plane_add(size=p['water_size_m'],location=(0,0,p['water_z_m']))
        material=bpy.data.materials.new('SCAN_REVIEW_Water');material.use_nodes=True
        bsdf=material.node_tree.nodes.get('Principled BSDF');bsdf.inputs['Base Color'].default_value=p['water_colour'];bsdf.inputs['Roughness'].default_value=p['water_roughness']
        bpy.context.object.data.materials.append(material)
        scene.render.filepath=str(output);bpy.ops.render.render(write_still=True)
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and sha(source)==p['source_sha256'] and output.is_file()
    result=dict(result='SCAN_WALL_MATERIAL_SOURCE_PREVIEW',image=str(output),sha256=sha(output),source_sha256=sha(source),config=p,scope=p['scope'])
    output.with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
