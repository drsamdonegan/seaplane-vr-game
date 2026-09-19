"""Import one normal-only mesh; save only after source/native corner checks."""
import json

def run(N,s,mode,H,DEST):
    U=N.U;S=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    path=DEST+'/SM_Island02_FloatingJetty'
    manifest=json.loads((H/'source-manifest.json').read_text())
    fbx=H/'SM_Island02_FloatingJetty.fbx'
    assert N.sha(fbx)==manifest['fbx_sha256']
    assert N.sha(H/'DriftwoodCove_JettyFinish.blend')==manifest['source_sha256']
    inspection=json.loads((H/'native-inspection.json').read_text())
    before=next(row for name,row in inspection['components'].items() if name.endswith('.FloatingDeck'))
    if mode=='IMPORT':
        assert not U.EditorAssetLibrary.does_asset_exist(path)
        I=N.module('import_navigation_runtime');I.common.DEST=DEST;I.common.enable_interchange_fbx()
        override,settings=I.pipeline(fbx)
        task=U.AssetImportTask();task.filename=str(fbx);task.destination_path=DEST
        task.automated=True;task.save=False;task.options=override
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
        assert len(task.imported_object_paths)==1,task.imported_object_paths
        mesh=U.load_asset(task.imported_object_paths[0]);assert mesh.get_name()=='SM_Island02_FloatingJetty'
        slots=[str(x.get_editor_property('material_slot_name')) for x in mesh.get_editor_property('static_materials')]
        assert slots==before['slots']
        original=U.load_asset(before['mesh'])
        for i in range(len(slots)):
            mesh.set_material(i,original.get_material(i))
            S.enable_section_collision(mesh,True,0,i)
        body=mesh.get_editor_property('body_setup')
        body.set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        body.set_editor_property('double_sided_geometry',True)
        build=S.get_lod_build_settings(mesh,0)
        for k,v in before['build'].items():assert build.get_editor_property(k)==v,(k,build.get_editor_property(k),v)
        sections=[]
        for i in range(mesh.get_num_sections(0)):
            data=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,i)
            sections.append(dict(vertices=[N.xyz(v) for v in data[0]],indices=list(data[1]),
                normals=[N.xyz(v) for v in data[2]],uvs=[[v.x,v.y] for v in data[3]]))
        N.write(H/'pending-import.json',dict(mesh=mesh.get_path_name(),sections=sections,slots=slots,settings=settings,fbx_sha256=N.sha(fbx)))
        return dict(result='JETTY_FINISH1_PENDING_CORNER_VERIFICATION',triangles=mesh.get_num_triangles(0))
    assert mode=='SAVE_IMPORT'
    analysis=json.loads((H/'import-analysis.json').read_text());assert analysis['result']=='JETTY_FINISH1_GEOMETRY_UV_NORMALS_VERIFIED'
    assert analysis['fbx_sha256']==N.sha(fbx) and analysis['pending_sha256']==N.sha(H/'pending-import.json')
    mesh=U.load_asset(path)
    dirty={a.get_path_name() for a in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()}
    assert dirty=={path},dirty
    U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',N.sha(fbx))
    assert U.EditorAssetLibrary.save_loaded_asset(mesh,False)
    proof=dict(result='JETTY_FINISH1_IMPORT_SAVED_VERIFIED',mesh=mesh.get_path_name(),
        package_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/path.removeprefix('/Game/').__add__('.uasset')),
        fbx_sha256=N.sha(fbx),triangles=mesh.get_num_triangles(0),analysis=analysis)
    N.write(H/'import-proof.json',proof)
    return proof
