"""Isolate the matching optical atlas on the already-qualified shore-cap geometry.

The canonical water recipes stay unchanged. A private saved parent/instance/texture
copy changes only one optical sample; the shared sea binding is restored explicitly
before the existing shore-cap full-world restoration is allowed to run.
"""
from pathlib import Path
import gzip,json,os,re,traceback

STATE='_island02_shore_cap_v2'
TEX_PROPERTIES=('srgb','compression_settings','address_x','address_y','virtual_texture_streaming','filter','mip_gen_settings','lod_group')

def main(N,mode,run_id):
    assert mode in ('INSPECT','PREPARE','NEW','OLD','CHECK','HOME_VIEW','HIDE_WATER','SHOW_WATER','SUBSTRATE_INSPECT')
    assert re.fullmatch('[a-z0-9-]{1,70}',run_id)
    U=N.U;E=U.MaterialEditingLibrary;HERE=Path(__file__).parent
    q=json.loads((HERE/'config.json').read_text());p=json.loads((N.ROOT/q['terrain']).read_text())
    W=N.module('new_island_water_native');R=N.module('probe_production_water');V=N.module('make_navigation_scene')
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),author_sha256=N.sha(Path(__file__)))
    def read(path):return json.loads(path.read_text())
    def observe():return N.module('assign_production_cockpit').observe(U,V)
    def component():return U.load_object(None,W.recipe()['component'])
    def params(mi):
        return {kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')}
    def input_proof():
        assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==q['map_sha256']
        folder=N.ROOT/q['depth_directory'];m=read(folder/'manifest.json')
        assert m['terrain_source_sha256']==q['source_sha256'] and m['image_sha256']==q['image_sha256']
        assert N.sha(folder/'T_Island02_Bathymetry.png')==m['image_sha256'] and N.sha(folder/'depth.npz')==m['arrays_sha256']
        assert N.sha(N.ROOT/q['source'])==q['source_sha256']
        for path,digest in q['old_packages'].items():assert N.sha(N.ROOT/path)==digest
        return folder,m
    def graphs():
        original=U.load_asset(q['old_parent']);candidate=U.load_asset(q['new_parent'])
        return N.module('new_island_water_coast_native').exact_graph(N,original,candidate,dict(old_texture=q['old_texture'],texture=q['new_texture']))
    def verify_prepared():
        proof=read(HERE/'prepared.json');input_proof()
        for path,digest in proof['packages'].items():assert N.sha(N.ROOT/path)==digest
        before_sig,signature,before,after=graphs()
        assert before_sig==q['old_graph_signature'] and signature==proof['graph_signature']
        old=U.load_asset(q['old_texture']);tex=U.load_asset(q['new_texture'])
        for prop in TEX_PROPERTIES:assert tex.get_editor_property(prop)==old.get_editor_property(prop),prop
        # A freshly reopened texture can still expose its async placeholder size.
        # Finish its existing compilation before checking the exact source extent.
        U.SystemLibrary.execute_console_command(N.clean_world(False),'Editor.AsyncTextureCompilationFinishAll')
        assert [tex.blueprint_get_size_x(),tex.blueprint_get_size_y()]==[1024,1024]
        mat=U.load_asset(q['new_parent']);original=U.load_asset(q['old_parent'])
        for prop in R.PROPERTIES+('use_hq_forward_reflections','use_planar_forward_reflections','screen_space_reflections'):
            assert mat.get_editor_property(prop)==original.get_editor_property(prop),prop
        mi=U.load_asset(q['new_material']);oldmi=U.load_asset(q['old_material'])
        assert mi.get_editor_property('parent')==mat and params(mi)==params(oldmi)==W.recipe()['parameters']
        return dict(result='EXACT_DEPTH_TEXTURE_SUBSTITUTION_VERIFIED',graph_signature=signature,image_sha256=q['image_sha256'],instance_parameters_exact=True)
    def normalized(world):
        result=json.loads(json.dumps(world));cp=W.recipe()['component'];actor=cp.rsplit('.',1)[0]
        row=result['actors'][actor]['components'][cp]
        for key in ('materials','override_materials'):
            assert row[key]==[q['new_material']],(key,row[key]);row[key]=[q['old_material']]
        return result
    try:
        folder,depth=input_proof();world=N.clean_world(False)
        if mode in ('INSPECT','PREPARE'):
            N.clean_world();assert not getattr(U,STATE,None)
            assert component().get_material(0).get_path_name()==q['old_material']
            if mode=='INSPECT':
                r['water']=W.verify_optional(N,p,out)
                r['existing_destination_assets']=list(U.EditorAssetLibrary.list_assets(q['destination'],True,False))
                r['selection']=[a.get_path_name() for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_selected_level_actors()]
                r['old_texture_settings']={key:R.encode(U.load_asset(q['old_texture']).get_editor_property(key)) for key in TEX_PROPERTIES}
                r['old_graph_signature'],graph=W.graph_proof(N,U.load_asset(q['old_parent']))
                assert r['old_graph_signature']==q['old_graph_signature']
                N.write(out/'old-graph.json',graph);r.update(result='SHORE_DEPTH_INSPECTED',image_sha256=depth['image_sha256'])
                setattr(U,'_island02_shore_depth_inspected',dict(pid=os.getpid(),packages=N.packages(),world=observe()))
            else:
                inspected=getattr(U,'_island02_shore_depth_inspected',None);assert inspected and inspected['pid']==os.getpid()
                assert N.packages()==inspected['packages'];V.C.equal(observe(),inspected['world'],'Inspected world before prepare')
                assert not U.EditorAssetLibrary.list_assets(q['destination'],True,False) and not (HERE/'prepared.json').exists()
                old=U.load_asset(q['old_texture']);task=U.AssetImportTask()
                task.filename=str(folder/'T_Island02_Bathymetry.png');task.destination_path=q['destination'];task.destination_name='T_Island02_Bathymetry'
                task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory()
                U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert len(task.imported_object_paths)==1
                tex=U.load_asset(task.imported_object_paths[0]);assert tex.get_path_name()==q['new_texture']
                for prop in TEX_PROPERTIES:
                    if prop=='virtual_texture_streaming':tex.set_virtual_texture_streaming(old.get_editor_property(prop))
                    else:tex.set_editor_property(prop,old.get_editor_property(prop))
                U.SystemLibrary.execute_console_command(world,'Editor.AsyncTextureCompilationFinishAll')
                assert U.EditorAssetLibrary.save_loaded_asset(tex,False)
                mat=U.EditorAssetLibrary.duplicate_asset(q['old_parent'],q['new_parent']);assert mat
                nodes=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionTextureSample) and n.get_editor_property('texture')==old]
                assert len(nodes)==1;nodes[0].set_editor_property('texture',tex)
                before_sig,signature,before,after=graphs();assert before_sig==q['old_graph_signature']
                N.write(out/'old-graph.json',before);N.write(out/'new-graph.json',after)
                errors=E.recompile_material(mat);assert errors is not None and not list(errors),str(errors)
                assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
                mi=U.EditorAssetLibrary.duplicate_asset(q['old_material'],q['new_material']);assert mi
                E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
                packages={}
                for asset in (q['new_parent'],q['new_material'],q['new_texture']):
                    path='unreal/SeaplaneVR/Content/'+asset.split('.')[0].removeprefix('/Game/')+'.uasset';packages[path]=N.sha(N.ROOT/path)
                N.write(HERE/'prepared.json',dict(graph_signature=signature,packages=packages,image_sha256=q['image_sha256'],retained=False))
                r['verification']=verify_prepared();after_packages=N.packages()
                assert all(after_packages.get(k)==v for k,v in inspected['packages'].items())
                added=sorted(set(after_packages)-set(inspected['packages']));assert len(added)==3 and all(x.startswith(q['destination'].removeprefix('/Game/')+'/') for x in added)
                V.C.equal(observe(),inspected['world'],'Preparation preserves full world');N.clean_world()
                r.update(result='SHORE_DEPTH_PREPARED_UNBOUND',new_packages=added,compile_errors=list(errors))
        elif mode=='HOME_VIEW':
            r.update(W.home_view(N,out))
        else:
            s=getattr(U,STATE,None);assert s and s['pid']==os.getpid() and N.packages()==s['packages']
            r['verification']=verify_prepared()
            current=component().get_material(0).get_path_name()
            if mode=='SUBSTRATE_INSPECT':
                assert current==q['new_material'] and not component().get_editor_property('visible')
                V.C.equal(observe(),s['water_hidden_after'],'Owned hidden-water scene before read-only substrate inspection')
                actors=U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors();meshes=[];materials={}
                for name in ('SM_Island02_Sector_03','SM_Island02_Sector_04'):
                    a=next(a for a in actors if a.get_actor_label()=='Island02_'+name);c=a.static_mesh_component;mesh=c.static_mesh;sections=[]
                    for section in range(mesh.get_num_sections(0)):
                        data=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section)
                        points=[N.xyz(v) for v in data[0]];triangles=[]
                        for j in range(0,len(data[1]),3):
                            t=[points[int(i)] for i in data[1][j:j+3]]
                            if min(v[2] for v in t)<200 and max(v[2] for v in t)>-1000:
                                triangles.append(dict(section_triangle=j//3,vertices_cm=t))
                        mi=c.get_material(section);sections.append(dict(section=section,slot=str(mesh.get_editor_property('static_materials')[section].material_slot_name),material=mi.get_path_name(),triangles=triangles))
                        if mi.get_path_name() not in materials:
                            parent=mi.get_editor_property('parent');signature,graph=W.graph_proof(N,parent)
                            N.write(out/(mi.get_name()+'-graph.json'),graph)
                            materials[mi.get_path_name()]=dict(parent=parent.get_path_name(),graph_signature=signature,parameters=params(mi))
                    meshes.append(dict(name=name,mesh=mesh.get_path_name(),sections=sections))
                N.write(out/'low-substrate-triangles.json',meshes);N.write(out/'materials.json',materials)
                V.C.equal(observe(),s['water_hidden_after'],'Read-only substrate inspection preserves exact scene')
                r.update(result='SHORE_DEPTH_SUBSTRATE_INSPECTED',meshes=len(meshes),low_triangles=sum(len(x['triangles']) for m in meshes for x in m['sections']),materials=materials)
            elif mode in ('HIDE_WATER','SHOW_WATER'):
                assert current==q['new_material']
                cp=W.recipe()['component'];actor=cp.rsplit('.',1)[0]
                if mode=='HIDE_WATER':
                    assert component().get_editor_property('visible') and not s.get('water_hidden_after')
                    V.C.equal(observe(),s['depth_preview_after'],'Exact visible preview before hiding water')
                    try:
                        component().set_visibility(False,False)
                        hidden=observe();expected=json.loads(json.dumps(s['depth_preview_after']))
                        row=expected['actors'][actor]['components'][cp]
                        row['visible']=False;row['observable_render_eligible']=False
                        V.C.equal(hidden,expected,'Only shared-sea visibility changed')
                        r.update(result='SHORE_DEPTH_WATER_HIDDEN_DIAGNOSTIC',restore_required=True)
                    finally:s['water_hidden_after']=observe()
                else:
                    assert not component().get_editor_property('visible')
                    V.C.equal(observe(),s['water_hidden_after'],'Exact owned hidden-water diagnostic')
                    component().set_visibility(True,False)
                    V.C.equal(observe(),s['depth_preview_after'],'Exact optical preview restored after diagnostic')
                    s.pop('water_hidden_after',None);r.update(result='SHORE_DEPTH_WATER_VISIBILITY_RESTORED')
            elif mode=='NEW':
                assert current==q['old_material'];V.C.equal(observe(),s['after'],'Exact qualified geometry before new depth')
                try:
                    with U.ScopedEditorTransaction('Preview matching shoreline depth texture'):
                        c=component();c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(q['new_material']))
                    V.C.equal(normalized(observe()),s['after'],'Only water binding changed')
                    r.update(result='SHORE_DEPTH_NEW_PREVIEW_UNSAVED',restore_required=True)
                finally:s['depth_preview_after']=observe()
            elif mode=='OLD':
                assert current==q['new_material'];V.C.equal(observe(),s['depth_preview_after'],'Exact owned depth preview')
                V.C.equal(normalized(observe()),s['after'],'Only water binding before restore')
                with U.ScopedEditorTransaction('Restore retained depth texture'):
                    c=component();c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(q['old_material']))
                V.C.equal(observe(),s['after'],'Exact qualified scene with retained depth restored')
                s.pop('depth_preview_after',None);r.update(result='SHORE_DEPTH_OLD_BINDING_RESTORED',terrain_restore_required=True)
            else:
                assert current==q['new_material'];V.C.equal(observe(),s['depth_preview_after'],'Exact owned optical preview')
                V.C.equal(normalized(observe()),s['after'],'All world fields exact except declared water binding')
                r['canopy']=N.module('new_island_canopy_placement').verify(N,N.module('new_island_canopy_placement').recipe(),out)
                routes=N.route_queries(world,p);N.write(out/'routes.json',routes);assert not any(x['hit']['blocking_hit'] for x in routes)
                r['jetty']=N.module('new_island_jetty_native').verify_optional(world,out)
                r.update(result='SHORE_DEPTH_PREVIEW_CHECK_PASS',route_sweeps=len(routes),all_other_world_fields_exact=True,all_packages_exact=True,restore_required=True)
            assert N.packages()==s['packages']
            (out/'world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode()))
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:
        r.update(error=traceback.format_exc(),current_water=component().get_material(0).get_path_name())
        N.write(out/'result.json',r);raise
