"""Serial Unreal MCP inspection of the installed distant-impostor fallback."""
from pathlib import Path
import array,hashlib,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_impostor_shared',ROOT/'scripts/game/broadleaf_distance.py')
D=importlib.util.module_from_spec(spec);spec.loader.exec_module(D)
B,S,N,O,F,A=D.B,D.S,D.N,D.O,D.F,D.A
KEY='_seaplane_crown_impostor'
WIDGET='/ImpostorBaker/BP/EUW_Impostor_Editor.EUW_Impostor_Editor'
DEST='/Game/SeaplaneVR/Environment/CoastalCrown_Impostor_V1'
MESH=DEST+'/SM_CoastalCrown_Far'

def render_buffers(mesh,lod):
    h=hashlib.sha256();sections=[];sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    for section in range(mesh.get_num_sections(lod)):
        verts,indices,normals,uvs,tangents=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,section)
        h.update(array.array('I',indices).tobytes())
        for values in [verts,normals]:h.update(array.array('f',(v for row in values for v in [row.x,row.y,row.z])).tobytes())
        h.update(array.array('f',(v for row in uvs for v in [row.x,row.y])).tobytes())
        h.update(array.array('f',(v for row in tangents for v in [row.tangent_x.x,row.tangent_x.y,row.tangent_x.z,float(row.flip_tangent_y)])).tobytes())
        sections.append(dict(vertices=len(verts),indices=len(indices),material_slot=sub.get_lod_material_slot(mesh,lod,section)))
    return dict(sha256=h.hexdigest(),sections=sections,triangles=mesh.get_num_triangles(lod))

def finish_assets(p):
    mesh=U.load_asset(MESH);original=U.load_asset(B.B.asset(p,'SM_CoastalCrown_02'));sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    S.require(mesh.get_num_lods()==5 and mesh.get_num_sections(4)==4,'Observed fifth LOD with retained empty source slots required')
    far_before=render_buffers(mesh,4)
    populated=[i for i,v in enumerate(far_before['sections']) if v['indices']]
    S.require(populated==[3] and far_before['triangles']==8,'Only the eight-triangle impostor section may contain geometry')
    pairs=[]
    for lod in range(4):
        old,new=render_buffers(original,lod),render_buffers(mesh,lod)
        N.C.equal(new,old,'Copied near render buffers LOD'+str(lod));pairs.append(old)
    S.require(mesh.get_num_triangles(4)<=128,'Compact appended impostor geometry required')
    for i,role in enumerate(B.B.ROLES):mesh.set_material(i,U.load_asset(B.B.asset(p,'M_Crown_'+role)))
    screens=p['lod_screens']+[.022];S.require(sub.set_lod_screen_sizes(mesh,screens),'Five-LOD transition settings failed')
    for lod in range(5):
        for section in range(mesh.get_num_sections(lod)):sub.enable_section_collision(mesh,False,lod,section)
    assets=U.EditorAssetLibrary.list_assets(DEST,True,False)
    for path in assets:S.require(U.EditorAssetLibrary.save_loaded_asset(U.load_asset(path),False),'Explicit new asset save failed '+path)
    far_slot=sub.get_lod_material_slot(mesh,4,3);far_mat=mesh.get_material(far_slot)
    result=dict(mesh=mesh.get_path_name(),near_render_buffers=pairs,last_render_buffers=render_buffers(mesh,4),last_material=far_mat.get_path_name(),screens=list(sub.get_lod_screen_sizes(mesh)),assets=assets)
    p['impostor'].update(stage='READY_UNASSIGNED',native_facts=result);F.write(B.PROFILE,p)
    return result

