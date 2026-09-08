"""Prepare six unbound coastal stone assets; never edits the production map."""
from pathlib import Path
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
E=U.MaterialEditingLibrary

def main(p,W):
    A,S,F=W.A,W.S,W.F; I=A.I; dest=p['destination']
    S.require(not U.EditorAssetLibrary.list_assets(dest,True,False),'Inspect partial preparation before retry')
    source=ROOT/'artifacts/environment/polyhaven-source/sand_rocks_small_01'
    pins=S.read(source/'provenance.json')['files']; textures={}; reports={}
    for role,suffix in [('Base','diff_4k.jpg'),('Normal','nor_dx_4k.exr'),('Rough','rough_4k.exr')]:
        name='textures/sand_rocks_small_01_'+suffix; path=source/name
        S.require(S.sha(path)==pins[name]['sha256'],'Source texture pin differs')
        task=U.AssetImportTask();task.filename=str(path);task.destination_path=dest;task.destination_name='T_BeachStone_'+role
        task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory()
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);S.require(len(task.imported_object_paths)==1,'One texture required')
        t=U.load_asset(task.imported_object_paths[0]);t.set_editor_property('srgb',role=='Base');t.set_editor_property('flip_green_channel',False)
        t.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_BC7 if role=='Base' else U.TextureCompressionSettings.TC_NORMALMAP if role=='Normal' else U.TextureCompressionSettings.TC_GRAYSCALE)
        t.set_virtual_texture_streaming(False)
        U.SystemLibrary.execute_console_command(W.N.world(U),'Editor.AsyncTextureCompilationFinishAll')
        S.require(U.EditorAssetLibrary.save_loaded_asset(t,False),'Texture save failed');textures[role]=t
        reports[role]=dict(path=t.get_path_name(),srgb=t.get_editor_property('srgb'),compression=str(t.get_editor_property('compression_settings')),size=[t.blueprint_get_size_x(),t.blueprint_get_size_y()])
    original=U.load_asset('/Game/SeaplaneVR/Environment/BeachSurface_V1/MI_CoastSand')
    mat=U.EditorAssetLibrary.duplicate_asset(original.get_editor_property('parent').get_path_name(),dest+'/M_BeachStone')
    S.require(mat and mat.get_editor_property('tangent_space_normal'),'Inspected tangent sand material required')
    old={k:(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+k)),E.get_material_property_input_node_output_name(mat,getattr(U.MaterialProperty,'MP_'+k))) for k in ['BASE_COLOR','NORMAL','ROUGHNESS']}
    S.require(all(v[0] for v in old.values()),'Original surface outputs required')
    G=W.module('_stone_graph','build_forest_floor_materials.py');g=G.Graph(mat)
    color=g.node('VertexColor');mask=g.node('ComponentMask',r=True,g=False,b=False,a=False);g.link(color,mask,'')
    for prop,role,pin in [('BASE_COLOR','Base','RGB'),('NORMAL','Normal','RGB'),('ROUGHNESS','Rough','R')]:
        sample=g.node('TextureSample',texture=textures[role],sampler_type=U.MaterialSamplerType.SAMPLERTYPE_COLOR if role=='Base' else U.MaterialSamplerType.SAMPLERTYPE_NORMAL if role=='Normal' else U.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
        result=g.lerp(old[prop][0],sample,mask,old[prop][1],pin)
        if prop=='NORMAL':
            normal=g.node('Normalize');g.link(result,normal,'VectorInput');result=normal
        g.out(result,prop)
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Stone shader compile failed: '+str(errors))
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Material save failed')
    mi=U.EditorAssetLibrary.duplicate_asset(original.get_path_name(),dest+'/MI_BeachStone');S.require(mi,'Instance copy failed')
    E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Instance save failed')
    stats=E.get_statistics(mat)
    reports['shader']=dict(errors=list(errors),statistics={k:int(stats.get_editor_property(k)) for k in ['num_samplers','num_pixel_shader_instructions','num_vertex_shader_instructions']})
    source=ROOT/p['export_directory'];manifest=S.read(source/'manifest.json')
    for row in manifest['lods']:S.require(S.sha(source/(row['name']+'.fbx'))==row['fbx_sha256'],'FBX pin differs')
    I.common.enable_interchange_fbx();override,settings=I.pipeline(source/'SM_BeachStonePatch.fbx')
    task=U.AssetImportTask();task.filename=str(source/'SM_BeachStonePatch.fbx');task.destination_path=dest;task.destination_name='SM_BeachStonePatch'
    task.automated=True;task.save=False;task.replace_existing=False;task.options=override
    U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
    S.require(len(task.imported_object_paths)==1,'One mesh required');mesh=U.load_asset(task.imported_object_paths[0]);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    S.require(mesh.get_path_name().split('.')[0]==dest+'/SM_BeachStonePatch','Mesh identity differs')
    for row in manifest['lods'][1:]:S.require(sub.import_lod(mesh,row['lod'],str(source/(row['name']+'.fbx')))==row['lod'],'Custom LOD import failed')
    mesh.set_material(0,mi)
    for row in manifest['lods']:
        lod=row['lod'];S.require(mesh.get_num_triangles(lod)==row['triangles'] and mesh.get_num_sections(lod)==1 and sub.get_num_uv_channels(mesh,lod)==1,'LOD topology differs')
        sub.enable_section_collision(mesh,False,lod,0);build=sub.get_lod_build_settings(mesh,lod)
        for k,v in dict(use_full_precision_u_vs=True,recompute_normals=False,recompute_tangents=False,generate_lightmap_u_vs=False).items():build.set_editor_property(k,v)
        sub.set_lod_build_settings(mesh,lod,build)
    S.require(sub.set_lod_screen_sizes(mesh,p['lod_screens_proposed']),'LOD thresholds failed')
    S.require(I.common.collision_facts(mesh)['simple_count']==0 and not mesh.get_editor_property('nanite_settings').get_editor_property('enabled'),'No automatic collision or Nanite required')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Mesh save failed')
    reports['mesh']=dict(path=mesh.get_path_name(),bounds=I.common.mesh_bounds(mesh),lod_triangles=[mesh.get_num_triangles(i) for i in range(3)],pipeline=settings)
    return reports
