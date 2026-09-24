"""Inspect the three remaining scanned cliff receivers against the saved terrain."""
from pathlib import Path
import gzip,importlib.util,json,os,re,subprocess
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
NAMES=['SM_ScannedLagoon_01','SM_ScannedLagoon_02','SM_ScannedLagoon_03']
BASE=ROOT/'gates/mcp/flat-lm-fresh-audit-1'
SOURCE=ROOT/'artifacts/environment/scanned-lighting-v1'
DEST='/Game/SeaplaneVR/Environment/ScannedLighting_V1'
def module(name,file):
    s=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main(mode,run_id):
    W=module('_scan_world','water_discontinuity.py');A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
    C=module('_scan_facts','cliff_lightmap_native.py');S.require(mode in ['INSPECT','INSPECT_IMPORT'] or re.fullmatch(r'(?:EXPORT|IMPORT|CANDIDATE_EXPORT|CORRECT_GROUP|COLORS)_[0-2]|(?:READ_ORIGINAL|READ_CANDIDATE|ENCODE|CORRECT)_(?:[0-9]|1[01])',mode),'Bounded scan operation')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve receipts');out.mkdir(parents=True)
    pins=S.read(BASE/'result.json')['packages'];before=json.loads(gzip.decompress((BASE/'world-after.json.gz').read_bytes()))
    names=['SM_LM_Scan_0'+str(i) for i in [1,2,3]];paths=[DEST+'/'+n for n in names]
    S.require(A.packages()==pins and set(O.dirty_package_names(U))<=set(paths),'Current saved baseline with only owned imports');S.compare_world(O.observe(U,N),before,N.C)
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);r=dict(result='SCAN_LIGHTING_INSPECT_PASS',pid=os.getpid(),meshes={},special_surfaces=[])
    for name in NAMES:
        mesh=U.load_asset('/Game/SeaplaneVR/Environment/LagoonReshape_V1/'+name);facts=C.facts(mesh)
        facts.update(screens=list(sub.get_lod_screen_sizes(mesh)),import_file=mesh.get_editor_property('asset_import_data').get_first_filename())
        facts['components']=[dict(actor=ap,component=cp,properties=c) for ap,a in before['actors'].items() for cp,c in a['components'].items() if c.get('mesh')==mesh.get_path_name()]
        r['meshes'][name]=facts
    body_properties=['double_sided_geometry','never_needs_cooked_collision_data','phys_material','default_instance','collision_trace_flag']
    def collision_facts(mesh):
        body=mesh.get_editor_property('body_setup');data={}
        for key in body_properties:
            v=body.get_editor_property(key)
            if isinstance(v,(bool,int,float,str)) or v is None:data[key]=v
            elif isinstance(v,U.Object):data[key]=v.get_path_name()
            elif hasattr(v,'export_text'):data[key]=v.export_text()
            else:data[key]=str(v)
        return dict(body=data,simple=sub.get_simple_collision_count(mesh),convex=sub.get_convex_collision_count(mesh),lod_for_collision=mesh.get_editor_property('lod_for_collision'),section_collision=[[sub.is_section_collision_enabled(mesh,lod,section) for section in range(mesh.get_num_sections(lod))] for lod in range(4)])
    r['collision']={name:collision_facts(U.load_asset(facts['path'])) for name,facts in r['meshes'].items()}
    if mode=='INSPECT_IMPORT':
        S.require(not O.dirty_package_names(U) and not U.EditorAssetLibrary.list_assets(DEST,True,False),'Clean empty scan destination');r['result']='SCAN_LIGHTING_INSPECT_IMPORT_PASS'
    for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
        if actor.get_actor_label() not in ['GEN_DeepOcean','SkyDome']:continue
        c=actor.get_component_by_class(U.StaticMeshComponent);m=c.get_material(0);chain=[]
        while isinstance(m,U.MaterialInstance):chain.append(m.get_path_name());m=m.get_editor_property('parent')
        r['special_surfaces'].append(dict(actor=actor.get_actor_label(),material_chain=chain,base_material=m.get_path_name(),shading_model=str(m.get_editor_property('shading_model')),blend_mode=str(m.get_editor_property('blend_mode'))))
    if mode.startswith('EXPORT_'):
        inspected=S.read(ROOT/'gates/mcp/scan-lm-inspect-1/result.json');N.C.equal(r['meshes'],inspected['meshes'],'Export inspected original runtime data')
        name=NAMES[int(mode[-1])];mesh=U.load_asset(r['meshes'][name]['path']);file=out/(name+'.fbx')
        options=U.FbxExportOption();options.set_editor_property('ascii',False);options.set_editor_property('level_of_detail',True);options.set_editor_property('collision',False);options.set_editor_property('export_source_mesh',False)
        task=U.AssetExportTask();task.object=mesh;task.filename=str(file);task.automated=True;task.prompt=False;task.replace_identical=False;task.options=options
        S.require(U.Exporter.run_asset_export_task(task) and file.exists(),'Native render-LOD FBX export')
        r.update(result='SCAN_LIGHTING_'+mode+'_PASS',export=str(file.relative_to(ROOT)),export_sha256=S.sha(file),errors=list(task.errors))
        S.require(not r['errors'],'Native export errors')
    if mode.startswith('IMPORT_'):
        inspected=S.read(ROOT/'gates/mcp/scan-lm-import-inspect-1/result.json');S.require(inspected['result']=='SCAN_LIGHTING_INSPECT_IMPORT_PASS','Inspect source and collision first');N.C.equal(r['meshes'],inspected['meshes'],'Original renderers unchanged');N.C.equal(r['collision'],inspected['collision'],'Original collision unchanged')
        index=int(mode[-1]);original=U.load_asset(r['meshes'][NAMES[index]]['path']);S.require(not U.EditorAssetLibrary.does_asset_exist(paths[index]),'No replacement import');proof=S.read(SOURCE/'fbx-verification.json');S.require(proof['status']=='PASS' and S.read(SOURCE/'source-verification.json')['status']=='PASS','All source/export checks')
        rows=proof['lods'][index*4:index*4+4];files=[SOURCE/x['name']/'export'/(x['name']+'.fbx') for x in rows]
        for row,file in zip(rows,files):S.require(S.sha(file)==row['fbx_sha256'],'Pinned native-basis export')
        I=module('_scan_import','import_navigation_runtime.py');I.common.enable_interchange_fbx();override,settings=I.pipeline(files[0]);task=U.AssetImportTask();task.filename=str(files[0]);task.destination_path=DEST;task.automated=True;task.save=False;task.replace_existing=False;task.options=override
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False);S.require(len(task.imported_object_paths)==1,'Exactly one imported scan');mesh=U.load_asset(task.imported_object_paths[0]);S.require(mesh.get_path_name()==paths[index]+'.'+names[index],'Exact imported identity')
        for lod,file in enumerate(files[1:],1):S.require(sub.import_lod(mesh,lod,str(file))==lod,'Preserve authored native reduction')
        for lod in range(4):
            b=sub.get_lod_build_settings(mesh,lod);b.generate_lightmap_u_vs=False;b.recompute_normals=False;b.recompute_tangents=False;b.use_full_precision_u_vs=True;sub.set_lod_build_settings(mesh,lod,b)
            S.require(mesh.get_num_sections(lod)==original.get_num_sections(lod),'Original section count')
            for section in range(mesh.get_num_sections(lod)):sub.enable_section_collision(mesh,sub.is_section_collision_enabled(original,lod,section),lod,section);sub.set_lod_material_slot(mesh,sub.get_lod_material_slot(original,lod,section),lod,section)
        mesh.set_editor_property('static_materials',original.get_editor_property('static_materials'));S.require(sub.set_lod_screen_sizes(mesh,list(sub.get_lod_screen_sizes(original))),'Original LOD transitions')
        for key in body_properties:mesh.get_editor_property('body_setup').set_editor_property(key,original.get_editor_property('body_setup').get_editor_property(key))
        mesh.set_editor_property('lod_for_collision',original.get_editor_property('lod_for_collision'))
        for key in ['negative_bounds_extension','positive_bounds_extension']:mesh.set_editor_property(key,original.get_editor_property(key))
        mesh.set_editor_property('light_map_coordinate_index',1);mesh.set_editor_property('light_map_resolution',8192);facts=C.facts(mesh);S.require(facts['triangles']==r['meshes'][NAMES[index]]['triangles'] and facts['uv_channels']==[3]*4,'Exact four-LOD topology/UV count');N.C.equal(collision_facts(mesh),r['collision'][NAMES[index]],'Original collision settings')
        r.update(result='SCAN_LIGHTING_'+mode+'_PASS',imported=facts,imported_collision=collision_facts(mesh),screens=list(sub.get_lod_screen_sizes(mesh)))
    if mode.startswith('CANDIDATE_EXPORT_'):
        index=int(mode[-1]);mesh=U.load_asset(paths[index]);S.require(isinstance(mesh,U.StaticMesh),'Imported candidate');imported=S.read(ROOT/f'gates/mcp/scan-lm-import-{index}/result.json');N.C.equal(C.facts(mesh),imported['imported'],'Unchanged imported candidate');file=out/(names[index]+'.fbx')
        options=U.FbxExportOption();options.set_editor_property('ascii',False);options.set_editor_property('level_of_detail',True);options.set_editor_property('collision',False);options.set_editor_property('export_source_mesh',False);options.set_editor_property('vertex_color',True);options.set_editor_property('force_front_x_axis',False)
        task=U.AssetExportTask();task.object=mesh;task.filename=str(file);task.automated=True;task.prompt=False;task.replace_identical=False;task.options=options;S.require(U.Exporter.run_asset_export_task(task) and file.exists() and not task.errors,'Native candidate export')
        r.update(result='SCAN_LIGHTING_'+mode+'_PASS',export=str(file.relative_to(ROOT)),export_sha256=S.sha(file))
    if mode.startswith('READ_ORIGINAL_'):
        i=int(mode.split('_')[-1]);mesh=U.load_asset(r['meshes'][NAMES[i//4]]['path']);L=module('_scan_direct_render','cliff_lightmap_lods_native.py');r.update(result='SCAN_LIGHTING_'+mode+'_PASS',lod=i%4,name=NAMES[i//4],readback=L.read_lod(mesh,i%4,out,S,F,1,include_source=False),source_description_present=False)
    if mode.startswith('READ_CANDIDATE_'):
        i=int(mode.split('_')[-1]);mesh=U.load_asset(paths[i//4]);S.require(isinstance(mesh,U.StaticMesh),'Imported candidate');L=module('_scan_direct_candidate','cliff_lightmap_lods_native.py');r.update(result='SCAN_LIGHTING_'+mode+'_PASS',lod=i%4,name=names[i//4],readback=L.read_lod(mesh,i%4,out,S,F,3))
    if mode.startswith('ENCODE_'):
        # Asset serialization remains an explicit Unreal MCP operation. This
        # reviewed helper runs CPU Python only; it starts no Blender/editor.
        i=int(mode.split('_')[-1]);env=S.read(ROOT/'scripts/game/env.json')
        completed=subprocess.run([env['python'],str(ROOT/'scripts/game/encode_scanned_native_basis.py'),'--index',str(i)],cwd=str(ROOT),capture_output=True,text=True,creationflags=subprocess.CREATE_NO_WINDOW,timeout=180)
        (out/'serializer-output.txt').write_text(completed.stdout+'\n'+completed.stderr,encoding='utf8');S.require(completed.returncode==0,'CPU encoding failed; inspect retained output')
        r.update(result='SCAN_LIGHTING_'+mode+'_PASS',encoding=json.loads(completed.stdout.strip().splitlines()[-1]))
    if mode.startswith('COLORS_'):
        index=int(mode[-1]);results=[]
        for lod in range(4):
            pair=[]
            for mesh in [U.load_asset(r['meshes'][NAMES[index]]['path']),U.load_asset(paths[index])]:
                dynamic=U.new_object(U.DynamicMesh);dynamic,outcome=U.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(mesh,dynamic,U.GeometryScriptCopyMeshFromAssetOptions(),U.GeometryScriptMeshReadLOD(lod_type=U.GeometryScriptLODType.RENDER_DATA,lod_index=lod),False);S.require(outcome==U.GeometryScriptOutcomePins.SUCCESS,'Read actual native colour overlay')
                dynamic,colors,valid,gaps=U.GeometryScript_VertexColors.get_mesh_per_vertex_colors(dynamic,False);S.require(not gaps,'No colour gaps');values=[]
                if valid:
                    for vertex,color in enumerate(U.GeometryScript_List.convert_color_list_to_array(colors)):
                        p,ok=U.GeometryScript_MeshQueries.get_vertex_position(dynamic,vertex);S.require(ok,'Dense colour positions');values.append((p.x,p.y,p.z,color.r,color.g,color.b,color.a))
                pair.append(dict(present=bool(valid),values=sorted(set(values))))
            N.C.equal(pair[0],pair[1],'Exact native colour presence and values');results.append(dict(lod=lod,present=pair[0]['present'],unique_position_colors=len(pair[0]['values'])))
        r.update(result='SCAN_LIGHTING_'+mode+'_PASS',native_colors=results)
    if mode.startswith('CORRECT_'):
        number=int(mode.split('_')[-1]);indices=list(range(number*4,number*4+4)) if mode.startswith('CORRECT_GROUP_') else [number];asset=indices[0]//4;mesh=U.load_asset(paths[asset]);S.require(isinstance(mesh,U.StaticMesh),'Inspected imported candidate only')
        previous=C.facts(mesh);previous_collision=collision_facts(mesh);screens=list(sub.get_lod_screen_sizes(mesh));never_stream=mesh.get_editor_property('never_stream');encodings=[]
        for i in indices:
            lod=i%4
            row=S.read(SOURCE/'manifest.json')['rows'][i];folder=SOURCE/row['name']/'export-native-basis';proof=S.read(folder/'receipt.json');file=folder/(row['name']+'.fbx');uv_file=folder/'native-uv-target.json.gz'
            S.require(proof['status']=='ENCODING_VERIFIED_NATIVE_READBACK_REQUIRED' and S.sha(file)==proof['fbx_sha256'] and S.sha(uv_file)==proof['uv_target_sha256'],'Pinned corrected encoding')
            S.require(sub.import_lod(mesh,lod,str(file))==lod,'Reimport only owned candidate LOD')
            b=sub.get_lod_build_settings(mesh,lod);b.generate_lightmap_u_vs=False;b.recompute_normals=False;b.recompute_tangents=False;b.use_full_precision_u_vs=True;sub.set_lod_build_settings(mesh,lod,b)
            encodings.append(proof)
        descriptions=[mesh.get_static_mesh_description(j) for j in range(4)]
        for i in indices:
            lod=i%4;d=descriptions[lod];row=S.read(SOURCE/'manifest.json')['rows'][i];uv_file=SOURCE/row['name']/'export-native-basis/native-uv-target.json.gz'
            lookup={}
            for t in json.loads(gzip.decompress(uv_file.read_bytes()))['triangles']:
                k=min(range(3),key=lambda j:tuple(t[j][:3]));t=t[k:]+t[:k];key=tuple(v for c in t for v in c[:3]);S.require(key not in lookup,'Unique source triangles');lookup[key]=t
            for index in range(d.get_triangle_count()):
                corners=list(d.get_triangle_vertex_instances(U.TriangleID(id_value=index)));positions=[]
                for corner in corners:
                    p=d.get_vertex_position(d.get_vertex_instance_vertex(corner));positions.append([p.x,p.y,p.z])
                k=min(range(3),key=lambda j:tuple(positions[j]));key=tuple(v for p in positions[k:]+positions[:k] for v in p);S.require(key in lookup,'Exact triangle and winding for UV restoration');target=lookup.pop(key);target=target[-k:]+target[:-k] if k else target
                for corner,t in zip(corners,target):
                    for channel in range(3):d.set_vertex_instance_uv(corner,U.Vector2D(t[3+channel*2],t[4+channel*2]),channel)
            S.require(not lookup,'Every source triangle restored')
        mesh.build_from_static_mesh_descriptions(descriptions,False,False);mesh.set_editor_property('never_stream',never_stream)
        S.require(sub.set_lod_screen_sizes(mesh,screens),'Preserve original transitions');N.C.equal(C.facts(mesh),previous,'Only source encoding and UV precision may change');N.C.equal(collision_facts(mesh),previous_collision,'Collision remains unchanged')
        r.update(result='SCAN_LIGHTING_'+mode+'_PASS',candidate=C.facts(mesh),lods=[i%4 for i in indices],never_stream=never_stream,encodings=encodings)
    S.require(A.packages()==pins and set(O.dirty_package_names(U))<=set(paths),'Only owned unsaved imports');S.compare_world(O.observe(U,N),before,N.C)
    F.write(out/'result.json',r);return json.dumps(dict(result=r['result'],pid=r['pid']))