def prepare(p,widget):
    E=U.MaterialEditingLibrary
    S.require(not U.EditorAssetLibrary.list_assets(DEST,True,False),'Inspect partial preparation before changing assets')
    materials=[];rows=[]
    fn=U.load_asset('/ImpostorBaker/MaterialFunctions/ImposterCaptureSwitch.ImposterCaptureSwitch')
    for role in B.B.ROLES:
        mat=U.EditorAssetLibrary.duplicate_asset(B.B.asset(p,'M_Crown_'+role),DEST+'/M_Capture_'+role)
        S.require(isinstance(mat,U.Material),'Capture material copy failed')
        attrs=E.create_material_expression(mat,U.MaterialExpressionMakeMaterialAttributes,500,0)
        switch=E.create_material_expression(mat,U.MaterialExpressionMaterialFunctionCall,750,0)
        switch.set_material_function(fn)
        links=[]
        for prop,pin in [('BASE_COLOR','BaseColor'),('METALLIC','Metallic'),('SPECULAR','Specular'),('ROUGHNESS','Roughness'),('EMISSIVE_COLOR','EmissiveColor'),('NORMAL','Normal'),('OPACITY_MASK','OpacityMask'),('SUBSURFACE_COLOR','SubsurfaceColor')]:
            key=getattr(U.MaterialProperty,'MP_'+prop);node=E.get_material_property_input_node(mat,key)
            if node:
                source=E.get_material_property_input_node_output_name(mat,key)
                S.require(E.connect_material_expressions(node,source,attrs,pin),'Capture attribute connection failed '+pin);links.append(prop)
        normal_space=E.create_material_expression(mat,U.MaterialExpressionStaticBool,500,450);normal_space.set_editor_property('value',True)
        sign=E.create_material_expression(mat,U.MaterialExpressionTwoSidedSign,500,600)
        S.require(E.connect_material_expressions(attrs,'',switch,'Material Attributes') and E.connect_material_expressions(normal_space,'',switch,'IsTangentSpaceNormal') and E.connect_material_expressions(sign,'',switch,'Two Sided Sign'),'Capture switch inputs failed')
        mat.set_editor_property('use_material_attributes',True)
        S.require(E.connect_material_property(switch,'Result',U.MaterialProperty.MP_MATERIAL_ATTRIBUTES),'Capture attributes output failed')
        errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Capture shader compile failed '+str(errors))
        S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Capture material save failed')
        materials.append(mat);rows.append(dict(path=mat.get_path_name(),copied_inputs=links,compile_errors=list(errors)))
    mesh=U.EditorAssetLibrary.duplicate_asset(B.B.asset(p,'SM_CoastalCrown_02'),MESH);S.require(mesh and mesh.get_num_lods()==4,'Four-LOD mesh copy required')
    for i,mat in enumerate(materials):mesh.set_material(i,mat)
    S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Working mesh save failed')
    widget.call_method('setAsset',args=(mesh,))
    settings={'frames XY':12,'resolution':2048,'scene Capture Resolution':512,'impostor Type':'Upper Hemisphere Only',
              'captureUsingGBuffer':False,'orthographic':True,'new Asset Path':DEST,'use Relative Path':False,
              'new Asset Texture Prefix':'T_CrownFar','new Asset MIC Prefix':'MI_CrownFar','existingImpostorFoundBehavior':'Add New LOD',
              'parallax Mode':'Single Sample Parallax','shading Model Override':'Two Sided Foliage','constant Roughness':.82,'constant Specular':.25,
              'subsurface Color':dict(r=.25,g=.25,b=.25,a=1),'color Maps to Render':['BaseColor','Normal','Subsurface'],
              'channel Packed Masks':[dict(r='Roughness',g='Specular',b='Metallic',a='None')]}
    S.require(U.ToolsetLibrary.set_object_properties(widget,json.dumps(settings)),'Inspected baker settings refused')
    actual=json.loads(U.ToolsetLibrary.get_object_properties(widget,list(settings)))
    p['impostor']=dict(stage='PREPARED',destination=DEST,mesh=MESH,settings=actual,scope='Built-in hemisphere baker on a copy, with capture switches on copied materials for the fixed forward renderer. Saved near source/production map remain unchanged. Third native visual cycle is reserved for the rendered candidate.')
    F.write(B.PROFILE,p)
    return dict(materials=rows,mesh=mesh.get_path_name(),settings=actual)

