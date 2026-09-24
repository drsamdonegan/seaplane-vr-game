"""Serial MCP repair of obsolete hidden contacts behind the complete 02B face."""
import unreal as U
from array import array

def operation(B,mode,p,r,out):
    S=B.S;sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    roles=[U.load_object(None,S.MAP+'.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_'+str(i)).static_mesh_component for i in [160,193]]
    source=B.ROOT/p['backing_repair_source'];manifest=S.read(source/'manifest.json');name=p.get('backing_repair_name','COLV_FullPierBacking_68');path=p['destination']+'/'+name
    if mode=='COLLISION_INSPECT':
        S.require([str(c.get_collision_profile_name()) for c in roles]==['IslandTraversalQuery','IslandAircraftSafety'],'Known backing roles')
        p['backing_original_meshes']={c.get_path_name():c.static_mesh.get_path_name() for c in roles}
        r['backing_roles']=[dict(component=c.get_path_name(),mesh=c.static_mesh.get_path_name(),profile=str(c.get_collision_profile_name())) for c in roles]
    elif mode=='COLLISION_BIND':
        S.require(p.get('backing_original_meshes') and not p.get('backing_repair_bound'),'Inspect backing before mutation')
        S.require(manifest['result']=='SOURCE_PASS' and manifest['protrusions']==0 and manifest['max_outside_change_m']<.002 and manifest['max_displacement_m']<3,'Bounded source contact repair')
        fbx=source/(name+'.fbx');S.require(S.sha(fbx)==manifest['fbx_sha256'] and not U.EditorAssetLibrary.does_asset_exist(path),'Frozen new backing asset')
        I=B.module('_full_pier_import','import_navigation_runtime.py');I.common.enable_interchange_fbx();options,_=I.pipeline(fbx)
        task=U.AssetImportTask();task.filename=str(fbx);task.destination_path=p['destination'];task.destination_name=name;task.automated=True;task.save=False;task.replace_existing=False;task.options=options
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
        S.require([str(x) for x in task.imported_object_paths]==[path+'.'+name],'One intended backing import')
        mesh=U.load_asset(path);mesh.set_editor_property('static_materials',roles[1].static_mesh.get_editor_property('static_materials'))
        settings=sub.get_lod_build_settings(mesh,0);settings.set_editor_property('generate_lightmap_u_vs',False);sub.set_lod_build_settings(mesh,0,settings)
        body=mesh.get_editor_property('body_setup');body.set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);body.set_editor_property('double_sided_geometry',True)
        for i in range(mesh.get_num_sections(0)):sub.enable_section_collision(mesh,True,0,i)
        sub.set_lod_build_settings(mesh,0,settings);S.require(mesh.get_num_triangles(0)==manifest['triangles'],'Exact backing triangle count')
        S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Save corrected backing')
        meshes=[B.owned()[0].static_mesh_component.static_mesh,mesh]
        p['backing_repair_meshes']={c.get_path_name():m.get_path_name() for c,m in zip(roles,meshes)}
        for c,m in zip(roles,meshes):c.modify();S.require(c.set_static_mesh(m),'Bind matching hidden collision')
        p['backing_repair_bound']=True
    elif mode=='COLLISION_READ':
        S.require(p.get('backing_repair_bound'),'Bound backing required');mesh=roles[1].static_mesh;chunks=[]
        for section in range(mesh.get_num_sections(0)):
            vertices,indices,*_=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section)
            positions=array('f',(n for v in vertices for n in [v.x,v.y,v.z]));idx=array('I',indices)
            vf=out/f'positions-{section}.bin';ix=out/f'indices-{section}.bin';vf.write_bytes(positions.tobytes());ix.write_bytes(idx.tobytes())
            chunks.append(dict(vertices=len(vertices),triangles=len(indices)//3,positions=str(vf),indices=str(ix),positions_sha256=S.sha(vf),indices_sha256=S.sha(ix)))
        r['backing_readback']=chunks;p['backing_readback']=str(out)
    elif mode=='COLLISION_CHECK':
        S.require(p.get('backing_transport_verified') and p.get('backing_repair_bound'),'Verified backing geometry transport')
        for c in roles:
            S.require(c.static_mesh.get_path_name()==p['backing_repair_meshes'][c.get_path_name()],'Declared backing mesh')
            body=c.static_mesh.get_editor_property('body_setup')
            S.require(body.get_editor_property('collision_trace_flag')==U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE and body.get_editor_property('double_sided_geometry'),'Exact static backing collision')