def main(mode,run_id):
    if mode=='EXIT':
        p=S.read(B.PROFILE);S.require(p['impostor']['stage']=='ARCHIVED_REJECTED' and not O.dirty_package_names(U),'Restored clean editor required before normal exit')
        S.require(A.packages()==S.read(ROOT/p['distance_policy']['saved_receipt'])['packages'],'All original native bytes required')
        S.require(not U.get_editor_subsystem(U.LevelEditorSubsystem).is_in_play_in_editor(),'No PIE allowed')
        out=ROOT/'gates/mcp'/run_id;S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id) and not out.exists(),'Fresh exit receipt required');out.mkdir(parents=True)
        F.write(out/'result.json',dict(result='NORMAL_EDITOR_EXIT_REQUESTED',pid=os.getpid(),command='QUIT_EDITOR',clean=True))
        U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
        return json.dumps(dict(result='NORMAL_EDITOR_EXIT_REQUESTED',pid=os.getpid()))
    if mode in ['CLEANUP_INSPECT','CLEANUP']:return cleanup(mode,run_id)
    S.require(mode in ['INSPECT','CAPTURE_INSPECT','MESH_INSPECT','OPEN','PREPARE','RENDER','CREATE','RELOCATE','FINISH_ASSETS','STATUS','CLOSE'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Defined impostor operation required')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Fresh receipt required');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),scene_changed=False)
    try:
        p=S.read(B.PROFILE);prior=S.read(ROOT/p['distance_policy']['saved_receipt']);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        r['world']=N.world(U).get_outermost().get_path_name();r['dirty_before']=O.dirty_package_names(U)
        # Loading the installed editor utility Blueprints dirties their generated
        # editor state. Never save these engine packages; require all game assets clean.
        misplaced=[DEST+v for v in ['MI_CrownFar_SM_CoastalCrown_Far','T_CrownFar_SM_CoastalCrown_Far_BaseColor','T_CrownFar_SM_CoastalCrown_Far_Normal','T_CrownFar_SM_CoastalCrown_Far_PackedMasks_1','T_CrownFar_SM_CoastalCrown_Far_Subsurface']]
        allowed_dirty=lambda v:v.startswith('/ImpostorBaker/') or (p.get('impostor',{}).get('stage')=='CREATED' and (v.startswith(DEST+'/') or (mode=='RELOCATE' and v in misplaced)))
        S.require(r['world']==S.MAP and not level.is_in_play_in_editor() and all(allowed_dirty(v) for v in r['dirty_before']),'Clean production required')
        current=A.packages();S.require(all(current[k]==v for k,v in prior['packages'].items()),'Saved native baseline changed')
        S.require(all(k.startswith(DEST.removeprefix('/Game/')+'/') for k in set(current)-set(prior['packages'])),'Unexpected new package')
        before=O.observe(U,N);policies=D.policies();state=getattr(U,KEY,{})
        subsystem=U.get_editor_subsystem(U.EditorUtilitySubsystem)
        if mode=='INSPECT':
            r['widget']=U.load_asset(WIDGET).get_path_name()
            r['utility_api']={k:str(getattr(subsystem,k).__doc__) for k in ['spawn_and_register_tab_and_get_id','close_tab_by_id']}
            r['call_method_doc']=str(U.Object.call_method.__doc__)
        elif mode=='CAPTURE_INSPECT':
            E=U.MaterialEditingLibrary;fn=U.load_asset('/ImpostorBaker/MaterialFunctions/ImposterCaptureSwitch.ImposterCaptureSwitch')
            r['capture_switch']=fn.get_path_name();r['inputs']=[];r['outputs']=[]
            for node in E.get_material_function_expressions(fn):
                if isinstance(node,U.MaterialExpressionFunctionInput):r['inputs'].append(dict(name=str(node.get_editor_property('input_name')),type=str(node.get_editor_property('input_type'))))
                if isinstance(node,U.MaterialExpressionFunctionOutput):r['outputs'].append(str(node.get_editor_property('output_name')))
            r['forward_shading']=U.SystemLibrary.get_console_variable_string_value('r.ForwardShading')
            r['near_materials']=[B.B.asset(p,'M_Crown_'+v) for v in B.B.ROLES]
        elif mode=='MESH_INSPECT':
            mesh=U.load_asset(MESH);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
            r['mesh']=dict(lods=mesh.get_num_lods(),sections=[mesh.get_num_sections(i) for i in range(mesh.get_num_lods())],triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],slots=[str(v) for v in mesh.get_editor_property('static_materials')],screens=list(sub.get_lod_screen_sizes(mesh)))
        elif mode=='OPEN':
            S.require(not state,'Existing impostor widget must be reused')
            widget,tab=subsystem.spawn_and_register_tab_and_get_id(U.load_asset(WIDGET))
            S.require(widget and tab,'Impostor editor creation failed')
            state=dict(widget=widget,tab=tab,pid=os.getpid());setattr(U,KEY,state)
            r.update(widget=widget.get_path_name(),tab=str(tab))
        else:
            S.require(state and state['pid']==os.getpid(),'Owned current widget required')
            if mode=='PREPARE':
                S.require(p['source_cycles_used']==2 and p['native_visual_cycles_used']==2,'Existing remaining cycle required')
                r['prepared']=prepare(p,state['widget'])
            elif mode=='RENDER':
                S.require(p['impostor']['stage']=='PREPARED' and p['native_visual_cycles_used']==2,'Prepared final native cycle required')
                p['native_visual_cycles_used']=3;p['impostor']['stage']='RENDERING';F.write(B.PROFILE,p)
                state['widget'].call_method('RenderFrames')
            elif mode=='CREATE':
                S.require(p['impostor']['stage']=='RENDERING' and state['widget'].get_editor_property('rendered') and not state['widget'].get_editor_property('rendering'),'Completed one bake required')
                state['widget'].call_method('Create Static Assets')
                p['impostor']['stage']='CREATED';F.write(B.PROFILE,p)
            elif mode=='RELOCATE':
                S.require(p['impostor']['stage']=='CREATED','Only the observed unsaved bake outputs may move')
                r['relocated']=[]
                for old in misplaced:
                    new=DEST+'/'+old[len(DEST):]
                    S.require(U.EditorAssetLibrary.does_asset_exist(old) and not U.EditorAssetLibrary.does_asset_exist(new),'Exact new output identity required')
                    obj=U.load_asset(old);S.require(isinstance(obj,(U.Texture2D,U.MaterialInstanceConstant)),'Only authored texture/MIC output may move')
                    S.require(U.EditorAssetLibrary.rename_loaded_asset(obj,new),'Output move failed')
                    if U.EditorAssetLibrary.does_asset_exist(old):
                        redirector=U.load_asset(old);S.require(redirector and redirector.get_class().get_name()=='ObjectRedirector','Old path must only be a redirector')
                        S.require(U.EditorAssetLibrary.delete_loaded_asset(redirector),'Own redirector cleanup failed')
                    r['relocated'].append(dict(old=old,new=obj.get_path_name()))
                S.require(U.ToolsetLibrary.set_object_properties(state['widget'],json.dumps({'new Asset Path':DEST+'/'})),'Corrected output folder refused')
            elif mode=='FINISH_ASSETS':
                S.require(p['impostor']['stage']=='CREATED','Created bake required');r['assets']=finish_assets(p)
            elif mode=='CLOSE':
                r['closed']=subsystem.close_tab_by_id(state['tab']);S.require(r['closed'],'Owned tab close failed');setattr(U,KEY,{})
            else:
                r['widget']=state['widget'].get_path_name()
                keys=['static Mesh','rendered','rendering','frames XY','resolution','scene Capture Resolution','impostor Type','captureUsingGBuffer','new Asset Path','use Relative Path','parallax Mode','curframe','currentMapIndex','totalMaps','created MIC','processed Texture Path','processed MIC Path']
                r['settings']={k:str(state['widget'].get_editor_property(k)) for k in keys}
        S.compare_world(O.observe(U,N),before,N.C);N.C.equal(D.policies(),policies,'Preserve HISM policies')
        r['dirty_after']=O.dirty_package_names(U)
        current=A.packages();S.require(all(current[k]==v for k,v in prior['packages'].items()) and all(k.startswith(DEST.removeprefix('/Game/')+'/') for k in set(current)-set(prior['packages'])),'Changes must stay in new impostor directory')
        S.require(all(allowed_dirty(v) for v in r['dirty_after']),'Unexpected dirty game package')
        r.update(result='IMPOSTOR_'+mode+'_PASS',actors=len(before['actors']),packages=current)
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Impostor operation failed'))
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))

def cleanup(mode,run_id):
    import gzip,zipfile
    S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Fresh cleanup ID required')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve cleanup receipt');out.mkdir(parents=True)
    r=dict(result='FAIL',pid=os.getpid(),mode=mode)
    try:
        p=S.read(B.PROFILE);S.require(p['impostor']['stage']=='PARKED','Only rejected unassigned assets may be archived/removed')
        level=U.get_editor_subsystem(U.LevelEditorSubsystem);S.require(not level.is_in_play_in_editor() and not O.dirty_package_names(U),'Clean restored production required')
        base=json.loads(gzip.decompress((ROOT/'gates/mcp/crown-policy-fresh-finish-1/world-after.json.gz').read_bytes()));before=O.observe(U,N);S.compare_world(before,base,N.C)
        prior=S.read(ROOT/p['distance_policy']['saved_receipt'])['packages'];current=A.packages();S.require(all(current[k]==v for k,v in prior.items()),'Original native bytes changed')
        delta={k:v for k,v in current.items() if k not in prior};S.require(len(delta)==9 and all(k.startswith(DEST.removeprefix('/Game/')+'/') for k in delta),'Exactly nine generated native assets required')
        paths=['/Game/'+k.removesuffix('.uasset') for k in sorted(delta)]
        r['references']={path:list(U.EditorAssetLibrary.find_package_referencers_for_asset(path,True)) for path in paths}
        S.require(all(ref.startswith(DEST+'/') for refs in r['references'].values() for ref in refs),'Generated assets have external referencers')
        r['generated_packages']=delta
        if mode=='CLEANUP':
            archive=S.read(ROOT/'gates/crown-impostor/rejected-native-assets.json');file=ROOT/archive['file']
            S.require(S.sha(file)==archive['sha256'] and archive['packages']==delta,'Verified native backup required')
            with zipfile.ZipFile(file) as z:
                S.require(set(z.namelist())==set(delta),'Exact archive inventory required')
                for path,h in delta.items():S.require(hashlib.sha256(z.read(path)).hexdigest()==h,'Native archive payload differs')
            S.require(U.EditorAssetLibrary.delete_loaded_assets([U.load_asset(path) for path in paths]),'Scoped generated asset cleanup failed')
            S.require(A.packages()==prior,'Original native package inventory must be restored exactly')
            p['impostor']['stage']='ARCHIVED_REJECTED';p['impostor']['native_archive']=archive;F.write(B.PROFILE,p)
        S.compare_world(O.observe(U,N),before,N.C);N.C.equal(D.policies(),S.read(ROOT/p['distance_policy']['saved_receipt'])['policies_after'],'Saved policies unchanged')
        r.update(result='IMPOSTOR_'+mode+'_PASS',packages=A.packages(),dirty_after=O.dirty_package_names(U));S.require(not r['dirty_after'],'Cleanup left dirty packages')
        F.world_file(out/'world-after.json.gz',O.observe(U,N))
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Cleanup failed'))
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))
